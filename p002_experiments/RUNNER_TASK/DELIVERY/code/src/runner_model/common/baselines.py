"""Small, deterministic baselines shared by all runner modes."""
from __future__ import annotations

from statistics import median
from typing import Iterable

from runner_model.common.contracts import Activity, Lap, RaceLabel


def previous_same_type(labels: Iterable[RaceLabel]) -> RaceLabel | None:
    rows = list(labels)
    return rows[-1] if rows else None


def recent_median(values: Iterable[float]) -> float | None:
    rows = [float(value) for value in values]
    return float(median(rows)) if rows else None


def cumulative_pace(laps: list[Lap], cutoff_lap: int) -> float:
    elapsed = sum(lap.lap_time_sec for lap in laps[:cutoff_lap])
    distance = sum(lap.lap_distance_km for lap in laps[:cutoff_lap])
    if elapsed <= 0 or distance <= 0:
        raise ValueError("INVALID_CUTOFF")
    return elapsed / distance


def previous_lap_pace(laps: list[Lap], cutoff_lap: int) -> float:
    lap = laps[cutoff_lap - 1]
    if lap.lap_distance_km <= 0 or lap.lap_time_sec <= 0:
        raise ValueError("INVALID_LAP")
    return lap.lap_time_sec / lap.lap_distance_km


def historical_next_ratio(history: list[Activity], cutoff_lap: int) -> float | None:
    ratios = []
    for activity in history[-3:]:
        laps = list(activity.laps)
        if len(laps) <= cutoff_lap:
            continue
        try:
            ratios.append(previous_lap_pace(laps, cutoff_lap + 1) / cumulative_pace(laps, cutoff_lap))
        except ValueError:
            continue
    return recent_median(ratios)


def historical_remaining_ratio(history: list[Activity], cutoff_lap: int) -> float | None:
    ratios = []
    for activity in history[-3:]:
        laps = list(activity.laps)
        if len(laps) <= cutoff_lap:
            continue
        elapsed = sum(lap.lap_time_sec for lap in laps[:cutoff_lap])
        if elapsed <= 0:
            continue
        remaining = activity.duration_sec - elapsed
        if remaining > 0:
            ratios.append(remaining / elapsed)
    return recent_median(ratios)
