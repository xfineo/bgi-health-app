"""EXP-02: reload archived v1 models and redraw the standard figures."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import ARCHIVE, load_modules

OUT = Path(__file__).resolve().parent
SEGMENTS = ((1, 5), (6, 10), (11, 15), (16, 20), (21, 30))
samples_mod, engine = load_modules()


def segment_table(mae: pd.DataFrame) -> pd.DataFrame:
    rows = []
    running = mae[mae.group.eq("running")]
    for lo, hi in SEGMENTS:
        z = running[running.step.between(lo, hi)]
        rows.append({
            "segment": f"{lo}-{hi}",
            "model_mae": float(z.model_mae.mean()),
            "persistence_mae": float(z.persistence_mae.mean()),
            "previous_minute_mae": float(z.previous_minute_mae.mean()),
            "sessions_min": int(z.intersection_sessions.min()),
        })
    return pd.DataFrame(rows)


def main() -> None:
    samples = samples_mod.Samples()
    recheck, reload_rows = [], []
    with threadpool_limits(limits=1):
        for task in (1, 2, 3):
            points = pd.read_csv(ARCHIVE / f"task_{task}" / "test_points.csv", float_precision="round_trip")
            mae, quant = engine.report(points, task)
            running = mae[mae.group.eq("running")]
            archived = json.loads((ARCHIVE / f"task_{task}" / "run.json").read_text())["test_summary"]["running"]
            got = float(running.model_mae.mean())
            recheck.append({
                "task": task,
                "archived_model_mae": archived["model_mae"],
                "recomputed_model_mae": got,
                "abs_diff": abs(got - archived["model_mae"]),
            })

            f, y, raw = samples.extract(task)
            samples_mod.audit_samples(samples, task, f, y, raw)
            x, _ = samples.features(task, f)
            test = f.split.eq(2)
            if task == 3:
                test &= f.test_ok
            bundle = joblib.load(ARCHIVE / f"task_{task}" / "model_running.joblib")
            pred = engine.predict(bundle, x[test])
            archived_points = points[points.group.eq("running")].reset_index(drop=True)
            reload_rows.append({
                "task": task,
                "n_points": int(pred.size),
                "max_abs_diff": float(np.max(np.abs(pred.ravel() - archived_points.model.to_numpy()))),
            })

            task_dir = OUT / f"task_{task}"
            fig_dir = task_dir / "figures"
            fig_dir.mkdir(parents=True, exist_ok=True)
            points.to_csv(task_dir / "test_points.csv", index=False, encoding="utf-8-sig")
            mae.to_csv(task_dir / "test_mae_by_step.csv", index=False, encoding="utf-8-sig")
            quant.to_csv(task_dir / "test_hr_quantiles.csv", index=False, encoding="utf-8-sig")
            segment_table(mae).to_csv(task_dir / "test_mae_by_segment.csv", index=False, encoding="utf-8-sig")
            engine.plots(fig_dir, mae, quant, task)
            print(f"EXP-02 task {task}: mae diff {recheck[-1]['abs_diff']}, point diff {reload_rows[-1]['max_abs_diff']}")

    pd.DataFrame(recheck).to_csv(OUT / "archived_test_recheck.csv", index=False)
    pd.DataFrame(reload_rows).to_csv(OUT / "archived_model_reload.csv", index=False)
    if any(row["abs_diff"] > 0 for row in recheck) or any(row["max_abs_diff"] > 0 for row in reload_rows):
        raise SystemExit("EXP-02 failed: archived results were not reproduced exactly")
    print("EXP-02 passed")


if __name__ == "__main__":
    main()
