#!/usr/bin/env python3
"""Run the full reproducible pipeline in order."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
SRC = Path(__file__).resolve().parent

STEPS = [
    "clean_bird_data.py",
    "clean_forest_data.py",
    "spatial_join.py",
    "forest_analysis.py",
    "resilience_analysis.py",
    "bird_analysis.py",
    "fragmentation_analysis.py",
    "visualization.py",
    "download_photos.py",
    "build_website_pages.py",
]


def main() -> int:
    for step in STEPS:
        print(f"\n===== {step} =====")
        proc = subprocess.run([PY, str(SRC / step)], cwd=str(ROOT))
        if proc.returncode != 0:
            print(f"FAILED {step} exit={proc.returncode}")
            return proc.returncode
    print("\nPipeline complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
