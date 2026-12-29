# Raw 数据收集与字段说明｜使用指南

> 配套工作簿：[RAW_COLLECTION_FORM.xlsx](../templates/RAW_COLLECTION_FORM.xlsx)。本指南与该工作簿的 `field_dictionary` 工作表由同一份字段定义生成。

## 1. 我们现在有，还是缺？

不是从零开始。历史 TCX／FIT 和可派生的 42 天／16 周训练序列已经存在，**不用重复提供**。当前真正缺失的是官方 GPX／完整路线和结束后至少 30 分钟恢复心率；比赛分段、官方检查点／关门、实时持久化 GPS／HR、日级背景与独立验证仍为部分覆盖。

- **已有**：393 个活动、15 场赛事，13／15 场有匹配 TCX；可由历史活动派生训练负荷。
- **部分**：F01 可用的净成绩与部分官方记录、数值关门 11 场、CP 6 场、历史 TCX 与 APP 蓝牙心率、部分 RHR／睡眠背景。
- **缺失**：官方 GPX／完整路线、可信恢复流与结束语义。

工作簿用于**补缺口、新增活动和新增赛事**，已有历史数据无需重复收集。

## 2. 使用方式

1. 先填 `manifest`，确定 `subject_id／activity_id／race_id／session_id` 与原始文件的对应关系。
2. 再按工作表补原始 TCX／FIT／GPX、证书、连续流、日级背景与授权。
3. 每张表都保留一行 `EXAMPLE`，它只演示格式，**全部为虚构值**；正式导出前删除或过滤 `EXAMPLE`。
4. `INPUT` 行为数据录入区。浅橙色为必填或条件必填，浅绿色为公式列，白色为可选或条件字段。
5. 原始文件与表格一起提供，不要只给处理后的平均值或截图。

## 3. 通用格式与底线

- 日期时间：ISO 8601，保留原始时区，例如 `2026-12-06T08:00:00+08:00`。
- 时长：秒；距离：按字段名使用米或公里；速度：米／秒；配速：秒／公里；心率：bpm；海拔／爬升：米。
- 缺失：留空，不补零、不填“正常”、不伪造标签；异常保留质量标记。
- `available_time <= prediction_time` 才能进入该次预测；不使用未来轨迹、未来心率或赛后汇总构造当时特征。
- 官方净成绩、枪声成绩、设备用时和 Lap 累计用时分别保存，不互相覆盖。
- 自设检查点的 `plan_buffer` 与官方关门的 `cutoff_buffer` 不混用。
- 健康数据去标识，功能使用与模型训练授权分开，传输和存储走受控渠道。

## 4. 与当前代码直接兼容的最小字段

### `race_labels.csv`

```text
race_id,event_type,date,net_time_sec,distance_km
```

### `activity_laps.csv`

```text
activity_id,event_type,date,lap_index,lap_time_sec,lap_distance_km,avg_hr
```

工作簿在这两组最小字段之后增加研究字段。`lap_index` 必须从 1 连续递增；`date` 使用 ISO 8601；时长为秒、距离为公里、平均心率为 bpm。

## 5. 工作表与逐字段字典

“必填”是该表最小接入条件；“条件／可选”表示按功能或场景补充，缺失时请留空并说明原因。

### `manifest`｜部分

