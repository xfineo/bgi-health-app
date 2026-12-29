from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from runner_model.common.contracts import Activity, ContractError, Lap, RaceLabel
from runner_model.common.raw_adapter import load_activities, load_race_labels
from runner_model.common.pipeline import RunnerModel
from runner_model.evaluation.placeholder_eval import evaluate_placeholder
from runner_model.placeholder.data import make_placeholder_dataset, placeholder_request


class RunnerPipelineTests(unittest.TestCase):
    def setUp(self):
        self.labels, self.activities = make_placeholder_dataset()
        self.model = RunnerModel(self.labels, self.activities)
        self.request = placeholder_request()
        self.request["session_plan"]["target_T_sec"] = 4.75 * 3600
        self.request["session_plan"]["checkpoints"] = [
            {"checkpoint_id": f"cp_{d}", "checkpoint_type": "official_timed", "checkpoint_origin": "official", "plan_version": 1, "distance_km": d}
            for d in [5, 10, 21.0975, 42.195]
        ]
        self.request["features"]["cutoff_lap"] = 10

    def test_response_contract_and_placeholder_flag(self):
        result = self.model.predict("F01", self.request)
        for key in ["request_id", "function_id", "result_status", "evidence_level", "quality_flags", "reason_codes", "model_version", "feature_version", "fallback_used", "user_boundary"]:
            self.assertIn(key, result)
        self.assertEqual(result["input_data_status"], "placeholder")
        self.assertFalse(result["production_ready"])
        self.assertIn("PLACEHOLDER_DATA", result["reason_codes"])

    def test_f01_history_and_cold_start(self):
        result = self.model.predict("F01", self.request)
        self.assertEqual(result["evidence_level"], "S1")
        self.assertIsNotNone(result["prediction_value"]["recent_3_median_sec"])
        cold = placeholder_request("placeholder_activity_01")
        cold["session_plan"]["race_id"] = "placeholder_race_01"
        result = self.model.predict("F01", cold)
        self.assertEqual(result["evidence_level"], "S0")
        self.assertEqual(result["feasibility_status"], "insufficient_data")

    def test_f03_target_constraints(self):
        result = self.model.predict("F03", self.request)["prediction_value"]
        self.assertTrue(result["constraints_passed"])
        self.assertAlmostEqual(sum(row["target_interval_sec"] for row in result["splits"]), 4.75 * 3600)
        self.assertAlmostEqual(result["splits"][-1]["target_elapsed_sec"], 4.75 * 3600)

    def test_f04_does_not_use_target_future_laps(self):
        baseline = self.model.predict("F04", self.request)["prediction_value"]
        target = self.activities[-1]
        modified = list(target.laps)
        modified[10:] = [Lap(lap.lap_index, lap.lap_time_sec * 5, lap.lap_distance_km, lap.avg_hr) for lap in modified[10:]]
        changed = Activity(target.activity_id, target.event_type, target.date, tuple(modified))
        model = RunnerModel(self.labels, self.activities[:-1] + [changed])
        after = model.predict("F04", self.request)["prediction_value"]
        self.assertEqual(baseline, after)

    def test_f05_plan_and_official_cutoff_buffers(self):
        self.request["features"]["official_cutoff_sec"] = 6 * 3600
        result = self.model.predict("F05", self.request)["prediction_value"]
        self.assertIsNotNone(result["plan_buffer_sec"])
        self.assertIsNotNone(result["cutoff_buffer_sec"])

    def test_f08_prediction_actual_alignment(self):
        self.request["features"].update({"actual_next_pace_sec_km": 390.0, "actual_finish_sec": 16000.0})
        result = self.model.predict("F08", self.request)["prediction_value"]
        self.assertIn("next_pace_error_sec_km", result)
        self.assertIn("finish_error_sec", result)

    def test_f12_cold_start_is_conservative_not_fake_precision(self):
        model = RunnerModel([], [])
        result = model.predict("F12", self.request)
        self.assertEqual(result["prediction_value"]["suggested_intensity"], "conservative")
        self.assertIsNone(result["prediction_value"]["reference_pace_sec_km"])

    def test_f13_required_pace_and_expired_target(self):
        self.request["features"]["request_type"] = "required_pace"
        result = self.model.predict("F13", self.request)
        self.assertGreater(result["prediction_value"]["required_pace_sec_km"], 0)
        self.request["session_plan"]["target_finish_elapsed_sec"] = 1
        result = self.model.predict("F13", self.request)
        self.assertEqual(result["feasibility_status"], "no_feasible_solution")

    def test_f13_milestone(self):
        self.request["features"].update({"request_type": "milestone", "milestone_distance_m": 20000})
        result = self.model.predict("F13", self.request)
        self.assertEqual(result["evidence_level"], "S1")
        self.assertGreater(result["prediction_value"]["time_to_milestone_sec"], 0)

    def test_planned_and_blocked_modules_do_not_fabricate(self):
        self.assertEqual(self.model.predict("F06", self.request)["function_status"], "PLANNED")
        self.assertEqual(self.model.predict("F09", self.request)["function_status"], "BLOCKED")

    def test_invalid_mode_rejected(self):
        self.request["session_mode"] = "invalid"
        with self.assertRaises(ContractError):
            self.model.predict("F01", self.request)

    def test_placeholder_evaluation_completes(self):
        result = evaluate_placeholder(self.model, self.activities)
        self.assertEqual(result["evaluation_status"], "placeholder_only")
        self.assertEqual(result["independent_activities"], 3)
        self.assertEqual(result["windows"], 123)
        self.assertFalse(result["production_ready"])
        self.assertIsNotNone(result["metrics_activity_equal"]["historical_next"])

    def test_real_csv_adapter_and_input_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            label_path = Path(tmp) / "labels.csv"
            lap_path = Path(tmp) / "laps.csv"
            with label_path.open("w", encoding="utf-8-sig", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["race_id", "event_type", "date", "net_time_sec", "distance_km"])
                for row in self.labels:
                    writer.writerow([row.race_id, row.event_type, row.date, row.net_time_sec, row.distance_km])
            with lap_path.open("w", encoding="utf-8-sig", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["activity_id", "event_type", "date", "lap_index", "lap_time_sec", "lap_distance_km", "avg_hr"])
                for activity in self.activities:
                    for lap in activity.laps:
                        writer.writerow([activity.activity_id, activity.event_type, activity.date, lap.lap_index, lap.lap_time_sec, lap.lap_distance_km, lap.avg_hr])
            labels = load_race_labels(label_path)
            activities = load_activities(lap_path)
            model = RunnerModel(labels, activities, input_data_status="real")
            result = model.predict("F01", self.request)
            self.assertEqual(result["input_data_status"], "real")
            self.assertNotIn("PLACEHOLDER_DATA", result["reason_codes"])

    def test_f01_respects_t7_and_t28_cutoffs(self):
        dates = ["2024-11-01", "2024-12-01", "2025-01-02", "2025-01-10"]
        labels = [RaceLabel(f"r{i + 1}", "full", date, 10000 + i * 1000) for i, date in enumerate(dates)]
        model = RunnerModel(labels, [])
        request = placeholder_request()
        request["session_plan"]["race_id"] = "r4"
        request["features"]["cutoff_type"] = "T-7d"
        result = model.predict("F01", request)
        self.assertEqual(result["evidence_level"], "S1")
        self.assertEqual(result["prediction_value"]["previous_same_type_sec"], 12000)
        request["features"]["cutoff_type"] = "T-28d"
        self.assertEqual(model.predict("F01", request)["evidence_level"], "S0")

    def test_f12_uses_only_same_activity_type(self):
        target = self.activities[-1]
        baseline = self.model.predict("F12", self.request)["prediction_value"]
        other = Activity("other_type", "trail", "2026-12-01T00:00:00+00:00", tuple([Lap(1, 100, 1.0, 80)]))
        model = RunnerModel(self.labels, self.activities + [other])
        after = model.predict("F12", self.request)["prediction_value"]
        self.assertEqual(baseline, after)


if __name__ == "__main__":
    unittest.main()
