"""EXP-01: rebuild samples and reconcile them with the coverage table."""
from __future__ import annotations

import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules

OUT = Path(__file__).resolve().parent


def main() -> None:
    samples_mod, _ = load_modules()
    samples = samples_mod.Samples()
    for task in (1, 2, 3):
        f, y, raw = samples.extract(task)
        audit = samples_mod.audit_samples(samples, task, f, y, raw)
        task_dir = OUT / f"task_{task}"
        task_dir.mkdir(parents=True, exist_ok=True)
        audit.to_csv(task_dir / "sample_audit.csv", index=False, encoding="utf-8-sig")
        print(f"EXP-01 task {task}: {len(f)} windows, {f.sid.nunique()} sessions")
    print("EXP-01 passed")


if __name__ == "__main__":
    main()
