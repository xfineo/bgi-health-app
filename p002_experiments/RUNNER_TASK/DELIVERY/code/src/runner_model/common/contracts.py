"""Shared request, response, and data contracts with no third-party dependency."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

MODEL_VERSION = "baseline-v1-placeholder"
FEATURE_VERSION = "feature-v1"
MODES = {"free_run", "planned_route", "race"}
IMPLEMENTED = {"F01", "F03", "F04", "F05", "F08", "F12", "F13"}
PLANNED = {"F02", "F06", "F07", "F11"}
BLOCKED = {"F09", "F10"}


class ContractError(ValueError):
    pass


@dataclass(frozen=True)
class RaceLabel:
    race_id: str
    event_type: str
    date: str
    net_time_sec: float
    distance_km: float = 42.195


@dataclass(frozen=True)
class Lap:
    lap_index: int
    lap_time_sec: float
    lap_distance_km: float
    avg_hr: float | None = None


@dataclass(frozen=True)
class Activity:
    activity_id: str
    event_type: str
    date: str
    laps: tuple[Lap, ...]

    @property
    def duration_sec(self) -> float:
        return sum(lap.lap_time_sec for lap in self.laps)

    @property
    def distance_km(self) -> float:
        return sum(lap.lap_distance_km for lap in self.laps)

    @property
    def avg_hr(self) -> float | None:
        values = [lap.avg_hr for lap in self.laps if lap.avg_hr is not None]
        return sum(values) / len(values) if values else None


def validate_request(function_id: str, request: dict[str, Any]) -> None:
    if function_id not in IMPLEMENTED | PLANNED | BLOCKED:
        raise ContractError("INVALID_FUNCTION_ID")
    mode = request.get("session_mode")
    if mode not in MODES:
        raise ContractError("INVALID_SCHEMA:session_mode")
    plan = request.get("session_plan") or {}
    version = plan.get("plan_version", request.get("plan_version"))
    if not isinstance(version, int) or version < 1:
        raise ContractError("INVALID_SCHEMA:plan_version")
    prediction_time = request.get("prediction_time")
    if not prediction_time:
        raise ContractError("INVALID_SCHEMA:prediction_time")
    try:
        datetime.fromisoformat(str(prediction_time).replace("Z", "+00:00"))
    except ValueError as exc:
        raise ContractError("INVALID_SCHEMA:prediction_time") from exc


def response(
    function_id: str,
    request: dict[str, Any],
    prediction_value: Any,
    prediction_unit: str | None,
    evidence_level: str,
    feasibility_status: str = "not_applicable",
    reason_codes: list[str] | None = None,
    quality_flags: list[str] | None = None,
    scenario_values: dict[str, Any] | None = None,
    candidates: list[dict[str, Any]] | None = None,
    function_status: str = "BASELINE_READY",
    user_boundary: str = "基础规则参考，不是成绩、健康或安全保证。",
    input_data_status: str = "placeholder",
) -> dict[str, Any]:
    reasons = list(dict.fromkeys((reason_codes or []) + (["PLACEHOLDER_DATA"] if input_data_status == "placeholder" else [])))
    plan = request.get("session_plan") or {}
    return {
        "request_id": request.get("request_id", "placeholder-request"),
        "function_id": function_id,
        "result_status": "ok",
        "function_status": function_status,
        "prediction_value": prediction_value,
        "prediction_unit": prediction_unit,
        "scenario_values": scenario_values or {},
        "candidates": candidates or [],
        "selected_candidate": scenario_values.get("selected_candidate") if scenario_values else None,
        "feasibility_status": feasibility_status,
        "evidence_level": evidence_level,
        "coverage": {},
        "quality_flags": quality_flags or [],
        "reason_codes": reasons,
        "model_version": MODEL_VERSION,
        "feature_version": FEATURE_VERSION,
        "plan_version": plan.get("plan_version", request.get("plan_version", 1)),
        "fallback_used": False,
        "fallback_version": None,
        "input_data_status": input_data_status,
        "production_ready": False,
        "user_boundary": user_boundary,
    }


def planned_response(function_id: str, request: dict[str, Any], blocked: bool = False, input_data_status: str = "placeholder") -> dict[str, Any]:
    return response(
        function_id,
        request,
        None,
        None,
        "S0",
        reason_codes=["MISSING_DATA" if blocked else "NOT_IMPLEMENTED"],
        function_status="BLOCKED" if blocked else "PLANNED",
        user_boundary="该模块只保留接口，当前不训练、不输出结果。",
        input_data_status=input_data_status,
    )