每个原始文件／活动／赛事／会话一行，负责关联、来源、版本和授权。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `record_id` | 记录 ID | 文本 | 必填 | 按格式填写 | 每条文件记录唯一；建议 source 缩写＋序号 |
| `subject_id` | 用户 ID | 文本 | 必填 | 按格式填写 | 去标识用户主键，不写姓名 |
| `session_id` | 开跑会话 ID | 文本 | 条件／可选 | 按格式填写 | 一次开跑计划／会话 |
| `activity_id` | 活动 ID | 文本 | 条件／可选 | 按格式填写 | 与 TCX／FIT／流数据一致 |
| `race_id` | 赛事 ID | 文本 | 条件／可选 | 按格式填写 | 与证书、官方路线和赛事 TCX 一致 |
| `session_mode` | 跑法 | free_run／planned_route／race | 条件／可选 | free_run, planned_route, race | 自由跑／规划路线／正式比赛 |
| `collection_priority` | 收集优先级 | P0／P1／P2／P3／P4 | 条件／可选 | P0, P1, P2, P3, P4 | 按项目优先级表 |
| `source_file` | 原始文件名 | 文件名或相对路径 | 必填 | 按格式填写 | 保留原始文件，不覆盖 |
| `file_type` | 文件类型 | TCX／FIT／GPX／CSV／JSON／PNG／PDF／URL | 必填 | TCX, FIT, GPX, CSV, JSON, PNG, PDF, URL | 原始格式 |
| `source_url` | 来源 URL | https://… | 条件／可选 | 按格式填写 | 官方网页地址；无则空 |
| `source_title` | 来源标题 | 文本 | 条件／可选 | 按格式填写 | 官方页面／证书标题 |
| `source_accessed_at` | 获取时间 | ISO 8601 带时区 | 条件／可选 | 按格式填写 | 例如 2026-12-28T10:00:00+08:00 |
| `file_sha256` | 文件 SHA-256 | 64 位十六进制 | 条件／可选 | 按格式填写 | 用于文件完整性校验 |
| `data_version` | 数据版本 | 文本 | 条件／可选 | 按格式填写 | 来源或清洗版本 |
| `available_time` | 可用时间 | ISO 8601 带时区 | 必填 | 按格式填写 | 只有 available_time <= prediction_time 才能入模 |
| `sport` | 运动类型 | Running／Biking／Other | 条件／可选 | 按格式填写 | 保持设备原值并补充映射 |
| `start_time_utc` | 开始时间 | ISO 8601 UTC | 条件／可选 | 按格式填写 | 例如 2026-12-28T01:00:00Z |
| `timezone` | 原始时区 | IANA 时区或 UTC 偏移 | 必填 | 按格式填写 | 例如 Asia/Hong_Kong 或 +08:00 |
| `duration_sec` | 时长 | 秒，整数 | 条件／可选 | 按格式填写 | 不用 hh:mm:ss 字符串 |
| `distance_m` | 距离 | 米，数值 | 条件／可选 | 按格式填写 | 不使用公里字符串 |
| `official_distance_km` | 官方距离 | 公里，数值 | 条件／可选 | 按格式填写 | 证书／官方标称距离 |
| `net_time_sec` | 净成绩 | 秒，整数 | 条件／可选 | 按格式填写 | 官方净计时，不与设备用时混写 |
| `gun_time_sec` | 枪声成绩 | 秒，整数 | 条件／可选 | 按格式填写 | 无则留空 |
| `plan_version` | 目标版本 | 正整数 | 条件／可选 | 按格式填写 | 每次改目标递增，不回写旧版本 |
| `has_gps` | 有 GPS | true／false | 条件／可选 | true, false | 是否存在轨迹 |
| `has_hr` | 有心率 | true／false | 条件／可选 | true, false | 是否存在心率序列 |
| `has_altitude` | 有海拔 | true／false | 条件／可选 | true, false | 是否存在海拔 |
| `has_laps` | 有 Lap | true／false | 条件／可选 | true, false | 是否存在分段 |
| `sample_rate_hz` | 采样率 | Hz，数值 | 条件／可选 | 按格式填写 | 设备采样频率 |
| `device_id` | 设备 ID | 文本 | 条件／可选 | 按格式填写 | 去标识设备编号 |
| `device_firmware` | 设备固件 | 文本 | 条件／可选 | 按格式填写 | 便于跨设备质量分析 |
| `consent_functional` | 功能使用授权 | true／false | 必填 | true, false | 是否允许产品功能使用 |
| `consent_model_training` | 训练授权 | true／false | 必填 | true, false | 是否允许模型训练／评估 |
| `privacy_level` | 隐私级别 | private／restricted／research_only／shareable | 必填 | private, restricted, research_only, shareable | 按项目治理规则 |
| `label_status` | 标签状态 | confirmed／unconfirmed／rejected | 条件／可选 | confirmed, unconfirmed, rejected | 仅 confirmed 进入监督训练 |
| `quality_status` | 质量状态 | pass／warn／fail／unreviewed | 必填 | pass, warn, fail, unreviewed | 异常保留并说明 |
| `match_confidence` | 匹配置信度 | high／medium／low／unconfirmed | 条件／可选 | high, medium, low, unconfirmed | 赛事—TCX 匹配确认 |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

### `athlete_profile`｜部分

