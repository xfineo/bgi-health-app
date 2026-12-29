"""Deterministic synthetic inputs. Never use these values as performance evidence."""
from __future__ import annotations

from datetime import datetime, timedelta

from runner_model.common.contracts import Activity, Lap, RaceLabel


def make_placeholder_dataset() -> tuple[list[RaceLabel], list[Activity]]:
    labels, activities = [], []
    start = datetime(2025, 1, 5, 7, 30)
    for index in range(6):
        race_id = f"placeholder_race_{index + 1:02d}"
        activity_id = f"placeholder_activity_{index + 1:02d}"
        date = (start + timedelta(days=index * 56)).isoformat() + "+00:00"
        laps = []
        base_pace = 360 + index * 4
        for lap_index in range(1, 43):
            # Synthetic monotonic fatigue plus a small deterministic undulation.
            pace = base_pace + lap_index * 0.65 + ((lap_index % 4) - 1.5) * 3
            laps.append(Lap(lap_index, float(round(pace, 3)), 1.0, float(132 + lap_index % 9 + index)))
        activity = Activity(activity_id, "full", date, tuple(laps))
        activities.append(activity)
        labels.append(RaceLabel(race_id, "full", date, activity.duration_sec, 42.195))
    return labels, activities


def placeholder_request(activity_id: str = "placeholder_activity_06", **overrides):
    request = {
        "request_id": "placeholder-request-001",
        "subject_id": "placeholder_subject",
        "activity_id": activity_id,
        "session_mode": "race",
        "session_plan": {
            "session_id": "placeholder_session_06",
            "subject_id": "placeholder_subject",
            "session_mode": "race",
            "plan_version": 1,
            "goal_type": "race",
            "goal_mode": "distance",
            "target_distance_m": 42195,
            "target_finish_elapsed_sec": 4.75 * 3600,
            "route_id": None,
            "race_id": "placeholder_race_06",
            "checkpoints": [
                {
                    "checkpoint_id": "cp5k",
                    "checkpoint_type": "official_timed",
                    "checkpoint_origin": "official",
                    "plan_version": 1,
                    "distance_km": 5.0,
                }
            ],
        },
        "tracking_capabilities": {"gps": True, "heart_rate": True, "map": True, "altitude": False},
        "prediction_time": "2026-12-28T10:00:00+08:00",
        "feature_version": "feature-v1",
        "features": {},
        "context": {},
    }
    request.update(overrides)
    return request
