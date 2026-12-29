# EXP-21 任务 2 小规模神经基线

## 定义与意义

- **实验问题：** 在任务 2 上，改用锁定表格 MLP 或 30 分钟原始序列 MLP，是否比锁定 ExtraTrees 更接近未来真实心率。
- **依赖关系：** 只使用 DAY 1 冻结样本、特征和任务 2 的 256 棵 ExtraTrees 对照，**不读取 EXP-17～20，也不依赖已停止归档的穷举**。
- **适配审计：** 每个预测步单独拟合，缺测标签不填补，保留会话权重；614 个历史开发窗口和序列形状都有独立检查。
- **结果边界：** 当前只有 seed=42 的 F0 验证和历史开发，不能据此宣称跨期稳定，也不能外推为所有深度学习模型无效。

## 输入与模型设置

- 仅任务 2，seed=42。
- ExtraTrees：256 棵，沿用锁定特征和超参数。
- 同特征 MLP：使用与 ExtraTrees 相同的锁定表格特征。
- 序列 MLP：使用 c−29 到 c 的 30 分钟网格，不使用 c 之后的信息。
- MLP 为 32→16 隐藏单元，最多 80 轮，未启用 early stopping。
- 本实验不是 TCN、GRU 或预训练模型，也没有使用 48 棵结果，因此不需要另建 `_48` 目录。

## 指标与实际结果

主指标仍为会话等权 practical MAE，同时保存 Bias、P90 和运行耗时。数值越低越好。

| 变体 | 验证 MAE（bpm） | 历史开发 MAE（bpm） |
|---|---:|---:|
| ExtraTrees | 9.782 | 11.329 |
| 同特征 MLP | 10.030 | 11.495 |
| 30 分钟序列 MLP | 11.665 | 13.146 |

- 表格 MLP 验证比 ExtraTrees 差约 0.248 bpm，历史开发差约 0.166 bpm。
- 序列 MLP 验证 ΔMAE 为 +1.883 bpm，历史开发 ΔMAE 为 +1.817 bpm。
- 多个模型达到 80 轮上限，因此不靠单纯增加迭代或扩大模型包装成有效路线。

## 决策

**不安装 PyTorch／TensorFlow，不继续当前简单 MLP 路线的多种子扩模，也不直接宣称 TCN 已失败。** 现有证据只说明这两种小规模全连接对照没有超过 ExtraTrees。后续若做短步长实验，应优先研究 h=1／1～5 的目标加权和分视野模型，而不是把 30 步全部交给同一个序列 MLP。

## 输出文件

- `mlp_comparison.csv`：三模型 × 两切分，共 6 行指标。
- `neural_adapter_audit.json`：样本、序列形状、标签规则和信息边界。
- `run.log`：实际训练记录。
- `figures/`：验证与历史开发对照图。
- `validate_results.py`：不重训，只核验已有结果。

## 复核与重训

```bash
.venv/bin/python "DAY 2/EXP-21_sequence_models/validate_results.py"
.venv/bin/python "DAY 2/EXP-21_sequence_models/plot_mlp_comparison.py"
```

如确需重训：

```bash
.venv/bin/python "DAY 2/EXP-21_sequence_models/run_mlp.py"
```

统一术语见 [`GLOSSARY.md`](../../GLOSSARY.md)。
