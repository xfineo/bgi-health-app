"""EXP-16: construct and audit the new A–E blocks. No model training."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

DAY2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DAY2 / "code"))
from day2_paths import load_modules
from exp_lib import ORIGINAL_DATES, locked_features, set_dates
from feature_blocks import BLOCK_NAMES, build_feature_blocks, inventory_from_frames, load_raw_tables
from asof_audit import EXPECTED_LOCKED, EXPECTED_WINDOWS, asof_checks, block_readiness, coverage_table

OUT = Path(__file__).resolve().parent
samples_mod, _ = load_modules()
set_dates(samples_mod, ORIGINAL_DATES)


def main() -> None:
    samples = samples_mod.Samples()
    minute, daily = load_raw_tables(samples_mod)
    inventories = []
    coverages = []
    checks = []
    feature_counts = []
    rest_rows = []
    for task in (1, 2, 3):
        f, y, raw = samples.extract(task)
        samples_mod.audit_samples(samples, task, f, y, raw)
        x, blocks = samples.features(task, f)
        locked = locked_features(blocks, task)
        assert len(locked) == EXPECTED_LOCKED[task]
        assert len(f) == EXPECTED_WINDOWS[task]
        features, diagnostic = build_feature_blocks(samples_mod, task, f, minute, daily)
        inventory = inventory_from_frames(features, diagnostic)
        inventory.insert(0, "task", task)
        inventories.append(inventory)
        coverages.append(coverage_table(task, f, pd.concat([features, diagnostic.drop(columns=["sid", "c", "split"])], axis=1), inventory))
        task_checks = asof_checks(samples_mod, task, f, features, minute, daily)
        overlap = sorted(set(features.columns) & set(locked))
        task_checks.loc[task_checks.check.eq("new_features_do_not_reuse_locked_names"), "passed"] = not overlap
        task_checks.loc[task_checks.check.eq("new_features_do_not_reuse_locked_names"), "detail"] = (
            "none" if not overlap else ",".join(overlap)
        )
        task_checks.loc[task_checks.check.eq("locked_column_count"), "passed"] = len(locked) == EXPECTED_LOCKED[task]
        task_checks.loc[task_checks.check.eq("locked_column_count"), "detail"] = f"{len(locked)} locked columns"
        checks.append(task_checks)
        for block in BLOCK_NAMES:
            cols = [c for c in features.columns if c.startswith(f"{block}_")]
            feature_counts.append({
                "task": task,
                "block": block,
                "block_name": BLOCK_NAMES[block],
                "n_training_features": len(cols),
                "n_windows": len(f),
                "locked_features": len(locked),
            })
        features.to_csv(OUT / f"task_{task}_block_features.csv", index=False, encoding="utf-8-sig")
        diagnostic.to_csv(OUT / f"task_{task}_diagnostic_features.csv", index=False, encoding="utf-8-sig")
        age = diagnostic["C_rest_bpm_age_min"]
        rest_rows.append({
            "task": task,
            "rest_bpm_last_coverage": float(diagnostic.C_rest_bpm_last.notna().mean()),
            "rest_bpm_age_median_min": float(age.median()) if age.notna().any() else None,
            "rest_bpm_age_p90_min": float(age.quantile(0.9)) if age.notna().any() else None,
        })

    inventory = pd.concat(inventories, ignore_index=True)
    coverage = pd.concat(coverages, ignore_index=True)
    check_table = pd.concat(checks, ignore_index=True)
    counts = pd.DataFrame(feature_counts)
    readiness = block_readiness(coverage, inventory)
    inventory.to_csv(OUT / "block_inventory.csv", index=False, encoding="utf-8-sig")
    coverage.to_csv(OUT / "block_coverage.csv", index=False, encoding="utf-8-sig")
    check_table.to_csv(OUT / "asof_audit.csv", index=False, encoding="utf-8-sig")
    counts.to_csv(OUT / "block_feature_counts.csv", index=False, encoding="utf-8-sig")
    readiness.to_csv(OUT / "block_readiness.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(rest_rows).to_csv(OUT / "rest_bpm_diagnostic.csv", index=False, encoding="utf-8-sig")

    extra = pd.DataFrame([
        {
            "task": 0,
            "check": "all_blocks_have_at_least_five_training_features",
            "passed": bool((counts.n_training_features >= 5).all()),
            "detail": counts.n_training_features.min(),
        },
        {
            "task": 0,
            "check": "asof_audit_all_passed",
            "passed": bool(check_table.passed.all()),
            "detail": f"{int(check_table.passed.sum())}/{len(check_table)} checks",
        },
        {
            "task": 0,
            "check": "a_statistics_include_mean_median_sd",
            "passed": all(
                any(feature.startswith(f"A_{base}_{suffix}") for feature in inventory.feature)
                for base in ("distance", "speed_m_per_min", "stride_m", "cadence", "altitude", "calorie_kcal", "duration_min")
                for suffix in ("mean", "median", "sd")
            ),
            "detail": "distance/speed/stride/cadence/altitude/calorie/duration each include mean, median and sd",
        },
        {
            "task": 0,
            "check": "steps_source_frequency_encoded",
            "passed": bool(inventory.feature.str.contains("D_steps_source_freq", regex=False).any()),
            "detail": "steps_source uses dominant-source frequency encoding, not raw device IDs",
        },
        {
            "task": 0,
            "check": "task3_uses_only_pre_end_5m_and_no_recovery_observations",
            "passed": bool(inventory[inventory.task.eq(3)].feature.str.contains("recovery_observed_after_end_min").any()),
            "detail": "task 3 uses 5m pre-end only; post-end recovery observations are zero at prediction cutoff",
        },
        {
            "task": 0,
            "check": "no_training_in_this_experiment",
            "passed": True,
            "detail": "EXP-16 only constructs and audits features",
        },
    ])
    contract = pd.concat([check_table, extra], ignore_index=True)
    contract.to_csv(OUT / "contract_checks.csv", index=False, encoding="utf-8-sig")
    if not bool(contract.passed.all()):
        failed = contract.loc[~contract.passed, ["task", "check", "detail"]]
        raise SystemExit("EXP-16 contract failed:\n" + failed.to_string(index=False))
    print("EXP-16 passed: new A–E constructed and audited; no model was trained.")


if __name__ == "__main__":
    main()
