"""Input transforms shared by training, calibration, and desktop replay."""

import json

import numpy as np


MODES = ("raw", "contrast")


def resolve_mode(metadata, requested=None):
    recorded = json.loads(metadata.read_text(encoding="utf-8")).get("preprocess") if metadata.is_file() else None
    if recorded is not None and recorded not in MODES:
        raise ValueError(f"Unknown preprocessing mode in {metadata}: {recorded}")
    if requested is not None and recorded is not None and requested != recorded:
        raise ValueError(f"Preprocessing mode differs from {metadata}: {requested} vs {recorded}")
    return requested or recorded or "raw"


def contrast_patch(pixels):
    if pixels.shape != (64, 64) or pixels.dtype != np.uint8:
        raise ValueError("Contrast preprocessing requires a 64x64 uint8 image")
    # The 5th and 95th percentile ranks of 4096 values are 204.75 and 3890.25.
    order = np.partition(pixels.ravel(), (204, 205, 3890, 3891))
    low = int(order[204]) + 3 * int(order[205])
    high = 3 * int(order[3890]) + int(order[3891])
    span = max(4 * 48, high - low)
    scaled = (40 * span + 175 * (4 * pixels.astype(np.int32) - low)) // span
    return np.clip(scaled, 0, 255).astype(np.uint8)


def model_inputs(images, mode):
    if mode == "contrast":
        images = [contrast_patch(image) for image in images]
    elif mode != "raw":
        raise ValueError(f"Unknown preprocessing mode: {mode}")
    return np.stack(images).astype(np.float32)[..., None] / np.float32(255.)
