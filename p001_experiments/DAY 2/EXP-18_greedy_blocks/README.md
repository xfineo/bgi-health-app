# EXP-18 过线块贪心组合

## 定义与意义

- **实验定义：** 只把 EXP-17 过线的块按 F0 验证改善排序，逐个加入 X，最多 2–3 块。
- **输入与操作的意义：** 输入是单块消融的候选表，不重新发明特征，也不让未过线块借组合进入主方案。
- **输出与指标的意义：** 若存在候选，`greedy_path.csv` 记录每一步的验证、历史开发和滚动结果，`greedy_summary.csv` 汇总多 seed，`greedy_decision.csv` 给出是否采用。
- **结果边界：** 验证集上的局部改善不能直接替换 X；必须继续检查开发集是否回吐、滚动是否同向、任务 1 是否优于历史开练曲线。

## 实际结果：已完成门槛判定，无需训练

EXP-17 的 256／256／48 棵正式版本和 EXP-17_48 的全 48 棵复验均得到 **0 个过线块**。因此按预设停止规则，本实验不启动贪心训练；这是一项有依据的实验结论，不是缺失结果。

- `stage_status.json`：`completed`，`trains_models=false`。
- `greedy_path.csv`：以 `no_greedy_candidates` 明确记录停止原因。
- `figures/no_greedy_candidates.png`：门槛未通过的可视化说明。

**决策：** 不形成任何贪心组合，不改变锁定特征 X。EXP-20 的 32 组合只作探索，不能绕过本实验的单块证据门槛。

## 复现

只依据现有候选表完成判定，不训练：

```bash
.venv/bin/python "DAY 2/EXP-18_greedy_blocks/run_greedy.py"
```

如果未来出现合格候选，才使用 `--train` 启动贪心组合。

统一术语与完整定义见 [`GLOSSARY.md`](../../GLOSSARY.md)。
