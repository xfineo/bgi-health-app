# M06｜证据、情景与部署

## F11｜情景模拟与敏感性分析

### 用户问题

“如果目标、天气、赛道或补给改变，预测会怎么变？”

### Raw

已冻结的 F01–F07 模型和输入；`[MISSING_DATA]` 真实天气、完整地形、补给与对应结果标签。

### 输入

冻结输入＋一个明确改变的情景变量；每次只改必要因素，并保留原始对照。

### Label

情景本身没有天然真实标签。只有新赛事真实发生后，才能将对应情景转为前向验证样本。

### Feature

目标 T、赛道坡度／技术等级、温湿度／风、补给停留、历史覆盖和用户状态。

### 模型与超参

不另训“反事实模型”；调用冻结模型。校准目标可设 `{0.8,0.9}` 为评估目标而非覆盖率承诺，只有足够独立残差后启用区间。

### 输出

`scenario_name、changed_fields、reference_output、scenario_output、delta、sensitivity_rank、assumptions、user_boundary`。

### 边界条件探索

保守／参考／挑战目标，热／冷／风，平路／坡道，补给短／长分别运行。缺真实环境时明确是假设情景，不写成现实因果或训练处方。

### 当前状态 `PLANNED`

只有冻结模型后才可做产品化情景模拟；当前参考／保守／挑战不等于已校准概率区间。

### 生理意义

情景分析展示模型对环境和执行假设的敏感性，不能证明改变某个因素必然造成相同幅度的生理结果。

---

## 证据分级、校准与模型选择

- S0：缺数据／标签或质量不合格，不出数。
- S1：历史参考，只使用简单历史规则。
- S2：开发期前向结果稳定超过强基线。
- S3：赛中动态回放成立，明确不是实时上线证明。
- S4：冻结后经新赛事独立确认的产品候选。

每个等级同时保存 `coverage、quality_flags、reason_codes、model_version`。残差不足时不输出精确概率和“完赛率”。

## APP 部署接口 `[DESIGN]`

推荐将模型推理与页面解耦：

```text
Raw stream → 持久化与特征服务 → 模型注册表／推理接口
                                      ↓
                             prediction_log
                                      ↓
                              state.predictions
                                      ↓
                     pre／live／post 页面与证据提示
```

### 最小接口

`POST /predict/{function_id}`：

```json
{
  "subject_id": "...",
  "activity_id": "...",
  "session_mode": "free_run|planned_route|race",
  "session_plan": {"plan_version": 1, "goal_mode": "none"},
  "tracking_capabilities": {"gps": true, "heart_rate": true, "map": true},
  "prediction_time": "...",
  "feature_version": "...",
  "features": {},
  "context": {}
}
```

返回：

```json
{
  "prediction_value": null,
  "prediction_unit": "sec|sec/km|bpm|min",
  "scenario_values": {},
  "evidence_level": "S0",
  "quality_flags": [],
  "reason_codes": ["MISSING_DATA"],
  "model_version": "...",
  "user_boundary": "..."
}
```

### 页面映射

- F12 → 开跑前模式与目标选择；自由跑进入 `runView=pre`，规划路线／比赛进入相应 `pre`；
- F01/F02 → 正式比赛 `raceView=pre`；F03 → 规划路线或比赛的 `pre`；
- F04/F05/F06/F07/F13 → `runView=live` 或 `raceView=live`，由当前目标与数据条件控制 ETA 是否显示，而不是由 `session_mode` 关闭；F13 负责目标反算、候选情景与可行性卡片；
- 运动中新增／修改检查点或目标时，`sessionPlan.plan_version + 1`，生成新预测并保留旧预测；
- F08/F09/F10 → `runView=post`、`raceView=post` 或恢复页面；
- `state.predictions` 与 `state.live` 分离，模型结果不覆盖原始采集。

### 部署约束

- Python 模型优先后端或离线推理，避免为了浏览器而重写并改变口径。
- 简单 persistence／历史曲线可作为前端回退，但必须有同一版本和测试。
- 预测日志、真实结果和模型版本必须持久化；不能仅存在页面 `state`。
- 数据不足时返回 S0，前端不自行补值。
