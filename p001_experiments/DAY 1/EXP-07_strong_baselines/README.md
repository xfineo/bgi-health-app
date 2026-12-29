# EXP-07｜强基线裁决

## 定义与意义（2026-12-23 更新）

- **实验定义：** 复杂模型相对最强简单基线是否仍有不可替代的增益？
- **输入与操作的意义：** EXP-03/06/12/13 的既有结果，不复制新数据。脚本按“汇总可部署基线与 practical 指标 → 对照三个滚动切分的最强基线 → 检查逐场胜负而非只看均值 → 按任务保留复杂模型或简单曲线”执行，目的是控制变量，而不是只增加运行次数。
- **输出与指标的意义：** EXP-07 结果导航与三张裁决图。当前结果为：任务 2 复杂模型优势最明确；任务 1 仅原切分胜出；任务 3 不形成模型结论。
- **结果边界：** EXP-07 已完成，结果保留在原实验目录，本页只汇总，不重复训练或复制结果。
- **决策含义：** 后续优化必须继续相对最强简单基线，而不是只相对持久性。

统一术语与完整定义见 [`GLOSSARY.md`](../../GLOSSARY.md)。


## 实验目的

确认 ExtraTrees 相对简单历史曲线是否仍有不可替代的增益。主对照不能只使用持久性，必须加入历史曲线、recent5、阻尼趋势以及逐场配对结果。

## 为什么训练结果不放在这里

综合强基线、Bias、P90、逐场分布和胜率仍由 EXP-03 计算；跨期对照在 EXP-06；任务 1 专项在 EXP-12；任务 3 专项在 EXP-13。本目录不复制那些 CSV 和模型，避免版本不一致。

本目录现在补了裁决图。`plot_strong_baseline_decision.py` 只读取上述实验结果，不重新训练。

## 图怎么看

- `figures/model_vs_strongest_baseline.png`：原切分历史开发集上，v1 是否超过最强可部署简单基线。
- `figures/rolling_delta_vs_strongest.png`：三个滚动切分里，模型相对当期最强简单基线的差值。
- `figures/session_win_rate.png`：原切分上模型相对历史曲线的逐场胜负。

这些图比较的是 30 步可部署基线。h=1 时 previous_minute 等于 persistence，应另表报告；h=2～30 的 previous_minute 不是可部署基线，所以不画进这些 30 步裁决图。

## 实现与结果分别在哪里

| 内容 | 运行脚本 | 主要结果 |
|---|---|---|
| 综合强基线、Bias、P90、逐场分布和胜率 | `DAY 1/EXP-03_eval_baselines/run_eval.py` | `metrics_comparison.csv`、`session_win_rate.csv`、`worst_sessions.csv`、各任务 `figures/` |
| 任务 1 历史开练曲线专项裁决 | `DAY 1/EXP-12_task1_curves/run_curves.py` | `task1_curve_baselines.csv`、`v1_vs_historical_curve.csv`、`figures/mae_by_step.png` |
| 跨时间切分的复杂模型与最强简单基线对照 | `DAY 1/EXP-06_rolling_splits/run_rolling.py` | `rolling_summary.csv`、`fold_manifest.csv`、各任务 `figures/rolling_mae.png` |
| 任务 3 恢复基线专项对照 | `DAY 1/EXP-13_recovery_baselines/run_recovery.py` | `recovery_baseline_report.csv`、`recovery_cohort_manifest.csv` |
| 本目录裁决图 | `DAY 1/EXP-07_strong_baselines/plot_strong_baseline_decision.py` | `figures/` |

## 当前口径

- 任务 1 的主对照是历史开练曲线，不是持久性。原切分上模型略好，但跨期会翻转。
- 任务 2 需要在每个时间切分重新选最强简单基线。三个切分里模型都更好。
- 任务 3 样本少，恢复基线结果只作观察。
- 只有复杂模型稳定超过最强简单基线，才继续保留模型优化路线。

## 2026-12-23 修正

本目录仍然不复制训练结果。本轮没有重跑 EXP-03、EXP-06、EXP-12、EXP-13 的原始脚本。任务 1 继续以历史开练曲线为主对照；任务 3 继续只作观察。

后来补了 `plot_strong_baseline_decision.py`，按 PPT 里 EXP-07 要回答的问题画出裁决图。数字仍来自已有结果文件。

## 复现

在完整项目的 `p001_experiments/` 下运行：

```bash
.venv/bin/python "DAY 1/EXP-03_eval_baselines/run_eval.py"
.venv/bin/python "DAY 1/EXP-12_task1_curves/run_curves.py"
.venv/bin/python "DAY 1/EXP-06_rolling_splits/run_rolling.py"
.venv/bin/python "DAY 1/EXP-13_recovery_baselines/run_recovery.py"
.venv/bin/python "DAY 1/EXP-07_strong_baselines/plot_strong_baseline_decision.py"
```

查看结果不需要重跑。完整一键流程会运行这些原始脚本，然后执行本目录的 `plot_strong_baseline_decision.py`，不会额外训练一个 EXP-07 模型。
