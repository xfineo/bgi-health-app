# EXP-09 手工特征与 as-of 契约

## 定义与意义（2026-12-23 更新）

- **实验定义：** 每个手工特征来自哪里，在预测时点是否已可用？
- **输入与操作的意义：** 分钟字段、日级字段、Samples.features 特征块。脚本按“重建四组特征及锁定列 → 登记每列 as-of 规则和缺失率 → 核对原始字段覆盖与可用时刻 → 执行锁定列数、窗口和睡眠断言”执行，目的是控制变量，而不是只增加运行次数。
- **输出与指标的意义：** feature_dictionary.csv；locked_feature_sets.csv；contract_checks.csv。当前结果为：任务 1 使用四组共 107 个名义列，其中 6 列按契约恒缺失；任务 2 两组，任务 3 仅 context。
- **结果边界：** RHR 日表覆盖高不等于 v1 已验证可用；audit_background 对未闭环核验字段有意置空，不能回填覆盖历史结果。
- **决策含义：** 先满足 as-of 契约，再讨论新增特征或降维。

统一术语与完整定义见 [`GLOSSARY.md`](../../GLOSSARY.md)。


## 特征是根据什么手工做的

v1 特征不是随意堆列，而是按预测时刻能拿到的信息分组：

1. **context**：锚点心率、锚点年龄、时刻、星期，以及近 3/5/10/15 分钟心率均值、波动、覆盖和斜率。这些描述“现在人处在什么状态”。
2. **activity**：近窗步数、运动分钟、同编码已观察心率、已运动时长。任务 2 和任务 3 用它们描述本场已经发生的负荷。
3. **daily**：预测日前 1/3/7 天的运动分钟、步数、活动小时、中高强度分钟和静息心率。不用预测当日尚未结束的日汇总。
4. **sleep**：只用起床时刻不晚于预测时刻的日表睡眠。共享 `sleep_events.csv` 与 P001 对不上，所以不用。

锁定结果是：任务 1 用全部四组，共 107 个名义锁定列，其中 6 个按契约恒缺失：`intensity_midhigh_min_prev1d/3d/7d` 和 `rhr_median_prev1d/3d/7d`。这是因为 `audit_background()` 只保留能用分钟表闭环核验的日级字段，其余字段因没有已验证的 as-of 可用性而写成缺失。原始日表 `rhr_median` 覆盖高，不等于 v1 已验证可用。不要把这 6 列直接填回日表数值并覆盖 v1。任务 2 用 context+activity，任务 3 只用 context。任务 1/2 不用整场 `plan_*`，因为预测时本场总时长、均速和爬升还不知道。

## 为什么不先做 PCA

PCA 只能压缩已经构造好的数值列。它不会告诉你某个字段在预测时刻是否可得，也不会处理睡眠可用时刻、切分边界和缺失语义。先把 as-of 契约写清，再在 EXP-14 把 PCA/PLS 当作对照：如果压缩后不能稳定降低 MAE，就继续保留可解释的手工特征。

`night_rmssd_median` 只有 75 天非空，本轮不进模型。HRmax 没有可靠来源，所以不做 HRR。

## 文件

- `feature_dictionary.csv`：逐任务、逐特征的组别、是否进入 v1、缺失率
- `feature_availability_matrix.csv`：原始字段覆盖和可用时刻
- `locked_feature_sets.csv`：三个任务的锁定特征组
- `contract_checks.csv`：锁定列数、窗口数、sleep as-of 和恒缺失列断言
- `plot_feature_contract.py`、`figures/`：锁定组、原始覆盖和缺失率图

脚本通过这些断言后输出 `EXP-09 passed`。

## 2026-12-23 修正

- 写明任务 1 有 107 个名义锁定列，其中 6 列按契约恒缺失。
- 日表 `rhr_median` 覆盖高，不等于 v1 已验证可用；本轮没有把这 6 列填回日表数值。
- 脚本增加锁定列数、窗口数、睡眠 as-of 和恒缺失列断言，并写出 `contract_checks.csv`。
- 本轮重跑了契约脚本，没有重训模型。
- 后来补了 `plot_feature_contract.py`。图回答的是 PPT 里的问题：每个手工特征来自哪里，在预测时点是否真的已经可用。日表 `rhr_median` 当前覆盖是 1447/1465，不是旧汇报里的其他口径。

## 复现

```bash
.venv/bin/python EXP-09_feature_contract/run_contract.py
.venv/bin/python EXP-09_feature_contract/plot_feature_contract.py
```