一行一个用户档案版本；人口学和安全信息必须由用户确认。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `subject_id` | 用户 ID | 文本 | 必填 | 按格式填写 | 去标识用户主键，不写姓名 |
| `profile_version` | 档案版本 | 正整数 | 必填 | 按格式填写 | 每次档案变更递增 |
| `valid_from` | 生效时间 | ISO 8601 带时区 | 必填 | 按格式填写 | 该档案版本何时生效 |
| `birth_date` | 出生日期 | YYYY-MM-DD | 条件／可选 | 按格式填写 | 允许留空；不要用演示年龄替代 |
| `sex` | 性别 | female／male／other／unknown | 条件／可选 | female, male, other, unknown | 允许 unknown |
| `height_cm` | 身高 | 厘米，数值 | 条件／可选 | 按格式填写 | 允许留空 |
| `weight_kg` | 体重 | 公斤，数值 | 条件／可选 | 按格式填写 | 允许留空 |
| `sports` | 运动项目 | 文本／分号分隔 | 条件／可选 | 按格式填写 | 例如 running;trail;cycling |
| `primary_sports` | 主要运动 | 文本／分号分隔 | 条件／可选 | 按格式填写 | 主运动项目 |
| `experience` | 运动经验 | 文本或年限 | 条件／可选 | 按格式填写 | 例如 3 years；不使用固定类别猜测 |
| `weekly_freq` | 每周频率 | 次／周，数值 | 条件／可选 | 按格式填写 | 训练频率 |
| `weekly_hours` | 每周时长 | 小时，数值 | 条件／可选 | 按格式填写 | 训练小时数 |
| `rhr_bpm` | 静息心率 | bpm，整数 | 条件／可选 | 按格式填写 | 需配测量时间与来源 |
| `rhr_source` | 静息心率来源 | device／manual／clinical／unknown | 条件／可选 | device, manual, clinical, unknown | 设备／手动／医疗／未知 |
| `rhr_measured_at` | 静息测量时间 | ISO 8601 带时区 | 条件／可选 | 按格式填写 | 没有测量时间则不可按实时特征使用 |
| `cvd_flag` | 心血管风险标记 | true／false／unknown | 条件／可选 | true, false, unknown | 问卷安全筛查；不由模型猜测 |
| `meds_flag` | 相关用药标记 | true／false／unknown | 条件／可选 | true, false, unknown | 用户主动提供 |
| `safety_confirmed_at` | 安全确认时间 | ISO 8601 带时区 | 条件／可选 | 按格式填写 | 安全筛查完成时刻 |
| `illness_flag` | 疾病标记 | true／false／unknown | 条件／可选 | true, false, unknown | 仅用户主动标记 |
| `injury_flag` | 伤病标记 | true／false／unknown | 条件／可选 | true, false, unknown | 仅用户主动标记 |
| `RPE` | 主观用力程度 | 0–10 | 条件／可选 | 按格式填写 | 主观评分，不转换为医学结论 |
| `sleep_quality` | 睡眠质量 | 文本或项目约定等级 | 条件／可选 | 按格式填写 | 保持原始量表并注明版本 |
| `timezone` | 原始时区 | IANA 时区或 UTC 偏移 | 必填 | 按格式填写 | 例如 Asia/Hong_Kong 或 +08:00 |
| `consent_functional` | 功能使用授权 | true／false | 必填 | true, false | 是否允许产品功能使用 |
| `consent_model_training` | 训练授权 | true／false | 必填 | true, false | 是否允许模型训练／评估 |
| `privacy_level` | 隐私级别 | private／restricted／research_only／shareable | 必填 | private, restricted, research_only, shareable | 按项目治理规则 |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

### `race_labels`｜部分

