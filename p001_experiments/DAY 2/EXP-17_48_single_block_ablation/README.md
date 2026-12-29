# EXP-17_48：48 棵树单块消融

## 目的

这是与 `EXP-17_single_block_ablation` **平行的受控复验**：三个任务全部使用 48 棵 ExtraTrees，统一比较锁定特征 X 与 X+A／B／C／D／E。它用于判断新特征块的结论是否依赖树数，不覆盖 EXP-17 的 256／256／48 棵正式结果。

## 输入与操作

- 锁定样本、原始分钟与日级记录：通过 `DAY 2/code/day2_paths.py` 从项目相对路径定位，不使用本机绝对路径。
- 锁定特征 X：沿用 DAY 1 的 `Samples.features()`。
- 新块 A–E：每个滚动折次都通过 `load_fold_features()` 从 raw 重新构造，不能复用 F0 的特征表。
- 训练列筛选：只用当前 fit split 判断低覆盖、常数与近零标记；缺失仍为 NaN。
- 固定 ExtraTrees 48 棵，seed 为 0／1／42，`n_jobs=1`，与另一路训练并行时减少资源竞争。
- 三任务 × 三折次 × 两种切分 × 六个版本 × 三个 seed，共 **324 次拟合**。

## 输出及意义

- `stage1_ablation.csv`：每次拟合的会话等权 practical MAE、Bias、P50／P90、h=1 等。
- `seed_summary.csv`：相同实验条件下三个 seed 的均值、标准差和极差。
- `candidate_blocks.csv`：单块是否通过预设门槛；任务 3 仅报告，不进入贪心。
- `dropped_columns.csv`：因训练段低覆盖、常数或近零而未进入模型的列及原因。
- `sport_slice.csv`、`step_slice.csv`：检查总体改善是否由牺牲某运动或某预测步长换来。
- `baseline_comparison.csv`：与 persistence、历史曲线等简单方案的同点对照。
- `checkpoints_asof_v2/`：逐切分断点；中断后可续跑。

## 结果边界

候选块须同时满足：F0 验证 ΔMAE ≤ −0.1 bpm、改善超过 locked 的 seed 极差、h=1 不回退超过 0.1 bpm、三折历史开发均改善，以及分运动／分步长不反向；任务 1 还必须三折都优于历史开练曲线。验证集负责筛选，滚动历史开发负责检验兑现，二者不能混为同一证据。

`checkpoints/` 是早期草稿留下的诊断文件：当时滚动折误用了 F0 新特征表，**不属于有效实验结果，也不会被当前脚本读取或汇总**。正式输出只来自 `checkpoints_asof_v2/`。

## 实际结果

本实验已完成并通过验收：324 次拟合、108 条 seed 汇总、15 条候选决策，**没有任何单块通过全部门槛**。

- 任务 1：B／C／D 在 F0 验证分别改善约 0.187／0.302／0.249 bpm，但三折历史开发都未全部改善；C／D 也没有稳定超过历史开练曲线。
- 任务 2：A 在 F0 验证改善约 0.090 bpm、h=1 改善约 0.121 bpm，但未达到 0.1 bpm 总 MAE 门槛，且三折历史开发全部退步；B–E 同样没有过线。
- 任务 3：只报告。五块在三折历史开发中方向都不一致，不用于选特征。
- 与 256／256／48 棵正式 EXP-17 对照，两者均为 **0 个过线块**；任务 3 因均为 48 棵，324 行中的任务 3 逐 seed MAE 完全一致。

这说明“停止单块路线、不进入贪心”对树数设置具有稳健性，但不等于证明这些原始变量永远没有价值，只说明在当前标签、样本、as-of 特征定义和 ExtraTrees 协议下，没有足够证据替换 X。

## 复现与验收

```bash
.venv/bin/python "DAY 2/EXP-17_48_single_block_ablation/run_single_blocks.py" --train
.venv/bin/python "DAY 2/EXP-17_48_single_block_ablation/validate_results.py"
```

只有 324 次拟合、108 条 seed 汇总、15 条候选决策和全部图表通过校验后，才能把本实验标为完成。
