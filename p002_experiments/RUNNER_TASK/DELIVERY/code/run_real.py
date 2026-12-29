"""Run the baseline against real CSVs; results remain unvalidated until release gates."""
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from runner_model.common.pipeline import RunnerModel
from runner_model.common.raw_adapter import load_activities, load_race_labels
from runner_model.evaluation.placeholder_eval import evaluate_placeholder
from runner_model.placeholder.data import placeholder_request


def main():
    parser = argparse.ArgumentParser(description="Run runner baselines with real race-label and Lap CSVs.")
    parser.add_argument("--race-labels", required=True, help="CSV: race_id,event_type,date,net_time_sec,distance_km")
    parser.add_argument("--activity-laps", required=True, help="CSV: activity_id,event_type,date,lap_index,lap_time_sec,lap_distance_km,avg_hr")
    parser.add_argument("--activity-id", help="Defaults to the last activity by date")
    parser.add_argument("--race-id", help="Defaults to the last race label by date")
    parser.add_argument("--session-mode", choices=["free_run", "planned_route", "race"], default="race")
    parser.add_argument("--prediction-time", default="2026-12-28T10:00:00+08:00")
    parser.add_argument("--cutoff-lap", type=int, default=1)
    parser.add_argument("--target-distance-m", type=float, default=42195)
    parser.add_argument("--target-T-sec", type=float, default=17100)
    parser.add_argument("--target-finish-elapsed-sec", type=float, default=17100)
    parser.add_argument("--output-dir", default=str(ROOT / "runtime" / "real_unvalidated"))
    args = parser.parse_args()

    labels = load_race_labels(args.race_labels)
    activities = load_activities(args.activity_laps)
    model = RunnerModel(labels, activities, input_data_status="real")
    activity = activities[-1] if args.activity_id is None else next(row for row in activities if row.activity_id == args.activity_id)
    race = labels[-1] if args.race_id is None else next(row for row in labels if row.race_id == args.race_id)
    request = placeholder_request(activity.activity_id)
    request.update({
        "request_id": "real-request-001",
        "subject_id": "real_subject",
        "session_mode": args.session_mode,
        "prediction_time": args.prediction_time,
    })
    plan = request["session_plan"]
    plan.update({
        "session_id": f"real_session_{activity.activity_id}",
        "subject_id": "real_subject",
        "session_mode": args.session_mode,
        "race_id": race.race_id,
        "target_distance_m": args.target_distance_m,
        "target_T_sec": args.target_T_sec,
        "target_finish_elapsed_sec": args.target_finish_elapsed_sec,
        "checkpoints": [
            {"checkpoint_id": f"cp_{distance}", "checkpoint_type": "official_timed", "checkpoint_origin": "official", "plan_version": 1, "distance_km": distance}
            for distance in [5, 10, 21.0975, args.target_distance_m / 1000]
        ],
    })
    request["features"].update({"cutoff_lap": args.cutoff_lap, "request_type": "required_pace"})

    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    examples = {function_id: model.predict(function_id, request) for function_id in ["F01", "F03", "F04", "F05", "F12", "F13"]}
    evaluation = evaluate_placeholder(model, activities, input_data_status="real")
    payload = {"input_data_status": "real", "production_ready": False, "examples": examples, "evaluation": evaluation}
    (out / "real_predictions.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "real_evaluation.json").write_text(json.dumps(evaluation, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": "real_pipeline_completed_unvalidated",
        "production_ready": False,
        "output_dir": str(out),
        "independent_activities": evaluation["independent_activities"],
        "windows": evaluation["windows"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