一行一场正式比赛；前六列保持代码最小接口，官方净成绩与真实分段分开保存。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `race_id` | 赛事 ID | 文本 | 必填 | 按格式填写 | 与证书、官方路线和赛事 TCX 一致 |
| `event_type` | 项目类型 | road_full_marathon／road_half_marathon／trail／other | 必填 | 按格式填写 | 不同项目分开建队列 |
| `date` | 日期／时间 | ISO 8601 带时区 | 必填 | 按格式填写 | 代码适配器要求 ISO 8601 |
| `net_time_sec` | 净成绩 | 秒，整数 | 必填 | 按格式填写 | 官方净计时，不与设备用时混写 |
| `distance_km` | 距离 | 公里，数值 | 必填 | 按格式填写 | 代码适配器使用 |
| `official_pace_sec_km` | 官方配速 | 秒／公里，公式 | 条件／可选 | 按格式填写 | net_time_sec ÷ distance_km |
| `event_name` | 赛事名称 | 文本 | 条件／可选 | 按格式填写 | 官方名称 |
| `race_family` | 赛事族 | road／trail／other | 条件／可选 | road, trail, other | 公路／越野等 |
| `race_start_local` | 当地开赛时间 | ISO 8601 带时区 | 条件／可选 | 按格式填写 | 必须同时保留 timezone |
| `timezone` | 原始时区 | IANA 时区或 UTC 偏移 | 条件／可选 | 按格式填写 | 例如 Asia/Hong_Kong 或 +08:00 |
| `distance_certificate_km` | 证书距离 | 公里，数值 | 条件／可选 | 按格式填写 | 与 distance_km 同义时保留一致 |
| `gun_time_sec` | 枪声成绩 | 秒，整数 | 条件／可选 | 按格式填写 | 无则留空 |
| `source_image` | 证书图片 | 文件名或相对路径 | 条件／可选 | 按格式填写 | 原始图片／PDF |
| `source_url` | 来源 URL | https://… | 条件／可选 | 按格式填写 | 官方网页地址；无则空 |
| `label_status` | 标签状态 | confirmed／unconfirmed／rejected | 必填 | confirmed, unconfirmed, rejected | 仅 confirmed 进入监督训练 |
| `date_status` | 日期状态 | confirmed／unconfirmed／rejected | 条件／可选 | confirmed, unconfirmed, rejected | 日期是否确认 |
| `match_activity_id` | 匹配活动 ID | 文本 | 条件／可选 | 按格式填写 | 与该赛事对应的 TCX 活动 |
| `match_confidence` | 匹配置信度 | high／medium／low／unconfirmed | 条件／可选 | high, medium, low, unconfirmed | 赛事—TCX 匹配确认 |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

### `activity_laps`｜已有历史／部分实时

一行一个活动 Lap；前七列保持代码最小接口，lap_index 必须从 1 连续递增。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `activity_id` | 活动 ID | 文本 | 必填 | 按格式填写 | 与 TCX／FIT／流数据一致 |
| `event_type` | 项目类型 | road_full_marathon／road_half_marathon／trail／other | 必填 | 按格式填写 | 不同项目分开建队列 |
| `date` | 日期／时间 | ISO 8601 带时区 | 必填 | 按格式填写 | 代码适配器要求 ISO 8601 |
| `lap_index` | Lap 序号 | 从 1 连续递增 | 必填 | 按格式填写 | 代码适配器强制检查 |
| `lap_time_sec` | Lap 时长 | 秒，数值 | 必填 | 按格式填写 | 不使用整场平均替代 |
| `lap_distance_km` | Lap 距离 | 公里，数值 | 必填 | 按格式填写 | 代码适配器使用 |
| `avg_hr` | 平均心率 | bpm，数值 | 条件／可选 | 按格式填写 | 缺失留空，不补零 |
| `lap_distance_m` | Lap 距离 | 米，公式 | 条件／可选 | 按格式填写 | lap_distance_km × 1000 |
| `avg_pace_sec_km` | 平均配速 | 秒／公里，公式 | 条件／可选 | 按格式填写 | lap_time_sec ÷ lap_distance_km |
| `lap_id` | Lap ID | 文本 | 条件／可选 | 按格式填写 | 与原始 Lap 对应 |
| `lap_start_utc` | Lap 开始 | ISO 8601 UTC | 条件／可选 | 按格式填写 | 分段开始时刻 |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

### `activity_stream`｜部分

一行一个原始 Trackpoint／固定网格点；时间戳、GPS、心率与质量标记不得只用平均值替代。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `activity_id` | 活动 ID | 文本 | 必填 | 按格式填写 | 与 TCX／FIT／流数据一致 |
| `timestamp_utc` | 时间戳 | ISO 8601 UTC | 必填 | 按格式填写 | 原始点时刻；样本序号不能代替时间 |
| `sample_seq` | 样本序号 | 正整数 | 必填 | 按格式填写 | 同一 activity 内顺序 |
| `latitude` | 纬度 | 十进制度数 | 条件／可选 | 按格式填写 | WGS84；非法值留空并标记 |
| `longitude` | 经度 | 十进制度数 | 条件／可选 | 按格式填写 | WGS84；非法值留空并标记 |
| `distance_m` | 距离 | 米，数值 | 必填 | 按格式填写 | 不使用公里字符串 |
| `speed_mps` | 速度 | 米／秒，数值 | 条件／可选 | 按格式填写 | 不使用 mph |
| `hr_bpm` | 心率 | bpm，整数 | 条件／可选 | 按格式填写 | 无效／断连留空并标质量 |
| `altitude_m` | 海拔 | 米，数值 | 条件／可选 | 按格式填写 | 无则留空 |
| `cadence` | 步频 | 步／分钟，数值 | 条件／可选 | 按格式填写 | 保持设备定义 |
| `lap_id` | Lap ID | 文本 | 条件／可选 | 按格式填写 | 与原始 Lap 对应 |
| `device_id` | 设备 ID | 文本 | 条件／可选 | 按格式填写 | 去标识设备编号 |
| `time_gap_sec` | 时间间隔异常 | 秒，非负数 | 条件／可选 | 按格式填写 | 与上一有效点时间差 |
| `distance_jump_m` | 距离跳变 | 米，数值 | 条件／可选 | 按格式填写 | 异常距离增量 |
| `hr_valid` | 心率有效 | true／false | 必填 | true, false | 无效心率单独标记 |
| `imputation_flag` | 插值标记 | true／false | 必填 | true, false | 禁止用未来点插值当前预测 |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

