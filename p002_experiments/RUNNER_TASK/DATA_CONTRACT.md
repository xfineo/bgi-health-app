# RUNNER_TASK｜统一数据契约

## 1. 总规则

1. 一行一个明确主键；原始流与汇总表分开。
2. 每个字段都有 `source_file`、`source_time`、`available_time` 和质量状态。
3. `available_time <= prediction_time` 才能进入该次预测。
4. 本场未来轨迹、未来心率、完赛标签和赛后汇总不得进入赛前／赛中特征。
5. 缺失不是 0；未知不是正常；设备停止记录不是恢复完成。
6. 官方净计时、枪声成绩、设备用时、Lap 累计用时分别命名，不互相覆盖。
7. 所有派生字段保留代码版本和原始行引用。

## 2. 核心实体表

### 2.1 `athlete_profile`｜一行一个用户版本

| 字段组 | 字段 | 状态与用途 |
|---|---|---|
| 主键 | `subject_id、profile_version、valid_from` | `[DESIGN]` 版本化用户档案 |
| 安全筛查 | `cvd_flag、meds_flag、safety_confirmed_at` | `[RAW]` 问卷；异常时限制输出 |
| 人口学 | `birth_date、sex、height_cm、weight_kg` | `[RAW]/[PARTIAL]`；允许未知 |
| 运动背景 | `sports、primary_sports、experience、weekly_freq、weekly_hours` | `[RAW]` 问卷 |
| 静息生理 | `rhr_bpm、rhr_source、rhr_measured_at` | `[PARTIAL]` 当前覆盖有限 |
| 阈值 | `hrmax_est、threshold_hr_est、estimation_method` | `[DERIVED]` 估计值；不得冒充实测 VT₂／HRmax |
| 主观状态 | `illness_flag、injury_flag、RPE、sleep_quality` | `[MISSING_DATA]` 用户主动标记，优先用于降级 |

### 2.2 `activity_ledger`｜一行一个 Activity

| 字段组 | 字段 |
|---|---|
| 主键与来源 | `activity_id、source_file、activity_index、sport、start_utc、timezone` |
| 汇总 | `duration_sec、distance_m、lap_count、avg_pace_sec_km` |
| 心率 | `hr_n、hr_mean、hr_max、hr_invalid_share` |
| 其他 | `cadence_mean、altitude_gain_m、calories`（无则空） |
| 质量 | `multi_activity_flag、lap_metadata_status、time_status、distance_status、review_status` |

当前 TCX 审计可支持部分字段 `[RAW]/[PARTIAL]`。活动时长优先 Lap `TotalTimeSeconds`；Trackpoint 异常不能直接被忽略，必须保留质量说明。

### 2.3 `activity_stream`｜一行一个原始点或固定网格点

| 字段组 | 字段 |
|---|---|
| 主键 | `activity_id、timestamp_utc、sample_seq` |
| 运动 | `distance_m、speed_mps、cadence` |
| 生理 | `hr_bpm` |
| 地形 | `altitude_m、latitude、longitude` |
| 分段 | `lap_id、lap_start_utc、lap_time_sec、lap_distance_m` |
| 质量 | `time_gap_sec、distance_jump_m、hr_valid、imputation_flag` |

**禁止：** 用未来点插值当前预测；把脏时间／距离静默删除后称完整轨迹；把样本序号当真实时间。

### 2.4 `race_labels`｜一行一场赛事

`race_id、event_name、event_type、race_family、race_start_local、distance_certificate_km、net_time_sec、gun_time_sec、source_image、label_status、date_status`。

- 当前有全马 9、半马 1、越野 5 场 `[RAW]`。
- 全马、半马、越野分别建队列；越野官方实际距离只并列保存。
- `label_status != confirmed` 时不进入监督训练。

### 2.5 `session_plan`｜一行一次开跑计划

`session_id、subject_id、session_mode、created_at、updated_at、plan_version、goal_type、goal_mode、target_duration_sec、target_distance_m、target_T_sec、route_id、race_id、plan_status`。

