"""Write README files for EXP-03 through EXP-14 follow-up experiments."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def fmt(x) -> str:
    return f"{float(x):.2f}"


def fig_readme(title: str, meaning: str) -> str:
    return f"""# {title}

{meaning}

图只回答一个问题。配套数字在上一级目录的 CSV 里。
"""


def main() -> None:
    metrics = pd.read_csv(ROOT / "EXP-03_eval_baselines/metrics_comparison.csv")
    wins = pd.read_csv(ROOT / "EXP-03_eval_baselines/session_win_rate.csv")
    worst = pd.read_csv(ROOT / "EXP-03_eval_baselines/worst_sessions.csv")
    slices = pd.read_csv(ROOT / "EXP-03_eval_baselines/error_slices.csv")
    seeds = pd.read_csv(ROOT / "EXP-04_seed_stability/seed_summary.csv")
    trees = pd.read_csv(ROOT / "EXP-05_tree_count/tree_count_comparison.csv")
    rolling = pd.read_csv(ROOT / "EXP-06_rolling_splits/rolling_summary.csv")
    load = pd.read_csv(ROOT / "EXP-10_task2_causal_load/task2_load_ablation.csv")
    curves = pd.read_csv(ROOT / "EXP-12_task1_curves/task1_curve_baselines.csv")
    recovery = pd.read_csv(ROOT / "EXP-13_recovery_baselines/recovery_baseline_report.csv")
    pca = pd.read_csv(ROOT / "EXP-14_pca_ablation/feature_selection_comparison.csv")

    def dev(task, method):
        z = metrics[(metrics.task == task) & (metrics.split == "historical_development") & (metrics.method == method)]
        return z.iloc[0]

    t1, t2, t3 = dev(1, "v1_extratrees"), dev(2, "v1_extratrees"), dev(3, "v1_extratrees")
    c1, c2, c3 = dev(1, "historical_curve"), dev(2, "historical_curve"), dev(3, "historical_curve")

    write(ROOT / "EXP-03_eval_baselines/README.md", f"""# EXP-03 评估协议、强基线与非 MAE 指标

## 为什么做

导师指出只报 MAE 会让结论显得单调。本实验在不改模型的前提下，把评估钉死：主指标仍是 practical 会话等权 MAE，同时报告 Bias、P50/P90 绝对误差、单场 MAE 分布和会话胜率。可部署基线只用预测时点之前的信息。前一分钟参照继续只作事后对照。

## 可部署基线

- `persistence`：最近有效心率水平延续
- `historical_median`：拟合集各预测步残差中位数
- `recent5_median`：最近 5 场残差中位数
- `historical_curve`：拟合集各预测步心率中位数，任务 1 和任务 3 的强简单曲线
- `damped_trend`：当前 15 分钟斜率的阻尼外推

## 历史开发评估集结果

| 任务 | v1 MAE | v1 Bias | v1 P90 | 最强简单基线 | 基线 MAE |
|---|---:|---:|---:|---|---:|
| 1 | {fmt(t1.mae)} | {fmt(t1.bias)} | {fmt(t1.p90_ae)} | historical_curve | {fmt(c1.mae)} |
| 2 | {fmt(t2.mae)} | {fmt(t2.bias)} | {fmt(t2.p90_ae)} | historical_curve | {fmt(c2.mae)} |
| 3 | {fmt(t3.mae)} | {fmt(t3.bias)} | {fmt(t3.p90_ae)} | historical_curve | {fmt(c3.mae)} |

任务 1 不能再只拿 57 bpm 的持久性证明模型有效。历史开练曲线已经到 {fmt(c1.mae)} bpm，v1 只再低 {fmt(c1.mae - t1.mae)} bpm。任务 1 的 Bias 为 {fmt(t1.bias)}，说明平均误差之外还有轻度高估。任务 2 模型仍明显好于历史曲线。任务 3 历史曲线 {fmt(c3.mae)} 低于 v1 的 {fmt(t3.mae)}，但只有 4 场，只能说明简单恢复曲线值得保留为对照。

会话胜率见 `session_win_rate.csv`。最差单场见 `worst_sessions.csv`。任务 1 最差一场 MAE 为 {fmt(worst[worst.task==1].session_mae.max())} bpm，平均 MAE 会被这类场次拉动。

## 2026-12-23 修正

