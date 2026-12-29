# P001 实验交付

## 定义与意义（2026-12-23 更新）

- **版本意义：** 本文件保留早期实验包说明，用于理解当时目录和口径，不作为最新结果的唯一依据。
- **当前阅读方式：** 先读 `DAY 1/README.md` 的最新结果与修正，再查统一术语表；历史数字必须核对数据版本、切分和指标口径。

统一术语与完整定义见 [`GLOSSARY.md`](../GLOSSARY.md)。


本目录是给导师复现用的实验包。实验按证据顺序排列：先确认数据和 v1 可复现，再补评估口径和传统模型，然后检查稳定性、手工特征和 PCA。协议里的神经模型和最终确认还没有做。

## 实验逻辑

1. 先证明输入、样本和 v1 结果可信。
2. 导师要求比较其他传统模型，所以在锁定特征上做 EXP-15。
3. 只报 MAE 不够解释结论，所以 EXP-03 增加 Bias、P90、单场分布和强基线。
4. 小幅模型差异要先排除随机种子，所以做 EXP-04/05。
5. 特征是按预测时刻可得信息手工分组的。PCA 不能替代 as-of 规则，只在 EXP-14 作为压缩对照。

## 为什么是这七个传统模型

| 模型 | 选择原因 |
|---|---|
| Ridge | v1 的线性候选，带步长基函数，用来代表可解释线性方案 |
| Huber | 稳健线性，检查异常心率点会不会拉动线性模型 |
| ElasticNet | 在共线手工特征上做稀疏线性对照 |
| ExtraTrees | v1 锁定模型族，所有新实验的共同参照 |
| RandomForest | 与 ExtraTrees 同深度的袋装树，检查随机划分是否更好 |
| HistGB_squared | 直方图提升，代表 sklearn 内的 GBDT，损失与常见平方误差训练一致 |
| HistGB_absolute | 同样的提升树，但训练目标改成绝对误差，对齐 MAE 评估 |

没有上 LightGBM / XGBoost / CatBoost，是因为复现环境锁定在 scikit-learn。没有上神经网络，是因为任务 3 样本太少，而且协议把序列模型放在经典模型复核之后。

## 目录

| 目录 | 内容 |
|---|---|
| `EXP-00_env_manifest/` | 环境版本和输入指纹 |
| `EXP-01_sample_audit/` | 三个任务的样本对账 |
| `EXP-02_v1_reproduce/` | v1 归档复现、逐步指标和标准图 |
| `EXP-03_eval_baselines/` | 评估协议、强基线、Bias/P90 和误差切片 |
| `EXP-04_seed_stability/` | ExtraTrees 三种子稳定性 |
| `EXP-05_tree_count/` | 48 棵与 256 棵的方差对照 |
| `EXP-06_rolling_splits/` | 三个时间切分 |
| `EXP-07_strong_baselines/` | 强基线裁决图；训练结果仍保留在 EXP-03/06/12/13 |
| `EXP-08_light_tuning/` | 原结构逐项轻量调参、滚动复核与冻结配置 |
| `EXP-09_feature_contract/` | 手工特征字典和 as-of 契约 |
| `EXP-10_task2_causal_load/` | 任务 2 截至当前的负荷特征 |
| `EXP-11_hrr_audit/` | HRR 能否合法构造 |
| `EXP-12_task1_curves/` | 任务 1 历史开练曲线 |
| `EXP-13_recovery_baselines/` | 任务 3 简单恢复基线 |
| `EXP-14_pca_ablation/` | 分组消融与 PCA/PLS |
| `EXP-15_classical_models/` | 传统模型对照。每个模型一个子目录 |
| `SYNTHESIS/` | 跨实验总图：双期对照、滚动效应、样本量和异常场次轨迹 |
| `data/` `code/` `archive/v1/` | 复现所需数据、冻结代码和 v1 归档 |
| `requirements.txt` `run_all.py` | 依赖和命令行复现 |

EXP-07 的强基线训练结果保留在 EXP-03、EXP-06、EXP-12 和 EXP-13，`EXP-07_strong_baselines/` 用这些结果画裁决图，不重新训练。EXP-08 已独立实现原结构轻量调参与滚动复核。EXP-16 原始特征块实验位于同级 `DAY 2/`。各 EXP 的单图看完后，先读 `SYNTHESIS/README.md`。

## 复现

解压后进入本目录。需要 Python 3.12。按下面三步运行即可，数据和代码都在本压缩包内。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_all.py
```

Windows 把 `.venv/bin/python` 换成 `.venv\Scripts\python.exe`。

`run_all.py` 会按编号顺序重跑全部已交付实验并重写 README。全流程会重新训练多组模型，大约需要几十分钟。

## 读结果时的口径

- 选型看验证集。改善不到 0.1 bpm 时按预先写明的规则保留，不事后改口。
- 原测试集已经看过，下文称为历史开发评估集。
- 主指标是会话等权 MAE。Bias、P90 和单场分布用来解释误差结构。
- 前一分钟参照使用了目标分钟之前的实测，只作事后对照。
- 任务 1 的主对照是历史开练曲线，不是 57 bpm 的持久性。