- `session_mode ∈ {free_run, planned_route, race}` 只描述用户意图，不限制 GPS、地图、心率或临时目标。
- `goal_mode ∈ {none, distance, duration, pace, route, checkpoint, intensity}`，可在运动中改变；改变时 `plan_version + 1`，旧版本不可回写。
- 自由跑允许 `route_id、race_id、target_T_sec` 为空；只有当前没有目标点／终点时才不生成对应 ETA。
- 规划路线可有用户自设检查点和目标时间，其时间差叫 `plan_buffer`，不叫官方关门余量。
- 正式比赛必须关联 `race_id`，可叠加官方净成绩和关门规则。

### 2.6 `route_checkpoints`｜一行一个用户／官方检查点

`route_id、checkpoint_id、checkpoint_type、checkpoint_origin、plan_version、created_at、active_from、active_to、distance_km、location、position_source、target_elapsed_sec、target_intensity、cutoff_elapsed_sec、rule_source、rule_status`。

- `checkpoint_type ∈ {user_defined, user_ad_hoc, official_timed, official_cutoff, aid_stop}`。
- `checkpoint_origin ∈ {preplanned, live_user, live_gps_drop, official}`；临时点与预设点同样可触发下一目标预测。
- 用户检查点可来自地图点选、当前 GPS 位置或手动距离；位置／距离不明确时只用于强度分段，不计算地点 ETA。
- `user_defined／user_ad_hoc` 在有目标时刻时计算计划余量；`official_cutoff` 才计算关门余量。
- 自设检查点可以用地图绿色标记展示 `[DESIGN]`，颜色不代表预测置信度。
- 检查点新增、移动、完成和删除均保留 `plan_version、active_from、active_to`；历史预测不随目标修改而被覆盖。

### 2.7 `course_segments`｜一行一个赛道段

`course_id、segment_id、start_distance_m、end_distance_m、geometry_ref、grade_pct、climb_m、descent_m、surface_type、technical_grade、checkpoint_id`。

- 官方 GPX：`[MISSING_DATA]`。
- 官方文字路线和检查点：`[PARTIAL]`，不能伪装成完整几何。
- 坡度／技术等级缺失时，地形特征留空，不走平地校正假精确路线。

### 2.8 `checkpoint_rules`｜一行一个检查点规则

`race_id、checkpoint_id、distance_km、cutoff_elapsed_sec、aid_location、source_url、rule_status`。

- 当前部分赛事有数值关门和检查点 `[PARTIAL]`。
- 无规则时 `cutoff_buffer` 不可计算；不得跨赛事套用。

### 2.9 `daily_context`｜一行一个用户日

`subject_id、date、sleep_duration_min、sleep_end_time、night_rmssd_median、rhr_median、steps_actual、stress_mean、body_temp_mean、availability_time`。

当前多项为空 `[MISSING_DATA]`。只有已结束的睡眠日或日汇总才能使用；当天未结束日表不能进入实时预测。

### 2.10 `segment_environment`｜一行一个赛道段×时间窗

`course_id、segment_id、valid_time、temperature_c、humidity_pct、wind_mps、precipitation、heat_index、source`。

全部预留 `[MISSING_DATA]`。用于环境敏感性和降级，不补造“无风／常温”。

### 2.11 `recovery_stream`｜一行一个恢复点

`activity_id、timestamp_utc、minutes_since_end、hr_bpm、activity_code、quiet_flag、next_exercise_time`。

当前缺系统恢复采集 `[MISSING_DATA]`。必须区分设备记录结束、安静恢复、再次锻炼和用户主观恢复。

### 2.12 `prediction_log`｜一行一个功能×截点×模型版本

`function_id、subject_id、activity_id、race_id、checkpoint_id、plan_version、prediction_time、model_version、feature_version、label_version、prediction_value、scenario_values、update_reason、evidence_level、quality_flags、reason_codes、input_data_status`。

### 2.13 `outcome_log`｜一行一个真实结果

`function_id、activity_id、race_id、checkpoint_id、plan_version（用于对齐预测版本）、outcome_time、outcome_value、outcome_unit、label_status、source`。

用于赛后评估，不能在预测时读取。

### 2.14 `navigation_request`｜一行一个目标导航请求