### `session_plan`｜部分

一行一次开跑计划版本；自由跑、路线跑和比赛都使用，目标变化必须递增 plan_version。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `session_id` | 开跑会话 ID | 文本 | 必填 | 按格式填写 | 一次开跑计划／会话 |
| `subject_id` | 用户 ID | 文本 | 必填 | 按格式填写 | 去标识用户主键，不写姓名 |
| `session_mode` | 跑法 | free_run／planned_route／race | 必填 | free_run, planned_route, race | 自由跑／规划路线／正式比赛 |
| `created_at` | 创建时间 | ISO 8601 带时区 | 必填 | 按格式填写 | 目标／检查点创建时刻 |
| `updated_at` | 修改时间 | ISO 8601 带时区 | 必填 | 按格式填写 | 目标最后修改时刻 |
| `plan_version` | 目标版本 | 正整数 | 必填 | 按格式填写 | 每次改目标递增，不回写旧版本 |
| `goal_type` | 目标类型 | distance／duration／pace／route／checkpoint／intensity／none | 必填 | none, distance, duration, pace, route, checkpoint, intensity | 用户目标类别 |
| `goal_mode` | 目标模式 | none／distance／duration／pace／route／checkpoint／intensity | 必填 | none, distance, duration, pace, route, checkpoint, intensity | 可在运动中改变并递增版本 |
| `target_duration_sec` | 目标时长 | 秒，数值 | 条件／可选 | 按格式填写 | 无则留空 |
| `target_distance_m` | 目标距离 | 米，数值 | 条件／可选 | 按格式填写 | 全马 42195；其他按实际目标 |
| `target_T_sec` | 目标总时间 | 秒，数值 | 条件／可选 | 按格式填写 | F03 使用；不是实际完赛 Label |
| `target_finish_elapsed_sec` | 目标完成用时 | 秒，数值 | 条件／可选 | 按格式填写 | 用于 plan_buffer |
| `target_pace_sec_km` | 目标配速 | 秒／公里，公式 | 条件／可选 | 按格式填写 | target_T_sec ÷ (target_distance_m ÷ 1000) |
| `route_id` | 路线 ID | 文本 | 条件／可选 | 按格式填写 | 无预设路线可留空 |
| `race_id` | 赛事 ID | 文本 | 条件／可选 | 按格式填写 | 与证书、官方路线和赛事 TCX 一致 |
| `plan_status` | 计划状态 | draft／active／completed／abandoned | 必填 | draft, active, completed, abandoned | 当前计划状态 |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

### `route_checkpoints`｜部分

