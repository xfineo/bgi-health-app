# PLANNED_ROUTE｜规划路线预测模型具体架构

> 规划路线在自由跑全部能力之上增加预设路线、目标 T 和检查点。临时修改仍然允许；用户计划余量不称官方关门余量。
>
> 检查点／终点目标反算与可行配速筛选统一调用 [F13 目标导航](../modules/07_goal_navigation.md)。

## 模型调用顺序

```text
自由跑共享输入＋路线／检查点／目标 T
                  ↓
PR01 路线目标与参考分段
                  ↓ 实时位置与路线匹配
PR02 下一段配速 → PR03 检查点／终点 ETA＋计划余量
                  ↓
PR04 未来心率 → PR05 疲劳／漂移
                  ↓
PR06 路线复盘 → PR07 恢复／准备度 → PR08 情景与版本更新
```

## PR01｜路线目标与参考分段（共享 F12＋F03）

- **Raw：** `[RAW]` 历史训练、GPS／心率；`[PARTIAL]` 用户路线、检查点、目标 T；`[MISSING_DATA]` 完整官方 GPX、天气和技术路面。
- **输入：** `session_plan、plan_version、route_id、checkpoint_id、target_T_sec、segment_distance、grade_pct、historical_segment_time`。
- **Label：** 历史真实 `segment_time_sec` 用于分配形状；用户给定 T 不是实际完赛标签。
- **Feature：** 赛段距离／坡度／中点／累计爬升、历史分段比例、目标 T、路线与数据质量。
- **模型：** 均匀分配、历史比例模板；样本允许时用加权 Huber＋ridge 条件分配。
- **超参：** Huber `delta=0.005`、ridge `alpha=0.1`；每段 `τ_j>0`、`Στ_j=T`、检查点单调、无异常跳段。
- **输出：** `target_checkpoint_times、target_pace_sec_km、route_checkpoints、reference_only=True、quality_flags`。
- **边界：** 无目标 T 只规划路线不分配时间；地形未知不做精确坡度修正；约束失败则 S0；目标明显偏离历史时标挑战而非保证可行。
- **结果分析：** 当前 `PLANNED／REFERENCE_ONLY`，只评中间检查点和约束，不评给定终点为“预测命中”。
- **生理意义：** 分段反映个人历史执行形状，不证明分配能改变能力。

## PR02｜下一路线段的配速／时间（共享 F04）

- **Raw：** 当前及过去 GPS／Lap／心率、历史同类路线段。
- **输入：** `activity_id、route_id、segment_id、cutoff_time、mapped_distance、current_pace、previous_segment_pace`。
- **Label：** 下一路线段真实时间和配速。
- **Feature：** 累计／上一段配速、路线进度、坡度、历史同类段、心率、停留、偏航和质量。
- **模型：** 累计配速、上一段配速、近 3 次历史曲线；有地形时才加入地形校正；Ridge 为候选。
- **超参：** `history_n=3`；Ridge `alpha{0.1,1,10,100}`；每段／检查点更新，无新信息不强制更新。
- **输出：** `plan_version、pred_next_segment_sec、pred_next_pace、update_reason、track_quality`。
- **边界：** 平路／上下坡、早／中／后段、偏航／停留、GPS／心率异常分别评估。
- **结果分析：** `PLANNED`；报告路线段 MAE／Bias、覆盖和路线间差异，不将窗口当独立活动。
- **生理意义：** 分段表现是地形、负荷和策略共同结果，不单独解释体能。

## PR03｜检查点／路线终点 ETA 与计划余量（共享 F05）

- **Raw：** PR02＋用户检查点、目标终点和目标时刻；`[MISSING_DATA]` 部分剩余地形与补给。
- **输入：** `checkpoint_id、checkpoint_origin、plan_version、elapsed_sec、remaining_distance、pred_segment_times、target_elapsed_sec、aid_stop_sec`。
- **Label：** 真实检查点到达和设备口径路线终点时间；没有官方净计时要求。
- **Feature：** 已完成的路线段、剩余段预测、历史衰减、进入时刻、地形、停留和目标版本。
- **模型：** 累计外推、历史剩余比例、逐段前推；`plan_buffer = target_elapsed − pred_eta`。
- **超参：** 可选路线级 Ridge `alpha{0.1,1,10,100}`；无新有效信息不强更新。
- **输出：** `pred_checkpoint_eta、pred_route_finish、plan_buffer_min、previous_prediction、update_reason、evidence_level`。
- **边界：** 无目标时刻只关闭计划余量；临时新增／移动检查点生成新版本；偏航与长停留单列；无官方规则不叫关门余量。
- **结果分析：** `PLANNED`；分别评估各检查点、终点和计划余量误差，不能只报最终命中。
- **生理意义：** 路线执行预测，不是安全保证或剩余生理能力。

## PR04｜未来心率曲线（共享 F06）

