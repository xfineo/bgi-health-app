# EXP-19_48：48 棵树的特征块冗余诊断

## 血缘与定义

本目录只承接 `EXP-17_48_single_block_ablation`，与 256／256／48 正式树数路线分开。

- 对过线块比较“完整 X＋新块”与“移除疑似相关旧组后的 X＋新块”。
- 计划对照：A／B／E 对 activity，C 对 daily／sleep，D 对 daily。
- 三任务统一 48 棵 ExtraTrees，seed 0／1／42；任务 3 不做组合诊断。
- 目的是区分独立信息增量与对旧特征的替代，而不是通过删除旧组追逐偶然低 MAE。

## 实际结果

EXP-17_48 没有任何单块过线，因此没有合法候选进入冗余诊断。本实验按协议完成并停止，`trains_models=false`。

- `redundancy_diagnostics.csv` 以 `no_candidates` 记录停止原因。
- `figures/no_redundancy_candidates.png` 记录未启动训练的原因。

**结论边界：** 当前不能声称新块具有独立增量；也不存在可据此删除 activity／daily／sleep 的证据。

## 复现

```bash
.venv/bin/python "DAY 2/EXP-19_48_block_redundancy/run_redundancy.py"
```

未来出现 48 棵过线块时才增加 `--train`。本实验不读取或覆盖 EXP-19 的任何输出。
