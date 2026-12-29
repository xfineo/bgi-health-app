"""Write README files for the EXP deliverable tree."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
FAMILIES = (
    "Ridge", "Huber", "ElasticNet", "ExtraTrees",
    "RandomForest", "HistGB_squared", "HistGB_absolute",
)
TASK_NAME = {1: "运动前", 2: "运动中", 3: "运动后恢复"}
MODEL_NOTE = {
    "Ridge": "带 L2 正则的线性模型，使用与 v1 相同的步长基函数。",
    "Huber": "稳健线性模型。特征已按 Ridge 设计矩阵标准化。先检查尺度和收敛，再把 max_iter 提到 8000；未收敛候选不进入选型。",
    "ElasticNet": "同时带 L1 和 L2 的线性模型。",
    "ExtraTrees": "与 v1 相同的极端随机树，作为本次重训对照。",
    "RandomForest": "随机森林，树深和叶节点设置与 ExtraTrees 对齐。",
    "HistGB_squared": "直方图梯度提升，训练目标是平方误差。",
    "HistGB_absolute": "直方图梯度提升，训练目标是绝对误差，更接近 MAE。",
}


def read_segments(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def fmt(value: float) -> str:
    return f"{value:.2f}"


def figure_readme(title: str, segments: pd.DataFrame, mae: pd.DataFrame, task: int, extra: str) -> str:
    running = mae[mae.group.eq("running")]
    overall = float(running.model_mae.mean())
    persist = float(running.persistence_mae.mean())
    early = float(segments.loc[segments.segment.eq("1-5"), "model_mae"].iloc[0])
    late = float(segments.loc[segments.segment.eq("21-30"), "model_mae"].iloc[0])
    lines = [
        f"# {title}",
        "",
        "这两张图沿用前人 v1 的标准，只回答两个问题：误差随预测步长怎么变，以及预测心率曲线是否跟上实测。",
        "",
        "## 文件",
        "",
        "- `mae.png`：逐预测步会话等权 MAE。蓝线是模型，橙线是持久性基线，绿线是前一分钟参照。",
        "- `hr_quantiles.png`：各会话心率中位数和 P25–P75 分位带。分位带表示场次之间的离散，不是置信区间。",
        "",
        "## 这组图说明什么",
        "",
        f"- 历史开发评估集上，30 步会话等权 MAE 为 {fmt(overall)} bpm，持久性基线为 {fmt(persist)} bpm。",
        f"- 第 1–5 分钟 MAE 为 {fmt(early)} bpm，第 21–30 分钟为 {fmt(late)} bpm。",
    ]
    if task == 1:
        lines.append("- 任务 1 要看模型能否跟上开练后心率上升。持久性基线停在开练前心率，所以橙线会远离实测。")
        if overall > 15:
            lines.append("- 这个模型的中位预测曲线整体高于实测平台，说明线性步长曲线没有学到这名跑者开练后的心率水平。")
        else:
            lines.append("- 这个模型的中位曲线在上升段之后贴近实测平台；后 10 分钟误差回升，和 v1 的形态一致。")
    elif task == 2:
        lines.append("- 任务 2 的持久性基线已经比较强，因为运动中心率变化慢。模型要看的是它是否在 1–30 分钟都低于橙线。")
        lines.append("- 误差随步长上升是正常现象。若后段仍低于持久性，说明模型没有在长步长上退回基线。")
    else:
        lines.append("- 任务 3 历史开发评估集主分析只有 4 场，逐步曲线会大幅抖动。这张图只能看形状，不能用来宣布某个模型更好。")
    lines.extend(["", extra, "", "配套数字在同级目录的 `test_mae_by_step.csv`、`test_mae_by_segment.csv` 和 `test_hr_quantiles.csv`。", ""])
    return "\n".join(lines)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main() -> None:
    # DAY 1/README.md is the maintained entry document. Do not overwrite it here.
    write(ROOT / "README_original.md", """# P001 实验交付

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

