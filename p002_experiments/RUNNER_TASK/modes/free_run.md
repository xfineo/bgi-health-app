# FREE_RUN｜自由跑预测模型具体架构

> 自由跑从日常强度和实时采集开始，GPS／地图／心率／复盘全部保留。运动中可以新增检查点或终点；只有对应目标存在时才增加 ETA 和计划余量。
>
> 剩余里程、目标反算和心率参考约束统一调用 [F13 目标导航](../modules/07_goal_navigation.md)，不另建自由跑专用求值器。

## 模型调用顺序

```text
用户意图与历史训练
      ↓
FR01 日常强度参考
      ↓ 实时 GPS／心率／Lap
FR02 下一赛段配速 ──→ FR04 未来心率 ──→ FR05 疲劳／漂移
      ↓ 用户新增目标／检查点
FR03 目标点 ETA＋可选计划余量
      ↓ 运动结束
FR06 预测—实际复盘 → FR07 恢复／准备度 → FR08 情景与下一版本
```

## FR01｜日常训练目标与强度参考（共享 F12）

- **Raw：** `[RAW]` 问卷、日常训练 TCX、GPS／心率；`[DERIVED]` 近 5 次同类训练和 42 天负荷；`[MISSING_DATA]` 连续恢复、RPE、天气。
- **输入：** `session_plan、athlete_profile、activity_ledger、plan_version`；目标可为轻松、恢复、日常、长距离、节奏、间歇或无明确目标。
- **Label：** 规则阶段无强制 Label；后续可研究目标完成率、实际配速／心率／RPE。
- **Feature：** 最近 5 次配速／心率中位数、近期负荷、问卷强度、历史覆盖、恢复和天气（有则）。
- **模型：** 无历史用问卷保守强度；有历史用同类中位数；足够目标—实际记录后才评估 Ridge。
- **超参：** `lookback_sessions=5、load_window_days=42`；Ridge `alpha ∈ {0.1,1,10,100}`，新特征≤2–3。
- **输出：** `goal_type、suggested_intensity、reference_pace_range、reference_hr_range、missing_inputs、evidence_level`。
- **边界：** 无历史只给保守强度；恢复不足不推荐强度提升；无比赛历史不妨碍日常训练参考。
- **结果分析：** `PLANNED`；先评估目标覆盖、建议可执行性和目标完成误差，不虚构成绩 MAE。
- **生理意义：** 外部训练负荷与当前内部反应参考，不是训练处方或医学许可。

## FR02｜下一赛段配速／时间（共享 F04）

- **Raw：** 当前及过去 GPS／Lap／心率和历史日常训练。
- **输入：** `activity_id、cutoff_time、elapsed_sec、mapped_distance、current_pace、previous_segment_pace`。
- **Label：** 下一赛段真实 `segment_time_sec／pace_sec_km`，缺测为 NaN。
- **Feature：** 累计／上一段配速、近期斜率、活动进度、历史同类段、心率、临时检查点和数据质量。
- **模型：** 累计配速延续、上一段配速延续、近 3 次历史分段曲线；Ridge 仅作增量候选。
- **超参：** `history_n=3`；Ridge `alpha ∈ {0.1,1,10,100}`；每 Lap／有效检查点更新；无新信息不强制更新。
- **输出：** `plan_version、pred_next_segment_sec、pred_next_pace_sec_km、update_reason、quality_flags`。
- **边界：** 早／中／后段、GPS 异常、心率无效、长停留分别评估；只有后段改善不能称全程最优。
- **结果分析：** `PLANNED`；按活动等权报告 MAE／Bias、覆盖和 S0，窗口不冒充独立活动。
- **生理意义：** 分段变化由地形、策略、疲劳和设备共同影响，不等于体力耗尽。

## FR03｜动态目标点 ETA 与计划余量（共享 F05）

- **Raw：** FR02＋用户临时／预设目标点、距离或终点；目标时刻可选。
- **输入：** `checkpoint_id、checkpoint_origin、plan_version、remaining_distance、target_elapsed_sec、pred_segment_times`。
- **Label：** 用户目标点真实到达时间；没有官方比赛标签也可计算。
- **Feature：** 当前时间／位置、剩余距离、历史衰减、实时配速、目标版本和轨迹质量。
- **模型：** 累计外推、历史剩余比例、逐段前推；`plan_buffer = target_time − ETA`。
- **超参：** 同 FR02；只有目标点明确才计算 ETA，只有目标时刻明确才计算计划余量。
- **输出：** `pred_eta_sec、pred_finish_sec（若设终点）、plan_buffer_min、previous_prediction_sec、update_reason`。
- **边界：** 当前无目标点只关闭对应 ETA；临时设点后追加；修改目标保留旧版本；无官方规则不输出关门余量。
- **结果分析：** `PLANNED`；分别评估预设／临时目标、不同版本和剩余距离区间。
- **生理意义：** 这是活动执行预测，不代表剩余体力或安全保证。