本轮没有重跑评估。表中的 v1 MAE 是 practical 口径：9.57 / 11.37 / 15.64。它和 EXP-02 的归档 intersection MAE 9.443 / 11.343 / 16.064 不是同一套数字。前一分钟参照继续只作事后对照。

## 复现

```bash
.venv/bin/python EXP-03_eval_baselines/run_eval.py
```
""")

    for task in (1, 2, 3):
        write(
            ROOT / f"EXP-03_eval_baselines/task_{task}/figures/README.md",
            fig_readme(
                f"EXP-03 任务 {task} 图",
                "这四张图分别看：模型是否真的超过强基线，是否系统高估或低估，尾部难场有多差，以及单场误差是否被少数会话主导。",
            ),
        )

    s1, s2, s3 = seeds.iloc[0], seeds.iloc[1], seeds.iloc[2]
    write(ROOT / "EXP-04_seed_stability/README.md", f"""# EXP-04 ExtraTrees 随机种子稳定性

## 为什么做

EXP-15 里任务 1 的 RandomForest 与 ExtraTrees 验证集只差 0.148 bpm，任务 2 的 HistGB 与 ExtraTrees 只差 0.091 bpm。如果只改种子就能走出 0.1 bpm，这些差距就不能解释成模型更好。

## 设置

锁定 v1 特征，ExtraTrees 48 棵，只改 `random_state` 为 0、1、42。不挑选最好的种子。

## 结果

| 任务 | 验证 MAE 均值 | 三种子极差 | 是否不超过 0.1 bpm |
|---|---:|---:|---|
| 1 | {fmt(s1.val_mae_mean)} | {fmt(s1.val_mae_range)} | {"是" if s1.stable_within_0_1 else "否"} |
| 2 | {fmt(s2.val_mae_mean)} | {fmt(s2.val_mae_range)} | {"是" if s2.stable_within_0_1 else "否"} |
| 3 | {fmt(s3.val_mae_mean)} | {fmt(s3.val_mae_range)} | {"是" if s3.stable_within_0_1 else "否"} |

任务 2 稳定。任务 1 和任务 3 的种子极差超过 0.1 bpm，所以任务 1 上小于该幅度的模型替换不能成立。下一步看 EXP-05 增加树数能否把方差压下来。

本实验比较的是当前代码重训口径下的种子波动。它不能解释归档回读与当前代码重训之间的差异；那两件事要分开写。

## 2026-12-23 修正

本轮没有重跑种子实验。说明里补了一句：种子波动属于当前代码重训口径，不能用来解释归档回读与重训结果的差异。

## 复现

```bash
.venv/bin/python EXP-04_seed_stability/run_seeds.py
```
""")
    for task in (1, 2, 3):
        write(ROOT / f"EXP-04_seed_stability/task_{task}/figures/README.md",
              fig_readme(f"EXP-04 任务 {task} 图", "三条曲线是同一模型的三个种子。曲线分开，说明逐步 MAE 也受随机性影响。"))

    r1, r2, r3 = trees.iloc[0], trees.iloc[1], trees.iloc[2]
    write(ROOT / "EXP-05_tree_count/README.md", f"""# EXP-05 树数量与方差

## 为什么做

EXP-04 若不稳定，先增加树数，而不是改特征或换模型。

## 结果

| 任务 | 48 棵极差 | 256 棵极差 | 48 棵均值 | 256 棵均值 | 是否改用 256 |
|---|---:|---:|---:|---:|---|
| 1 | {fmt(r1.range_48)} | {fmt(r1.range_256)} | {fmt(r1.mean_48)} | {fmt(r1.mean_256)} | {"是" if r1.adopt_256 else "否"} |
| 2 | {fmt(r2.range_48)} | {fmt(r2.range_256)} | {fmt(r2.mean_48)} | {fmt(r2.mean_256)} | {"是" if r2.adopt_256 else "否"} |
| 3 | {fmt(r3.range_48)} | {fmt(r3.range_256)} | {fmt(r3.mean_48)} | {fmt(r3.mean_256)} | {"是" if r3.adopt_256 else "否"} |

采纳规则预先写明：验证集种子极差下降，且均值变化不超过 0.1 bpm。没有同时满足就保留 48 棵。

## 2026-12-23 修正

