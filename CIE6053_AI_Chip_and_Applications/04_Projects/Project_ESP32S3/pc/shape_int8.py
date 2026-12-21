"""Train an INT8 classifier on desktop shape features, or replay a saved tray."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
import tensorflow as tf

from pipeline import LABELS, embed as embed_model, read_manifest, scores_for
from shape_reference import describe, read_gray


def inputs_for(features, mean, scale):
    return np.clip((features - mean) / scale, -6, 6).astype(np.float32)


def rotate_image(gray, angle):
    matrix = cv2.getRotationMatrix2D((31.5, 31.5), angle, 1.0)
    return cv2.warpAffine(gray, matrix, (64, 64), borderMode=cv2.BORDER_REPLICATE)


def train(args):
    rows = read_manifest(args.manifest, pilot_capture_split=args.pilot_capture_split)
    classes = np.array([int(row["class_id"]) for row in rows], dtype=np.int32)
    splits = np.array([row["split"] for row in rows])
    training = splits == "train"
    validation = splits == "val"
    if set(classes[training]) != set(range(len(LABELS))) or not validation.any():
        raise ValueError("Require every class in training and at least one validation image")

    angles = [360.0 * step / args.augment_rotations for step in range(1, args.augment_rotations)] if args.augment_rotations > 1 else []
    eval_features = []
    train_features = []
    train_classes = []
    for row, cid in zip(rows, classes):
        gray = read_gray(args.manifest.parent / row["path"])
        base = describe(gray)
        eval_features.append(base)
        if row["split"] == "train":
            train_features.append(base)
            train_classes.append(cid)
            for angle in angles:
                train_features.append(describe(rotate_image(gray, angle)))
                train_classes.append(cid)
    features = np.stack(eval_features)
    train_x = np.stack(train_features)
    train_y = np.array(train_classes, dtype=np.int32)
    mean = train_x.mean(0).astype(np.float32)
    scale = (train_x.std(0) + .02).astype(np.float32)
    train_inputs = inputs_for(train_x, mean, scale)
    inputs = inputs_for(features, mean, scale)
    class_weight = None
    if angles:
        counts = np.bincount(train_y, minlength=len(LABELS))
        class_weight = {index: float(len(train_y)) / (len(LABELS) * counts[index]) for index in range(len(LABELS))}

    tf.keras.utils.set_random_seed(6053)
    classifier = tf.keras.Sequential([
        tf.keras.layers.Input((train_inputs.shape[1],)),
        tf.keras.layers.Dense(16, activation="relu"),
        tf.keras.layers.Dense(len(LABELS), activation="softmax"),
    ])
    classifier.compile("adam", "sparse_categorical_crossentropy", metrics=["accuracy"])
    classifier.fit(
        train_inputs, train_y, validation_data=(inputs[validation], classes[validation]),
        class_weight=class_weight, batch_size=32 if angles else 16, epochs=100, verbose=0,
        callbacks=[tf.keras.callbacks.EarlyStopping(patience=12, restore_best_weights=True)],
    )

    def representative():
        stride = max(1, len(train_inputs) // 400) if angles else 1
        for sample in train_inputs[::stride]:
            yield [sample[None, :]]

    converter = tf.lite.TFLiteConverter.from_keras_model(classifier)
    converter.representative_dataset = representative
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    converter.inference_input_type = tf.int8
    converter.inference_output_type = tf.int8
    model = converter.convert()
    args.out.mkdir(parents=True, exist_ok=True)
    model_path = args.out / "parts_shape_int8.tflite"
    model_path.write_bytes(model)
    np.savez(args.out / "shape_normalization.npz", mean=mean, scale=scale)

    metrics = {
        "manifest": str(args.manifest), "manifest_sha256": hashlib.sha256(args.manifest.read_bytes()).hexdigest(),
        "opencv": cv2.__version__, "class_order": LABELS, "training_count": int(training.sum()),
        "augmented_training_count": int(len(train_y)), "augment_rotations": int(args.augment_rotations),
        "input_features": inputs.shape[1], "model_bytes": len(model), "model_sha256": hashlib.sha256(model).hexdigest(),
        "splits": {},
    }
    with (args.out / "predictions.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(["split", "frame_id", "slot", "truth", "guess", "score"])
        for split in ("val", "test"):
            indexes = np.flatnonzero(splits == split)
            if not len(indexes):
                continue
            confusion = np.zeros((len(LABELS), len(LABELS)), dtype=int)
            for index, (_, probabilities) in zip(indexes, scores_for(model_path, inputs[indexes], tf)):
                guess = int(probabilities.argmax())
                truth = classes[index]
                confusion[truth, guess] += 1
                row = rows[index]
                writer.writerow([split, row["frame_id"], row["slot"], LABELS[truth], LABELS[guess],
                                 float(probabilities[guess])])
            metrics["splits"][split] = {"count": len(indexes), "correct": int(confusion.trace()),
                                        "confusion": confusion.tolist()}
    (args.out / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics))


def replay(args):
    with np.load(args.model_dir / "shape_normalization.npz") as saved:
        mean, scale = saved["mean"], saved["scale"]
    features = np.stack([
        describe(read_gray(args.prefix.with_name(args.prefix.name + slot + ".PGM")),
                 filter_weak_border=args.filter_weak_border) for slot in "ABC"
    ])
    model_path = args.model_dir / "parts_shape_int8.tflite"
    for slot, (_, probabilities) in zip("ABC", scores_for(model_path, inputs_for(features, mean, scale), tf)):
        guess = int(probabilities.argmax())
        print(json.dumps({"slot": slot, "guess": LABELS[guess], "score": float(probabilities[guess])}))


def embed(args):
    model = args.model_dir / "parts_shape_int8.tflite"
    with np.load(args.model_dir / "shape_normalization.npz") as saved:
        mean, scale = saved["mean"], saved["scale"]
    if mean.shape != (343,) or scale.shape != mean.shape or not np.isfinite(mean).all() or \
            not np.isfinite(scale).all() or (scale <= 0).any():
        raise ValueError("Require 343 finite shape normalization constants with positive scales")
    embed_model(model, args.header, preprocess="raw")
    with args.header.open("a", encoding="ascii") as output:
        output.write("\n#define PARTS_SHAPE_PREPROCESS 1\n")
        output.write(f"inline constexpr bool kFilterWeakBorder = {str(args.filter_weak_border).lower()};\n")
        for name, values in (("kShapeMean", mean), ("kShapeScale", scale)):
            output.write(f"inline constexpr float {name}[] = {{\n")
            for start in range(0, len(values), 6):
                literals = ", ".join(float(value).hex() + "f" for value in values[start:start + 6])
                output.write(f"    {literals},\n")
            output.write("};\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    training = commands.add_parser("train")
    training.add_argument("--manifest", required=True, type=Path)
    training.add_argument("--pilot-capture-split", action="store_true")
    training.add_argument("--out", required=True, type=Path)
    training.add_argument("--augment-rotations", type=int, default=1,
                          help="Number of evenly spaced 0..360 rotation angles per training image (e.g. 12)")
    playback = commands.add_parser("replay")
    playback.add_argument("prefix", type=Path, help="Prefix of three saved A/B/C PGM images")
    playback.add_argument("--model-dir", required=True, type=Path)
    firmware = commands.add_parser("embed")
    firmware.add_argument("--model-dir", required=True, type=Path)
    firmware.add_argument("--header", type=Path, default=Path("firmware/main/model_data.h"))
    for command in (playback, firmware):
        command.add_argument("--filter-weak-border", action="store_true",
                             help="Ignore faint contours connected to the crop border")
    args = parser.parse_args()
    cv2.setNumThreads(2)
    tf.config.threading.set_inter_op_parallelism_threads(2)
    tf.config.threading.set_intra_op_parallelism_threads(2)
    {"train": train, "replay": replay, "embed": embed}[args.action](args)


if __name__ == "__main__":
    main()