`request_id、session_id、plan_version、request_type、prediction_time、current_distance_m、elapsed_sec、current_pace_sec_km、current_hr_bpm、target_distance_m、target_finish_elapsed_sec、target_duration_sec、target_pace_range、hr_reference_lo、hr_reference_hi、route_id、checkpoint_id、quality_flags`。

- `request_type` 区分剩余时间、里程点、目标反算、心率约束、可行配速、触限参考和最大可完成距离。
- `hr_reference_hi` 是个体参考上限，不是医学危险阈值。
- 目标可以运动中新增，必须带 `plan_version`；没有目标时不生成对应请求。

### 2.15 `navigation_candidate`｜一行一个候选情景

`request_id、candidate_id、candidate_type、remaining_time_sec、pred_finish_sec、time_to_milestone_sec、required_pace_sec_km、feasible_pace_range、pred_hr_curve、time_to_hr_reference_limit_sec、feasibility_status、objective_value、constraint_violations、evidence_level、reason_codes、user_boundary`。

- `feasibility_status ∈ {feasible, feasible_with_change, no_feasible_solution, insufficient_data}`。
- 候选同时保存配速／时间预测与心率预测；不能只返回一个数字而丢掉依据。
- 预测视野内未触限不等于全程不触限；无可行解不得强行输出“最佳配速”。

## 3. 各功能最小数据依赖

| 功能 | 最低输入 | 可选增强 | 阻塞条件 |
|---|---|---|---|
| F12 日常训练目标与开跑建议 | `session_plan`＋`athlete_profile`＋训练史 | GPS地图、恢复、RPE、天气、临时检查点 | 当前无目标点时不给对应 ETA；运动中新增目标后可追加 |
| F01 赛前历史成绩 | `race_labels` | 历史分段 | 日期／净成绩不明 |
| F02 训练＋心率赛前 | F01＋`activity_ledger` | `daily_context`、环境 | 历史不足或增量未过基线 |
| F03 目标 T | 目标 T＋检查点＋历史分段 | `course_segments`、环境 | 约束无法满足则 S0 |
| F04 下一赛段 | 当前及过去 `activity_stream`＋历史 | 地形、天气、WT／WTV | 当前段不可定位 |
| F05 ETA／关门 | F04＋目标距离 | `checkpoint_rules`、补给 | 无距离则不出 ETA；无规则不出余量 |
| F06 未来心率 | 时间戳心率序列＋锚点 | 日背景、速度、历史曲线 | 无有效锚点或时间网格 |
| F07 疲劳 | 当前配速／心率＋历史同类段 | 地形、天气、主观状态 | 不输出疾病／伤病标签 |
| F08 赛后复盘 | 预测日志＋真实结果 | 分段心率、环境 | 无预测日志则只做描述 |
| F09 恢复心率 | `recovery_stream` | 睡眠、RHR、再锻炼 | 缺恢复流与结束语义 |
| F10 准备度 | 恢复、睡眠、RPE、训练史 | HRV、疾病／伤病标记 | 缺可靠“已恢复”Label |
| F11 情景模拟 | 已冻结模型＋情景输入 | 天气、赛道、目标变化 | 未冻结模型不做产品反事实 |
| F13 目标导航 | 当前GPS／配速／心率＋目标＋F04/F05/F06 | 路线、天气、疲劳、历史表现 | 分输出降级；无目标点不算ETA、无目标时刻不算余量、心率约束不足则S0 |

## 4. APP 数据接口留位

当前 `state.sessions` 是汇总记录，`state.live.hrSamples` 主要是心率值。接入时需要新增而不是覆盖：

```text
state.sessionMode: "free_run|planned_route|race"
state.sessionPlan: {plan_version, goal_type, goal_mode, route_id, target_T_sec, user_checkpoints}
state.trackingCapabilities: {gps, heart_rate, map, altitude}
state.activityStream: [{activity_id, timestamp_utc, hr_bpm, distance_m, ...}]
state.predictions: {
  F01: {...}, F03: {...}, F04: {...}, F05: {...},
  F06: {anchor_time, horizon_min, actual_curve, predicted_curve, quality_flags},
  F08: {...}, F09: {...},
  F13: {request_type, candidates, feasibility_status, selected_candidate, reason_codes}
}
```

`[DESIGN]` 实时流应先持久化，再进行预测；页面不能成为唯一数据存储。
