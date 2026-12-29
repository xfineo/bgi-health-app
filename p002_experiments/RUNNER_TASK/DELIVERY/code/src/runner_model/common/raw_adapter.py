"""Load real race-label and Lap CSV files into the same model contracts."""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from runner_model.common.contracts import Activity, ContractError, Lap, RaceLabel


def _number(row: dict, field: str, path: Path, allow_none: bool = False) -> float | None:
    value = row.get(field, "")
    if value in {"", None}:
        if allow_none:
            return None
        raise ContractError(f"MISSING_DATA:{path.name}:{field}")
    try:
        number = float(value)
    except ValueError as exc:
        raise ContractError(f"INVALID_SCHEMA:{path.name}:{field}") from exc
    if allow_none and number == 0:
        return None
    if number <= 0:
        raise ContractError(f"QUALITY_GATE_FAILED:{path.name}:{field}")
    return number


def load_race_labels(path: str | Path) -> list[RaceLabel]:
    path = Path(path)
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            race_id = row.get("race_id", "")
            event_type = row.get("event_type", "")
            date = row.get("date", "")
            if not race_id or not event_type or not date:
                raise ContractError(f"MISSING_DATA:{path.name}:race_id/event_type/date")
            rows.append(RaceLabel(race_id, event_type, date, _number(row, "net_time_sec", path), _number(row, "distance_km", path)))
    return rows


def load_activities(path: str | Path) -> list[Activity]:
    path = Path(path)
    grouped: dict[tuple[str, str, str], list[Lap]] = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            activity_id = row.get("activity_id", "")
            event_type = row.get("event_type", "")
            date = row.get("date", "")
            if not activity_id or not event_type or not date:
                raise ContractError(f"MISSING_DATA:{path.name}:activity_id/event_type/date")
            key = (activity_id, event_type, date)
            lap_index = int(_number(row, "lap_index", path))
            grouped[key].append(Lap(
                lap_index,
                _number(row, "lap_time_sec", path),
                _number(row, "lap_distance_km", path),
                _number(row, "avg_hr", path, allow_none=True),
            ))
    activities = []
    for (activity_id, event_type, date), laps in grouped.items():
        laps.sort(key=lambda lap: lap.lap_index)
        expected = list(range(1, len(laps) + 1))
        if [lap.lap_index for lap in laps] != expected:
            raise ContractError(f"QUALITY_GATE_FAILED:{activity_id}:non_contiguous_laps")
        activities.append(Activity(activity_id, event_type, date, tuple(laps)))
    if not activities:
        raise ContractError(f"MISSING_DATA:{path.name}:activities")
    return activities
