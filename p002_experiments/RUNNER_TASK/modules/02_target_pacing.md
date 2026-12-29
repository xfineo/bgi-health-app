# M02｜F03 目标 T 的参考分段

## 用户问题

“如果目标已经定为 T，各检查点参考时间怎么分配？”

## Raw

- `[RAW]` 用户目标 T、历史证书分段和已记录活动。
- `[PARTIAL]` 官方检查点、路线文字、关门设置。
- `[MISSING_DATA]` 完整官方 GPX、逐段天气和技术路面。

## 输入

`session_id、session_mode、race_id（可选）、target_T_sec、checkpoint_id、segment_distance、grade_pct、segment_midpoint、cumulative_climb、historical_segment_time`。规划路线使用用户自设检查点，正式比赛可叠加官方检查点。

## Label

条件分配任务使用历史真实 `segment_time_sec` 学习分配形状；当前预测目标是满足用户给定 T 的 `τ_j`，不是预测实际完赛是否等于 T。

## Feature

正负坡度、赛段中点、累计爬升、目标 T、个人历史同类赛段比例、赛道与数据质量。

## 模型与超参

1. **均匀分配：** 按距离比例分配 T。
2. **历史模板：** 历史分段比例×T，无训练参数。
3. **条件模型候选：** 加权 Huber `delta=0.005`＋ridge `alpha=0.1`；参数数随有效样本限制。
4. 约束：每段 `τ_j>0`、`Στ_j=T`、检查点单调、目标变化无异常跳段。

## 输出

`checkpoint_id、target_elapsed_sec、target_interval_sec、target_pace_sec_km、target_feasibility_reference、model_version、reference_only=True、quality_flags`。

## 边界条件探索

| 情况 | 结果与分析 |
|---|---|
| 目标接近历史 | 可参考历史模板，解释个人分配形状 |
| 目标明显快／慢于历史 | 标挑战或不可行风险，不强行称合理目标 |
| 有完整地形 | 才评估坡度分配增量 |
| 只有检查点文字 | 可做距离比例参考，不伪造逐段坡度 |
| 无同项目历史 | 只给均匀分配或不出个体化分段 |
| 约束不满足 | S0，不输出负段时或跳点 |
| 天气／补给未知 | 保留未知，不给“按此必达”的建议 |

## 当前状态 `REFERENCE_ONLY`

深圳分段使用冻结中位数预测 **16345 秒**，并标记 `used_test_race_actual_time=False`。这是目标条件分配，不使用实际 17521 秒回调，不是最优配速或目标可实现证明。[EXP-02](../../EXP-02_raw_official/README.md)

## 结果验收

- 约束全部通过；
- 与均匀分配和历史模板对照；
- 只评中间检查点，不把给定终点当模型命中；
- 目标变化时曲线连续且无异常跳段。

## 生理意义

历史分段反映个人在地形、疲劳和补给共同作用下的执行形状，不能证明某种分配能改变运动能力或保证更好成绩。
