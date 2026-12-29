# EXP-20 探索性穷举（已停止，未完成）

## 定义与意义

本实验比较 locked＋新 A–E 的 32 种组合。任务 1／2 使用 256 棵、任务 3 使用 48 棵 ExtraTrees，seed 为 0／1／42。它只作探索，不能绕过 EXP-17 的单块证据门槛替换 X。

## 停止时的真实状态

用户决定停止穷举并归档。停止时：

- F0 验证检查点：**39／96 个组合**；任务 1 为 32／32，任务 2 为 7／32（locked、A、B、A+B、C、A+C、B+C），任务 3 为 0／32。
- 每个检查点包含该组合三个 seed 的完整记录。
- 终端最后完整写出的拟合是 `task=2 A+B+C seed=1: 9.808`。A+B+C 没有三个 seed 的完整检查点。
- 三折历史开发检查点：**0**。
- 没有完整 `exhaustive_validation.csv`、组合选择、滚动复验或最终决策。
- `stage_status.json` 为 `stopped_incomplete`，不是 `completed`。

## 结果边界

部分日志和检查点只证明这些组合曾实际训练，不能用于声称某组合跨期有效，也不能从任务 1 的完整验证搜索直接推广到任务 2／3。任务 1 的验证最低 MAE 还受到 32 重比较影响，不构成生产替换证据。

脚本、日志、状态、检查点和终端记录已复制到：

`DAY 2/ARCHIVE/work_notes/EXP-20_partial_2026-12-24/`

2026-12-23 第一次叫停的快照仍在 `DAY 2/ARCHIVE/work_notes/EXP-20_partial_2026-12-23/`。

原目录保留相同检查点，便于明确实验血缘；默认复核不会自动续跑，也不会把状态改回 pending。

## 如未来明确恢复

```bash
.venv/bin/python "DAY 2/EXP-20_exhaustive_exploratory/run_exhaustive.py" --train
```

只有 96 个验证组合和选后滚动复验全部完成，并通过 `validate_results.py`，才能标记完成。当前不需要运行。