本轮没有重跑树数量实验。任务 1、2 仍采用 256 棵，任务 3 仍保留 48 棵。这些数字属于当前代码重训口径。

## 复现

先完成 EXP-04，再运行：

```bash
.venv/bin/python EXP-05_tree_count/run_trees.py
```
""")
    for task in (1, 2, 3):
        write(ROOT / f"EXP-05_tree_count/task_{task}/figures/README.md",
              fig_readme(f"EXP-05 任务 {task} 图", "这张图看 256 棵树时三个种子的验证集逐步 MAE 是否收拢。"))

    t1_beats = int(rolling[rolling.task == 1].beats_baseline.sum())
    t2_beats = int(rolling[rolling.task == 2].beats_baseline.sum())
    write(ROOT / "EXP-06_rolling_splits/README.md", f"""# EXP-06 滚动前向时间切分

## 为什么做

原切分只给出一个后期窗口。把训练结束和验证结束的日期向前滚动 6 个月、12 个月，队列终点仍固定在 2026-11-16，避免后期场次掉出三个集合。看 ExtraTrees 是否在别的时期也超过最强简单基线。

## 结果

任务 1 只在原切分上超过历史开练曲线，另外两个切分上历史曲线更好，3 个切分里只赢了 {t1_beats} 次。任务 1 不能再写成稳定优于简单曲线。任务 2 三个切分都超过历史曲线，赢了 {t2_beats} 次。任务 3 样本随切分变化很大，只作观察。

本实验属于当前代码重训口径。EXP-02 证明的是归档回读一致，不能把滚动切分里的重训数字写成与归档模型逐点相同。

明细在 `rolling_summary.csv` 和 `fold_manifest.csv`。

## 2026-12-23 修正

本轮没有重跑滚动切分。说明里补了复现口径：滚动结果来自当前代码重训，不能写成与归档模型逐点相同。任务 2 三个切分都超过历史曲线的结论保持不变。

## 复现

```bash
.venv/bin/python EXP-06_rolling_splits/run_rolling.py
```
""")
    for task in (1, 2, 3):
        z = rolling[rolling.task == task]
        beats = int(z.beats_baseline.sum())
        write(ROOT / f"EXP-06_rolling_splits/task_{task}/figures/README.md",
              fig_readme(f"EXP-06 任务 {task} 图",
                         f"三个切分里，模型比最强简单基线低超过 0.1 bpm 的次数是 {beats}/3。柱高只比较同一时期的模型和基线。"))

    write(ROOT / "EXP-09_feature_contract/README.md", """# EXP-09 手工特征与 as-of 契约

## 特征是根据什么手工做的

v1 特征不是随意堆列，而是按预测时刻能拿到的信息分组：

1. **context**：锚点心率、锚点年龄、时刻、星期，以及近 3/5/10/15 分钟心率均值、波动、覆盖和斜率。这些描述“现在人处在什么状态”。
2. **activity**：近窗步数、运动分钟、同编码已观察心率、已运动时长。任务 2 和任务 3 用它们描述本场已经发生的负荷。
3. **daily**：预测日前 1/3/7 天的运动分钟、步数、活动小时、中高强度分钟和静息心率。不用预测当日尚未结束的日汇总。
4. **sleep**：只用起床时刻不晚于预测时刻的日表睡眠。共享 `sleep_events.csv` 与 P001 对不上，所以不用。

锁定结果是：任务 1 用全部四组，共 107 个名义锁定列，其中 6 个按契约恒缺失：`intensity_midhigh_min_prev1d/3d/7d` 和 `rhr_median_prev1d/3d/7d`。这是因为 `audit_background()` 只保留能用分钟表闭环核验的日级字段，其余字段因没有已验证的 as-of 可用性而写成缺失。原始日表 `rhr_median` 覆盖高，不等于 v1 已验证可用。不要把这 6 列直接填回日表数值并覆盖 v1。任务 2 用 context+activity，任务 3 只用 context。任务 1/2 不用整场 `plan_*`，因为预测时本场总时长、均速和爬升还不知道。

## 为什么不先做 PCA

PCA 只能压缩已经构造好的数值列。它不会告诉你某个字段在预测时刻是否可得，也不会处理睡眠可用时刻、切分边界和缺失语义。先把 as-of 契约写清，再在 EXP-14 把 PCA/PLS 当作对照：如果压缩后不能稳定降低 MAE，就继续保留可解释的手工特征。

