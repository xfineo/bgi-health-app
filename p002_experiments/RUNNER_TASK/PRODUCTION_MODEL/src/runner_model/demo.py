"""Run the complete placeholder baseline and write auditable outputs."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from runner_model.common.pipeline import RunnerModel
from runner_model.evaluation.placeholder_eval import evaluate_placeholder
from runner_model.placeholder.data import make_placeholder_dataset, placeholder_request


def main(output_dir: Path | None = None) -> dict:
    out = output_dir or Path(__file__).resolve().parents[2] / "runtime" / "placeholder"
    out.mkdir(parents=True, exist_ok=True)
    labels, activities = make_placeholder_dataset()
    model = RunnerModel(labels, activities)

    with (out / "placeholder_race_labels.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["race_id", "event_type", "date", "net_time_sec", "distance_km", "input_data_status"])
        for row in labels:
            writer.writerow([row.race_id, row.event_type, row.date, row.net_time_sec, row.distance_km, "placeholder"])
    with (out / "placeholder_activity_laps.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["activity_id", "event_type", "date", "lap_index", "lap_time_sec", "lap_distance_km", "avg_hr", "input_data_status"])
        for activity in activities:
            for lap in activity.laps:
                writer.writerow([activity.activity_id, activity.event_type, activity.date, lap.lap_index, lap.lap_time_sec, lap.lap_distance_km, lap.avg_hr, "placeholder"])

    request = placeholder_request()
    request["session_plan"]["target_T_sec"] = 4.75 * 3600
    request["session_plan"]["checkpoints"] = [
        {"checkpoint_id": f"cp_{distance}", "checkpoint_type": "official_timed", "checkpoint_origin": "official", "plan_version": 1, "distance_km": distance}
        for distance in [5, 10, 21.0975, 42.195]
    ]
    request["features"]["cutoff_lap"] = 10
    examples = {}
    for function_id in ["F01", "F03", "F04", "F05", "F12", "F09"]:
        examples[function_id] = model.predict(function_id, request)
    examples["F08"] = model.predict("F08", {**request, "features": {**request["features"], "actual_next_pace_sec_km": 390.0, "actual_finish_sec": 16000.0}})
    examples["F13"] = model.predict("F13", {**request, "features": {**request["features"], "request_type": "required_pace"}})
    evaluation = evaluate_placeholder(model, activities)
    predictions = {
        "input_data_status": "placeholder",
        "production_ready": False,
        "examples": examples,
        "evaluation": evaluation,
    }
    (out / "placeholder_predictions.json").write_text(json.dumps(predictions, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "placeholder_evaluation.json").write_text(json.dumps(evaluation, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {
        "status": "placeholder_pipeline_passed",
        "production_ready": False,
        "output_dir": str(out),
        "examples": list(examples),
        "independent_activities": evaluation["independent_activities"],
        "windows": evaluation["windows"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


if __name__ == "__main__":
    main()