- **Raw：** 带时间戳的历史和实时心率，日级背景可选。
- **输入：** `activity_id、cutoff_time c、timestamped_hr、anchor_hr、anchor_time、route_progress、current_load`。
- **Label：** `c` 后 1…30 分钟真实心率，缺测不补。
- **Feature：** 3／5／10／15 分钟心率统计、锚点年龄、路线进度、坡度／负荷、历史曲线、recent5。
- **模型：** persistence、历史曲线、recent5、阻尼趋势；ExtraTrees 仅在前向增量成立后保留。
- **超参：** `h=1／1–5／1–30`；ET `trees{48,256}、leaf{6,12,24}、depth{13,None}、features{.8,1}、seed=42`。
- **输出：** `actual_hr_curve、pred_hr_curve、pred_h1、quality_flags、evidence_level`。
- **边界：** 上下坡、锚点过旧、心率异常、路线中断和日背景缺失分别报告。
- **结果分析：** `PLANNED`；必须重新训练，h=1 与长视野分开，不能拿 P001 结果直接部署。
- **生理意义：** 地形与负荷下的内部反应参考，不诊断疾病。

## PR05｜路线疲劳与心率漂移（共享 F07）

- **Raw：** PR02／PR04＋历史同类路线段；天气、RPE 可选。
- **输入：** 当前与历史配速、速度／心率比、路线坡度、进度、停留和环境。
- **Label：** 个人历史同类路段的配速残差、配速衰减和速度／心率变化。
- **Feature：** 前后段配速、速度／心率比、同类地形分位、偏航／停留和传感器质量。
- **模型：** 个人历史分位规则；可选 Ridge 残差解释，不做医学分类。
- **超参：** `alpha{0.1,1,10,100}`；新特征≤2–3；阈值开发期冻结。
- **输出：** `pace_decay、hr_decoupling、historical_percentile、likely_context、user_boundary`。
- **边界：** 上下坡、热天、长停留、偏航、正常后程衰减和心率异常分别分析。
- **结果分析：** `PLANNED`；上下文不足时只描述差异，不写原因分类。
- **生理意义：** 耐疲劳代理，不等于体力耗尽或伤病。

## PR06｜路线预测—实际复盘（共享 F08）

- **Raw：** PR01–PR05 预测日志、真实路线、检查点到达和计划版本。
- **输入：** `prediction_log＋outcome_log＋route_checkpoints＋plan_version`。
- **Label：** 各版本真实分段、检查点、终点和目标完成情况。
- **Feature：** 预测残差、路线地形、配速／心率、偏航／停留和目标变化。
- **模型：** 规则复盘，不训练原因分类器；更新下一次历史，不回写旧预测。
- **超参：** 无额外模型参数。
- **输出：** `split_error、checkpoint_error、route_finish_error、goal_completion、next_activity_baseline_update、data_quality`。
- **边界：** 无预测日志只做实际描述；修改路线后各版本独立评估，不以最终路线回写全程。
- **结果分析：** `PLANNED`；分别报告各检查点、版本和失败原因。
- **生理意义：** 描述路线执行，不推断训练、疾病或伤病因果。

## PR07｜恢复心率与准备度（共享 F09／F10）

- **Raw：** `[MISSING_DATA]` 恢复流、安静状态、睡眠、HRV、RPE 和下一次表现。
- **输入：** 结束后心率、再锻炼、睡眠、近期路线负荷和主观状态。
- **Label：** 恢复分钟心率；准备度金标准 `[MISSING_LABEL]`。
- **Feature：** 运动末心率、历史恢复、睡眠／RHR、路线负荷和 RPE。
- **模型：** 恢复先用 persistence／历史曲线；准备度无标签时只提示缺失，不输出恢复天数。
- **超参：** 恢复 ET 候选 `trees=48、leaf{6,12,24}、seed=42`；准备度 Ridge `alpha{0.1,1,10,100}`。
- **输出：** `recovery_curve、readiness_scenario、missing_inputs、evidence_level`。
- **边界：** 再锻炼、提前停止、主客观不一致分别标记。
- **结果分析：** F09/F10 当前为 `BLOCKED`，不训练、不报性能。
- **生理意义：** 恢复心率不等于全身恢复或医学许可。

## PR08｜路线情景模拟（共享 F11）

- **Raw／输入：** 冻结模型＋目标 T、路线、地形、天气或补给假设。
- **Label：** 假设情景无 Label；新活动真实发生后才可验证。
- **Feature／模型：** 调用冻结模型，每次改变必要因素，不另训反事实模型。
- **超参：** 覆盖目标 `{0.8,0.9}` 仅为后续评估目标，不是当前概率承诺。
- **输出：** `scenario_output、delta、sensitivity_rank、assumptions、user_boundary`。
- **边界条件与结果分析：** `PLANNED`；未冻结时不产品化；假设天气／路线不写成现实因果。
- **生理意义：** 表示模型对路线和执行假设的敏感性，不证明生理因果。