一行一个用户或官方检查点；临时地图点和官方关门点必须使用不同语义。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `route_id` | 路线 ID | 文本 | 必填 | 按格式填写 | 无预设路线可留空 |
| `checkpoint_id` | 检查点 ID | 文本 | 必填 | 按格式填写 | 同一计划版本内唯一 |
| `checkpoint_type` | 检查点类型 | user_defined／user_ad_hoc／official_timed／official_cutoff／aid_stop | 必填 | user_defined, user_ad_hoc, official_timed, official_cutoff, aid_stop | 临时／官方／补给点 |
| `checkpoint_origin` | 检查点来源 | preplanned／live_user／live_gps_drop／official | 必填 | preplanned, live_user, live_gps_drop, official | 预设／临时地图点／官方 |
| `plan_version` | 目标版本 | 正整数 | 必填 | 按格式填写 | 每次改目标递增，不回写旧版本 |
| `created_at` | 创建时间 | ISO 8601 带时区 | 必填 | 按格式填写 | 目标／检查点创建时刻 |
| `active_from` | 生效时间 | ISO 8601 带时区 | 必填 | 按格式填写 | 该检查点版本生效时刻 |
| `active_to` | 失效时间 | ISO 8601 带时区 | 条件／可选 | 按格式填写 | 未完成可留空 |
| `distance_km` | 距离 | 公里，数值 | 条件／可选 | 按格式填写 | 代码适配器使用 |
| `latitude` | 纬度 | 十进制度数 | 条件／可选 | 按格式填写 | WGS84；非法值留空并标记 |
| `longitude` | 经度 | 十进制度数 | 条件／可选 | 按格式填写 | WGS84；非法值留空并标记 |
| `position_source` | 位置来源 | official／map_click／current_gps／manual_distance／unknown | 必填 | official, map_click, current_gps, manual_distance, unknown | 位置不明确时仅用于强度分段 |
| `target_elapsed_sec` | 目标到点用时 | 秒，数值 | 条件／可选 | 按格式填写 | 用于用户计划余量 |
| `target_intensity` | 目标强度 | 文本或项目区间 | 条件／可选 | 按格式填写 | 如 easy／HR 区间；不要伪装医学阈值 |
| `cutoff_elapsed_sec` | 官方关门用时 | 秒，数值 | 条件／可选 | 按格式填写 | 仅官方规则用于 cutoff_buffer |
| `rule_source` | 规则来源 | URL／文件名 | 条件／可选 | 按格式填写 | 官方规则出处 |
| `rule_status` | 规则状态 | confirmed／unconfirmed／rejected | 必填 | confirmed, unconfirmed, rejected | 未确认不得冒充官方 |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

### `course_rules`｜GPX 缺失／规则部分

合并赛道段和检查点规则；record_kind 区分，完整几何只能来自官方 GPX 等可靠来源。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `record_kind` | 记录类型 | course_segment／checkpoint_rule | 必填 | course_segment, checkpoint_rule | 赛道段／检查点规则 |
| `course_id` | 赛道 ID | 文本 | 必填 | 按格式填写 | 通常与 race_id 对应 |
| `segment_id` | 赛道段 ID | 文本 | 条件／可选 | 按格式填写 | 路线分段唯一 |
| `race_id` | 赛事 ID | 文本 | 必填 | 按格式填写 | 与证书、官方路线和赛事 TCX 一致 |
| `checkpoint_id` | 检查点 ID | 文本 | 条件／可选 | 按格式填写 | 同一计划版本内唯一 |
| `start_distance_m` | 段起点距离 | 米，数值 | 条件／可选 | 按格式填写 | 赛道段起点 |
| `end_distance_m` | 段终点距离 | 米，数值 | 条件／可选 | 按格式填写 | 赛道段终点 |
| `segment_distance_m` | 段长度 | 米，公式 | 条件／可选 | 按格式填写 | end_distance_m − start_distance_m |
| `distance_km` | 距离 | 公里，数值 | 条件／可选 | 按格式填写 | 代码适配器使用 |
| `geometry_ref` | 几何引用 | GPX 路径＋片段 ID | 条件／可选 | 按格式填写 | 无完整 GPX 不得伪造 |
| `grade_pct` | 坡度 | 百分比，数值 | 条件／可选 | 按格式填写 | 有可靠来源时填写 |
| `climb_m` | 爬升 | 米，数值 | 条件／可选 | 按格式填写 | 该段累计爬升 |
| `descent_m` | 下降 | 米，数值 | 条件／可选 | 按格式填写 | 该段累计下降 |
| `surface_type` | 路面 | road／trail／track／treadmill／unknown | 条件／可选 | road, trail, track, treadmill, unknown | 路跑／越野等 |
| `technical_grade` | 技术等级 | 文本 | 条件／可选 | 按格式填写 | 官方技术路面等级；无则空 |
| `cutoff_elapsed_sec` | 官方关门用时 | 秒，数值 | 条件／可选 | 按格式填写 | 仅官方规则用于 cutoff_buffer |
| `aid_location` | 补给位置 | 文本／公里点 | 条件／可选 | 按格式填写 | 补给站位置 |
| `rule_source` | 规则来源 | URL／文件名 | 条件／可选 | 按格式填写 | 官方规则出处 |
| `rule_status` | 规则状态 | confirmed／unconfirmed／rejected | 必填 | confirmed, unconfirmed, rejected | 未确认不得冒充官方 |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

### `daily_context`｜部分／多项缺失

