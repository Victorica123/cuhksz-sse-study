"""Draw the capture firmware's ROI rectangles on a 320x240 preview image."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from recrop import read_rois

parser = argparse.ArgumentParser()
parser.add_argument("pgm", type=Path)
parser.add_argument("--roi", nargs=4, type=int, action="append", metavar=("X", "Y", "W", "H"))
args = parser.parse_args()
rois = args.roi or read_rois()
with Image.open(args.pgm) as original:
    if original.size != (320, 240) or len(rois) != 3:
        raise ValueError("Require 320x240 input and exactly three ROIs")
    image = original.convert("RGB").resize((960, 720), Image.Resampling.NEAREST)
draw = ImageDraw.Draw(image)
for name, (x, y, w, h) in zip("ABC", rois):
    if not (0 <= x < x + w <= 320 and 0 <= y < y + h <= 240):
        raise ValueError(f"ROI {name} falls outside the image")
    draw.rectangle((3*x, 3*y, 3*(x+w)-1, 3*(y+h)-1), outline="#2eaed8", width=3)
    draw.text((3*x+4, 3*y+4), f"{name} {x},{y},{w},{h}", fill="#2eaed8")
image.save("roi_preview.png")
print("Saved roi_preview.png at 3x scale. Coordinates refer to the 320x240 source.")
