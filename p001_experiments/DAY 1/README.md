# DAY 1｜P001 实验与结果包（2026-12-22）

**已有结果无需运行即可查看；如确需重新训练，请使用上一级目录的 `run_all.py` 命令行入口，路径会随项目位置自动适配。**

这份目录用于回答三件事：

1. 昨天的 P001 实验到底做了什么，结果在哪里看。
2. 所有结果图是否都有真实脚本和结果文件支撑，而不是汇报时临时编造。
3. 如果需要复现，应该按什么顺序运行，而不是一上来就重训全部模型。

**当前结论先说清楚：任务 2 的 ExtraTrees 是目前最值得继续坐实的主线；任务 1 的模型优势跨期翻转；任务 3 因恢复样本少、队列变化和恢复语义问题，当前不可下结论。**

## 统一定义与阅读口径

完整术语见 [`GLOSSARY.md`](../GLOSSARY.md)。DAY 1 阅读时尤其要分清：

- **任务 1／2／3：** 分别是开练前预测、运动中预测和运动后恢复，预测截点不同。
- **窗口与会话：** 任务 2 一场可贡献多个窗口，窗口数不能当独立样本数。
- **as-of：** 字段存在于输入文件，不等于预测截点已经可用；睡眠按起床时刻过滤，负荷按 c 截断。
- **intersection 与 practical MAE：** 前者用于共同有效点集对照，后者是当前主分析口径，数字不能交叉比较。
- **验证、历史开发与滚动：** 验证用于选型，历史开发只报告，滚动用于跨期复核；三者都不是新的独立最终测试。
- **采纳与冻结：** 达到形式阈值只表示可进入后续对照，不自动等于替换生产方案。
- **图片溯源：** 有脚本输出证明图不是孤立文件，但不自动证明科学解释正确。

## 2026-12-23 修正了什么

这次先修了 Day 1 的 EXP-00～15 和 SYNTHESIS，随后按当前口径更新了 README 和汇报 PPT。Day 2 的当前状态见同级 `DAY 2/README.md`。各目录 README 末尾都有对应的“2026-12-23 修正”小节。

| 路径 | 这次更新了什么 | 有没有重跑 |
|---|---|---|
| `EXP-00_env_manifest/` | 未改输入指纹和脚本；后来补了说明性绘图脚本 | 否，只补图 |
| `EXP-01_sample_audit/` | 未改样本规则；睡眠覆盖改在 `code/data_dist/data.md` 按任务和 split 分开写；后来补了说明性绘图脚本 | 否，只补图 |
| `EXP-02_v1_reproduce/` | 写明归档回读一致，不是从零重训逐点一致；intersection 与 practical 分开；补了归档回读总图 | 否，只补图 |
| `EXP-03_eval_baselines/` | 写明表中 v1 MAE 是 practical 口径，不能和 EXP-02 intersection 混比；补了可部署基线总图 | 否，只补图 |
| `EXP-04_seed_stability/` | 写明种子波动属于当前代码重训口径；补了种子极差图 | 否，只补图 |
| `EXP-05_tree_count/` | 写明树数量结论未改，数字属于当前代码重训口径；补了 48 对 256 对照图 | 否，只补图 |
| `EXP-06_rolling_splits/` | 写明滚动结果来自当前代码重训；补了滚动 ΔMAE 森林图 | 否，只补图 |
| `EXP-07_strong_baselines/` | 导航未改训练结果；后来补了裁决图 `plot_strong_baseline_decision.py` | 否，只补图 |
| `EXP-08_light_tuning/` | 分开写验证最优和滚动复核候选；任务 1 只冻结为后续对照；补了决策图 | 否，只改说明并补图 |
| `EXP-09_feature_contract/` | 写明 107 列中 6 列恒缺失；增加断言和 `contract_checks.csv`；后来补了说明性绘图脚本 | 是，未重训；后来只补图 |
| `EXP-10_task2_causal_load/` | `load_speed_mps` 改名为 `load_speed_m_per_min`；补了双期增量图 | 是，MAE 不变；后来只补图 |
| `EXP-11_hrr_audit/` | 扫描 HRmax 候选列，写出 `hrmax_column_scan.csv`；后来补了说明性绘图脚本 | 是，未训练；后来只补图 |
| `EXP-12_task1_curves/` | 未使用的 metrics 读取改成前置断言；补了整体 MAE/Bias 图 | 是，数字不变；后来只补图 |
| `EXP-13_recovery_baselines/` | 未改结果；继续只作 4 场观察；补了整体 MAE/Bias 图 | 否，只补图 |
| `EXP-14_pca_ablation/` | 选择规则改成与代码一致；补 `development_mae_by_step.csv` 和 PCA/PLS 双期图 | 是，选型不变；后来只补图 |
| `EXP-15_classical_models/` | 固定家族优先级；Huber 收敛诊断并重跑；未收敛候选排除；补了选型、开发集和收敛图 | 只重跑 Huber；后来只补图 |
| `SYNTHESIS/` | 轨迹 MAE 动态计算；任务 2 区分开场窗口和全场次；复现路径写全；补了 EXP-08 决策图和 Huber 收敛图 | 是，只重画图 |
| `code/data_dist/data.md` | 睡眠日覆盖和窗口覆盖分开写 | 否 |

