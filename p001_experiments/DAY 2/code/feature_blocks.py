"""Construct the new DAY 2 A–E blocks from raw minute and daily records.

These blocks are a new feature version. They are not the archived EXP-16 A–E.
Missing values stay NaN. Daily fields use only completed previous days.
Minute fields use only records at or before the prediction cutoff c.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

WINDOWS = (3, 5, 10, 15)
STRIDE_MASK_CODES = {3.0, 265.0, 274.0}  # 骑行、室内单车、划船机
MISS_REASON_COLS = (
    "rhr_miss_reason",
    "night_hr_miss_reason",
    "night_rmssd_miss_reason",
    "sleep_miss_reason",
    "steps_miss_reason",
    "active_hours_miss_reason",
    "spo2_miss_reason",
    "altitude_miss_reason",
    "stress_miss_reason",
    "bp_miss_reason",
    "sport_miss_reason",
)
BP_COLS = (
    "bp_morning_sbp_mean",
    "bp_morning_dbp_mean",
    "bp_morning_n",
    "bp_evening_sbp_mean",
    "bp_evening_dbp_mean",
    "bp_evening_n",
    "bp_sbp_mean",
    "bp_dbp_mean",
    "bp_strict_n",
    "bp_lenient_n",
)
BLOCK_NAMES = {
    "A": "运动力学与步幅",
    "B": "设备与采集质量",
    "C": "高覆盖生理扩展",
    "D": "日背景扩展",
    "E": "缺失与质量标记",
}


def _finite(values):
    values = np.asarray(values, dtype=float)
    return values[np.isfinite(values)]


def _mean(values):
    values = _finite(values)
    return float(values.mean()) if len(values) else np.nan


def _median(values):
    values = _finite(values)
    return float(np.median(values)) if len(values) else np.nan


def _sd(values):
    values = _finite(values)
    return float(values.std(ddof=1)) if len(values) > 1 else np.nan


def _slope(times, values):
    mask = np.isfinite(times) & np.isfinite(values)
    if mask.sum() < 2:
        return np.nan
    x = times[mask] - times[mask].mean()
    y = values[mask]
    denom = np.dot(x, x)
    return float(np.dot(x, y) / denom) if denom else np.nan


def _coverage(values, width):
    return float(np.isfinite(values).sum() / width) if width else np.nan


def _parse_hhmm(text):
    if pd.isna(text):
        return np.nan
    raw = str(text)
    if ":" not in raw:
        return np.nan
    hour, minute = raw.split(":")[:2]
    try:
        return int(hour) + int(minute) / 60.0
    except ValueError:
        return np.nan


def load_raw_tables(samples_mod):
    minute = pd.read_csv(samples_mod.MINUTE, low_memory=False)
    minute["m"] = minute.minute_start_ms.to_numpy(np.int64) // 60000
    minute = minute.sort_values("m").reset_index(drop=True)
    daily = pd.read_csv(samples_mod.DAILY, low_memory=False)
    epoch = pd.Timestamp("1970-01-01")
    daily["day"] = ((pd.to_datetime(daily.local_date) - epoch).dt.total_seconds() // 86400).astype(int)
    daily["bed_hour"] = daily.bedtime_hhmm.map(_parse_hhmm)
    daily["wake_hour"] = daily.wake_hhmm.map(_parse_hhmm)
    return minute, daily


def _window_slice(minutes, cutoff, width, split_lo):
    start = max(cutoff - width + 1, split_lo)
    left = np.searchsorted(minutes, start)
    right = np.searchsorted(minutes, cutoff, side="right")
    return left, right, cutoff - start + 1


def _previous_days(daily, day, width, split_lo):
    if (day - width) * 1440 - 480 < split_lo:
        return daily.iloc[0:0]
    return daily[(daily.day < day) & (daily.day >= day - width)]


def _device_switches(values):
    finite = values[np.isfinite(values)]
    if len(finite) <= 1:
        return 0.0 if len(finite) else np.nan
    return float(np.sum(np.diff(finite) != 0))


def _device_n(values):
    finite = values[np.isfinite(values)]
    return float(len(np.unique(finite))) if len(finite) else np.nan


def training_feature_names(inventory: pd.DataFrame) -> dict[str, list[str]]:
    out = {block: [] for block in BLOCK_NAMES}
    rows = inventory[inventory.in_training_block.eq(True)]
    for block, group in rows.groupby("block"):
        out[block] = group.feature.tolist()
    return out


def build_feature_blocks(samples_mod, task, f, minute=None, daily=None):
    """Return A–E features aligned to f, plus a diagnostic frame."""
    if minute is None or daily is None:
        minute, daily = load_raw_tables(samples_mod)
    minutes = minute.m.to_numpy()
    arrays = {
        "distance": minute.distance_m.to_numpy(float),
        "altitude": minute.altitude_m.to_numpy(float),
        "calorie": minute.calorie_kcal.to_numpy(float) / 1000.0,
        "duration": minute.duration_min.to_numpy(float),
        "steps": minute.steps.to_numpy(float),
        "code": minute.sport_type_merged.to_numpy(float),
        "hr_device": minute.hr_deviceCode.to_numpy(float),
        "act_device": minute.act_deviceCode.to_numpy(float),
        "hr_batch": pd.factorize(minute.hr_batch.astype(str), sort=True)[0].astype(float),
        "act_batch": pd.factorize(minute.act_batch.astype(str), sort=True)[0].astype(float),
        "minute_end_missing": minute.minute_end_ms.isna().to_numpy(float),
        "spo2": minute.spo2_pct.to_numpy(float),
        "rest_bpm": minute.rest_bpm.to_numpy(float),
        "hr": minute.hr_bpm.to_numpy(float),
        "steps_missing": (~np.isfinite(minute.steps.to_numpy(float))).astype(float),
        "hr_missing": (~np.isfinite(minute.hr_bpm.to_numpy(float))).astype(float),
    }
    arrays["hr_batch"][minute.hr_batch.isna().to_numpy()] = np.nan
    arrays["act_batch"][minute.act_batch.isna().to_numpy()] = np.nan

    sleep_flags = sorted({str(v) for v in daily.sleep_quality_flag.dropna().unique()})
    abnormal_flags = sorted({str(v) for v in daily.sleep_abnormal_reason.dropna().unique()})
    miss_values = {
        col: sorted({str(v) for v in daily[col].dropna().unique()})
        for col in MISS_REASON_COLS
    }

    rows = []
    diagnostics = []
    for record in f.itertuples():
        split_lo = samples_mod.EDGES[record.split]
        day = (record.c + 480) // 1440
        row = {}
        diag = {"sid": record.sid, "c": record.c, "split": record.split}
        # At the recovery prediction cutoff (session end), no post-end recovery
        # observations are available. They must not be synthesized from labels.
        diag["recovery_observed_after_end_min"] = 0 if task == 3 else np.nan

        for width in ((5,) if task == 3 else WINDOWS):
            left, right, actual = _window_slice(minutes, record.c, width, split_lo)
            dist = arrays["distance"][left:right]
            alt = arrays["altitude"][left:right]
            cal = arrays["calorie"][left:right]
            dur = arrays["duration"][left:right]
            steps = arrays["steps"][left:right]
            code = arrays["code"][left:right]
            times = minutes[left:right]
            with np.errstate(invalid="ignore", divide="ignore"):
                speed = np.where(np.isfinite(dist) & np.isfinite(dur) & (dur > 0), dist / dur, np.nan)
                stride = np.where(
                    np.isfinite(dist) & np.isfinite(steps) & (steps >= 5) & ~np.isin(code, list(STRIDE_MASK_CODES)),
                    dist / steps,
                    np.nan,
                )
                cadence = np.where(np.isfinite(steps) & np.isfinite(dur) & (dur > 0), steps / dur, np.nan)
            prefix = f"_{width}m"
            row[f"A_distance_mean{prefix}"] = _mean(dist)
            row[f"A_distance_median{prefix}"] = _median(dist)
            row[f"A_distance_sd{prefix}"] = _sd(dist)
            row[f"A_distance_coverage{prefix}"] = _coverage(dist, actual)
            row[f"A_speed_m_per_min_mean{prefix}"] = _mean(speed)
            row[f"A_speed_m_per_min_median{prefix}"] = _median(speed)
            row[f"A_speed_m_per_min_sd{prefix}"] = _sd(speed)
            row[f"A_stride_m_mean{prefix}"] = _mean(stride)
            row[f"A_stride_m_median{prefix}"] = _median(stride)
            row[f"A_stride_m_sd{prefix}"] = _sd(stride)
            row[f"A_cadence_mean{prefix}"] = _mean(cadence)
            row[f"A_cadence_median{prefix}"] = _median(cadence)
            row[f"A_cadence_sd{prefix}"] = _sd(cadence)
            row[f"A_altitude_mean{prefix}"] = _mean(alt)
            row[f"A_altitude_median{prefix}"] = _median(alt)
            row[f"A_altitude_sd{prefix}"] = _sd(alt)
            row[f"A_altitude_slope{prefix}"] = _slope(times, alt)
            row[f"A_calorie_kcal_mean{prefix}"] = _mean(cal)
            row[f"A_calorie_kcal_median{prefix}"] = _median(cal)
            row[f"A_calorie_kcal_sd{prefix}"] = _sd(cal)
            row[f"A_duration_min_mean{prefix}"] = _mean(dur)
            row[f"A_duration_min_median{prefix}"] = _median(dur)
            row[f"A_duration_min_sd{prefix}"] = _sd(dur)

            hr_dev = arrays["hr_device"][left:right]
            act_dev = arrays["act_device"][left:right]
            row[f"B_hr_device_switch_cnt{prefix}"] = _device_switches(hr_dev)
            row[f"B_act_device_switch_cnt{prefix}"] = _device_switches(act_dev)
            row[f"B_hr_device_n{prefix}"] = _device_n(hr_dev)
            row[f"B_act_device_n{prefix}"] = _device_n(act_dev)
            row[f"B_hr_batch_n{prefix}"] = _device_n(arrays["hr_batch"][left:right])
            row[f"B_act_batch_n{prefix}"] = _device_n(arrays["act_batch"][left:right])
            row[f"B_minute_end_missing{prefix}"] = _mean(arrays["minute_end_missing"][left:right])

            spo2 = arrays["spo2"][left:right]
            diag[f"C_spo2_mean{prefix}"] = _mean(spo2)
            diag[f"C_spo2_coverage{prefix}"] = _coverage(spo2, actual)
            row[f"E_hr_missing_minutes{prefix}"] = float(np.sum(arrays["hr_missing"][left:right]))
            row[f"E_steps_missing_minutes{prefix}"] = float(np.sum(arrays["steps_missing"][left:right]))
            row[f"E_hr_coverage{prefix}"] = 1.0 - _mean(arrays["hr_missing"][left:right]) if actual else np.nan
            row[f"E_steps_coverage{prefix}"] = 1.0 - _mean(arrays["steps_missing"][left:right]) if actual else np.nan

        rest = arrays["rest_bpm"]
        rest_idx = np.where(np.isfinite(rest) & (minutes <= record.c) & (minutes >= split_lo))[0]
        if len(rest_idx):
            last = rest_idx[-1]
            diag["C_rest_bpm_last"] = float(rest[last])
            diag["C_rest_bpm_age_min"] = float(record.c - minutes[last])
        else:
            diag["C_rest_bpm_last"] = np.nan
            diag["C_rest_bpm_age_min"] = np.nan

        for width in (1, 3, 7):
            prev = _previous_days(daily, day, width, split_lo)
            for name, col in (
                ("device_n", "device_n"),
                ("device_switch_flag", "device_switch_flag"),
            ):
                row[f"B_{name}_prev{width}d"] = _mean(pd.to_numeric(prev[col], errors="coerce")) if len(prev) else np.nan
            if len(prev) and prev.primary_device.notna().any():
                counts = prev.primary_device.value_counts(normalize=True)
                row[f"B_primary_device_freq_prev{width}d"] = float(counts.iloc[0])
            else:
                row[f"B_primary_device_freq_prev{width}d"] = np.nan

            for name, col in (
                ("night_hr_mean", "night_hr_mean"),
                ("night_hr_n", "night_hr_n"),
                ("hr_n", "hr_n"),
                ("workout_hr_n", "workout_hr_n"),
            ):
                row[f"C_{name}_prev{width}d"] = _mean(pd.to_numeric(prev[col], errors="coerce")) if len(prev) else np.nan
            row[f"C_stress_mean_prev{width}d"] = _mean(pd.to_numeric(prev.stress_mean, errors="coerce")) if len(prev) else np.nan
            row[f"C_spo2_min_prev{width}d"] = _mean(pd.to_numeric(prev.spo2_min, errors="coerce")) if len(prev) else np.nan
            row[f"C_spo2_mean_prev{width}d"] = _mean(pd.to_numeric(prev.spo2_mean, errors="coerce")) if len(prev) else np.nan
            row[f"C_spo2_n_prev{width}d"] = _mean(pd.to_numeric(prev.spo2_n, errors="coerce")) if len(prev) else np.nan

            for name, col in (
                ("steps_rings", "steps_rings"),
                ("steps_goal", "steps_goal"),
                ("steps_sportmin", "steps_sportmin"),
                ("sport_calorie_kcal", "sport_calorie_kcal"),
                ("rhr_report_count", "rhr_report_count"),
                ("rhr_last", "rhr_last"),
                ("rhr_min", "rhr_min"),
                ("rhr_max", "rhr_max"),
                ("rhr_median_daily", "rhr_median"),
                ("nap_duration_min", "nap_duration_min"),
                ("sleep_n_devices", "sleep_n_devices"),
                ("sleep_regular_flag", "sleep_regular_flag"),
            ):
                row[f"D_{name}_prev{width}d"] = _mean(pd.to_numeric(prev[col], errors="coerce")) if len(prev) else np.nan
            if len(prev):
                bed = prev.bed_hour.to_numpy(float)
                wake = prev.wake_hour.to_numpy(float)
                row[f"D_bedtime_sin_prev{width}d"] = _mean(np.sin(2 * np.pi * bed / 24.0))
                row[f"D_bedtime_cos_prev{width}d"] = _mean(np.cos(2 * np.pi * bed / 24.0))
                row[f"D_wake_sin_prev{width}d"] = _mean(np.sin(2 * np.pi * wake / 24.0))
                row[f"D_wake_cos_prev{width}d"] = _mean(np.cos(2 * np.pi * wake / 24.0))
                sport_types = prev.sport_types.dropna().astype(str)
                row[f"D_sport_types_nunique_prev{width}d"] = float(sport_types.nunique()) if len(sport_types) else np.nan
                if len(sport_types):
                    row[f"D_primary_sport_type_freq_prev{width}d"] = float(sport_types.value_counts(normalize=True).iloc[0])
                else:
                    row[f"D_primary_sport_type_freq_prev{width}d"] = np.nan
                steps_source = prev.steps_source.dropna().astype(str)
                row[f"D_steps_source_freq_prev{width}d"] = (
                    float(steps_source.value_counts(normalize=True).iloc[0]) if len(steps_source) else np.nan
                )
            else:
                row[f"D_bedtime_sin_prev{width}d"] = np.nan
                row[f"D_bedtime_cos_prev{width}d"] = np.nan
                row[f"D_wake_sin_prev{width}d"] = np.nan
                row[f"D_wake_cos_prev{width}d"] = np.nan
                row[f"D_sport_types_nunique_prev{width}d"] = np.nan
                row[f"D_primary_sport_type_freq_prev{width}d"] = np.nan
                row[f"D_steps_source_freq_prev{width}d"] = np.nan
            for col in BP_COLS:
                row[f"D_{col}_prev{width}d"] = _mean(pd.to_numeric(prev[col], errors="coerce")) if len(prev) else np.nan

            row[f"E_altitude_max_prev{width}d"] = _mean(pd.to_numeric(prev.altitude_max, errors="coerce")) if len(prev) else np.nan
            row[f"E_altitude_n_prev{width}d"] = _mean(pd.to_numeric(prev.altitude_n, errors="coerce")) if len(prev) else np.nan
            diag[f"E_body_temp_mean_prev{width}d"] = _mean(pd.to_numeric(prev.body_temp_mean, errors="coerce")) if len(prev) else np.nan
            diag[f"E_night_rmssd_median_prev{width}d"] = (
                _mean(pd.to_numeric(prev.night_rmssd_median, errors="coerce")) if len(prev) else np.nan
            )
            last_prev = prev.iloc[-1] if len(prev) else None
            for flag in sleep_flags:
                key = f"E_sleep_quality_{flag}_prev{width}d"
                row[key] = float(str(last_prev.sleep_quality_flag) == flag) if last_prev is not None and pd.notna(last_prev.sleep_quality_flag) else np.nan
            for flag in abnormal_flags:
                key = f"E_sleep_abnormal_{flag}_prev{width}d"
                row[key] = float(str(last_prev.sleep_abnormal_reason) == flag) if last_prev is not None and pd.notna(last_prev.sleep_abnormal_reason) else np.nan
            for col, values in miss_values.items():
                observed = None if last_prev is None else last_prev[col]
                for value in values:
                    key = f"E_{col}_{value}_prev{width}d"
                    row[key] = float(str(observed) == value) if last_prev is not None and pd.notna(observed) else np.nan
                row[f"E_{col}_missing_prev{width}d"] = (
                    float(pd.isna(observed)) if last_prev is not None else np.nan
                )

        rows.append(row)
        diagnostics.append(diag)

    features = pd.DataFrame(rows, index=f.index)
    diagnostic = pd.DataFrame(diagnostics, index=f.index)
    return features, diagnostic


def inventory_from_frames(features: pd.DataFrame, diagnostic: pd.DataFrame) -> pd.DataFrame:
    rows = []
    units = {
        "A_distance": "m",
        "A_speed": "m/min",
        "A_stride": "m/step",
        "A_cadence": "steps/min",
        "A_altitude": "m/min",
        "A_calorie": "kcal",
        "A_duration": "min",
        "B_": "count_or_flag",
        "C_": "native_daily_or_minute",
        "D_": "native_daily",
        "E_": "count_or_flag",
    }

    def unit_of(name: str) -> str:
        for prefix, unit in units.items():
            if name.startswith(prefix):
                return unit
        return "unspecified"

    def as_of_of(name: str) -> str:
        if "_prev" in name and name.endswith("d"):
            return "只用预测日前已结束的 1/3/7 天日表，不用当日"
        return "只用预测截点 c 及以前、且不跨切分边界的分钟记录"

    for block in BLOCK_NAMES:
        cols = [c for c in features.columns if c.startswith(f"{block}_")]
        for col in cols:
            rows.append({
                "block": block,
                "block_name": BLOCK_NAMES[block],
                "feature": col,
                "unit": unit_of(col),
                "as_of": as_of_of(col),
                "in_training_block": True,
                "role": "candidate",
            })
    for col in diagnostic.columns:
        if col in {"sid", "c", "split"}:
            continue
        block = col[0]
        rows.append({
            "block": block,
            "block_name": BLOCK_NAMES.get(block, block),
            "feature": col,
            "unit": unit_of(col),
            "as_of": as_of_of(col),
            "in_training_block": False,
            "role": "low_coverage_or_empty_diagnostic",
        })
    return pd.DataFrame(rows)