Windows 把 `.venv/bin/python` 换成 `.venv\\Scripts\\python.exe`。

`run_all.py` 会按编号顺序重跑全部已交付实验并重写 README。全流程会重新训练多组模型，大约需要几十分钟。

## 读结果时的口径

- 选型看验证集。改善不到 0.1 bpm 时按预先写明的规则保留，不事后改口。
- 原测试集已经看过，下文称为历史开发评估集。
- 主指标是会话等权 MAE。Bias、P90 和单场分布用来解释误差结构。
- 前一分钟参照使用了目标分钟之前的实测，只作事后对照。
- 任务 1 的主对照是历史开练曲线，不是 57 bpm 的持久性。
""")

    write(ROOT / "EXP-00_env_manifest/README.md", """# EXP-00 环境、输入指纹与归档边界

## 做了什么

确认后续实验读的是同一份 P001 宽表，并固定依赖版本。本实验不训练模型。

## 交付物

| 文件 | 用途 |
|---|---|
| `check_env.py` | 核对输入哈希并写出环境版本 |
| `plot_input_fingerprint.py` | 画出输入指纹和环境版本 |
| `environment.json` | Python 和库版本 |
| `input_manifest.csv` | 分钟表、日表、任务覆盖表的字节数和 SHA256 |
| `figures/` | 输入是否固定、依赖版本是否登记 |
| `../manifests/sleep_events_stub.csv` | 原 `sleep_events.csv` 不在本压缩包。这个文件只有表头，只为让旧审计代码启动 |

## 结果

分钟表、日表、任务覆盖表的 SHA256 与 v1 `run.json` 一致。依赖版本见 `requirements.txt`：scikit-learn 1.9.1、pandas 2.3.3、numpy 2.5.4。归档 Python 是 3.12.10。

## 2026-12-23 修正

本轮没有改输入文件、哈希闸门或环境脚本。EXP-00 的结论保持不变：后续实验仍必须先通过同一份输入指纹。

后来补了 `plot_input_fingerprint.py`，按汇报 PPT 的画法同时看输入文件大小、SHA256 是否登记，以及 Python 和依赖版本。

## 复现

在压缩包根目录执行：

```bash
.venv/bin/python EXP-00_env_manifest/check_env.py
.venv/bin/python EXP-00_env_manifest/plot_input_fingerprint.py
```
""")

    write(ROOT / "EXP-01_sample_audit/README.md", """# EXP-01 样本、标签与因果审计

## 做了什么

按 v1 规则重建三个任务的样本，并与 `heart_rate_task_coverage.csv` 对账。本实验不训练模型。

## 交付物

| 路径 | 用途 |
|---|---|
| `run_audit.py` | 重建样本并写出对账表 |
| `plot_sample_audit.py` | 画出三个任务的场次、窗口、标签覆盖和跨切分会话 |
| `task_1/sample_audit.csv` | 运动前任务各切分、各预测步的场次数 |
| `task_2/sample_audit.csv` | 运动中任务的场次和窗口数 |
| `task_3/sample_audit.csv` | 恢复任务的基础队列、主训练和主测试场次 |
| `figures/` | 样本对账图 |

## 结果

对账通过。任务 1 为 174 / 34 / 31 场。任务 2 为 288 场 4004 窗、47 场 746 窗、44 场 614 窗。任务 3 主分析为 149 / 15 / 4 场。

睡眠特征只使用起床时刻不晚于预测截点的日表记录。任务 1 和任务 2 的比较没有加入整场 `plan_*` 负荷。

## 2026-12-23 修正

本轮没有改样本规则、标签或切分。对账数字保持不变。睡眠窗口覆盖已在 `code/data_dist/data.md` 按任务和 split 分开写，不再和日覆盖 93.9% 混用。

后来补了 `plot_sample_audit.py`。图回答的是 PPT 里的问题：三个任务的会话、窗口、标签和预测截点是否对账一致。任务 3 主分析仍是 149 / 15 / 4 场。

