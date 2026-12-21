"""Reproduce the complete experiment and PDF using the current interpreter."""

import argparse
import os
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("results"))
    parser.add_argument("--pdf-dir", type=Path, default=Path("output/pdf"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    for script, extra in [
        ("experiment.py", []),
        ("build_report.py", ["--pdf-dir", str(args.pdf_dir.resolve())]),
    ]:
        subprocess.run([sys.executable, str(root / script), "--out", str(args.out.resolve()), *extra],
                       env=env, check=True)


if __name__ == "__main__":
    main()
