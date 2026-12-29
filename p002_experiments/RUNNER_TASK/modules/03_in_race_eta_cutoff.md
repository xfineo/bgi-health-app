# M03｜运动中配速、ETA 与计划／关门

> 自由跑、规划路线和正式比赛共用 GPS、地图、心率、配速、序列预测、疲劳与复盘能力。只有具体输出所需的数据条件不满足时才关闭该项输出：当前无目标点不算对应 ETA，无目标时刻不算计划余量，无官方规则不算关门余量。运动中临时设点可立即补齐这些条件。

## F04｜下一赛段配速／时间

### 用户问题

“下一公里或下一赛段大概会跑多快？当前掉速是否超出个人历史？”

### Raw

当前及过去 `activity_stream`、Lap 元数据、历史同类赛事；`[PARTIAL]` 检查点／地形；`[MISSING_DATA]` 完整实时流和天气。

### 输入

`activity_id、cutoff_time、lap_id、elapsed_sec、mapped_distance、current_pace、previous_segment_pace、history_n`。

### Label

下一赛段 `actual_segment_time_sec / actual_pace_sec_km`。缺测留空，不用未来插值生成标签。

### Feature

累计配速、上一段配速、近期配速斜率、活动进度、当前心率（可选）、历史同类段、临时／预设检查点、目标强度、地形和补给（有则）。

### 模型与超参

- 累计配速延续、上一段配速延续：无训练参数。
- 近3场历史分段曲线：`history_n=3`，按同 Lap／赛段或相对难度对齐。
- 简单候选：Ridge `alpha ∈ {0.1,1,10,100}`，新特征最多 2–3 个。
- WT＝分段时间／相对难度；WTV＝后续同类地形 WT 变化，仅在定义可计算时使用。
- 更新频率 `[DESIGN]`：每 1 Lap 或检查点；无新有效信息不强行更新。

### 输出

`pred_next_segment_sec、pred_next_pace_sec_km、previous_prediction、update_reason、coverage、quality_flags、evidence_level`。

### 边界探索

早／中／后程、平路／上下坡、正常／异常轨迹、停留／偏航、心率有效／无效分别评估；若只后程改善，不能宣称全赛段最优。

### 生理意义

分段变化反映地形、外部负荷、疲劳与策略共同作用，不能把一次掉速等同于体力耗尽或伤病。

---

## F05｜动态路线终点、检查点 ETA 与计划／关门余量

### 用户问题

“按当前状态何时到路线终点／下一检查点？如果设了计划，时间余量还够吗？正式比赛的官方关门余量够吗？”

### Raw

F04＋目标距离；`[PARTIAL]` 官方检查点和关门规则；`[MISSING_DATA]` 完整剩余地形与补给预测。

### 输入

`checkpoint_id、checkpoint_origin、plan_version、elapsed_sec、remaining_distance、pred_segment_times、target_elapsed_sec、checkpoint_cutoff_sec、aid_stop_sec`。

### Label

真实检查点到达时间、设备口径完赛时间；官方净计时另列，不能混成同一 Label。

### Feature

已完成时间／距离、剩余各段预测、历史衰减、预计进入时刻、地形、天气、补给停留和轨迹质量。

### 模型与超参

\[
\hat T_{finish}=t_{elapsed}+\sum_{j\in remaining}\hat\tau_j+\hat\tau_{aid}
\]

- 平地基线：累计时间／累计距离×目标距离。
- 历史曲线：当前锚点×历史同类赛事剩余时间比例。
- 地形版：逐段前推，下一段进入时刻决定其疲劳阶段。
- 可选路线级 Ridge 校正：`alpha ∈ {0.1,1,10,100}`，只在增量稳定时保留。
- 计划余量＝用户目标时刻−预计到达时刻；官方关门余量＝官方关门时刻−预计到达时刻；两者都没有独立新模型。
- 当前没有目标点／终点时不调用对应 ETA；自由跑中新增临时检查点、距离或终点后立即调用。仅改变强度目标时，只更新配速／心率预测，不虚构空间 ETA。

### 输出

`plan_version、checkpoint_origin、pred_eta_sec、pred_finish_sec、plan_buffer_min、cutoff_buffer_min、previous_prediction_sec、update_reason、scenario_values、track_quality、evidence_level`。

### 边界条件探索

| 情况 | 输出与降级 |
|---|---|
| 自由跑当前无目标点 | 仅不显示对应 ETA，GPS／地图／心率／疲劳等继续 |
| 自由跑临时打点 | 新版本计算下一点 ETA；有目标时刻再加计划余量；旧预测保留 |
| 自设路线无目标时间 | 可给检查点／终点 ETA，不给计划余量 |
| 自设检查点有目标时间 | 给计划余量，不称官方关门余量 |
| 无官方关门规则 | 可给 ETA，不给官方关门余量 |
| 无可靠剩余地形 | 用平地／历史基线并降级 |
| 设备时间异常 | 受影响段 S0，不插值伪造 |
| 长补给／偏航 | 单列停留，不直接解释为疲劳 |
| 早程信息少 | 给宽波动或只给历史参考 |
| 末程接近终点 | 末次误差单独报告，不代替全程 MAE |
| 无实时流 | 标历史回放，不称在线产品验证 |

### 当前状态

- F04：`PLANNED`，本框架不预填性能数值。
- F05：`COVERAGE_ONLY`。Official 当前数值关门 11 场、检查点／CP 6 场、匹配 TCX 13 场；可登记关门余量 9 场、检查点 ETA 5 场。覆盖不是精度结果。[EXP-02](../../EXP-02_raw_official/README.md)

### 生理意义

ETA 是活动执行与路线／赛事物流预测；计划或关门余量不是安全保证，也不直接代表心脏或肌肉剩余能力。
