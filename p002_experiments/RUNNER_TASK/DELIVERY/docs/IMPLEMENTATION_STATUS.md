# 当前实现状态｜RAW_READY_BASELINE，不是 LAUNCH_READY

> 更新：2026-12-28。当前已有可运行的自主基线和真实 CSV 替换入口，但不能据此承诺 Raw 一到即可上线。

## 1. 已实现并可运行

| 部分 | 当前实现 |
|---|---|
| 输入契约 | 三模式、`session_plan`、`plan_version`、预测时间、特征版本 |
| 输出契约 | 预测值／曲线、S0–S1、原因、边界、`input_data_status`、`production_ready=false` |
| 真实 CSV 适配 | 关联键、必填字段、正值、Lap 索引连续性和活动分组检查 |
| F01 | 上一场与近3场同类型净成绩中位数；历史不足 S0 |
| F03 | 均匀目标 T 分段；正段时、总时长和单调约束检查 |
| F04 | 累计配速、上一 Lap、近3场历史曲线预测下一公里；不使用本场未来 Lap |
| F05 | 基础完赛 ETA、剩余时间、计划余量和官方关门余量 |
| F08 | 预测—实际配速／完赛误差对齐；缺实际标签时 S0 |
| F12 | 无历史保守强度；近5次同类训练配速／心率中位数 |
| F13 | 剩余时间、里程点、目标所需配速、最大距离；心率可行性未接入时明确 S0 |
| 未实现模块 | F02／F06／F07／F11 返回 `PLANNED`；F09／F10 返回 `BLOCKED`，不伪造结果 |
| 评估 | 逐活动逐窗口误差、活动等权汇总；占位结果标为 `placeholder_only` |
| 替换兼容 | 同一模型支持 `placeholder` 与 `real` 输入状态，真实输入不附 `PLACEHOLDER_DATA` |

## 2. 已执行验证

- `run_placeholder.py`：完整管线通过，生成 8 个功能示例和 3 个独立活动、123 个窗口的占位评估。
- `run_tests.py`：**15 项测试全部通过**。
- `run_real.py`：真实 CSV 替换命令已跑通；验证时仍使用占位 CSV，仅证明接口兼容，不是实际用户模型结果。

所有输出均为：

```json
{
  "production_ready": false
}
```

## 3. 运行方式

在交付包 `code/`（与 `PRODUCTION_MODEL` 同源）目录执行：

```bash
python3 run_placeholder.py
python3 run_tests.py
```

占位输出位于：

- `runtime/placeholder/placeholder_predictions.json`
- `runtime/placeholder/placeholder_evaluation.json`
- `runtime/placeholder/placeholder_race_labels.csv`
- `runtime/placeholder/placeholder_activity_laps.csv`

## 4. 真实 Raw 替换格式

### `race_labels.csv`

```text
race_id,event_type,date,net_time_sec,distance_km
```

### `activity_laps.csv`

```text
activity_id,event_type,date,lap_index,lap_time_sec,lap_distance_km,avg_hr
```

要求：

- `date` 使用 ISO 8601，保留时区；
- 时长秒、距离公里、平均心率 bpm；
- 每个活动的 `lap_index` 必须从 1 连续递增；
- 不填缺失值为 0，不伪造标签；
- 同一次预测只使用目标活动日期之前的其他活动。

### 替换运行

```bash
python3 run_real.py \
  --race-labels /path/to/race_labels.csv \
  --activity-laps /path/to/activity_laps.csv \
  --activity-id your_last_activity \
  --race-id your_last_race \
  --cutoff-lap 10
```

可选参数：`--session-mode`、`--prediction-time`、`--target-distance-m`、`--target-T-sec`、`--target-finish-elapsed-sec`、`--output-dir`。

默认输出到 `runtime/real_unvalidated/`。`real_unvalidated` 只表示真实输入已完成计算，**不表示模型已经通过真实性能验收**。

## 5. 距离 launch 仍缺少什么

1. mentor 的真实 Raw、数据质量审查和足够的独立活动；
2. 真实数据上的前向指标、分情况分析、阈值和模型冻结；
3. F02 训练负荷增量、F06 心率曲线、F07 疲劳、F09/F10 恢复与准备度；
4. F13 心率约束下的可行配速和长时程验证；
5. 官方 GPX、实时流持久化和跨设备验证；
6. HTTP 推理服务、APP 接入和前后端联调；
7. 商用隐私、安全、监控、回退和独立 challenge。

因此当前准确表述是：

**“自主基线可运行，真实 CSV 可替换，15 项测试通过；不是 Raw 一到即可 launch。”**
