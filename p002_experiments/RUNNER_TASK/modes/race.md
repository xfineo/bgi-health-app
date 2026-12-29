# RACE｜正式比赛预测模型具体架构

> 正式比赛继承自由跑与规划路线的全部能力，并增加官方净成绩、项目分组、官方检查点和关门规则。官方字段缺失时降级，不影响共享 GPS／心率／疲劳与复盘能力。
>
> 目标成绩、检查点和官方关门约束统一调用 [F13 目标导航](../modules/07_goal_navigation.md)。

## 模型调用顺序

```text
官方赛事标签＋历史训练＋路线／检查点
                  ↓
R01 赛前历史成绩 → R02 训练负荷／心率增量
                  ↓ 用户目标 T
R03 官方／个人目标分段
                  ↓ 实时 GPS／心率／Lap
R04 下一赛段 → R05 完赛／检查点 ETA＋官方关门余量
                  ↓
R06 未来心率 → R07 比赛疲劳／漂移
                  ↓
R08 赛后复盘 → R09 恢复／准备度 → R10 情景与冻结部署
```

## R01｜赛前历史成绩与完赛情景（F01）

- **Raw：** `[RAW]` 证书净成绩、日期、项目、组别距离；本场 TCX 可缺。
- **输入：** `race_id×cutoff_type`；T−7d 主截点，T−28d 敏感性；截点前同项目历史。
- **Label：** `net_time_sec`，辅助 `official_pace_sec_km`。
- **Feature：** 上一场、近 3 场中位数、历史波动、距上场天数、历史场数。
- **模型：** 上一场同类型／近 3 场中位数；残差足够后才评估校准区间。
- **超参：** `history_n≤3、min_history=3`，无训练参数。
- **输出：** `pred_net_sec、pred_pace、reference/conservative/challenge、history_n、evidence_level`。
- **边界：** 冷启动不出精确成绩；T−7d／T−28d 队列不混比；全马／半马／越野分开；单场最终测试不外推。
- **结果分析 `RESULT_LOCKED`：** 中位数开发 MAE **7.373 min**，上一场 **9.433 min**；深圳单场分别为 **19.600／23.650 min**，不是普遍精度。[EXP-01](../../EXP-01_raw_only/README.md)
- **生理意义：** 历史综合耐力与执行表现，不是单独体能或 VO₂max。

## R02｜训练负荷与心率增量（F02）

- **Raw：** R01＋截点前训练 TCX；`[PARTIAL]` RHR／睡眠；`[MISSING_DATA]` 天气、主观状态。
- **输入：** `race_id×cutoff_type`；42 天和 16 周 as-of 活动。
- **Label：** 同 R01，只在同场、同切分比较增量。
- **Feature：** 42 天负荷、16 周训练块、速度／心率、心率漂移、配速衰减和覆盖。
- **模型：** 历史基线→Ridge 训练负荷→心率增量；Huber／ExtraTrees 敏感性。
- **超参：** Ridge `alpha{0.1,1,10,100}`；最多 2 个新增特征；Huber `epsilon=1.35、alpha=.0001、max_iter=1000`；ET `48/depth3/leaf2/seed42`。
- **输出：** `pred_net_sec、delta_vs_baseline、selected_features、coverage、reason_codes`。
- **边界：** 训练／心率覆盖不足、训练突增减量、睡眠缺失、天气未知分别分析；心率无增量则退出。
- **结果分析：** `PLANNED`；须 MAE 和 Median AE 超基线且非单场驱动。
- **生理意义：** 训练是外部负荷，心率是内部反应代理，不等于疾病或 VT₂。

## R03｜目标 T 的官方／个人参考分段（F03）