主结论没有改：不把 6 个恒缺失列填回 v1，不因 EXP-08 任务 1 的形式阈值替换主方案，不在任务 3 的 4 场上调参。h=1 时 previous_minute 等于 persistence；h=2～30 的 previous_minute 只作事后参照，不能当成可部署多步基线。

---

## 1. 从哪里开始看

### 只想快速看结果

按下面顺序，不需要运行代码：

1. `REPORT/P001_简易汇报_v2.pptx`：30 页，适合先理解每个实验做了什么、图怎么看、下一步怎么优化。
2. `REPORT/P001_实验闭环与稳健性评估_v2.pptx`：47 页，适合查看完整实验流程、代码功能块和技术细节。
3. `REPORT/P001_EXP00-15_SYNTHESIS_图集.pptx`：129 页，一页一图，按 EXP-00～15→SYNTHESIS 顺序覆盖全部 128 张结果图。
4. `SYNTHESIS/README.md`：跨实验总图解释。
5. `SYNTHESIS/figures/`：双期对照、滚动切分、异常轨迹、特征与模型成本等综合图。
6. `PROVENANCE/figure_provenance.csv`：每张图的脚本来源、生成方式、文件大小和 SHA256。
7. `log_v1.md`：实际运行记录的问题分级、独立数值复核和修改顺序；原始记录保存在 `log_v1_raw.txt`。
8. 两份旧版 PPT 仍保留在 `REPORT/`，仅作历史版本，不作为本轮最新汇报。更新前的 v2 备份在 `REPORT/_archive_v2_before_2026-12-23_h1/`。

### 想逐个实验检查

按下表进入对应目录。每个实验目录都有脚本、CSV 结果和对应图片。

