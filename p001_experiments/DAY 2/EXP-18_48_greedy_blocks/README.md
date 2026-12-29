# EXP-18_48：48 棵树的贪心组合门槛

## 血缘与定义

本目录是 `EXP-18_greedy_blocks` 的独立 48 棵复验，不与 256／256／48 正式版本共用结果。

- 唯一候选输入：`EXP-17_48_single_block_ablation/candidate_blocks.csv`。
- 若存在过线块，按 F0 验证改善排序，逐块加入 X，最多 2–3 块。
- 三任务统一 48 棵 ExtraTrees，seed 0／1／42；任务 3 不进入组合。
- 验证改善不能单独作为采用依据，还需历史开发、滚动、分运动、分步长及任务 1 历史曲线门槛。

## 实际结果

EXP-17_48 的 15 条单块决策中，过线块数量为 **0**。因此本实验按协议完成门槛判定并停止，不启动贪心训练。

- `stage_status.json`：`completed`，`trains_models=false`。
- `greedy_path.csv`：明确记录 `no_greedy_candidates`。
- `figures/no_greedy_candidates.png`：停止原因图。

这不是借用 EXP-18 的结论，也不是缺失训练结果，而是由 48 棵候选表独立触发的预设停止规则。

## 复现

```bash
.venv/bin/python "DAY 2/EXP-18_48_greedy_blocks/run_greedy.py"
```

未来若 EXP-17_48 出现合格候选，再加 `--train`。本实验不读取或覆盖 EXP-18 的任何输出。
