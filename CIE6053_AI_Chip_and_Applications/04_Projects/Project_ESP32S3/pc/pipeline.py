"""Train, convert, evaluate or export a C header for the parts-tray CNN."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

from preprocessing import MODES, model_inputs, resolve_mode

LABELS = ("empty", "nut", "washer", "screw")
OUT = Path("artifacts")
# Each profile selects the first convolution's stride and the last feature grid's side.
PROFILES = {"baseline": (1, 1), "compact": (2, 1), "spatial": (1, 2), "spatial-detail": (1, 4)}


def read_manifest(path, *, pilot_capture_split=False):
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    split_keys = ("frame_id", "session_id") if pilot_capture_split else ("frame_id", "session_id", "part_id")
    for key in split_keys:
        assigned = defaultdict(set)
        for row in rows:
            if row[key]:
                assigned[row[key]].add(row["split"])
        if any(len(splits) > 1 for splits in assigned.values()):
            raise ValueError(f"Data split overlap detected in {key}")
    seen = set()
    frames = defaultdict(set)
    paths = set()
    for row in rows:
        if row["split"] not in {"train", "val", "test"} or not row["frame_id"] or not row["session_id"]:
            raise ValueError(f"Check split, frame and session: {row}")
        c = int(row["class_id"])
        if not (0 <= c < len(LABELS) and LABELS[c] == row["label"]):
            raise ValueError(f"Check class ID and label: {row}")
        key = (row["frame_id"], row["slot"])
        if key in seen or row["slot"] not in "ABC" or len(row["slot"]) != 1:
            raise ValueError(f"Check unique frame and slot: {row}")
        seen.add(key)
        if bool(c) != bool(row["part_id"]):
            raise ValueError(f"Empty slots have no part ID. A part needs its physical ID: {row}")
        resolved = (path.parent / row["path"]).resolve()
        if resolved in paths:
            raise ValueError(f"Image used more than once: {resolved}")
        paths.add(resolved)
        frames[row["frame_id"]].add(row["slot"])
    if not rows or any(slots != set("ABC") for slots in frames.values()):
        raise ValueError("Every placement must include A, B and C.")
    return rows


def load_split(manifest, split, *, pilot_capture_split=False, preprocess="raw"):
    records = [r for r in read_manifest(manifest, pilot_capture_split=pilot_capture_split) if r["split"] == split]
    ys = np.array([int(row["class_id"]) for row in records], dtype=np.int32)
    if set(ys) != set(range(4)):
        raise ValueError(f"Split '{split}' must contain all four classes")
    images = []
    for row in records:
        path = manifest.parent / row["path"]
        with Image.open(path) as image:
            if image.size != (64, 64) or image.mode != "L":
                raise ValueError(f"Require a 64x64 8-bit grayscale image: {path}")
            images.append(np.asarray(image))
    return model_inputs(images, preprocess), ys, records


def audit(manifest, *, pilot_capture_split=False):
    rows = read_manifest(manifest, pilot_capture_split=pilot_capture_split)
    counts = defaultdict(Counter)
    seen_parts = {}
    issues, missing, unreadable, copied = [], 0, 0, 0
    for row in rows:
        split, label = row["split"], row["label"]
        counts[split][label] += 1
        path = manifest.parent / row["path"]
        if not path.is_file():
            missing += 1
            issues.append(f"Missing: {row['path']}")
            continue
        try:
            with Image.open(path) as image:
                if image.size != (64, 64) or image.mode != "L":
                    raise ValueError("expected 64x64 grayscale")
                pixels = image.tobytes()
        except (OSError, ValueError) as error:
            unreadable += 1
            issues.append(f"Invalid image {row['path']}: {error}")
            continue
        if label != "empty":
            digest = hashlib.sha256(pixels).digest()
            earlier_split, earlier_path = seen_parts.setdefault(digest, (split, row["path"]))
            if split != earlier_split:
                copied += 1
                issues.append(f"Same pixels in {earlier_split} and {split}: {earlier_path}, {row['path']}")
    incomplete = sorted(split for split in {"train", "val"} | counts.keys()
                        if set(counts[split]) != set(LABELS))
    if incomplete:
        issues.append(f"Splits missing one or more classes: {', '.join(incomplete)}")
    result = {
        "pilot_capture_split": pilot_capture_split,
        "rows": len(rows), "placements": len({row["frame_id"] for row in rows}),
        "by_split": {split: {label: counts[split][label] for label in LABELS}
                     for split in ("train", "val", "test") if split in counts},
        "missing_images": missing, "invalid_images": unreadable,
        "cross_split_identical_nonempty_images": copied,
        "incomplete_splits": incomplete, "ok": not issues,
    }
    print(json.dumps(result, indent=2))
    for issue in issues[:20]:
        print(issue)
    if len(issues) > 20:
        print(f"{len(issues) - 20} additional issues")
    return result


def train(args, tf):
    preprocess = resolve_mode(args.init_model.with_name("training.json"), args.preprocess) if args.init_model else args.preprocess or "raw"
    split_options = {"pilot_capture_split": args.pilot_capture_split, "preprocess": preprocess}
    x_train, y_train, train_rows = load_split(args.manifest, "train", **split_options)
    x_val, y_val, _ = load_split(args.manifest, "val", **split_options)
    tf.keras.utils.set_random_seed(6053)
    layers = tf.keras.layers
    stride, grid_side = PROFILES[args.profile]
    if args.init_model:
        net = tf.keras.models.load_model(args.init_model, compile=False)
    else:
        net = tf.keras.Sequential([
            layers.Input(shape=(64, 64, 1)),
            layers.Conv2D(8, 3, strides=stride, padding="same", activation="relu"),
            layers.MaxPooling2D(2),
            layers.Conv2D(16, 3, padding="same", activation="relu"),
            layers.MaxPooling2D(2),
            layers.Conv2D(32, 3, padding="same", activation="relu"),
            layers.AveragePooling2D(pool_size=16 // (stride * grid_side)),
            layers.Flatten(),
            layers.Dense(4, activation="softmax"),
        ])
    net.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.0005 if args.init_model else 0.001),
                loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    net.summary()
    sample_weights = None
    if args.balance_classes:
        class_counts = np.bincount(y_train, minlength=len(LABELS))
        weights = len(y_train) / (len(LABELS) * class_counts)
        sample_weights = weights[y_train]
    elif args.balance_layouts:
        slots = defaultdict(dict)
        for row in train_rows:
            slots[row["frame_id"]][row["slot"]] = row["class_id"]
        layouts = {frame: tuple(parts[slot] for slot in "ABC") for frame, parts in slots.items()}
        counts = Counter(layouts.values())
        sample_weights = np.array([
            len(layouts) / (len(counts) * counts[layouts[row["frame_id"]]]) for row in train_rows
        ], dtype=np.float32)
    balanced = args.balance_classes or args.balance_layouts
    batch_size = 8 if balanced else 32
    early_stop = [] if args.init_model else [tf.keras.callbacks.EarlyStopping(
        monitor="val_loss", patience=20 if balanced else 8, restore_best_weights=True)]
    fit_options = {"validation_data": (x_val, y_val), "epochs": args.epochs, "callbacks": early_stop}
    if args.augment_pose:
        pose = tf.keras.Sequential([
            layers.RandomFlip("horizontal_and_vertical", seed=6053),
            layers.RandomRotation(0.17, fill_mode="nearest", seed=6054),
            layers.RandomTranslation(0.10, 0.10, fill_mode="nearest", seed=6055),
        ])
        weights = sample_weights if sample_weights is not None else np.ones(len(y_train), dtype=np.float32)
        examples = tf.data.Dataset.from_tensor_slices((x_train, y_train, weights))
        examples = examples.shuffle(len(y_train), seed=6053).batch(batch_size)
        examples = examples.map(lambda images, labels, w: (pose(images, training=True), labels, w))
        history = net.fit(examples, **fit_options)
    else:
        history = net.fit(x_train, y_train, sample_weight=sample_weights, batch_size=batch_size, **fit_options)
    net.save(OUT / "parts.keras")
    (OUT / "history.json").write_text(json.dumps(history.history, indent=2), encoding="utf-8")
    record = {"preprocess": preprocess, "augment_pose": args.augment_pose}
    (OUT / "training.json").write_text(json.dumps(record, indent=2), encoding="utf-8")


def export(args, tf):
    net = tf.keras.models.load_model(OUT / "parts.keras", compile=False)
    preprocess = resolve_mode(OUT / "training.json", args.preprocess)
    x, y, _ = load_split(args.manifest, "train", pilot_capture_split=args.pilot_capture_split, preprocess=preprocess)
    rng = np.random.default_rng(6053)
    selections = [rng.permutation(np.flatnonzero(y == cls))[:75] for cls in range(4)]
    chosen = np.concatenate(selections)

    def representative():
        for idx in chosen:
            yield [x[idx:idx+1]]

    first_stride = net.layers[0].strides[0]
    feature_grid = net.layers[-2].input_shape[1:3]
    metadata = {"class_order": LABELS, "manifest": str(args.manifest), "pilot_capture_split": args.pilot_capture_split,
                "preprocess": preprocess, "manifest_sha256": hashlib.sha256(args.manifest.read_bytes()).hexdigest(),
                "first_conv_stride": first_stride,
                "feature_grid": feature_grid,
                "calibration_count": int(len(chosen)), "models": {}}
    for kind in ("fp32", "int8"):
        converter = tf.lite.TFLiteConverter.from_keras_model(net)
        if kind == "int8":
            converter.optimizations = [tf.lite.Optimize.DEFAULT]
            converter.representative_dataset = representative
            converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
            converter.inference_input_type = tf.int8
            converter.inference_output_type = tf.int8
        model = OUT / f"parts_{kind}.tflite"
        model.write_bytes(converter.convert())
        interpreter = tf.lite.Interpreter(model_path=str(model), num_threads=1)
        interpreter.allocate_tensors()
        input_, output = interpreter.get_input_details()[0], interpreter.get_output_details()[0]
        expected = np.int8 if kind == "int8" else np.float32
        if input_["dtype"] != expected or output["dtype"] != expected:
            raise ValueError(f"Unexpected input or output dtype in {model}")
        if list(input_["shape"]) != [1, 64, 64, 1] or list(output["shape"]) != [1, 4]:
            raise ValueError("Unexpected fixed batch-1 input/output shape")
        print(model, model.stat().st_size, "bytes",
              "input", input_["quantization"], "output", output["quantization"])
        metadata["models"][kind] = {
            "bytes": model.stat().st_size,
            "sha256": hashlib.sha256(model.read_bytes()).hexdigest(),
            "input_dtype": str(input_["dtype"].__name__),
            "output_dtype": str(output["dtype"].__name__),
            "input_quantization": [float(input_["quantization"][0]), int(input_["quantization"][1])],
            "output_quantization": [float(output["quantization"][0]), int(output["quantization"][1])],
        }
    (OUT / "models.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print("Calibration ROIs:", [len(s) for s in selections])


def scores_for(model, xs, tf):
    it = tf.lite.Interpreter(model_path=str(model), num_threads=1)
    it.allocate_tensors()
    inp, out = it.get_input_details()[0], it.get_output_details()[0]
    integer = inp["dtype"] == np.int8
    if integer:
        si, zi = inp["quantization"]
        so, zo = out["quantization"]
        if si <= 0 or so <= 0:
            raise ValueError("Invalid per-tensor quantization parameters")
    for i in range(len(xs)):
        x = xs[i:i+1]
        if integer:
            x = np.clip(np.floor(x / si + .5) + zi, -128, 127).astype(np.int8)
        it.set_tensor(inp["index"], x)
        it.invoke()
        raw = it.get_tensor(out["index"])[0]
        probs = ((raw.astype(np.float32) - zo) * so) if integer else raw
        yield raw, probs


def evaluate(args, tf):
    if not 0.0 <= args.threshold <= 1.0:
        raise ValueError("Threshold must be in [0, 1]")
    preprocess = resolve_mode(OUT / "models.json", args.preprocess)
    xs, ys, rows = load_split(args.manifest, args.split, pilot_capture_split=args.pilot_capture_split, preprocess=preprocess)
    for kind in ("fp32", "int8"):
        outrows = []
        matrix = np.zeros((4, 4), dtype=int)
        accepted = 0
        model = OUT / f"parts_{kind}.tflite"
        for row, y, (raw, probs) in zip(rows, ys, scores_for(model, xs, tf)):
            guess = int(np.argmax(probs))
            matrix[y, guess] += 1
            retained = float(probs[guess]) >= args.threshold
            accepted += retained
            outrows.append(dict(frame_id=row["frame_id"], slot=row["slot"], path=row["path"],
                                truth=int(y), guess=guess,
                                confidence=float(probs[guess]), accepted=int(retained),
                                **{f"prob{i}": float(a) for i, a in enumerate(probs)},
                                **{f"raw{i}": a.item() for i, a in enumerate(raw)}))
        stats = {"kind": kind, "split": args.split, "class_order": LABELS, "pilot_capture_split": args.pilot_capture_split,
                 "preprocess": preprocess,
                 "count": len(ys), "accuracy": float(matrix.trace() / len(ys)),
                 "recall": (matrix.diagonal() / matrix.sum(axis=1)).tolist(),
                 "confusion": matrix.tolist(), "threshold": args.threshold,
                 "acceptance_rate": accepted / len(ys),
                 "model_bytes": model.stat().st_size}
        stem = OUT / f"{args.split}_{kind}"
        stem.with_suffix(".json").write_text(json.dumps(stats, indent=2))
        with stem.with_suffix(".csv").open("w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(outrows[0]))
            writer.writeheader()
            writer.writerows(outrows)
        print(json.dumps(stats))


def embed(model, filename=Path("firmware/main/model_data.h"), *, preprocess=None):
    data = model.read_bytes()
    if len(data) < 12 or data[4:8] != b"TFL3":
        raise ValueError(f"Not a TFLite model: {model}")
    mode = resolve_mode(model.with_name("models.json"), preprocess)
    flag = "#define PARTS_CONTRAST_PREPROCESS 1\n\n" if mode == "contrast" else ""
    data_lines = ["  " + ", ".join(f"0x{b:02X}" for b in data[i:i+12]) + ","
                  for i in range(0, len(data), 12)]
    filename.write_text("#pragma once\n\n" + flag + "alignas(16) const unsigned char kModel[] = {\n"
                        + "\n".join(data_lines) + "\n};\n")
    print(f"{filename}: {len(data)} bytes from {model}, preprocess={mode}")


def main():
    global OUT
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("audit", "train", "export", "evaluate", "embed"))
    parser.add_argument("--manifest", type=Path, default=Path("manifest.csv"))
    parser.add_argument("--pilot-capture-split", action="store_true", help="Allow shared physical parts in a capture-separated pilot only")
    balance = parser.add_mutually_exclusive_group()
    balance.add_argument("--balance-classes", action="store_true", help="Train with inverse-frequency class weights and smaller batches")
    balance.add_argument("--balance-layouts", action="store_true", help="Train with equal total weight per observed tray layout")
    parser.add_argument("--epochs", type=int, default=60)
    parser.add_argument("--init-model", type=Path, help="Fine-tune from an existing Keras checkpoint")
    parser.add_argument("--profile", choices=PROFILES, default="baseline", help="Training architecture")
    parser.add_argument("--augment-pose", action="store_true", help="Rotate and translate only the training images")
    parser.add_argument("--split", choices=("val", "test"), default="val")
    parser.add_argument("--threshold", type=float, default=.80)
    parser.add_argument("--model", type=Path)
    parser.add_argument("--preprocess", choices=MODES, help="Apply the same preprocessing in training and inference")
    parser.add_argument("--header", type=Path, default=Path("firmware/main/model_data.h"), help="Output header for embed")
    parser.add_argument("--out", type=Path, default=OUT, help="Model and evaluation directory")
    args = parser.parse_args()
    if args.stage == "audit":
        if not audit(args.manifest, pilot_capture_split=args.pilot_capture_split)["ok"]:
            parser.exit(1)
        return
    if args.stage == "embed":
        embed(args.model or args.out / "parts_int8.tflite", args.header, preprocess=args.preprocess)
        return
    import tensorflow as tf

    OUT = args.out
    OUT.mkdir(parents=True, exist_ok=True)
    {"train": train, "export": export, "evaluate": evaluate}[args.stage](args, tf)


if __name__ == "__main__":
    main()
