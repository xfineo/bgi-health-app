"""Locate package files and load the frozen P001 sample/engine modules."""
from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True

PACKAGE = Path(__file__).resolve().parents[1]
DATA = PACKAGE / "data"
DIST = PACKAGE / "code" / "data_dist"
TRAIN = PACKAGE / "code" / "train_task"
ARCHIVE = PACKAGE / "archive" / "v1"
STUB_SLEEP = PACKAGE / "manifests" / "sleep_events_stub.csv"
MINUTE = DATA / "minute_hr_activity.csv"
DAILY = DATA / "daily_features.csv"
COVERAGE = DIST / "heart_rate_task_coverage.csv"

for path in (DIST, TRAIN):
    text = str(path)
    if text not in sys.path:
        sys.path.insert(0, text)


def load_modules():
    import summarize_session_duration as duration
    import summarize_heart_rate_tasks as coverage

    duration.DEFAULT_INPUT = MINUTE
    coverage.DEFAULT_INPUT = MINUTE
    coverage.DEFAULT_OUTPUT = COVERAGE

    import p001_running_samples as samples_mod
    import p001_running_engine as engine

    samples_mod.MINUTE = MINUTE
    samples_mod.DAILY = DAILY
    samples_mod.SLEEP = STUB_SLEEP
    engine.MINUTE = MINUTE
    engine.DAILY = DAILY
    engine.SLEEP = STUB_SLEEP
    engine.plt.rcParams["font.sans-serif"] = [
        "PingFang SC", "Hiragino Sans GB", "Heiti SC",
        "Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Arial Unicode MS",
    ]
    engine.plt.rcParams["axes.unicode_minus"] = False
    return samples_mod, engine
