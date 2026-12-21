"""Measure a desktop shape-based reference on the same labeled captures."""

import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np

from pipeline import LABELS, read_manifest


BACKGROUND = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))
HOG = cv2.HOGDescriptor((32, 32), (16, 16), (8, 8), (8, 8), 9)
YY, XX = np.mgrid[0:32, 0:32]
RADIUS = np.sqrt((XX - 15.5)**2 + (YY - 15.5)**2)
STRONG_DETAIL = 38
WEAK_BORDER_PEAK = 55


def locate(gray, *, filter_weak_border=False):
    smooth = cv2.GaussianBlur(gray, (3, 3), 0)
    detail = cv2.subtract(cv2.morphologyEx(smooth, cv2.MORPH_CLOSE, BACKGROUND), smooth)
    best = None
    strength = 0.0
    for threshold in (16, 27, STRONG_DETAIL):
        mask = (detail >= threshold).astype(np.uint8)
        _, groups, stats, centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
        for index in range(1, len(stats)):
            x, y, width, height, area = stats[index]
            if not 12 <= area <= 950 or not 5 <= min(width, height) <= 35 or max(width, height) > 49:
                continue
            component = groups == index
            pixels = detail[component]
            touches_border = x == 0 or y == 0 or x + width == gray.shape[1] or y + height == gray.shape[0]
            if filter_weak_border and touches_border and pixels.max() < WEAK_BORDER_PEAK:
                continue
            distance = np.linalg.norm(centers[index] - 32)
            score = float(pixels.mean()) * float(area)**0.30 / (1 + distance / 48)
            if score > strength:
                strength = score
                best = (x, y, width, height, area, component)
    return detail, best, strength


def center_detail(detail, box, side=32):
    if box is None:
        return np.zeros((side, side), dtype=np.uint8)
    x, y, width, height, _, _ = box
    radius = max(width, height) / 2 + 3
    size = round(2 * radius)
    offset = np.array([[1, 0, radius - x - width/2], [0, 1, radius - y - height/2]], dtype=np.float32)
    patch = cv2.warpAffine(detail, offset, (size, size), borderMode=cv2.BORDER_REFLECT)
    patch = cv2.resize(patch, (side, side), interpolation=cv2.INTER_LINEAR)
    return cv2.normalize(patch, None, 0, 255, cv2.NORM_MINMAX)


def describe(gray, *, filter_weak_border=False):
    detail, box, strength = locate(gray, filter_weak_border=filter_weak_border)
    if box is None:
        return np.zeros(19 + HOG.getDescriptorSize())

    _, _, width, height, area, component = box
    contours, _ = cv2.findContours(component.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contour = max(contours, key=cv2.contourArea)
    _, (rw, rh), _ = cv2.minAreaRect(contour)
    filled = np.zeros_like(gray)
    cv2.drawContours(filled, [contour], -1, 1, thickness=-1)
    perimeter = max(1, cv2.arcLength(contour, True))
    contour_area = cv2.contourArea(contour)
    hull_area = max(1, cv2.contourArea(cv2.convexHull(contour)))
    corners = len(cv2.approxPolyDP(contour, .035 * perimeter, True))
    centered = center_detail(detail, box)
    radial = [centered[(RADIUS >= inner) & (RADIUS < inner + 3)].mean() for inner in (0, 3, 6, 9)]
    geometry = np.array([
        min(width, height), max(width, height), min(width, height) / max(width, height),
        min(rw, rh) / max(1, rw, rh), area, area / (width * height), contour_area / (width * height),
        area / max(1, filled.sum()), contour_area / hull_area, 4 * np.pi * contour_area / perimeter**2,
        corners, strength, *np.percentile(detail[component], (10, 50, 90)), *radial,
    ], dtype=np.float32)
    return np.concatenate((geometry, HOG.compute(centered).ravel()))


def read_gray(path):
    image = cv2.imdecode(np.frombuffer(path.read_bytes(), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    if image is None or image.shape != (64, 64):
        raise ValueError(f"Require a 64x64 grayscale image: {path}")
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--pilot-capture-split", action="store_true")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    cv2.setNumThreads(2)
    rows = read_manifest(args.manifest, pilot_capture_split=args.pilot_capture_split)
    features = np.stack([describe(read_gray(args.manifest.parent / row["path"])) for row in rows])
    classes = np.array([int(row["class_id"]) for row in rows], dtype=np.int32)
    splits = np.array([row["split"] for row in rows])
    train = splits == "train"
    if set(classes[train]) != set(range(len(LABELS))):
        raise ValueError("Each class must appear in the training split")
    mean = features[train].mean(0)
    scale = features[train].std(0) + .02
    inputs = ((features - mean) / scale).astype(np.float32)

    model = cv2.ml.SVM_create()
    model.setType(cv2.ml.SVM_C_SVC)
    model.setKernel(cv2.ml.SVM_RBF)
    model.setC(10)
    model.setGamma(1 / inputs.shape[1])
    if not model.train(inputs[train], cv2.ml.ROW_SAMPLE, classes[train]):
        raise RuntimeError("Shape classifier could not be trained")

    metrics = {"manifest": str(args.manifest), "class_order": LABELS, "splits": {}}
    predictions = []
    for split in ("val", "test"):
        indexes = np.flatnonzero(splits == split)
        if not len(indexes):
            continue
        guesses = model.predict(inputs[indexes])[1].ravel().astype(int)
        confusion = np.zeros((len(LABELS), len(LABELS)), dtype=int)
        np.add.at(confusion, (classes[indexes], guesses), 1)
        metrics["splits"][split] = {"count": len(indexes), "correct": int(confusion.trace()), "confusion": confusion.tolist()}
        for index, guess in zip(indexes, guesses):
            row = rows[index]
            predictions.append(dict(split=split, frame_id=row["frame_id"], slot=row["slot"],
                                    truth=LABELS[classes[index]], guess=LABELS[guess]))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    if predictions:
        with (args.out / "predictions.csv").open("w", newline="", encoding="utf-8") as output:
            writer = csv.DictWriter(output, fieldnames=list(predictions[0]))
            writer.writeheader()
            writer.writerows(predictions)
    print(json.dumps(metrics))


if __name__ == "__main__":
    main()
