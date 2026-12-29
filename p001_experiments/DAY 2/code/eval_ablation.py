"""Shared ExtraTrees ablation helpers for later DAY 2 stages.

Default DAY 2 run_all does not call these trainers. They exist so EXP-17～20
can start only after the block contract has passed.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from day2_paths import DAY2, TREE_COUNT
from exp_lib import fit_residual, make_extratrees, point_metrics, predict_residual


def contract_passed() -> bool:
    path = DAY2 / "EXP-16_block_contract" / "contract_checks.csv"
    if not path.is_file():
        return False
    checks = pd.read_csv(path)
    return bool(checks.passed.all())


def require_contract() -> None:
    if not contract_passed():
        raise SystemExit("EXP-16 契约尚未通过，不能开始特征块训练。")


def write_pending(path: Path, experiment: str, reason: str) -> None:
    path.write_text(
        json.dumps(
            {
                "experiment": experiment,
                "status": "pending",
                "reason": reason,
                "trains_models": False,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def fit_predict(samples, engine, f, x, y, features, task, seed, fit_mask, target_mask):
    estimator = make_extratrees(TREE_COUNT[task], seed)
    bundle = fit_residual(engine, f[fit_mask], x[fit_mask], y[fit_mask], features, estimator)
    pred = predict_residual(engine, bundle, x[target_mask])
    stats = point_metrics(engine.points(samples, f[target_mask], y[target_mask], pred))
    return stats
