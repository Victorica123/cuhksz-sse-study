"""Limit the official espressif/opencv 4.10.0~3 build to shape feature dependencies."""

import argparse
from pathlib import Path
import re


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("component", type=Path, help="Unpacked opencv component directory")
    args = parser.parse_args()
    cmake = args.component / "CMakeLists.txt"
    text = cmake.read_text(encoding="utf-8")
    optimized = text.replace('set(opt_flags "-Og ', 'set(opt_flags "-Os ')
    if "-DBUILD_LIST=objdetect" in text:
        if optimized != text:
            cmake.write_text(optimized, encoding="utf-8")
        return
    text = optimized
    changes = {
        r"set\(opencv_libraries[^)]*\)": "set(opencv_libraries objdetect calib3d features2d flann imgproc core)",
        r"set\(3rdparty_libraries[^)]*\)": "set(3rdparty_libraries zlib)",
        r" *-DOPENCV_EXTRA_MODULES_PATH=[^\n]+": "        -DBUILD_LIST=objdetect\n        -DWITH_QUIRC=0\n        -DWITH_OPENJPEG=0",
    }
    for pattern, replacement in changes.items():
        text, count = re.subn(pattern, replacement, text)
        if count != 1:
            raise ValueError(f"Unexpected ESP OpenCV component layout: {pattern}")
    for library in ("JPEG", "PNG", "TIFF", "WEBP"):
        text = text.replace(f"-DWITH_{library}=1", f"-DWITH_{library}=0")
    cmake.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
