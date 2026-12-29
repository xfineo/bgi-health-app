# EXP-19 特征块冗余诊断

## 定义与意义

- **实验定义：** 对 EXP-17 过线块做定向 leave-one-out，判断增量是独立贡献，还是替代了 X 内的 activity、daily 或 sleep。
- **输入与操作的意义：** 每个候选块最多比较完整新块和移除疑似相关旧组两个版本，不做 X 内部四组与新五块的全排列。任务 3 不做组合诊断。
- **计划对照：** A 对 activity；B 对 activity；C 对 daily／sleep；D 对 daily；E 对 activity。
- **输出与指标的意义：** `redundancy_diagnostics.csv` 保存逐次拟合，`redundancy_summary.csv` 汇总多 seed，`redundancy_decision.csv` 解释增量来源。
- **结果边界：** 若去掉疑似冗余旧组后效果基本不变，说明新块可能主要替代旧组，而不能据此认定存在独立信息。

## 实际结果：已完成门槛判定，无需训练

两套 EXP-17 树数设置均没有单块通过预设门槛，因此没有合法候选可做冗余诊断。本实验按协议停止，状态为 `completed`，`trains_models=false`。

- `redundancy_diagnostics.csv`：以 `no_candidates` 记录停止，不伪造模型 MAE。
- `figures/no_redundancy_candidates.png`：记录未启动原因。

**决策：** 当前无法声称任何新块具有独立增量，也不应通过删除旧 activity／daily／sleep 来追逐偶然改善。

## 复现

```bash
.venv/bin/python "DAY 2/EXP-19_block_redundancy/run_redundancy.py"
```

只有未来出现过线块时，才增加 `--train` 做定向诊断。

统一术语与完整定义见 [`GLOSSARY.md`](../../GLOSSARY.md)。
