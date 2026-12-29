# EXP-02 原 v1 模型复现

## 定义与意义（2026-12-23 更新）

- **实验定义：** 归档指标能否重算，保存的模型能否产生相同预测？
- **输入与操作的意义：** 归档 test_points、run.json、model_running.joblib。脚本按“重算归档逐点指标 → 重建相同样本和模型输入 → 回读模型并逐点重预测 → 比较最大绝对差并保存证据”执行，目的是控制变量，而不是只增加运行次数。
- **输出与指标的意义：** archived_test_recheck.csv；archived_model_reload.csv；逐任务点表与标准图。当前结果为：三任务 MAE 重算差与模型回读最大绝对差均为 0；预测点为 930/18,420/120。
- **结果边界：** 这证明归档回读一致，不证明当前代码从零重训逐点一致，也不代表预测本身准确。
- **决策含义：** v1 可作为公平对照；后续提升必须注明相同评估口径。

统一术语与完整定义见 [`GLOSSARY.md`](../../GLOSSARY.md)。


## 做了什么

分两级核对 v1：

1. 用归档 `test_points.csv` 重算 MAE。
2. 重新加载 `model_running.joblib`，在重建样本上预测，并与归档逐点比较。

## 交付物

| 路径 | 用途 |
|---|---|
| `run_reproduce.py` | 重算归档指标、重载模型并出图 |
| `plot_archive_reload.py` | 画出归档 MAE 重算差和模型回读逐点差 |
| `archived_test_recheck.csv` | 归档逐点表重算的 MAE 与 `run.json` 的差 |
| `archived_model_reload.csv` | 重新加载模型后的逐点最大绝对差 |
| `figures/archive_mae_and_reload.png` | 归档 MAE 与回读核对总图 |
| `task_1/` `task_2/` `task_3/` | 逐步指标、分位表、分段表和标准图 |

每个 `task_*` 目录包含 `test_points.csv`、`test_mae_by_step.csv`、`test_hr_quantiles.csv`、`test_mae_by_segment.csv` 和 `figures/`。

## 结果

三个任务的 MAE 重算差为 0。重新加载模型后，逐点最大绝对差为 0。这证明的是**归档回读一致**。

任务 1 / 2 / 3 的归档 intersection MAE 分别是 9.443、11.343、16.064。EXP-03 的 practical MAE 分别是 9.571、11.369、15.638。两套数字口径不同，不能交叉比较。

当前代码从训练集重拟合，属于**当前代码重训口径**。它没有被本实验证明与归档模型逐点完全相同。任务 3 的 seed=42 重训结果已经说明这两件事不是同一件事，不能只用随机种子解释。

`mae.png` 的第 1 步要单独读。h=1 时，只要前一分钟有实测，绿线 previous_minute 就等于 persistence；第 2 步起绿线使用了当时尚未发生的真实心率，只作事后参照。

## 2026-12-23 修正

- 把复现结论改写成“归档回读一致”，不再写成从零重训逐点一致。
- 归档 intersection MAE 9.443 / 11.343 / 16.064 与 EXP-03 practical MAE 9.571 / 11.369 / 15.638 分开写。
- 本轮没有重跑归档模型，逐点差仍为 0。

## 复现

在压缩包根目录执行：

```bash
.venv/bin/python EXP-02_v1_reproduce/run_reproduce.py
.venv/bin/python EXP-02_v1_reproduce/plot_archive_reload.py
```

图由归档逐点预测重画，不重新训练。归档模型在 `archive/v1/task_1`、`task_2`、`task_3`。
