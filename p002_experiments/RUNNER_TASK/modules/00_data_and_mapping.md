# M00｜数据、质量与赛道映射

## 目的

给所有预测模块提供统一、可追溯、as-of 合法的数据。该模块不是预测模型，但决定后续数字能否使用。

## Raw

- `[RAW]` 原始 TCX、活动 Lap／Trackpoint、证书图片及转录。
- `[PARTIAL]` 官方日期、距离、检查点、关门和路线文字。
- `[MISSING_DATA]` 官方 GPX、完整天气、技术路面、实时持久化流。
- `[RAW]` APP 当前 GPS 与蓝牙心率流，但目前主要是运行时数据。

## 输入

`activity_ledger、activity_stream、race_labels、course_segments、checkpoint_rules、athlete_profile`。

## 操作

1. **活动切分：** 按 Activity／Lap 建立会话，不能将多活动文件直接当一场。
2. **时间／距离审计：** 分别检查 Lap 元数据和 Trackpoint，不用个别脏点否定完整 Lap。
3. **标签对齐：** 证书净计时、枪声、设备用时分别保存；赛事—TCX 匹配保留人工审核状态。
4. **赛道映射：** 有官方 GPX 时执行 GPS 投影→累计里程→检查点对齐→偏航／停留／跳跃检测。
5. **复杂道路：** 只有岔路、稀疏观测等确有需要时才评估 HMM＋Viterbi；当前非首选。
6. **质量输出：** 轨迹、心率、日期、标签、历史和赛道覆盖分别给标记，不用一个总分掩盖具体缺失。

## 输出字段

`mapped_distance、off_course_flag、aid_stop_sec、time_gap_sec、distance_jump_m、hr_coverage、track_quality、label_status、reason_codes`。

## 边界条件探索

| 情况 | 操作 | 下游结果 |
|---|---|---|
| Lap 完整、Trackpoint 脏点 | 以 Lap 为主并保留点异常标记 | 可做分段；不称轨迹完全正常 |
| 时间回退／长间隔 | 定位到具体段，不插值未来 | 受影响段 S0 或降级 |
| 赛事日期不全 | Raw 推断与 Official 补齐分开 | 未确认前不进入时间切分 |
| 无官方 GPX | 只使用证书距离或已记录轨迹 | 不做精确坡度／偏航预测 |
| 偏航／长停留 | 单独标记，不直接当掉速 | ETA 降级；疲劳分析排除或单列 |
| 设备／官方用时不同 | 分标签评估 | 不用设备 MAE 冒充净计时 MAE |
| 无实时流 | 仅历史回放 | S3 最多称动态回放，不称在线验证 |

## 当前状态

- Raw 活动和赛事标签已有基础审计。
- Official 信息提升的是日期和功能覆盖，不等于准确率提升。
- 官方 GPX、完整实时流与部分赛道上下文仍为 `[MISSING_DATA]`。

## 验收

每个下游功能都能回答：使用了哪个文件、哪一行、哪个预测截点、哪些字段当时已可用，以及为什么某些样本被排除。