一行一个用户日；睡眠、RHR、HRV、RPE 与日级背景只能使用已结束且当时可用的数据。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `subject_id` | 用户 ID | 文本 | 必填 | 按格式填写 | 去标识用户主键，不写姓名 |
| `date` | 日期／时间 | ISO 8601 带时区 | 必填 | 按格式填写 | 代码适配器要求 ISO 8601 |
| `sleep_start` | 睡眠开始 | ISO 8601 带时区 | 条件／可选 | 按格式填写 | 睡眠开始时刻 |
| `sleep_end_time` | 睡眠结束／起床 | ISO 8601 带时区 | 条件／可选 | 按格式填写 | 当天未结束汇总不可用于实时预测 |
| `sleep_duration_min` | 睡眠时长 | 分钟，数值 | 条件／可选 | 按格式填写 | 不是卧床时长时请备注 |
| `night_rmssd_median` | 夜间 RMSSD 中位数 | 毫秒，数值 | 条件／可选 | 按格式填写 | HRV 指标；设备来源必填 |
| `rhr_median` | 静息心率中位数 | bpm，数值 | 条件／可选 | 按格式填写 | 日级静息心率 |
| `rhr_measured_at` | 静息测量时间 | ISO 8601 带时区 | 条件／可选 | 按格式填写 | 没有测量时间则不可按实时特征使用 |
| `hrv_ms` | HRV | 毫秒，数值 | 条件／可选 | 按格式填写 | 注明指标与设备，不混用 RMSSD 等其他定义 |
| `steps_actual` | 日步数 | 步，整数 | 条件／可选 | 按格式填写 | 当天未结束不可作为实时特征 |
| `stress_mean` | 压力均值 | 设备原始量表 | 条件／可选 | 按格式填写 | 保留设备与量表版本 |
| `body_temp_mean` | 体温均值 | 摄氏度，数值 | 条件／可选 | 按格式填写 | 无则空 |
| `RPE` | 主观用力程度 | 0–10 | 条件／可选 | 按格式填写 | 主观评分，不转换为医学结论 |
| `illness_flag` | 疾病标记 | true／false／unknown | 条件／可选 | true, false, unknown | 仅用户主动标记 |
| `injury_flag` | 伤病标记 | true／false／unknown | 条件／可选 | true, false, unknown | 仅用户主动标记 |
| `availability_time` | 可用时间 | ISO 8601 带时区 | 必填 | 按格式填写 | 日级数据何时可用于预测 |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

### `segment_environment`｜缺失／后补

一行一个赛道段×时间窗；天气和环境只用于有来源的分析，不默认常温无风。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `course_id` | 赛道 ID | 文本 | 必填 | 按格式填写 | 通常与 race_id 对应 |
| `segment_id` | 赛道段 ID | 文本 | 必填 | 按格式填写 | 路线分段唯一 |
| `valid_time` | 有效时间 | ISO 8601 带时区 | 必填 | 按格式填写 | 环境记录生效时刻 |
| `temperature_c` | 温度 | 摄氏度，数值 | 条件／可选 | 按格式填写 | 不默认常温 |
| `humidity_pct` | 湿度 | 百分比，数值 | 条件／可选 | 按格式填写 | 0–100 |
| `wind_mps` | 风速 | 米／秒，数值 | 条件／可选 | 按格式填写 | 不默认无风 |
| `precipitation` | 降水 | 毫米或原文 | 条件／可选 | 按格式填写 | 保留来源单位并备注 |
| `heat_index` | 热指数 | 摄氏度，数值 | 条件／可选 | 按格式填写 | 保留计算方法来源 |
| `source` | 来源 | URL／设备／文件名 | 必填 | 按格式填写 | 环境／结果等来源 |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

### `recovery_stream`｜缺失

一行一个结束后恢复点；至少 30 分钟，必须区分安静恢复、再锻炼和设备停止。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `activity_id` | 活动 ID | 文本 | 必填 | 按格式填写 | 与 TCX／FIT／流数据一致 |
| `timestamp_utc` | 时间戳 | ISO 8601 UTC | 必填 | 按格式填写 | 原始点时刻；样本序号不能代替时间 |
| `minutes_since_end` | 结束后分钟 | 分钟，非负数 | 必填 | 按格式填写 | 从明确运动结束点计算 |
| `hr_bpm` | 心率 | bpm，整数 | 必填 | 按格式填写 | 无效／断连留空并标质量 |
| `activity_code` | 活动编码 | quiet_recovery／walking／exercise／unknown | 必填 | quiet_recovery, walking, exercise, unknown | 安静恢复／步行／再锻炼／未知 |
| `quiet_flag` | 安静恢复标记 | true／false | 必填 | true, false | 再锻炼不能冒充安静恢复 |
| `next_exercise_time` | 下次运动时间 | ISO 8601 带时区 | 条件／可选 | 按格式填写 | 用于截断恢复段 |
| `device_end_reason` | 设备结束原因 | user_stop／battery／device_error／planned_end／unknown | 必填 | user_stop, battery, device_error, planned_end, unknown | 设备停止不等于恢复完成 |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

