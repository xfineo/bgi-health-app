# M04｜实时心率与疲劳

## F06｜运动中未来心率曲线（P001 任务 2 迁移）

### 用户问题

“接下来 1／5／30 分钟心率可能怎么走？是否正偏离我的正常反应？”

### Raw

- `[RAW]` P002 历史 TCX 心率与 APP 实时蓝牙心率。
- `[DERIVED]` 分钟网格、最近有效锚点、历史开练／运动中曲线。
- `[PARTIAL]` 日级 RHR、睡眠和训练背景。
- `[MISSING_DATA]` 连续可靠的实时持久化时间戳、部分生理上下文。

### 输入

`activity_id、cutoff_time c、timestamped_hr、elapsed_sec、anchor_hr、anchor_time、current_pace/load、history_curve`。

只能使用 `c` 及以前的信息；预测步 `h=1…30` 分钟，短会话按真实标签截断。

### Label

`y[c+h]` 的真实分钟心率；缺测保留 NaN，不插值、不补零。

### Feature

- 最近 3／5／10／15 分钟心率均值、斜率、变化、覆盖；
- 最近有效心率及锚点年龄；
- 已运动时长、当前配速、距离、累计爬升和步数；
- 历史同项目心率曲线、recent5；
- 日级背景仅在可用时刻合法时加入；
- `plan_*` 或整场回顾统计不得进入实时特征。

### 模型与超参

1. persistence：最近有效心率延续。
2. 历史曲线／recent5／阻尼趋势：先作为强基线。
3. ExtraTrees 候选：`n_estimators ∈ {48,256}`、`min_samples_leaf ∈ {6,12,24}`、`max_depth ∈ {13,None}`、`max_features ∈ {0.8,1.0}`、`random_state=42`。P001 的 256／leaf12／depth13／0.8 仅为先验候选，不在 P002 直接锁定。
4. 不以简单 MLP 为优先路线；只有明确短步长目标和新增证据才评估其他序列模型。

### 输出

`anchor_time、horizon_min、actual_hr_curve、pred_hr_curve、pred_h1、pred_h1_5、evidence_level、quality_flags、reason_codes`。

### 边界条件探索

- h=1 与 30 步平均分开，不能用长视野优势代替下一分钟能力。
- 锚点新鲜／过旧、心率正常／跳点、运动早／中／后段分别报告。
- 有／无日级背景做增量，不伪造睡眠和 RHR。
- 与 persistence 近平或更差时保留简单基线。
- APP 实时流中断时退回历史曲线或 S0，不把样本序号当分钟。

### 当前状态 `PLANNED`

P001 结果只证明其原数据协议下的可行性，不是 P002 模型结果。当前 APP 的橙色虚线仍是历史平均心率，不是本功能输出。

### 生理意义

未来心率是运动强度与个体内部反应参考，不用于独立诊断疾病，也不直接换算完赛时间。

---

## F07｜配速疲劳与心率漂移提示

### 用户问题

“现在的掉速相对我的历史同类赛段是否异常？”

### Raw

F04／F06＋历史同类赛段；`[MISSING_DATA]` 完整天气、技术路面、疾病／伤病和主观 RPE。

### 输入

当前与历史 `pace、speed_hr_ratio、grade、race_progress、aid_stop、weather、RPE`。

### Label

主标签为相对个人历史的配速残差、配速衰减和速度／心率变化；**没有“疾病／伤病”Label，不训练医学分类器。**

### Feature

- 后半程配速−前半程配速；
- 后半程速度／心率÷前半程速度／心率−1；
- 同类地形历史残差和分位数；
- 停留、偏航、天气、补给与数据质量。

### 模型与超参

- 首选个人历史分位规则和残差分析，无固定通用阈值。
- 可选 Ridge 解释残差：`alpha ∈ {0.1,1,10,100}`，最多 2–3 个新特征。
- 阈值只在开发期确定并冻结；不输出“疲劳概率 87%”。

### 输出

`pace_decay_sec_km、hr_decoupling_pct、historical_percentile、likely_context、evidence_level、user_boundary`。

### 边界条件探索

上下坡、热天、长补给、偏航、后程正常衰减、心率传感器异常分别分析。无法排除上下文时只描述差异，不写“体力耗尽”。

### 当前状态 `PLANNED`

APP 的心率超限提醒可以保留，但它不是配速疲劳模型，也不能代替本功能。

### 生理意义

配速衰减和心率漂移是耐疲劳代理；可能同时受地形、温度、补水、策略和设备影响，不作医学判断。
