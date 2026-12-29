# EXP-11 图

## 定义与意义（2026-12-23 更新）

- **图片定义：** HRR 通道与 HRmax 扫描图，用于回答“静息心率、最大心率和 RMSSD 能否支持个人状态特征？”
- **指标与图形意义：** non_null 只表示非空；usable 还要求定义、覆盖和 as-of 合法，rhr_max 不是 HRmax。
- **结果含义：** RHR 为 1,447/1,465 天；RMSSD 仅 75 天；未获得可靠 HRmax。
- **边界：** 扫描命中的 rhr_max 是静息心率日最大值，不是运动最大心率；禁止用 220−年龄补造。

统一术语与完整定义见 [`GLOSSARY.md`](../../../GLOSSARY.md)。


这两张图回答：静息心率、最大心率和 RMSSD 能否合法支持个人状态特征。

- `hrr_channel_coverage.png`：RHR、分钟 rest_bpm、夜间 RMSSD 和 HRmax 的覆盖与可用性。
- `hrmax_scan_result.png`：当前输入列扫描是否找到可靠 HRmax。

图只回答一个问题。配套数字在 `hrr_feature_report.csv` 和 `hrmax_column_scan.csv`。
