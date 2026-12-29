# 正式 API 与错误契约

## 1. 调用方式

`POST /v1/predict/{function_id}`

`function_id ∈ {F01…F13}`。在线推理只能使用已注册模型版本；未注册版本返回 `MODEL_NOT_AVAILABLE`，不自动换成未验证复杂模型。

## 2. 请求

```json
{
  "request_id": "req-uuid",
  "subject_id": "subject",
  "activity_id": "activity-or-null",
  "session_mode": "free_run",
  "session_plan": {
    "plan_version": 1,
    "goal_type": "daily",
    "goal_mode": "distance",
    "target_distance_m": 10000,
    "target_finish_elapsed_sec": null,
    "route_id": null,
    "race_id": null,
    "checkpoints": []
  },
  "tracking_capabilities": {
    "gps": true,
    "heart_rate": true,
    "map": true,
    "altitude": false
  },
  "prediction_time": "2026-12-28T10:00:00+08:00",
  "feature_version": "feature-v1",
  "features": {},
  "context": {}
}
```

约束：

- `session_mode ∈ {free_run, planned_route, race}`。
- `plan_version ≥ 1`；目标修改后必须递增。
- `race` 必须有 `race_id`；其他模式可为空。
- 当前无目标点时不生成对应 ETA 请求；临时目标出现后可新增请求。
- 特征必须满足 `available_time <= prediction_time`。

## 3. 成功响应（包括合法的 S0）

```json
{
  "request_id": "req-uuid",
  "function_id": "F13",
  "result_status": "ok",
  "prediction_value": null,
  "prediction_unit": "sec",
  "scenario_values": {},
  "candidates": [],
  "selected_candidate": null,
  "feasibility_status": "insufficient_data",
  "evidence_level": "S0",
  "coverage": {},
  "quality_flags": ["GPS_DISTANCE_UNAVAILABLE"],
  "reason_codes": ["MISSING_DATA"],
  "model_version": "runner-model-v1-spec",
  "feature_version": "feature-v1",
  "fallback_used": false,
  "user_boundary": "当前缺少目标点或有效距离，无法计算对应 ETA。"
}
```

`result_status=ok` 只表示契约执行成功，不表示预测有效。有效性由 `evidence_level、feasibility_status、prediction_value` 和 `reason_codes` 共同表达。

## 4. 可行性枚举

- `feasible`：当前证据下满足目标与参考约束；
- `feasible_with_change`：需要调整配速／目标／计划；
- `no_feasible_solution`：所有候选均不满足；
- `insufficient_data`：无法可靠判断；
- `not_applicable`：该功能不需要可行性判断。

## 5. 错误分类

| HTTP／状态 | `reason_codes` | 含义 |
|---|---|---|
| 400 | `INVALID_SCHEMA` | 字段、单位、模式或版本不合法 |
| 400 | `INVALID_TIME_ORDER` | 使用了预测时刻之后的信息 |
| 409 | `STALE_PLAN_VERSION` | 请求的计划版本已过期 |
| 422 | `MISSING_DATA` | 缺当前所需输入，按功能降级 |
| 422 | `MISSING_LABEL` | 训练／评估缺真实标签 |
| 422 | `QUALITY_GATE_FAILED` | GPS／心率／时间／路线质量不合格 |
| 422 | `NO_FEASIBLE_SOLUTION` | 候选均不满足约束；不是服务器错误 |
| 503 | `MODEL_NOT_AVAILABLE` | 模型未注册或不可用，可尝试已登记回退 |

无可行解时若业务契约允许，可用 200＋`no_feasible_solution`，避免被前端当成网络失败；具体 HTTP 选择在实现时冻结并保持兼容。

## 6. 版本兼容

- `/v1` 内只新增可选字段，不改变原字段含义和单位。
- 新 Label、计时口径或可行性语义必须升级主版本。
- 响应必须带 `model_version、feature_version、plan_version`。
- 回退必须返回 `fallback_used=true、fallback_version`，不能静默替换。
- 所有请求和响应写日志，但敏感个人数据按权限和保留策略处理。

## 7. APP 映射

- `state.sessionPlan` 保存当前目标与版本；
- `state.activityStream` 保存原始实时数据；
- `state.predictions[function_id]` 保存预测结果；
- 页面不把 `result_status=ok` 直接解释成可出数；
- S0 展示缺失原因，复杂候选与解释放在次级区域。
