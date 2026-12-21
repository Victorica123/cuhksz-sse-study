"""Run the host pipeline on drawn fixtures, including a tray changed between frames."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

from plan import placements

LABELS = ("empty", "nut", "washer", "screw")
EXPECTED = (2, 1, 3)


def paint(cls, rng):
    background = int(rng.integers(66, 107))
    image = Image.new("L", (64, 64), background)
    draw = ImageDraw.Draw(image)
    x, y = map(int, rng.integers(25, 39, size=2))
    if cls == 1:
        draw.regular_polygon((x, y, 17), n_sides=6,
                             rotation=float(rng.integers(0, 60)), fill=214)
        draw.ellipse((x-6, y-6, x+6, y+6), fill=background)
    elif cls == 2:
        draw.ellipse((x-14, y-14, x+14, y+14), fill=168)
        draw.ellipse((x-10, y-10, x+10, y+10), fill=background)
    elif cls == 3:
        draw.rectangle((x-5, y-16, x+5, y+16), fill=225)
        draw.ellipse((x-10, y-18, x+10, y-5), fill=232)
        image = image.rotate(int(rng.integers(-180, 181)), fillcolor=background,
                             resample=Image.Resampling.BILINEAR)
    noise = rng.normal(0, 3.0, (64, 64))
    return np.clip(np.asarray(image, dtype=np.float32) + noise, 0, 255).astype(np.uint8)


def prepare(folder):
    images = folder / "captures"
    images.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(6053)
    rows = [r for r in placements() if r["session_id"] in {"S01", "S02", "S07", "S09"}]
    for row in rows:
        Image.fromarray(paint(row["class_id"], rng)).save(folder / row["path"])
    manifest = folder / "manifest.csv"
    with manifest.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return manifest, rng


def slot_status(first, second, expected, threshold):
    label = int(np.argmax(second))
    if int(np.argmax(first)) != label or min(first[label], second[label]) < threshold:
        return "UNKNOWN"
    return "OK" if label == expected else "MISSING" if label == 0 else "WRONG"


def inspect_pair(first, second, threshold):
    states = [slot_status(a, b, expected, threshold)
              for a, b, expected in zip(first, second, EXPECTED)]
    tray = "RECHECK" if "UNKNOWN" in states else "OK" if states == ["OK"] * 3 else "NG"
    return states, tray


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="work/demo", type=Path)
    parser.add_argument("--epochs", default=60, type=int)
    parser.add_argument("--profile", choices=("baseline", "compact"), default="baseline")
    args = parser.parse_args()
    out = args.out
    manifest, rng = prepare(out)
    models = out / "artifacts"
    env = {**os.environ, "TF_NUM_INTEROP_THREADS": "2", "TF_NUM_INTRAOP_THREADS": "4"}
    pipeline = Path(__file__).with_name("pipeline.py")
    for params in [("audit",), ("train", "--epochs", str(args.epochs), "--profile", args.profile), ("export",),
                   ("evaluate", "--split", "val"), ("evaluate", "--split", "test")]:
        subprocess.run([sys.executable, str(pipeline), *params, "--out", str(models),
                        "--manifest", str(manifest)], check=True, env=env)
    os.environ.update({key: env[key] for key in ("TF_NUM_INTEROP_THREADS", "TF_NUM_INTRAOP_THREADS")})
    import tensorflow as tf
    from pipeline import scores_for

    cases = [("complete", EXPECTED), ("missing_B", (2, 0, 3)), ("wrong_A", (1, 1, 3))]
    results = {}
    scores = {}
    for index, (case, labels) in enumerate(cases, 1):
        patches = np.stack([paint(cls, rng) for cls in labels])
        for slot, pixels in zip("ABC", patches):
            Image.fromarray(pixels).save(out / f"S00P{index:03d}{slot}.PGM")
        xs = patches.astype(np.float32)[..., None] / 255
        probs = [p for _, p in scores_for(models / "parts_int8.tflite", xs, tf)]
        scores[case] = probs
        states, tray = inspect_pair(probs, probs, .80)
        results[case] = {"labels": [LABELS[i] for i in labels], "slots": states, "tray": tray}
    states, tray = inspect_pair(scores["complete"], scores["missing_B"], .80)
    results["changed_between_frames"] = {"slots": states, "tray": tray}
    stats = {"source": "synthetic fixtures", "profile": args.profile,
             "hardware": None, "cases": results,
             "test": {kind: json.loads((models / f"test_{kind}.json").read_text())
                      for kind in ("fp32", "int8")}}
    (out / "demo_report.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats["cases"], indent=2))
    print(f"Evidence: {out / 'demo_report.json'}")


if __name__ == "__main__":
    main()
