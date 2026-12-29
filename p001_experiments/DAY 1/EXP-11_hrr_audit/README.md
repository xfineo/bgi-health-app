# EXP-11 HRR 与个人状态审计

## 定义与意义（2026-12-23 更新）

- **实验定义：** 静息心率、最大心率和 RMSSD 能否支持个人状态特征？
- **输入与操作的意义：** daily_features.csv 与 minute_hr_activity.csv。脚本按“读取候选生理通道 → 统计 RHR、rest_bpm 和 RMSSD 覆盖 → 扫描 HRmax 候选列并核对定义 → 无可靠 HRmax 则停止建模”执行，目的是控制变量，而不是只增加运行次数。
- **输出与指标的意义：** hrr_feature_report.csv；hrmax_column_scan.csv；rhr_source_audit.md。当前结果为：RHR 为 1,447/1,465 天；RMSSD 仅 75 天；未获得可靠 HRmax。
- **结果边界：** 扫描命中的 rhr_max 是静息心率日最大值，不是运动最大心率；禁止用 220−年龄补造。
- **决策含义：** 当前不能合法构造 HRR，本实验正确地停在审计。

统一术语与完整定义见 [`GLOSSARY.md`](../../GLOSSARY.md)。


静息心率日表覆盖高，但 HRR 需要可靠的最大心率。脚本会扫描当前日表和分钟表的候选列，结果写在 `hrmax_column_scan.csv`。截至当前提供的数据与协议，未获得可靠 HRmax。`rhr_max` 是静息心率窗口最大值，不是运动最大心率。协议禁止默认 220-年龄，所以本实验停在审计，不训练新模型。未找到列不能扩大解释为现实中不存在 HRmax。

日表 `rhr_median` 覆盖高，但 v1 锁定列因缺少已验证 as-of 可用性而恒缺失，本轮不回填。`minute.rest_bpm` 的分母是 P001 分钟表行数，不能和 W001 覆盖横比。`night_rmssd_median` 覆盖过低，同样不进入模型。

## 2026-12-23 修正

- 不再把 `HRmax non_null=0` 写成硬编码结论。脚本扫描日表和分钟表，结果在 `hrmax_column_scan.csv`。
- 扫描只命中 `rhr_max`，它是静息心率窗口最大值，不是运动最大心率。
- 结论改为：截至当前提供的数据与协议，未获得可靠 HRmax。未找到列不能扩大解释为现实中不存在 HRmax。
- 本轮重跑了审计脚本，没有训练 HRR 模型。
- 后来补了 `plot_hrr_audit.py`。图回答的是 PPT 里的问题：静息心率、最大心率和 RMSSD 能否合法支持个人状态特征。日表 `rhr_median` 当前覆盖是 1447/1465，不是旧汇报里的其他口径。

## 复现

```bash
.venv/bin/python EXP-11_hrr_audit/run_audit.py
.venv/bin/python EXP-11_hrr_audit/plot_hrr_audit.py
```
