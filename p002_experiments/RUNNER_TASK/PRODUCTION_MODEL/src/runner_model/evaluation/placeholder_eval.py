"""Evaluate pipeline mechanics on synthetic data; metrics are not model performance."""
from __future__ import annotations

from runner_model.common.contracts import Activity
from runner_model.common.pipeline import RunnerModel
from runner_model.placeholder.data import placeholder_request


def evaluate_placeholder(model: RunnerModel, activities: list[Activity], input_data_status: str = "placeholder") -> dict:
    methods = ["cumulative", "previous_lap", "historical"]
    pace_fields = {"cumulative": "cumulative_pace_sec_km", "previous_lap": "previous_lap_pace_sec_km", "historical": "historical_curve_pace_sec_km"}
    per_activity = []
    for target in activities[3:]:
        errors = {f"{method}_next": [] for method in methods}
        errors.update({f"{method}_finish": [] for method in methods})
        request = placeholder_request(target.activity_id)
        request["session_plan"]["race_id"] = target.activity_id.replace("activity", "race")
        for cutoff in range(1, len(target.laps)):
            request["features"]["cutoff_lap"] = cutoff
            actual_next = target.laps[cutoff].lap_time_sec / target.laps[cutoff].lap_distance_km
            pred4 = model.predict("F04", request)["prediction_value"]
            pred5 = model.predict("F05", request)["prediction_value"]
            for method in methods:
                pred_next = pred4.get(pace_fields[method])
                if pred_next is not None:
                    errors[f"{method}_next"].append(abs(pred_next - actual_next))
                pred_finish = pred5.get(f"{method}_finish_sec")
                if pred_finish is not None:
                    errors[f"{method}_finish"].append(abs(pred_finish - target.duration_sec) / 60)
        per_activity.append({
            "activity_id": target.activity_id,
            "n_windows": len(target.laps) - 1,
            **{key: sum(values) / len(values) if values else None for key, values in errors.items()},
        })
    metrics = {}
    for key in [f"{method}_{kind}" for method in methods for kind in ["next", "finish"]]:
        values = [row[key] for row in per_activity if row[key] is not None]
        metrics[key] = sum(values) / len(values) if values else None
    return {
        "evaluation_status": "placeholder_only" if input_data_status == "placeholder" else "real_unvalidated",
        "production_ready": False,
        "independent_activities": len(per_activity),
        "windows": sum(row["n_windows"] for row in per_activity),
        "metrics_by_activity": per_activity,
        "metrics_activity_equal": metrics,
        "user_boundary": "仅验证计算和指标链路，不代表真实用户性能、模型有效性或 launch readiness。",
    }