## FR04｜未来心率曲线（共享 F06）

- **Raw：** 带时间戳的历史与实时心率；日级背景可选。
- **输入：** `activity_id、cutoff_time c、timestamped_hr、anchor_hr、anchor_time、current_pace/load`。
- **Label：** `c` 后 1…30 分钟真实心率，缺测不补。
- **Feature：** 3／5／10／15 分钟心率统计、锚点年龄、运动时长、当前负荷、历史曲线、recent5。
- **模型：** persistence、历史曲线、recent5、阻尼趋势；ExtraTrees 仅在滚动前向胜出后保留。
- **超参：** `h=1／1–5／1–30`；ET `trees{48,256}、leaf{6,12,24}、depth{13,None}、features{.8,1}、seed=42`。
- **输出：** `actual_hr_curve、pred_hr_curve、pred_h1、evidence_level、quality_flags`。
- **边界：** 锚点过旧、异常跳点、实时中断、日背景缺失分别处理；h=1 不得被 30 步平均掩盖。
- **结果分析：** `PLANNED`；P001 仅作迁移依据，必须在 P002 重新训练并超过 persistence。
- **生理意义：** 反映内部运动反应，不诊断疾病，也不直接换算完赛时间。

## FR05｜配速疲劳与心率漂移（共享 F07）

- **Raw：** FR02／FR04＋历史同类段；天气、RPE 可选。
- **输入：** 当前与历史配速、速度／心率比、活动进度、停留和环境。
- **Label：** 个人历史配速残差、配速衰减、速度／心率变化；无疾病／伤病 Label。
- **Feature：** 前后半配速、速度／心率比、历史分位、停留和传感器质量。
- **模型：** 个人历史分位规则优先；可选 Ridge 残差解释，不做医学分类。
- **超参：** `alpha ∈ {0.1,1,10,100}`；新特征≤2–3；阈值开发期冻结。
- **输出：** `pace_decay、hr_decoupling、historical_percentile、likely_context、user_boundary`。
- **边界：** 坡度、热天、停留、传感器异常、正常后程衰减分开。
- **结果分析：** `PLANNED`；上下文不足时只描述，不写原因分类。
- **生理意义：** 耐疲劳代理，不是体力耗尽或伤病诊断。

## FR06｜运动后预测—实际复盘（共享 F08）

- **Raw：** FR01–FR05 预测日志、真实活动流和用户目标版本。
- **输入：** `prediction_log＋outcome_log＋plan_version`。
- **Label：** 实际分段／目标点／强度结果。
- **Feature：** 预测残差、目标变化、前后段配速／心率、停留和质量。
- **模型：** 规则复盘，不训练原因分类器；更新下一次历史中位数，旧预测冻结。
- **超参：** 无额外模型参数。
- **输出：** `split_error、goal_completion、likely_context、next_activity_baseline_update、data_quality`。
- **边界：** 无预测日志只做实际描述；目标改变时按各自版本评估，不用最终目标回写全过程。
- **结果分析：** `PLANNED`；分别报告各版本误差和可解释覆盖。
- **生理意义：** 描述运动表现，不推断训练或伤病因果。

## FR07｜恢复心率与准备度（共享 F09／F10）

- **Raw：** `[MISSING_DATA]` 恢复流、安静状态、睡眠、HRV、RPE 和下一次表现。
- **输入：** 结束后时间戳心率、再锻炼、睡眠、近期负荷和主观状态。
- **Label：** 恢复分钟心率；准备度金标准 `[MISSING_LABEL]`。
- **Feature：** 运动末心率、历史恢复、睡眠／RHR、负荷、RPE。
- **模型：** 恢复先用 persistence／历史曲线；准备度无标签时只提示缺失，不输出恢复天数。
- **超参：** 恢复 ET 仅后续候选 `trees=48、leaf{6,12,24}、seed=42`；准备度 Ridge `alpha{0.1,1,10,100}`。
- **输出：** `recovery_curve、readiness_scenario、missing_inputs、evidence_level`。
- **边界：** 再锻炼、提前停止、主客观不一致均单独标记。
- **结果分析：** F09/F10 当前为 `BLOCKED`，不训练、不报性能。
- **生理意义：** 恢复心率只是代理，不等于全身恢复或医学许可。

## FR08｜情景模拟（共享 F11）

- **Raw／输入：** 已冻结模型＋改变后的目标、路线或环境假设。
- **Label：** 假设情景本身无 Label；新活动发生后才可验证。
- **Feature／模型：** 仅调用冻结模型，每次改变必要因素，不另训反事实模型。
- **超参：** 覆盖目标 `{0.8,0.9}` 仅为后续评估目标，不是当前概率承诺。
- **输出：** `scenario_output、delta、assumptions、user_boundary`。
- **边界条件与结果分析：** `PLANNED`；未冻结时不做产品反事实，不把假设当真实因果。
- **生理意义：** 表示模型敏感性，不证明改变单因素必然产生相同生理结果。