| 顺序 | 实验 | 昨天做了什么 | 主要运行脚本 | 去哪里看结果 |
|---|---|---|---|---|
| 00 | 环境与输入指纹 | 固定三份核心输入的 SHA256、文件大小和依赖版本 | `EXP-00_env_manifest/check_env.py`、`plot_input_fingerprint.py` | `environment.json`、`input_manifest.csv`、`figures/` |
| 01 | 样本与因果审计 | 重建三个任务的会话、窗口、标签和预测截点，核对跨集合会话 | `EXP-01_sample_audit/run_audit.py`、`plot_sample_audit.py` | `task_1/2/3/sample_audit.csv`、`figures/` |
| 02 | v1 归档复现 | 重算归档 MAE，回读模型并逐点比较预测 | `EXP-02_v1_reproduce/run_reproduce.py`、`plot_archive_reload.py` | `archived_test_recheck.csv`、`archived_model_reload.csv`、`figures/`、`task_*/figures/` |
| 03 | 评估与强基线 | 加入历史曲线、recent5、阻尼趋势，以及 Bias、P90、逐场胜率 | `EXP-03_eval_baselines/run_eval.py`、`plot_baseline_summary.py` | `metrics_comparison.csv`、`session_win_rate.csv`、`worst_sessions.csv`、`figures/` |
| 04 | 随机种子稳定性 | 固定 48 棵 ExtraTrees，只改变 random_state 为 0/1/42 | `EXP-04_seed_stability/run_seeds.py`、`plot_seed_stability.py` | `seed_summary.csv`、`seed_metrics.csv`、`figures/` |
| 05 | 树数量 | 比较 48 与 256 棵树的种子极差和平均 MAE | `EXP-05_tree_count/run_trees.py`、`plot_tree_count.py` | `tree_count_comparison.csv`、`tree256_metrics.csv`、`figures/` |
| 06 | 滚动前向切分 | 原切分、回退 6 个月和 12 个月，逐期重建样本并重选最强基线 | `EXP-06_rolling_splits/run_rolling.py`、`plot_rolling_delta.py` | `rolling_summary.csv`、`fold_manifest.csv`、`figures/` |
| 07 | 强基线裁决 | 结果已在 EXP-03/06/12/13 完成，本目录读取这些结果画裁决图，不重新训练 | `EXP-07_strong_baselines/plot_strong_baseline_decision.py` | `EXP-07_strong_baselines/figures/`、`README.md` |
| 08 | 原结构轻量调参 | 固定 EXP-05 树数量与 seed=42，逐项调整 leaf、depth、max_features，并做三个滚动切分复核 | `EXP-08_light_tuning/run_tuning.py`、`plot_tuning_decision.py` | `EXP-08_light_tuning/README.md`、`hyperparameter_log.csv`、`adoption_summary.csv`、`figures/` |
| 09 | 手工特征契约 | 登记每个字段的来源、as-of 可用时刻、缺失率和锁定组 | `EXP-09_feature_contract/run_contract.py`、`plot_feature_contract.py` | `feature_dictionary.csv`、`feature_availability_matrix.csv`、`figures/` |
| 10 | 任务 2 因果负荷 | 只累计预测截点前的距离、爬升和步数，比较合法增量 | `EXP-10_task2_causal_load/run_load.py`、`plot_causal_load.py` | `task2_load_ablation.csv`、`causal_load_features.csv`、`figures/` |
| 11 | HRR 与个人状态 | 检查 RHR、HRmax、RMSSD 是否足以合法构造 HRR | `EXP-11_hrr_audit/run_audit.py`、`plot_hrr_audit.py` | `hrr_feature_report.csv`、`hrmax_column_scan.csv`、`figures/` |
| 12 | 任务 1 历史曲线 | 比较 v1、历史开练曲线、recent5、历史中位数和持久性 | `EXP-12_task1_curves/run_curves.py`、`plot_task1_curve_summary.py` | `task1_curve_baselines.csv`、`v1_vs_historical_curve.csv`、`figures/` |
| 13 | 任务 3 恢复基线 | 比较 v1、持久性、历史恢复曲线和 recent5，并保存恢复队列 | `EXP-13_recovery_baselines/run_recovery.py`、`plot_recovery_summary.py` | `recovery_baseline_report.csv`、`recovery_cohort_manifest.csv`、`figures/` |
| 14 | 消融与 PCA/PLS | 逐组消融，在拟合集内填补、标准化和压缩，再跨期复核 | `EXP-14_pca_ablation/run_pca.py`、`plot_pca_ablation.py` | `feature_selection_comparison.csv`、`figures/` |
| 15 | 七类传统模型 | 同样本、特征、切分和会话权重下比较模型家族 | `run_classical_compare.py`、`export_figures.py`、`plot_classical_selection.py` | `validation_comparison.csv`、`test_comparison.csv`、`validation_selection.csv`、`figures/` |
| 综合 | 跨实验总图 | 汇总双期、滚动、异常轨迹、样本覆盖、特征可用性和成本 | `SYNTHESIS/make_figures.py` | `SYNTHESIS/README.md`、`SYNTHESIS/figures/` |

`EXP-03_06_stability/` 是 EXP-03～06 的联合运行目录，不是新的独立实验。