## 复现

在压缩包根目录执行：

```bash
.venv/bin/python EXP-01_sample_audit/run_audit.py
.venv/bin/python EXP-01_sample_audit/plot_sample_audit.py
```

审计失败时脚本会停止。`EXP-15_classical_models/run_classical_compare.py` 训练前也会再做同样的审计。
""")

    write(ROOT / "EXP-02_v1_reproduce/README.md", """# EXP-02 原 v1 模型复现

## 做了什么

分两级核对 v1：

1. 用归档 `test_points.csv` 重算 MAE。
2. 重新加载 `model_running.joblib`，在重建样本上预测，并与归档逐点比较。

## 交付物

| 路径 | 用途 |
|---|---|
| `run_reproduce.py` | 重算归档指标、重载模型并出图 |
| `plot_archive_reload.py` | 画出归档 MAE 重算差和模型回读逐点差 |
| `archived_test_recheck.csv` | 归档逐点表重算的 MAE 与 `run.json` 的差 |
| `archived_model_reload.csv` | 重新加载模型后的逐点最大绝对差 |
| `figures/archive_mae_and_reload.png` | 归档 MAE 与回读核对总图 |
| `task_1/` `task_2/` `task_3/` | 逐步指标、分位表、分段表和标准图 |

每个 `task_*` 目录包含 `test_points.csv`、`test_mae_by_step.csv`、`test_hr_quantiles.csv`、`test_mae_by_segment.csv` 和 `figures/`。

## 结果

三个任务的 MAE 重算差为 0。重新加载模型后，逐点最大绝对差为 0。这证明的是**归档回读一致**。

任务 1 / 2 / 3 的归档 intersection MAE 分别是 9.443、11.343、16.064。EXP-03 的 practical MAE 分别是 9.571、11.369、15.638。两套数字口径不同，不能交叉比较。

当前代码从训练集重拟合，属于**当前代码重训口径**。它没有被本实验证明与归档模型逐点完全相同。任务 3 的 seed=42 重训结果已经说明这两件事不是同一件事，不能只用随机种子解释。

## 2026-12-23 修正

- 把复现结论改写成“归档回读一致”，不再写成从零重训逐点一致。
- 归档 intersection MAE 9.443 / 11.343 / 16.064 与 EXP-03 practical MAE 9.571 / 11.369 / 15.638 分开写。
- 本轮没有重跑归档模型，逐点差仍为 0。

## 复现

在压缩包根目录执行：

```bash
.venv/bin/python EXP-02_v1_reproduce/run_reproduce.py
.venv/bin/python EXP-02_v1_reproduce/plot_archive_reload.py
```

图由归档逐点预测重画，不重新训练。归档模型在 `archive/v1/task_1`、`task_2`、`task_3`。
""")

    for task in (1, 2, 3):
        segments = read_segments(ROOT / f"EXP-02_v1_reproduce/task_{task}/test_mae_by_segment.csv")
        mae = pd.read_csv(ROOT / f"EXP-02_v1_reproduce/task_{task}/test_mae_by_step.csv")
        write(
            ROOT / f"EXP-02_v1_reproduce/task_{task}/figures/README.md",
            figure_readme(
                f"EXP-02 任务 {task} {TASK_NAME[task]} 图",
                segments,
                mae,
                task,
                "这组图来自归档 v1 逐点预测，用来确认复现后的曲线与前人结果一致。",
            ),
        )
        write(
            ROOT / f"EXP-02_v1_reproduce/task_{task}/README.md",
            f"""# EXP-02 任务 {task} {TASK_NAME[task]}

本目录保存归档 v1 在历史开发评估集上的标准输出。

- `test_points.csv`：逐点实测、模型、持久性、前一分钟参照
- `test_mae_by_step.csv`：逐步 MAE 和有效场数
- `test_mae_by_segment.csv`：1–5、6–10、11–15、16–20、21–30 分钟分段 MAE
- `test_hr_quantiles.csv`：分位曲线数据
- `figures/`：标准图和读图说明
""",
        )

    write(ROOT / "EXP-15_classical_models/README.md", """# EXP-15 传统模型对照