- **Raw：** 用户目标 T、历史证书分段；`[PARTIAL]` 官方 CP／路线；`[MISSING_DATA]` 完整 GPX／天气。
- **输入：** `race_id、plan_version、target_T_sec、checkpoint_id、segment_distance、grade_pct、cumulative_climb、historical_segment_time`。
- **Label：** 历史 `segment_time_sec` 用于分配形状；给定 T 不是实际完赛 Label。
- **Feature：** 正负坡度、赛段中点、累计爬升、目标 T、个人历史比例、赛道质量。
- **模型：** 均匀分配、历史模板；加权 Huber＋ridge 条件分配。
- **超参：** Huber `delta=.005`、ridge `alpha=.1`；`τ_j>0、Στ_j=T、检查点单调`。
- **输出：** `target_checkpoint_times、target_pace、reference_only=True、quality_flags`。
- **边界：** 目标保守／挑战、地形未知、无历史、约束失败、天气补给未知分别处理。
- **结果分析 `REFERENCE_ONLY`：** 深圳使用冻结 **16345 s**，不使用实际 **17521 s**；不称最优配速或目标可实现。[EXP-02](../../EXP-02_raw_official/README.md)
- **生理意义：** 历史执行形状，不证明分配能改变运动能力。

## R04｜下一比赛赛段配速／时间（F04）

- **Raw：** 当前及过去 GPS／Lap／心率、历史同类比赛；地形／天气可选。
- **输入：** `activity_id、race_id、cutoff_time、lap_id、elapsed_sec、mapped_distance、current_pace`。
- **Label：** 下一赛段真实 `segment_time_sec／pace_sec_km`。
- **Feature：** 累计／上一段配速、近期斜率、比赛进度、历史同类段、心率、地形和补给。
- **模型：** 累计配速、上一段配速、近 3 场历史曲线；Ridge 增量；WT／WTV 可选。
- **超参：** `history_n=3`；Ridge `alpha{0.1,1,10,100}`；新特征≤2–3；每 Lap／CP 更新。
- **输出：** `plan_version、pred_next_segment_sec、pred_next_pace、update_reason、quality_flags`。
- **边界：** 早／中／后程、坡度、轨迹异常、停留偏航、心率异常分别评估。
- **结果分析：** `PLANNED`；按赛事等权，分阶段比较，窗口不独立。
- **生理意义：** 地形、疲劳与策略共同作用，一次掉速不等于体力耗尽。

## R05｜完赛／检查点 ETA 与官方关门余量（F05）

- **Raw：** R04＋目标距离；`[PARTIAL]` 官方 CP／关门；`[MISSING_DATA]` 剩余地形／补给。
- **输入：** `checkpoint_id、plan_version、elapsed_sec、remaining_distance、pred_segment_times、checkpoint_cutoff_sec、aid_stop_sec`。
- **Label：** 真实 CP 到达、设备口径完赛；官方净计时另列。
- **Feature：** 已赛段表现、剩余段、历史衰减、进入时刻、地形天气补给、轨迹质量。
- **模型：** 累计外推、历史剩余比例、逐段前推；可选路线级 Ridge；`cutoff_buffer = cutoff − ETA`。
- **超参：** Ridge `alpha{0.1,1,10,100}`；无新有效信息不强更新；无官方规则不算余量。
- **输出：** `pred_eta_sec、pred_finish_sec、plan_buffer_min、cutoff_buffer_min、update_reason、evidence_level`。
- **边界：** 无关门规则、地形未知、设备异常、早程／末程、长停留、无实时流分别降级。
- **结果分析 `COVERAGE_ONLY`：** 数值关门 11 场、CP 6 场、TCX 13 场、可登记余量 9 场、CP ETA 5 场；覆盖不是精度结果。[EXP-02](../../EXP-02_raw_official/README.md)
- **生理意义：** 赛事执行与物流预测，不是安全保证或剩余生理能力。

## R06｜比赛中未来心率曲线（F06）

- **Raw：** 带时间戳的历史与实时心率；日级背景可选。
- **输入：** `activity_id、cutoff_time c、timestamped_hr、anchor_hr、anchor_time、race_progress、current_load`。
- **Label：** `c` 后 1…30 分钟真实心率，缺测不补。
- **Feature：** 3／5／10／15 分钟心率统计、锚点年龄、比赛进度／负荷、历史曲线、recent5。
- **模型：** persistence、历史曲线、recent5、阻尼趋势；ExtraTrees 仅在前向胜出后保留。
- **超参：** `h=1／1–5／1–30`；ET `trees{48,256}、leaf{6,12,24}、depth{13,None}、features{.8,1}、seed=42`。
- **输出：** `actual_hr_curve、pred_hr_curve、pred_h1、quality_flags、evidence_level`。
- **边界：** 锚点新旧、心率异常、比赛阶段、日背景缺失、实时中断分别报告。
- **结果分析：** `PLANNED`；P001 结果只作迁移依据，必须重新训练并超过 persistence。
- **生理意义：** 比赛强度与内部反应参考，不诊断疾病，不直接换算完赛时间。