### EXP-07 和 EXP-08 如何归档

- **EXP-07｜强基线裁决：已完成，训练结果不重复复制。** 综合强基线、Bias、P90、逐场胜率在 `EXP-03_eval_baselines/`，跨期基线在 `EXP-06_rolling_splits/`，任务 1 专项在 `EXP-12_task1_curves/`，任务 3 专项在 `EXP-13_recovery_baselines/`。`EXP-07_strong_baselines/plot_strong_baseline_decision.py` 读取这些结果画裁决图。一键流程运行原始脚本后再画图，不再重复训练一个 EXP-07。
- **EXP-08｜原结构轻量调参：已独立补充。** `EXP-08_light_tuning/` 包含实际训练脚本、全部候选日志、滚动复核、逐点结果、模型、图片和冻结配置。`run_all.py` 会在 EXP-06 后执行 EXP-08，再进入 EXP-09。

**本包不包含 DAY 2 实验，避免把后续实验混入 DAY 1；第二天的工作位于同级 `DAY 2/`。**

---

## 2. 图片是否都是脚本输出

`PROVENANCE/figure_provenance.csv` 对 EXP-00～15 和 SYNTHESIS 中的 **128 张 PNG** 逐张登记：

- 图片相对路径；
- 文件大小和 SHA256；
- 来源脚本；
- 直接文件名输出语句、动态 f-string 输出语句，或共享 `engine.plots()` 生成方式；
- 文件修改时间。

目前 **128 张全部能对应脚本输出，未发现 needs_review 图片**。其中既有 98 张，新增 30 张实验汇总与决策图；全部绘图脚本使用说明性文件名，文件名直接写在脚本里。此前 98 张图的哈希与像素对照仍保留作历史审计，不把两套计数混写。溯源不是只看目录里是否存在脚本，而是同时检查：

1. 脚本是否明确写出该文件名；
2. 是否由共享绘图函数按 `kind` 输出；
3. 是否能由输入结果文件和运行日志支持；
4. 综合图与主要绘图脚本重跑后是否仍能生成对应文件。

### 实际重跑复核

- 实际重跑了 SYNTHESIS、EXP-02～04、EXP-06、EXP-10、EXP-12～15 的绘图或训练脚本，覆盖 **86 张图**；EXP-05 的 3 张图保留此前已完整成功运行的输出，没有为这次核对重复训练 256 棵模型。
- 文件哈希比较见 `PROVENANCE/regeneration_comparison.csv`：86 张重跑图的 PNG 字节哈希发生变化，EXP-05 的 3 张未变。**PNG 哈希变化不代表图中数值变化**，无损压缩和渲染也可能改变文件字节。
- 逐图像素比较见 `PROVENANCE/pixel_comparison.csv`：89 张中 **78 张像素完全一致，11 张存在像素差异**。在 86 张实际重跑图中，则是 75 张像素一致、11 张有差异。
- 对 11 张差异图所属的 6 个实验，继续比较了重跑前后的 **22 份结果 CSV，全部逐字节一致**，见 `PROVENANCE/result_table_comparison.csv`。图像差异来自中文字体回退引起的字形和排版变化，不是实验指标或曲线数值变化。
- 新增 EXP-08 的 9 张图由本次实际完整训练生成，`run.log` 和结果校验记录齐全；此前 89 张图的哈希与像素对照仍保留作历史审计，不把两套计数混写。
- 最新 128 张图全部由 16 个独立绘图脚本和 SYNTHESIS 再跑一遍：`new_plot_hash_comparison.csv` 与 `new_plot_pixel_comparison.csv` 显示 **87 张逐像素一致，41 张因字体回退出现排版差异**；抽查数值、标题和图形含义一致，绘图输入 CSV 未改变。

注意：图片由脚本生成，**不等于图里的科学解释一定正确**。结果解读仍需结合样本量、切分、基线和评估口径；本次复核确认的是来源与数值可复现性，不是替实验结论背书。

---

## 3. 怎么按顺序复现

### 环境要求