`night_rmssd_median` 只有 75 天非空，本轮不进模型。HRmax 没有可靠来源，所以不做 HRR。

## 文件

- `feature_dictionary.csv`：逐任务、逐特征的组别、是否进入 v1、缺失率
- `feature_availability_matrix.csv`：原始字段覆盖和可用时刻
- `locked_feature_sets.csv`：三个任务的锁定特征组
- `contract_checks.csv`：锁定列数、窗口数、sleep as-of 和恒缺失列断言
- `plot_feature_contract.py`、`figures/`：锁定组、原始覆盖和缺失率图

脚本通过这些断言后输出 `EXP-09 passed`。

## 2026-12-23 修正

- 写明任务 1 有 107 个名义锁定列，其中 6 列按契约恒缺失。
- 日表 `rhr_median` 覆盖高，不等于 v1 已验证可用；本轮没有把这 6 列填回日表数值。
- 脚本增加锁定列数、窗口数、睡眠 as-of 和恒缺失列断言，并写出 `contract_checks.csv`。
- 本轮重跑了契约脚本，没有重训模型。
- 后来补了 `plot_feature_contract.py`。图回答的是 PPT 里的问题：每个手工特征来自哪里，在预测时点是否真的已经可用。日表 `rhr_median` 当前覆盖是 1447/1465，不是旧汇报里的其他口径。

## 复现

```bash
.venv/bin/python EXP-09_feature_contract/run_contract.py
.venv/bin/python EXP-09_feature_contract/plot_feature_contract.py
```
""")

    lv = load[(load.variant == "locked") & (load.split == "validation")].iloc[0]
    nv = load[(load.variant == "locked_plus_causal_load") & (load.split == "validation")].iloc[0]
    ld = load[(load.variant == "locked") & (load.split == "historical_development")].iloc[0]
    nd = load[(load.variant == "locked_plus_causal_load") & (load.split == "historical_development")].iloc[0]
    write(ROOT / "EXP-10_task2_causal_load/README.md", f"""# EXP-10 任务 2 因果负荷

## 为什么做

v1 文档里，整场 `plan_*` 能让任务 2 变好，但那是回顾性上界。本实验只累计预测截点及以前的距离、爬升、步数和近 5 分钟距离。速度列是累计距离除以已运动分钟，单位是 m/min，字段名为 `load_speed_m_per_min`。旧名 `load_speed_mps` 容易被读成 m/s，已经停用。

## 结果

| 变体 | 验证 MAE | 历史开发 MAE | Bias |
|---|---:|---:|---:|
| 锁定特征 | {fmt(lv.mae)} | {fmt(ld.mae)} | {fmt(ld.bias)} |
| 锁定 + 因果负荷 | {fmt(nv.mae)} | {fmt(nd.mae)} | {fmt(nd.bias)} |

验证集改善 {fmt(lv.mae - nv.mae)} bpm，刚过 0.1 bpm 线；历史开发集只改善 {fmt(ld.mae - nd.mae)} bpm。本轮没有再做滚动切分，所以先保留 v1 锁定特征，把因果负荷记为待复核候选。

## 2026-12-23 修正

- 速度列从 `load_speed_mps` 改名为 `load_speed_m_per_min`，单位是 m/min。
- 重跑后验证 MAE 仍为 9.755，历史开发 MAE 仍为 11.331。因果负荷继续只作待复核候选。

## 复现

```bash
.venv/bin/python EXP-10_task2_causal_load/run_load.py
.venv/bin/python EXP-10_task2_causal_load/plot_causal_load.py
```
""")
    write(ROOT / "EXP-10_task2_causal_load/figures/README.md",
          fig_readme("EXP-10 图", "逐步曲线比较锁定特征和加入截至当前负荷后的 MAE。`causal_load_two_periods.png` 再比较验证集和历史开发集：验证改善 0.110 bpm，后期只剩 0.036 bpm。"))

    write(ROOT / "EXP-11_hrr_audit/README.md", """# EXP-11 HRR 与个人状态审计

静息心率日表覆盖高，但 HRR 需要可靠的最大心率。脚本会扫描当前日表和分钟表的候选列，结果写在 `hrmax_column_scan.csv`。截至当前提供的数据与协议，未获得可靠 HRmax。`rhr_max` 是静息心率窗口最大值，不是运动最大心率。协议禁止默认 220-年龄，所以本实验停在审计，不训练新模型。未找到列不能扩大解释为现实中不存在 HRmax。