这是导师要求的传统模型比较。特征、样本、切分和会话权重与 v1 锁定方案相同。这里只改模型家族，不改特征。模型选择理由见根目录 README。

## 目录

每个模型一个子目录：`Ridge`、`Huber`、`ElasticNet`、`ExtraTrees`、`RandomForest`、`HistGB_squared`、`HistGB_absolute`。

每个模型目录下再按 `task_1`、`task_2`、`task_3` 分开。

| 文件 | 用途 |
|---|---|
| `validation_comparison.csv` | 验证集总 MAE，用于选型 |
| `test_comparison.csv` | 历史开发评估集总 MAE，只报告 |
| `validation_selection.csv` | 按 0.1 bpm 容差和固定家族优先级得到的验证集选择 |
| `convergence_diagnostics.csv` | 各家族的迭代次数、是否收敛和特征尺度 |
| `huber_convergence.csv` | Huber 收敛诊断 |
| `decision.md` | 是否替换 v1 的决定 |
| `figures/` | 三个任务的跨模型逐步 MAE 对照图 |
| `run_classical_compare.py` | 训练七个传统模型并写出指标 |
| `export_figures.py` | 按前人标准重画各模型图和跨模型对照图 |
| `plot_classical_selection.py` | 画出验证选型、历史开发 MAE 和 Huber 收敛 |

## 每个任务目录里有什么

- `model.joblib`：训练加验证后重拟合的模型
- `model_validation_fit.joblib`：只在训练集上拟合、用于验证集选型的模型
- `validation_points.csv`、`validation_mae_by_step.csv`、`validation_hr_quantiles.csv`
- `test_points.csv`、`test_mae_by_step.csv`、`test_hr_quantiles.csv`、`test_mae_by_segment.csv`
- `figures/mae.png`、`figures/hr_quantiles.png`、`figures/README.md`

## 复现单个模型的测试预测

在压缩包根目录执行：

```bash
.venv/bin/python - <<'PY'
import joblib
bundle = joblib.load("EXP-15_classical_models/ExtraTrees/task_1/model.joblib")
print(bundle["model_name"], bundle["fit_sessions"], bundle["features"][:5])
PY
```

完整重跑见根目录 `README.md`：

```bash
.venv/bin/python EXP-15_classical_models/run_classical_compare.py
.venv/bin/python EXP-15_classical_models/export_figures.py
.venv/bin/python EXP-15_classical_models/plot_classical_selection.py
```

## 当前决定

不替换 v1。选型只看验证集 practical MAE；差距小于 0.1 bpm 时按固定家族优先级保留靠前的模型：Ridge → Huber → ElasticNet → ExtraTrees → RandomForest → HistGB_squared → HistGB_absolute。未收敛候选不进入选型。任务 1 验证集选中 RandomForest，但历史开发评估集上 ExtraTrees 更好。任务 2 的 HistGB 与 ExtraTrees 在验证集上相差不到 0.1 bpm，按固定优先级保留 ExtraTrees。任务 3 样本太少。

## 2026-12-23 修正

- 选型规则改写成固定家族优先级，不再写“并列取更简单的模型”。
- `decision.md` 分开写归档 intersection MAE 和 practical MAE。
- Huber 先检查标准化尺度，再把 `max_iter` 从 2000 提到 8000，并保存 `huber_convergence.csv`。三个任务都已收敛；未收敛候选不进入选型。
- 本轮只重跑了 Huber。其他六个家族的模型和比较表保持原结果。收敛后验证集选型仍是任务 1 RandomForest、任务 2 ExtraTrees、任务 3 Huber。任务 3 只有 4 场，Huber 入选不构成替换。
- 诊断见 `huber_diagnosis.md`。
""")

    write(ROOT / "EXP-15_classical_models/figures/README.md", """# EXP-15 跨模型对照图