- Python 3.12
- 依赖版本见 `requirements.txt`
- 原始数据、冻结代码和 v1 归档已包含在 `data/`、`code/`、`archive/`、`manifests/`

进入本目录后：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Windows 将下面的 `.venv/bin/python` 换成 `.venv\Scripts\python.exe`。

### 全部重跑

```bash
.venv/bin/python run_all.py
```

`run_all.py` 会按以下顺序执行：

1. EXP-00～06：输入、样本、复现、评估、种子、树数量、滚动切分。
2. EXP-07 不重新训练；EXP-08 实际运行轻量调参与滚动复核。每个 EXP 在写出结果后立刻跑对应的说明性绘图脚本。
3. EXP-09～15：特征契约、因果负荷、HRR、历史曲线、恢复、PCA/PLS、传统模型。EXP-13 之后运行 EXP-07 的 `plot_strong_baseline_decision.py`。
4. `write_readmes.py` 和 `write_followup_readmes.py`：更新各实验说明。
5. `SYNTHESIS/make_figures.py`：生成跨实验总图。

全流程会重新训练多组模型，**需要几十分钟，不是打开结果时必须执行的步骤**。如果只是检查已有结果，不需要先跑 `run_all.py`。

### 只重画综合图

在 `DAY 1/` 内：

```bash
.venv/bin/python SYNTHESIS/make_figures.py
```

在上一级 `p001_experiments/` 下：

```bash
.venv/bin/python "DAY 1/SYNTHESIS/make_figures.py"
```

### 只跑一个实验

```bash
.venv/bin/python EXP-06_rolling_splits/run_rolling.py
.venv/bin/python EXP-15_classical_models/export_figures.py
```

EXP-05 的 256 棵模型需要约数分钟，终端中的 `findfont` 只是字体回退提示，不是报错。判断是否完成，应看最后的 `EXP-05 done` 和结果文件，而不是停在字体提示上。

---

## 4. 结果怎么解释

### 任务 1：开练后预测

- 原切分上，v1 相对历史开练曲线只领先约 0.26～0.28 bpm。
- 回退 6 个月和 12 个月后，优势翻转为历史曲线更好。
- 原切分领先幅度与随机种子波动接近，不能据此宣称稳定提升。

**优化方向：** 找出翻转来自哪些会话和时期，尝试历史曲线与当前模型的简单融合，而不是直接换更复杂模型。

### 任务 2：运动中预测

- 三个滚动切分中，ExtraTrees 相对最强历史曲线的 ΔMAE 约为 −1.43、−0.79、−1.40 bpm。
- 这是当前最一致的方向，但还需要逐点预测、基线明细、置信区间、配对胜率和切片验证。

**优化方向：** 任务 1/2 已锁定 256 棵。下一步先把 h=1 从 30 步平均里拆出来：任务 2 历史开发 h=1 上，模型 8.26、persistence 8.30，几乎打平；同点集 intersection 上模型 7.97、persistence 7.27。30 步平均 11.37 对 persistence 17.49，不能代替下一分钟结论。

### 任务 3：运动后恢复

- 原历史开发主分析只有 4 场，回退后为 16 和 40 场，但不是同一批会话。
- 回退 12 个月验证集只剩 2 场，最强基线还从历史曲线变成历史中位数。
- 历史恢复曲线数值更低，但样本少且恢复结束语义仍有疑问。

**优化方向：** 只做队列清单、恢复窗审计、扩样和前向回测，不在 4 场上调参。

### EXP-08：原结构轻量调参

- 任务 1：`max_features` 从 0.8 调至 1.0，验证 ΔMAE 为 −0.168，三个滚动切分平均 ΔMAE 为 −0.130、2/3 同向，按协议阈值冻结为后续对照配置；但原切分为 +0.099，配对区间跨 0，不能宣称已最终稳定提升。
- 任务 2：验证最优是 `leaf_6`，MAE 9.772；近似并列池里进入滚动复核的是叶数更少的 `leaf_24`，MAE 9.793。两者都没有通过替换阈值，保留 256 棵、leaf=12、depth=13、max_features=0.8。
- 任务 3：候选验证改善不足 0.1，滚动平均改善不足 0.1，保留 48 棵原参数。
- 本实验为补做，已有 EXP-09～15 结果不回溯改写。完整证据见 `EXP-08_light_tuning/README.md` 和 `adoption_summary.csv`。