日表 `rhr_median` 覆盖高，但 v1 锁定列因缺少已验证 as-of 可用性而恒缺失，本轮不回填。`minute.rest_bpm` 的分母是 P001 分钟表行数，不能和 W001 覆盖横比。`night_rmssd_median` 覆盖过低，同样不进入模型。

## 2026-12-23 修正

- 不再把 `HRmax non_null=0` 写成硬编码结论。脚本扫描日表和分钟表，结果在 `hrmax_column_scan.csv`。
- 扫描只命中 `rhr_max`，它是静息心率窗口最大值，不是运动最大心率。
- 结论改为：截至当前提供的数据与协议，未获得可靠 HRmax。未找到列不能扩大解释为现实中不存在 HRmax。
- 本轮重跑了审计脚本，没有训练 HRR 模型。
- 后来补了 `plot_hrr_audit.py`。图回答的是 PPT 里的问题：静息心率、最大心率和 RMSSD 能否合法支持个人状态特征。日表 `rhr_median` 当前覆盖是 1447/1465，不是旧汇报里的其他口径。

## 复现

```bash
.venv/bin/python EXP-11_hrr_audit/run_audit.py
.venv/bin/python EXP-11_hrr_audit/plot_hrr_audit.py
```
""")

    v1c = curves[curves.method == "v1_extratrees"].iloc[0]
    hc = curves[curves.method == "historical_curve"].iloc[0]
    write(ROOT / "EXP-12_task1_curves/README.md", f"""# EXP-12 任务 1 历史开练曲线

## 为什么做

任务 1 的持久性基线停在开练前心率，误差极大。真正该比的是：不用本场未来配速时，历史开练后 30 分钟曲线能做到哪一步。

## 结果

| 方法 | MAE | Bias | P90 |
|---|---:|---:|---:|
| v1 ExtraTrees | {fmt(v1c.mae)} | {fmt(v1c.bias)} | {fmt(v1c.p90_ae)} |
| 历史开练曲线 | {fmt(hc.mae)} | {fmt(hc.bias)} | {fmt(hc.p90_ae)} |

v1 仍低于历史曲线，但差距只有 {fmt(hc.mae - v1c.mae)} bpm。历史曲线的 Bias 为 {fmt(hc.bias)}，高估更明显。后续若改任务 1，必须继续超过这条曲线，不能只超过持久性。

## 2026-12-23 修正

- 删掉原先读取后未使用的 EXP-03 指标变量，改成前置文件断言：必须存在 EXP-02 任务 1 点表和 EXP-03 的 v1 practical MAE。
- 重跑后 v1 仍为 9.57 bpm，历史开练曲线仍为 9.83 bpm。

## 复现

先完成 EXP-02 和 EXP-03，再运行：

```bash
.venv/bin/python EXP-12_task1_curves/run_curves.py
.venv/bin/python EXP-12_task1_curves/plot_task1_curve_summary.py
```
""")
    write(ROOT / "EXP-12_task1_curves/figures/README.md",
          fig_readme("EXP-12 图", "逐步曲线把持久性、历史曲线和 v1 放在同一尺度上。`task1_curve_mae_bias.png` 再给出整体 MAE 和 Bias：v1 为 9.57，历史曲线为 9.83。"))

    rec_v1 = recovery[recovery.method == "v1_extratrees"].iloc[0]
    rec_hc = recovery[recovery.method == "historical_curve"].iloc[0]
    rec_p = recovery[recovery.method == "persistence"].iloc[0]
    write(ROOT / "EXP-13_recovery_baselines/README.md", f"""# EXP-13 任务 3 恢复基线

历史开发主分析只有 4 场，低于协议建议的观察下限。本实验只比较简单恢复曲线，不训练新的恢复模型，也不做结束确认延迟的效果宣称。

| 方法 | MAE | Bias | P90 |
|---|---:|---:|---:|
| v1 ExtraTrees | {fmt(rec_v1.mae)} | {fmt(rec_v1.bias)} | {fmt(rec_v1.p90_ae)} |
| 持久性 | {fmt(rec_p.mae)} | {fmt(rec_p.bias)} | {fmt(rec_p.p90_ae)} |
| 历史恢复曲线 | {fmt(rec_hc.mae)} | {fmt(rec_hc.bias)} | {fmt(rec_hc.p90_ae)} |