逐步 MAE 图只比较历史开发评估集，用来看误差出现在哪一段，不用来改验证集选型。另有 `validation_selection_mae.png`、`development_family_mae.png` 和 `huber_convergence.png`。旧汇报里的“Huber 未收敛”已经过时：三个任务的验证和重拟合都已收敛。

## `task_1_mae_by_step.png`

开练前任务里，持久性基线在 50–60 bpm，所有模型都远低于它。树模型和 HistGB 集中在下方，线性模型从第 5 分钟后停在 15–25 bpm。RandomForest 验证集最好，但这张后期曲线上 ExtraTrees 和归档 v1 更低。任务 1 的主要差距是模型家族，不是某一步的偶然波动。

## `task_2_mae_by_step.png`

运动中任务里，各模型曲线靠得很近，并且都低于持久性基线。HistGB 平方误差和 RandomForest 在多数步长上略低于 ExtraTrees，但验证集差距小于 0.1 bpm。这张图支持“继续保留 ExtraTrees，并把 HistGB 留作滚动切分复核”，不支持当场换模型。

## `task_3_mae_by_step.png`

恢复任务的曲线上下跳动，因为主分析只有 4 场。线性模型在部分后段看起来更低，树模型在另一些步长更低。这种图不能支持模型替换。
""")

    val = pd.read_csv(ROOT / "EXP-15_classical_models/validation_comparison.csv")
    test = pd.read_csv(ROOT / "EXP-15_classical_models/test_comparison.csv")
    for family in FAMILIES:
        model_dir = ROOT / "EXP-15_classical_models" / family
        rows = []
        for task in (1, 2, 3):
            v = val[(val.task == task) & (val.family == family)].iloc[0]
            t = test[(test.task == task) & (test.family == family)].iloc[0]
            rows.append(
                f"| {task} {TASK_NAME[task]} | {fmt(v.practical_model_mae)} | {fmt(t.model_mae)} | {fmt(t.practical_model_mae)} | {fmt(t.persistence_mae)} |"
            )
            segments = read_segments(model_dir / f"task_{task}/test_mae_by_segment.csv")
            mae = pd.read_csv(model_dir / f"task_{task}/test_mae_by_step.csv")
            write(
                model_dir / f"task_{task}/figures/README.md",
                figure_readme(
                    f"{family} 任务 {task} {TASK_NAME[task]} 图",
                    segments,
                    mae,
                    task,
                    f"模型说明：{MODEL_NOTE[family]}",
                ),
            )
            write(
                model_dir / f"task_{task}/README.md",
                f"""# {family} / 任务 {task} {TASK_NAME[task]}

验证集 practical MAE：{fmt(v.practical_model_mae)} bpm。  
历史开发评估集 intersection MAE：{fmt(t.model_mae)} bpm。  
历史开发评估集 practical MAE：{fmt(t.practical_model_mae)} bpm。  
同一切分持久性 MAE：{fmt(t.persistence_mae)} bpm。

`model_validation_fit.joblib` 只用于核对验证集。`model.joblib` 是训练加验证后的重拟合模型，对应本目录的测试图和测试表。

加载示例见上一级实验 README。
""",
            )
        write(
            model_dir / "README.md",
            f"""# {family}

{MODEL_NOTE[family]}

| 任务 | 验证 practical MAE | 历史开发 intersection MAE | 历史开发 practical MAE | 持久性 MAE |
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

子目录 `task_1`、`task_2`、`task_3` 保存该模型在对应任务上的模型文件、逐点预测、逐步指标和标准图。

## 2026-12-23 修正

{"本轮重跑了 Huber，并记录收敛诊断。三个任务都已收敛，验证集选型没有变化。" if family == "Huber" else "本轮没有重跑该家族。比较表补了历史开发 practical MAE 列，原 intersection 数字保持不变。"}
""",
        )


if __name__ == "__main__":
    main()
