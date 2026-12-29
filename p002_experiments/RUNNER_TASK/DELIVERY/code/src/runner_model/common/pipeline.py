"""Deterministic baseline pipeline for the independent runner model."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from runner_model.common.baselines import (
    cumulative_pace,
    historical_next_ratio,
    historical_remaining_ratio,
    previous_lap_pace,
    recent_median,
)
from runner_model.common.contracts import (
    Activity,
    ContractError,
    RaceLabel,
    planned_response,
    response,
    validate_request,
)


class RunnerModel:
    def __init__(self, race_labels: list[RaceLabel], activities: list[Activity], input_data_status: str = "placeholder"):
        self.race_labels = sorted(race_labels, key=lambda row: row.date)
        self.activities = sorted(activities, key=lambda row: row.date)
        self.input_data_status = input_data_status

    def _respond(self, *args, **kwargs):
        return response(*args, input_data_status=self.input_data_status, **kwargs)

    def predict(self, function_id: str, request: dict[str, Any]) -> dict[str, Any]:
        validate_request(function_id, request)
        if function_id in {"F02", "F06", "F07", "F11"}:
            return planned_response(function_id, request, input_data_status=self.input_data_status)
        if function_id in {"F09", "F10"}:
            return planned_response(function_id, request, blocked=True, input_data_status=self.input_data_status)
        return getattr(self, f"_{function_id.lower()}")(request)

    def _activity(self, request: dict[str, Any]) -> Activity:
        activity_id = request.get("activity_id")
        for activity in self.activities:
            if activity.activity_id == activity_id:
                return activity
        raise ContractError("MISSING_DATA:activity_id")

    def _history_activities(self, target: Activity) -> list[Activity]:
        return [row for row in self.activities if row.date < target.date and row.event_type == target.event_type]

    def _cutoff(self, request: dict[str, Any], activity: Activity) -> int:
        value = request.get("features", {}).get("cutoff_lap", 1)
        if not isinstance(value, int) or value < 1 or value >= len(activity.laps):
            raise ContractError("QUALITY_GATE_FAILED:cutoff_lap")
        return value

    def _f01(self, request):
        plan = request["session_plan"]
        race_id = plan.get("race_id") or request.get("features", {}).get("race_id")
        labels = [row for row in self.race_labels if row.race_id == race_id]
        if not labels:
            return self._respond("F01", request, None, "sec", "S0", "insufficient_data", ["MISSING_DATA:race_id"])
        target = labels[0]
        cutoff_type = request.get("features", {}).get("cutoff_type", "T-7d")
        days = 28 if cutoff_type == "T-28d" else 7
        target_date = datetime.fromisoformat(target.date.replace("Z", "+00:00"))
        cutoff_date = target_date - timedelta(days=days)
        history = []
        for row in self.race_labels:
            row_date = datetime.fromisoformat(row.date.replace("Z", "+00:00"))
            if row_date < cutoff_date and row.event_type == target.event_type:
                history.append(row)
        if len(history) < 3:
            return self._respond("F01", request, None, "sec", "S0", "insufficient_data", ["COLD_START", "HISTORY_LT_3"])
        previous = history[-1]
        median = recent_median(row.net_time_sec for row in history[-3:])
        value = {"previous_same_type_sec": previous.net_time_sec, "recent_3_median_sec": median}
        return self._respond(
            "F01", request, value, "sec", "S1", scenario_values={"selected_candidate": "recent_3_median"},
            candidates=[{"candidate_id": "previous_same_type", "value_sec": previous.net_time_sec}, {"candidate_id": "recent_3_median", "value_sec": median}],
            user_boundary="历史同类型净成绩参考，不是普遍精度或完赛保证。",
        )

    def _f03(self, request):
        plan = request["session_plan"]
        target = plan.get("target_T_sec") or request.get("features", {}).get("target_T_sec")
        checkpoints = plan.get("checkpoints") or request.get("features", {}).get("checkpoints") or []
        if not target or target <= 0 or not checkpoints:
            return self._respond("F03", request, None, "sec", "S0", "insufficient_data", ["MISSING_DATA:target_or_checkpoints"])
        distances = [float(cp["distance_km"]) for cp in checkpoints]
        if distances != sorted(distances) or any(d <= 0 for d in distances):
            raise ContractError("INVALID_SCHEMA:checkpoint_order")
        splits, previous = [], 0.0
        for distance in distances:
            elapsed = target * distance / max(distances)
            splits.append({"distance_km": distance, "target_elapsed_sec": elapsed, "target_interval_sec": elapsed - previous})
            previous = elapsed
        valid = all(row["target_interval_sec"] > 0 for row in splits) and abs(previous - target) < 1e-6
        value = {"reference_only": True, "target_T_sec": target, "splits": splits, "constraints_passed": valid}
        return self._respond("F03", request, value, "sec", "S1" if valid else "S0", "feasible" if valid else "no_feasible_solution", user_boundary="均匀距离比例的目标分配，不是最优配速或目标可实现证明。")

    def _f04(self, request):
        activity = self._activity(request)
        cutoff = self._cutoff(request, activity)
        laps = list(activity.laps)
        cumulative = cumulative_pace(laps, cutoff)
        previous = previous_lap_pace(laps, cutoff)
        history = self._history_activities(activity)
        ratio = historical_next_ratio(history, cutoff)
        historical = cumulative * ratio if ratio is not None else None
        value = {
            "cutoff_lap": cutoff,
            "cumulative_pace_sec_km": cumulative,
            "previous_lap_pace_sec_km": previous,
            "historical_curve_pace_sec_km": historical,
        }
        reasons = [] if ratio is not None else ["HISTORY_CURVE_UNAVAILABLE"]
        return self._respond("F04", request, value, "sec/km", "S1", reason_codes=reasons, scenario_values={"selected_candidate": "historical_curve" if historical is not None else "cumulative_pace"}, user_boundary="只用当前及过去 Lap 和更早活动，预测下一赛段配速；不使用未来轨迹。")

    def _estimate_finish(self, activity: Activity, cutoff: int, target_distance_km: float):
        laps = list(activity.laps)
        elapsed = sum(lap.lap_time_sec for lap in laps[:cutoff])
        distance = sum(lap.lap_distance_km for lap in laps[:cutoff])
        remaining = target_distance_km - distance
        if remaining <= 0:
            raise ContractError("NO_FEASIBLE_SOLUTION:target_already_passed")
        cumulative = cumulative_pace(laps, cutoff)
        previous = previous_lap_pace(laps, cutoff)
        ratio = historical_remaining_ratio(self._history_activities(activity), cutoff)
        historical = elapsed * (1 + ratio) if ratio is not None else None
        return {
            "elapsed_sec": elapsed,
            "remaining_distance_km": remaining,
            "cumulative_finish_sec": elapsed + cumulative * remaining,
            "previous_lap_finish_sec": elapsed + previous * remaining,
            "historical_finish_sec": historical,
        }

    def _f05(self, request):
        activity = self._activity(request)
        cutoff = self._cutoff(request, activity)
        plan = request["session_plan"]
        target_distance = (plan.get("target_distance_m") or 42195) / 1000
        try:
            value = self._estimate_finish(activity, cutoff, target_distance)
        except ContractError:
            return self._respond("F05", request, None, "sec", "S0", "no_feasible_solution", ["TARGET_ALREADY_PASSED"])
        selected = value["historical_finish_sec"] if value["historical_finish_sec"] is not None else value["cumulative_finish_sec"]
        value["selected_finish_sec"] = selected
        value["remaining_time_sec"] = selected - value["elapsed_sec"]
        target_finish = plan.get("target_finish_elapsed_sec")
        value["plan_buffer_sec"] = target_finish - selected if target_finish is not None else None
        cutoff_sec = request.get("features", {}).get("official_cutoff_sec")
        value["cutoff_buffer_sec"] = cutoff_sec - selected if cutoff_sec is not None else None
        reasons = [] if value["historical_finish_sec"] is not None else ["HISTORY_CURVE_UNAVAILABLE"]
        return self._respond("F05", request, value, "sec", "S1", reason_codes=reasons, scenario_values={"selected_candidate": "historical_curve" if value["historical_finish_sec"] is not None else "cumulative_pace"}, user_boundary="基础 ETA 参考；无目标时刻不算计划余量，无官方规则不算关门余量。")

    def _f08(self, request):
        features = request.get("features", {})
        actual_next = features.get("actual_next_pace_sec_km")
        actual_finish = features.get("actual_finish_sec")
        if actual_next is None and actual_finish is None:
            return self._respond("F08", request, None, None, "S0", "insufficient_data", ["MISSING_LABEL"])
        value = {}
        if actual_next is not None:
            predicted = self._f04(request)["prediction_value"]
            value["next_pace_error_sec_km"] = {key.replace("pace_sec_km", "error_sec_km"): predicted[key] - actual_next for key in ["cumulative_pace_sec_km", "previous_lap_pace_sec_km", "historical_curve_pace_sec_km"] if predicted.get(key) is not None}
        if actual_finish is not None:
            predicted = self._f05(request)["prediction_value"]
            value["finish_error_sec"] = predicted["selected_finish_sec"] - actual_finish
        return self._respond("F08", request, value, "sec", "S1", user_boundary="赛后预测—实际差异，不用于推断疾病、伤病或训练因果。")

    def _f12(self, request):
        target_date = request["prediction_time"]
        target_activity = next((row for row in self.activities if row.activity_id == request.get("activity_id")), None)
        event_type = request.get("features", {}).get("event_type", target_activity.event_type if target_activity else "full")
        history = [row for row in self.activities if row.date < target_date and row.event_type == event_type]
        if not history:
            value = {"suggested_intensity": "conservative", "reference_pace_sec_km": None, "reference_hr_bpm": None}
            return self._respond("F12", request, value, None, "S1", reason_codes=["COLD_START"], user_boundary="无历史时只给保守强度，不编造精确配速或心率。")
        recent = history[-5:]
        pace = recent_median(row.duration_sec / row.distance_km for row in recent)
        hrs = [row.avg_hr for row in recent if row.avg_hr is not None]
        hr = recent_median(hrs)
        value = {"suggested_intensity": "historical_reference", "reference_pace_sec_km": pace, "reference_hr_bpm": hr, "history_n": len(recent)}
        return self._respond("F12", request, value, None, "S1", user_boundary="最近同类训练的中位数参考，不是训练处方或医学许可。")

    def _f13(self, request):
        features = request.get("features", {})
        request_type = features.get("request_type", "remaining_time")
        activity = self._activity(request)
        cutoff = self._cutoff(request, activity)
        plan = request["session_plan"]
        elapsed = sum(lap.lap_time_sec for lap in activity.laps[:cutoff])
        distance = sum(lap.lap_distance_km for lap in activity.laps[:cutoff])
        target_distance = (features.get("milestone_distance_m") or plan.get("target_distance_m") or 42195) / 1000
        try:
            estimate = self._estimate_finish(activity, cutoff, target_distance)
        except ContractError:
            return self._respond("F13", request, None, "sec", "S0", "no_feasible_solution", ["TARGET_ALREADY_PASSED"])
        selected = estimate["historical_finish_sec"] if estimate["historical_finish_sec"] is not None else estimate["cumulative_finish_sec"]
        value = {
            "request_type": request_type,
            "remaining_time_sec": selected - elapsed,
            "pred_finish_sec": selected,
            "time_to_milestone_sec": selected - elapsed,
            "remaining_distance_km": estimate["remaining_distance_km"],
        }
        if request_type in {"required_pace", "feasible_pace"}:
            target_finish = plan.get("target_finish_elapsed_sec")
            if target_finish is None:
                return self._respond("F13", request, None, "sec/km", "S0", "insufficient_data", ["MISSING_DATA:target_finish_time"])
            remaining_time = target_finish - elapsed
            if remaining_time <= 0:
                return self._respond("F13", request, None, "sec/km", "S0", "no_feasible_solution", ["TARGET_TIME_PASSED"])
            required = estimate["remaining_distance_km"] * 3600 / remaining_time
            value["required_pace_sec_km"] = required
            if request_type == "feasible_pace":
                return self._respond("F13", request, value, "sec/km", "S0", "insufficient_data", ["HR_MODEL_UNAVAILABLE"], user_boundary="可算目标所需配速，但心率模型未接入，不能判定安全可行配速。")
        if request_type == "max_distance":
            duration = plan.get("target_duration_sec")
            if not duration:
                return self._respond("F13", request, None, "km", "S0", "insufficient_data", ["MISSING_DATA:target_duration"])
            current_pace = cumulative_pace(list(activity.laps), cutoff)
            value["max_distance_km"] = distance + duration / current_pace
        return self._respond("F13", request, value, "sec", "S1", "feasible", user_boundary="目标导航基础计算；不等同医学安全、最佳配速或完赛保证。")
