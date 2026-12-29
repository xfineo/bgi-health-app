"""Locate DAY 1 frozen inputs and DAY 2 shared helpers."""
from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True

DAY2 = Path(__file__).resolve().parents[1]
ROOT = DAY2.parent
DAY1 = ROOT / "DAY 1"
DAY1_CODE = DAY1 / "code"
DAY2_CODE = Path(__file__).resolve().parent

for path in (DAY1_CODE, DAY2_CODE):
    text = str(path)
    if text not in sys.path:
        sys.path.insert(0, text)

from bootstrap import ARCHIVE, DAILY, DATA, MINUTE, load_modules  # noqa: E402

TREE_COUNT = {1: 256, 2: 256, 3: 48}
DELTA_GATE = 0.1
SEEDS = (0, 1, 42)
MIN_TRAIN_COVERAGE = 0.05
NEAR_ZERO_SHARE = 0.01