## R07｜比赛疲劳与心率漂移（F07）

- **Raw：** R04／R06＋历史同类赛段；天气、RPE 可选。
- **输入：** 当前与历史配速、速度／心率比、地形、比赛进度、停留和环境。
- **Label：** 个人历史配速残差、配速衰减和速度／心率变化；无疾病 Label。
- **Feature：** 前后半配速、速度／心率比、同类地形分位、停留、天气和数据质量。
- **模型：** 个人历史分位规则；可选 Ridge 残差解释，不做医学分类。
- **超参：** `alpha{0.1,1,10,100}`；新特征≤2–3；阈值开发期冻结。
- **输出：** `pace_decay、hr_decoupling、historical_percentile、likely_context、user_boundary`。
- **边界：** 坡度、热天、补给、偏航、正常后程衰减和心率异常分别分析。
- **结果分析：** `PLANNED`；上下文不足时只描述，不写原因分类。
- **生理意义：** 耐疲劳代理，不等于体力耗尽或伤病。

## R08｜赛后预测—实际复盘（F08）

- **Raw：** R01–R07 预测日志、官方净成绩、分段轨迹、心率和上下文。
- **输入：** `prediction_log＋outcome_log＋plan_version`。
- **Label：** 真实分段误差、净成绩误差、配速衰减和心率漂移。
- **Feature：** 预测残差、地形、前后半配速／心率、补给停留、历史同类表现和质量。
- **模型：** 规则复盘，不训练原因分类器；更新下一场历史，旧预测与最终测试冻结。
- **超参：** 无额外模型参数。
- **输出：** `split_error、finish_error、likely_context、next_race_baseline_update、data_quality`。
- **边界：** 无预测日志只做描述；缺少心率／地形／天气时限制解释；新比赛不回改旧输入。
- **结果分析：** `PLANNED`（已有部分描述性误差）；完整分段复盘未运行。
- **生理意义：** 运动表现证据，不将相关性写成训练、疾病或伤病因果。

## R09｜赛后恢复与准备度（F09／F10）

- **Raw：** `[MISSING_DATA]` 恢复流、安静状态、睡眠、HRV、RPE 和下一次表现。
- **输入：** 结束后心率、再锻炼、睡眠、近期比赛负荷和主观状态。
- **Label：** 恢复分钟心率；准备度金标准 `[MISSING_LABEL]`。
- **Feature：** 运动末心率、历史恢复、睡眠／RHR、比赛负荷和 RPE。
- **模型：** 恢复先用 persistence／历史曲线；准备度无标签时只提示缺失，不输出恢复天数。
- **超参：** 恢复 ET 候选 `trees=48、leaf{6,12,24}、seed=42`；准备度 Ridge `alpha{0.1,1,10,100}`。
- **输出：** `recovery_curve、readiness_scenario、missing_inputs、evidence_level`。
- **边界：** 再锻炼、提前停止、主客观不一致分别标记。
- **结果分析：** F09/F10 当前为 `BLOCKED`，不训练、不报性能。
- **生理意义：** 恢复心率只是代理，不等于全身恢复或医学许可。

## R10｜比赛情景模拟与冻结部署（F11）

- **Raw／输入：** 已冻结模型＋目标、赛道、天气或补给假设。
- **Label：** 假设情景无 Label；新比赛发生后才转前向验证。
- **Feature／模型：** 调用冻结模型，每次改变必要因素，不另训反事实模型。
- **超参：** 覆盖目标 `{0.8,0.9}` 仅为评估目标，不是概率承诺；特征、模型、阈值和切分均版本化。
- **输出：** `scenario_output、delta、sensitivity_rank、assumptions、model_version、user_boundary`。
- **边界条件与结果分析：** `PLANNED`；未冻结时不产品化；假设情景不写成现实因果。
- **生理意义：** 表示模型对赛道与执行假设的敏感性，不证明生理因果。
