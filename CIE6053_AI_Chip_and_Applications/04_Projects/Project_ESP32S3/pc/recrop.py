"""Recreate board-style slot images from previously saved grayscale frames."""

import argparse
from pathlib import Path
import re

from PIL import Image


def read_rois():
    header = Path(__file__).resolve().parents[1] / "firmware/main/roi_config.h"
    definition = re.search(r"\bkRois\s*\[\s*\]\s*=\s*\{(.*?)\}\s*;", header.read_text(encoding="utf-8"), re.DOTALL)
    if definition is None:
        raise ValueError(f"No kRois definition in {header}")
    rois = [tuple(map(int, values)) for values in re.findall(
        r"\{\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\}", definition[1]
    )]
    if len(rois) != 3:
        raise ValueError("Require exactly three ROIs")
    return rois


def axis_samples(start, length):
    for pixel in range(64):
        coordinate = max(0, min((pixel + 0.5) * length / 64 - 0.5, length - 1))
        lower = int(coordinate)
        yield start + lower, start + min(lower + 1, length - 1), coordinate - lower


def crop_slot(image, roi):
    x, y, width, height = roi
    if image.size != (320, 240) or image.mode != "L":
        raise ValueError("Require a 320x240 grayscale frame")
    if not (0 <= x <= 320 - width and 0 <= y <= 240 - height and width >= 2 and height >= 2):
        raise ValueError(f"Invalid ROI {roi}")
    pixels = image.load()
    xs = list(axis_samples(x, width))
    output = bytearray()
    for y0, y1, fy in axis_samples(y, height):
        for x0, x1, fx in xs:
            top = (1 - fx) * pixels[x0, y0] + fx * pixels[x1, y0]
            bottom = (1 - fx) * pixels[x0, y1] + fx * pixels[x1, y1]
            output.append(int((1 - fy) * top + fy * bottom + 0.5))
    return Image.frombytes("L", (64, 64), bytes(output))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    frames = sorted(args.source.glob("*F.PGM"))
    if not frames or args.source.resolve() == args.output.resolve():
        parser.error("Provide a folder of full-frame PGMs and a different output folder.")
    rois = read_rois()
    args.output.mkdir(parents=True, exist_ok=True)
    for frame in frames:
        with Image.open(frame) as image:
            for slot, roi in zip("ABC", rois):
                crop_slot(image, roi).save(args.output / f"{frame.stem[:-1]}{slot}.PGM")
    print(f"{len(frames)} full frames -> {len(frames)*3} slot images in {args.output}")


if __name__ == "__main__":
    main()
