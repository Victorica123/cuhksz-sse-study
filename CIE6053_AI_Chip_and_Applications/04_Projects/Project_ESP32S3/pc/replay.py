"""Classify a saved A/B/C PGM set and compare a replay with the board."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from demo import inspect_pair
from pipeline import LABELS, scores_for
from preprocessing import MODES, model_inputs, resolve_mode


def load(prefix, preprocess="raw"):
    pixels = []
    for slot in "ABC":
        path = prefix.with_name(prefix.name + slot + ".PGM")
        with Image.open(path) as image:
            if image.size != (64, 64) or image.mode != "L":
                raise ValueError(f"Expected 64×64 grayscale: {path}")
            pixels.append(np.asarray(image))
    return model_inputs(pixels, preprocess)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", type=Path, help="e.g. captures/S07P001")
    parser.add_argument("--second", type=Path, help="Optional second capture with the same tray")
    parser.add_argument("--model", type=Path, default=Path("artifacts/parts_int8.tflite"))
    parser.add_argument("--preprocess", choices=MODES, help="Override only for a model without its original metadata")
    parser.add_argument("--threshold", type=float, default=.80)
    args = parser.parse_args()
    if not 0 <= args.threshold <= 1:
        parser.error("--threshold must be in [0,1]")
    import tensorflow as tf

    preprocess = resolve_mode(args.model.with_name("models.json"), args.preprocess)
    frames = [list(scores_for(args.model, load(prefix, preprocess), tf))
              for prefix in [args.prefix] + ([args.second] if args.second else [])]
    last = frames[-1]
    for slot, (raw, probs) in zip("ABC", last):
        print(json.dumps({"slot": slot, "top": LABELS[int(np.argmax(probs))],
                          "raw": raw.tolist(), "probs": probs.tolist()}))
    if len(frames) == 2:
        first_scores = [probs for _, probs in frames[0]]
        last_scores = [probs for _, probs in last]
        slots, tray = inspect_pair(first_scores, last_scores, args.threshold)
        print(json.dumps({"slots": dict(zip("ABC", slots)), "tray": tray}))


if __name__ == "__main__":
    main()