v1 的 Bias 为 {fmt(rec_v1.bias)}，是明显低估。历史曲线在这 4 场上更好，但样本太少，不能据此替换模型。

## 2026-12-23 修正

本轮没有重跑恢复基线，也没有在 4 场上调参。结论保持：历史恢复曲线只作观察，不能替换模型。

## 复现

```bash
.venv/bin/python EXP-13_recovery_baselines/run_recovery.py
.venv/bin/python EXP-13_recovery_baselines/plot_recovery_summary.py
```
""")
    write(ROOT / "EXP-13_recovery_baselines/figures/README.md",
          fig_readme("EXP-13 图", "逐步曲线抖动来自 4 场样本。`recovery_mae_bias.png` 给出整体 MAE 和 Bias：历史恢复曲线 12.44，v1 为 15.64。这只能作观察，不能支持模型替换。"))

    write(ROOT / "EXP-14_pca_ablation/README.md", """# EXP-14 分组消融与 PCA / PLS

## 为什么做

手工特征是否必要，要用消融和降维来回答。本实验在锁定手工特征上做两件事：拿掉某一组特征，看哪一组真有贡献；再把数值列压成 2/4/8 个 PCA 或 PLS 成分，看降维能否更好。所有填补、标准化和降维都只在拟合集上估计。锚点和运动编码保留。

## 怎么读

先看验证集 `feature_selection_comparison.csv`。代码只把验证集最优变体与 locked 拿到历史开发集复核，不是把所有改善 ≥0.1 bpm 的变体都送去后期。因此任务 1 的 PLS_4、任务 2 的 PLS_4 即使验证集过线，也没有进入开发集，这不是漏跑。任务 1 和任务 2 的 PLS_8 是验证集最优，但历史开发集没有同样改善，所以不替换手工特征。PCA 若只是接近原特征，就保留手工特征，因为手工特征还能解释。逐步开发集曲线在 `task_*/development_mae_by_step.csv`。

## 2026-12-23 修正

- 选择规则改写成与代码一致：只把验证集最优变体和 locked 拿到历史开发集。
- 补存 `task_*/development_mae_by_step.csv`。
- 重跑后任务 1、2 的验证集最优仍是 PLS_8，历史开发集仍没有稳定超过锁定特征。

## 复现

```bash
.venv/bin/python EXP-14_pca_ablation/run_pca.py
.venv/bin/python EXP-14_pca_ablation/plot_pca_ablation.py
```
""")
    for task in (1, 2, 3):
        val = pca[(pca.task == task) & (pca.split == "validation")].sort_values("mae")
        locked_mae = float(val[val.variant == "locked"].mae.iloc[0])
        best = val.iloc[0]
        write(ROOT / f"EXP-14_pca_ablation/task_{task}/figures/README.md",
              fig_readme(
                  f"EXP-14 任务 {task} 图",
                  f"验证集锁定特征 MAE 为 {fmt(locked_mae)} bpm，验证集最优变体是 {best.variant}，MAE 为 {fmt(best.mae)} bpm。图上画的是锁定特征和该最优变体在历史开发集上的逐步曲线。",
              ))

    # Fill task-level PCA numbers into the EXP-14 README.
    lines = ["| 任务 | 验证集 locked MAE | 验证集最优变体 | 最优 MAE | 相对 locked |",
             "|---|---:|---|---:|---:|"]
    for task in (1, 2, 3):
        val = pca[(pca.task == task) & (pca.split == "validation")]
        locked_mae = float(val[val.variant == "locked"].mae.iloc[0])
        best = val.sort_values("mae").iloc[0]
        lines.append(f"| {task} | {fmt(locked_mae)} | {best.variant} | {fmt(best.mae)} | {fmt(locked_mae - best.mae)} |")
    text = (ROOT / "EXP-14_pca_ablation/README.md").read_text(encoding="utf-8")
    text = text.replace("## 怎么读", "## 验证集结果\n\n" + "\n".join(lines) + "\n\n## 怎么读")
    write(ROOT / "EXP-14_pca_ablation/README.md", text)
    print("follow-up READMEs written")


if __name__ == "__main__":
    main()