### 特征与模型替换

- 因果负荷：验证改善 0.110，历史开发只改善 0.036，暂不替换。
- PLS_8：验证期改善没有跨期复现，暂不替换手工特征。
- HistGB：局部结果略好，但没有滚动证据，不能凭验证集替换。
- HRR：截至当前提供的数据与协议，未获得可靠 HRmax，不能用默认 220−年龄补造。
- 任务 1 名义锁定 107 列，其中 6 列按契约恒缺失。日表 RHR 覆盖高，不等于 v1 已验证可用。
- EXP-02 证明的是归档回读一致。当前代码重训是另一套口径，不能写成从零重训逐点相同。
- EXP-15 选型在 0.1 bpm 并列时按固定家族优先级保留，不按“更简单”挑选。Huber 在尺度检查后把迭代上限提到 8000，三个任务都已收敛；未收敛候选不进入选型。
- 前一分钟参照：h=1 时等于 persistence，是合法下一分钟基线；h=2～30 只作事后对照。不要以全面打败 previous_minute 为目标。
- 任务 1 的 h=1 主对照是历史开练曲线。历史开发 h=1 上，模型 12.66，persistence 18.14，历史曲线 11.78。

---

## 5. 修改数据或代码时的注意事项

1. 不要直接用新数据覆盖 `data/` 后跳过 EXP-00。输入哈希变化时，`check_env.py` 会主动失败，这是防止误用数据版本的闸门。
2. 如果确实要更换数据版本，先记录新 SHA256，再决定是否有意更新 `EXPECTED`，并在实验记录中写明版本变化。
3. 特征必须满足预测时点 as-of：不能用未来配速、整场统计或尚未结束的日汇总。
4. 验证集用于选型，历史开发集用于解释和复核，不能反复用历史开发集挑模型。
5. 最终确认必须冻结配置后使用新的前向数据，不能把多轮历史开发结果当独立测试。
6. P001 与 W001 的样本口径不同，场次数和结论不能横向混比。

---

## 6. 目录结构

```text
DAY 1/
├── README.md                 # 本文件
├── README_original.md        # 原实验包说明
├── EXP-00_env_manifest/      # 输入与环境
├── EXP-01_sample_audit/      # 样本对账
├── EXP-02_v1_reproduce/      # v1 复现
├── EXP-03_06_stability/      # EXP-03～06 联合运行目录
├── EXP-03_eval_baselines/    # 强基线与误差指标
├── EXP-04_seed_stability/    # 种子稳定性
├── EXP-05_tree_count/        # 树数量
├── EXP-06_rolling_splits/    # 滚动切分
├── EXP-07_strong_baselines/  # 强基线裁决图
├── EXP-08_light_tuning/      # 原结构轻量调参与冻结配置
├── EXP-09_feature_contract/  # 特征契约
├── EXP-10_task2_causal_load/ # 因果负荷
├── EXP-11_hrr_audit/         # HRR 审计
├── EXP-12_task1_curves/      # 历史开练曲线
├── EXP-13_recovery_baselines/# 恢复基线
├── EXP-14_pca_ablation/      # 消融与 PCA/PLS
├── EXP-15_classical_models/  # 七类传统模型
├── SYNTHESIS/                # 跨实验总图与解释
├── PROVENANCE/               # 图片脚本溯源清单
├── REPORT/                   # 当前 v2 汇报、全图集，以及旧版和更新前备份
├── analysis/                 # 当天的统计、误差、效率与图片复核脚本
├── code/                     # 共享实验代码
├── data/                     # 原始分钟表和日表
├── archive/                  # v1 归档模型与点表
├── manifests/                # 输入占位与说明
├── requirements.txt
└── run_all.py
```

**推荐阅读方式：先看 `REPORT/`，再按实验目录抽查 CSV，最后用 `PROVENANCE/` 对图片和脚本逐一核对。**