### `navigation_request`｜部分

一行一个目标导航请求；当前状态、目标版本、心率参考约束和预测截点必须对齐。

| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |
|---|---|---|---|---|---|
| `request_id` | 导航请求 ID | 文本 | 必填 | 按格式填写 | 一次目标导航请求 |
| `session_id` | 开跑会话 ID | 文本 | 必填 | 按格式填写 | 一次开跑计划／会话 |
| `plan_version` | 目标版本 | 正整数 | 必填 | 按格式填写 | 每次改目标递增，不回写旧版本 |
| `request_type` | 请求类型 | remaining_time／milestone_eta／required_pace／hr_constraint／feasible_pace／max_distance | 必填 | remaining_time, milestone_eta, required_pace, hr_constraint, feasible_pace, max_distance | 按目标问题分类 |
| `prediction_time` | 预测截点 | ISO 8601 带时区 | 必填 | 按格式填写 | 只能使用此前信息 |
| `current_distance_m` | 当前距离 | 米，数值 | 必填 | 按格式填写 | 预测时已经完成的距离 |
| `elapsed_sec` | 已用时间 | 秒，数值 | 必填 | 按格式填写 | 预测时已用时间 |
| `current_pace_sec_km` | 当前配速 | 秒／公里，数值 | 必填 | 按格式填写 | 预测时最近有效配速 |
| `current_hr_bpm` | 当前心率 | bpm，整数 | 条件／可选 | 按格式填写 | 预测时最近有效心率 |
| `target_distance_m` | 目标距离 | 米，数值 | 条件／可选 | 按格式填写 | 全马 42195；其他按实际目标 |
| `target_finish_elapsed_sec` | 目标完成用时 | 秒，数值 | 条件／可选 | 按格式填写 | 用于 plan_buffer |
| `target_duration_sec` | 目标时长 | 秒，数值 | 条件／可选 | 按格式填写 | 无则留空 |
| `target_pace_range` | 目标配速区间 | 秒／公里，文本 | 条件／可选 | 按格式填写 | 例如 330-360 |
| `hr_reference_lo` | 心率参考下限 | bpm，整数 | 条件／可选 | 按格式填写 | 个体参考区间，不是医学阈值 |
| `hr_reference_hi` | 心率参考上限 | bpm，整数 | 条件／可选 | 按格式填写 | 个体参考上限，不是医学危险阈值 |
| `route_id` | 路线 ID | 文本 | 条件／可选 | 按格式填写 | 无预设路线可留空 |
| `checkpoint_id` | 检查点 ID | 文本 | 条件／可选 | 按格式填写 | 同一计划版本内唯一 |
| `quality_flags` | 质量标记 | 分号分隔 | 条件／可选 | 按格式填写 | 如 gps_weak;hr_dropout |
| `notes` | 备注 | 文本 | 条件／可选 | 按格式填写 | 异常、缺失原因、人工核对说明 |

`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。

## 6. 推荐的返回包结构

```text
raw_inbox/
├── manifest.csv
├── activities/<activity_id>.tcx|fit
├── races/<race_id>/certificate + labels.csv + activity.tcx
├── courses/<race_id>/course.gpx + checkpoints.csv + rules.csv
├── streams/<activity_id>.csv|json
├── recovery/<activity_id>.csv
├── context/daily.csv
└── environment/<race_id>.csv
```

原始文件不覆盖；清洗或转换后生成新版本并保留 `file_sha256、data_version、available_time`。

## 7. 验收清单

- 关联键能连接活动、赛事、路线、目标和真实结果；
- 原始序列存在，时间戳、单位、时区和设备信息完整；
- 缺失为空，异常有质量说明，没有未来数据泄漏；
- 功能使用与模型训练授权明确，来源与版本可追溯；
- `race_labels` 和 `activity_laps` 的最小字段顺序未被改动；
- 官方 GPX 未提供时不声称精确地形，恢复标签不足时不输出恢复天数或准备度。
