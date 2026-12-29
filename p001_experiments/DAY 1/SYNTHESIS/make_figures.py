"""Cross-experiment figures that compare results and explain anomalous sessions."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import MINUTE, load_modules

OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
_, engine = load_modules()

BG, INK, GREEN, ORANGE, MUTED, LINE = "#F7F5F0", "#202622", "#1F5A4C", "#C76435", "#737970", "#D5D8D0"
BLUE, BLACK = "#1872B6", "#222222"
plt.rcParams.update({
    "font.sans-serif": engine.plt.rcParams["font.sans-serif"],
    "axes.unicode_minus": False,
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.edgecolor": LINE,
    "font.size": 10,
})

FAMILY_COLOR = {
    "Ridge": "#4C78A8", "Huber": "#72B7B2", "ElasticNet": "#54A24B",
    "ExtraTrees": "#1872B6", "RandomForest": "#F58518",
    "HistGB_squared": "#E45756", "HistGB_absolute": "#B279A2",
}
SPORT_NAME = {
    1: "爬楼", 2: "登山", 3: "骑行", 4: "跑步", 5: "走路",
    9: "游泳", 13: "站立", 128: "乒乓球", 140: "力量训练",
}
DEVICE_NAME = {
    1342803375: "3375",
    2366947533: "7533",
    1324526237: "6237",
    2365703010: "3010",
}


def save(fig, name):
    fig.savefig(FIG / name, dpi=180, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def dual_period_scatter():
    val = pd.read_csv(PACKAGE / "EXP-15_classical_models" / "validation_comparison.csv")
    test = pd.read_csv(PACKAGE / "EXP-15_classical_models" / "test_comparison.csv")
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.8))
    for ax, task in zip(axes, (1, 2, 3)):
        v = val[val.task == task].set_index("family")
        t = test[test.task == task].set_index("family")
        for family in v.index:
            ax.scatter(
                v.loc[family, "practical_model_mae"], t.loc[family, "practical_model_mae"],
                s=52, color=FAMILY_COLOR[family], zorder=3, label=family,
            )
        lo = min(v.practical_model_mae.min(), t.practical_model_mae.min()) - 0.5
        hi = max(v.practical_model_mae.max(), t.practical_model_mae.max()) + 0.6
        ax.plot([lo, hi], [lo, hi], color=MUTED, linewidth=1, linestyle="--")
        ax.set(title=f"任务 {task}", xlabel="验证集 MAE（bpm）", ylabel="历史开发集 MAE（bpm）")
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        ax.grid(alpha=0.25, color=LINE)
    axes[0].legend(frameon=False, fontsize=7, loc="upper left")
    fig.suptitle("验证集更好，不等于换到后期也更好", fontsize=13, color=INK)
    fig.text(
        0.5, -0.02,
        "点在对角线上方：后期误差变大。任务 1 验证集选中 RandomForest，历史开发集却是 ExtraTrees 更好。任务 3 开发集只有 4 场。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "01_val_vs_development_scatter.png")


def rolling_forest():
    roll = pd.read_csv(PACKAGE / "EXP-06_rolling_splits" / "rolling_summary.csv")
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.8), sharex=False)
    folds = ["F0_original", "F1_back_6m", "F2_back_12m"]
    labels = ["原切分", "回退 6 个月", "回退 12 个月"]
    for ax, task in zip(axes, (1, 2, 3)):
        z = roll[roll.task == task].set_index("fold").loc[folds]
        y = np.arange(len(folds))[::-1]
        colors = [GREEN if d < -0.1 else ORANGE for d in z.delta_vs_baseline]
        ax.axvline(0, color=INK, linewidth=1)
        ax.axvline(-0.1, color=LINE, linewidth=1, linestyle="--")
        span = max(1.4, float(np.abs(z.delta_vs_baseline).max()) + 0.9)
        ax.set_xlim(-span, span)
        for i, rec in enumerate(z.itertuples()):
            ax.plot([0, rec.delta_vs_baseline], [y[i], y[i]], color=colors[i], linewidth=2)
            ax.scatter(rec.delta_vs_baseline, y[i], c=colors[i], s=56, zorder=3)
            ax.text(
                rec.delta_vs_baseline, y[i] + 0.28,
                f"{rec.delta_vs_baseline:+.2f}   {int(rec.sessions)}场",
                ha="center", va="bottom", fontsize=8, color=INK,
            )
        ax.set_yticks(y, labels)
        ax.set_ylim(-0.7, 2.85)
        ax.set(title=f"任务 {task}", xlabel="模型 MAE - 最强简单基线（bpm）")
        ax.grid(axis="x", alpha=0.25, color=LINE)
        ax.tick_params(axis="y", pad=8)
    fig.suptitle("滚动切分：负值表示 ExtraTrees 更好", fontsize=13, color=INK)
    fig.text(
        0.5, -0.04,
        "任务 1 只在原切分超过历史开练曲线。任务 2 三个时期都更好。任务 3 回退 12 个月的对照变成历史中位数，所以 -5.91 不能和另外两个切分直接比。HistGB、因果负荷和 PLS 本轮没有做滚动切分。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "02_rolling_delta_forest.png")


def load_minutes():
    m = pd.read_csv(MINUTE)
    m["minute"] = m.minute_start_ms // 60000
    return m.sort_values("minute")


def session_slice(minutes, start, lo, hi):
    sl = minutes[(minutes.minute >= lo) & (minutes.minute <= hi)].copy()
    idx = pd.Index(range(lo, hi + 1), name="minute")
    sl = sl.drop_duplicates("minute").set_index("minute").reindex(idx).reset_index()
    sl["rel"] = sl.minute - start
    return sl


def device_label(code):
    if pd.isna(code):
        return None
    code = int(code)
    return DEVICE_NAME.get(code, str(code)[-4:])


def session_mae(points: pd.DataFrame) -> float:
    z = points[points.practical_mask & points.group.eq("running")].copy()
    z["ae"] = (z.model - z.actual).abs()
    session_step = z.groupby(["sid", "step"]).ae.mean()
    return float(session_step.groupby("step").mean().mean())


def trajectory(task, sid, title, note, filename, pred_note):
    points = pd.read_csv(PACKAGE / "EXP-02_v1_reproduce" / f"task_{task}" / "test_points.csv")
    z = points[points.sid == sid].copy()
    session_all = session_mae(z)
    start, end = int(z.start.iloc[0]), int(z.end.iloc[0])
    minutes = load_minutes()
    lo = start - 10
    hi = max(end + 30, int(z.target_min.max()) + 2)
    sl = session_slice(minutes, start, lo, hi)

    if task == 2:
        first_c = int(z.c.min())
        pred = z[z.c == first_c].sort_values("step")
        later = z[z.c != first_c]
        first_mae = session_mae(pred)
        title = (
            f"异常场次 {sid}｜任务 2 从开场预测｜"
            f"全场次多窗口 MAE {session_all:.2f}；开场窗口 MAE {first_mae:.2f} bpm"
        )
        note = (
            f"这场只持续 19 分钟。心率先升到 125，后几分钟掉到 65-75，步数下降并缺测，运动码仍是跑步。"
            f"浅蓝色线是后面两个窗口的模型预测。图题同时给出全场次多窗口 MAE {session_all:.2f} 和开场窗口 MAE {first_mae:.2f}。"
        )
    else:
        pred = z.sort_values("step")
        later = z.iloc[0:0]
        title = f"异常场次 {sid}｜任务 {task} {'开练前' if task == 1 else '结束后'}预测｜MAE {session_all:.2f} bpm"

    if task == 1:
        sl = sl[sl.rel <= (end - start + 8)]
    fig, axes = plt.subplots(
        4, 1, figsize=(11.4, 9.6), sharex=True,
        gridspec_kw={"height_ratios": [1.45, 1.0, 0.72, 0.95]},
    )
    ax = axes[0]
    ax.axvspan(0, end - start, color=BLUE, alpha=0.07, label="会话区间")
    pred_lo = int(pred.target_min.min() - start)
    pred_hi = int(pred.target_min.max() - start)
    ax.axvspan(pred_lo, pred_hi, color=ORANGE, alpha=0.06, label="本图预测窗口")
    if task == 3:
        ax.axvline(end - start, color=ORANGE, linewidth=1, linestyle="--")
    ax.plot(sl.rel, sl.hr_bpm, color=BLACK, linewidth=2.0, label="实测心率")
    if len(later):
        for _, g in later.groupby("c"):
            ax.plot(g.target_min - start, g.model, color=BLUE, alpha=0.18, linewidth=1)
    ax.plot(pred.target_min - start, pred.model, color=BLUE, linewidth=2.0, label=pred_note)
    ax.plot(pred.target_min - start, pred.persistence, color=ORANGE, linewidth=1.6, label="持久性")
    ax.plot(pred.target_min - start, pred.previous_minute, color=GREEN, linewidth=1.6, label="前一分钟参照")
    ax.set_ylabel("心率（bpm）")
    handles, labels_ = ax.get_legend_handles_labels()
    fig.legend(handles, labels_, frameon=False, ncol=3, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, 1.02))
    ax.grid(alpha=0.25, color=LINE)
    ax.set_title(title, loc="left", fontsize=12, pad=18)

    ax = axes[1]
    ax.plot(sl.rel, sl.steps, color=GREEN, linewidth=1.8, label="步数")
    ax.set_ylabel("步数")
    ax2 = ax.twinx()
    ax2.plot(sl.rel, sl.distance_m, color=ORANGE, linewidth=1.5, label="距离")
    ax2.set_ylabel("距离（m）")
    ax2.tick_params(colors=MUTED)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.grid(alpha=0.25, color=LINE)

    ax = axes[2]
    sport = sl.sport_type_merged
    ax.step(sl.rel, sport, where="mid", color=INK, linewidth=1.6)
    ticks = sorted({int(v) for v in sport.dropna().unique()})
    ax.set_yticks(ticks)
    ax.set_yticklabels([SPORT_NAME.get(v, str(v)) for v in ticks])
    ax.set_ylabel("运动码")
    ax.grid(alpha=0.25, color=LINE)

    ax = axes[3]
    hr_codes = [int(v) for v in sl.hr_deviceCode.dropna().unique()]
    act_codes = [int(v) for v in sl.act_deviceCode.dropna().unique()]
    ytick, ylabels = [], []
    for i, code in enumerate(hr_codes):
        mask = sl.hr_deviceCode.eq(code)
        ax.scatter(sl.loc[mask, "rel"], np.full(mask.sum(), 2.2 - i * 0.35), s=16, color=BLUE, alpha=0.9)
        ytick.append(2.2 - i * 0.35)
        ylabels.append("心率 " + (device_label(code) or str(code)))
    for i, code in enumerate(act_codes):
        mask = sl.act_deviceCode.eq(code)
        ax.scatter(sl.loc[mask, "rel"], np.full(mask.sum(), 1.1 - i * 0.28), s=16, color=GREEN, alpha=0.9)
        ytick.append(1.1 - i * 0.28)
        ylabels.append("活动 " + (device_label(code) or str(code)))
    miss_hr = sl.hr_bpm.isna()
    miss_steps = sl.steps.isna()
    if miss_hr.any():
        ax.scatter(sl.loc[miss_hr, "rel"], np.full(miss_hr.sum(), 0.15), marker="x", color=ORANGE, s=22)
    if miss_steps.any():
        ax.scatter(sl.loc[miss_steps, "rel"], np.full(miss_steps.sum(), -0.15), marker="x", color=MUTED, s=22)
    ytick.extend([0.15, -0.15])
    ylabels.extend(["心率缺测", "步数缺测"])
    ax.set_yticks(ytick, ylabels)
    ax.set_ylabel("设备 / 缺测")
    ax.set_xlabel("相对开练的分钟")
    ax.grid(alpha=0.25, color=LINE)
    fig.text(0.5, -0.01, note, ha="center", fontsize=9, color=MUTED)
    save(fig, filename)


def coverage():
    man = pd.read_csv(PACKAGE / "EXP-06_rolling_splits" / "fold_manifest.csv")
    fig, axes = plt.subplots(1, 3, figsize=(12.8, 4.6))
    folds = ["F0_original", "F1_back_6m", "F2_back_12m"]
    labels = ["原切分", "回退6个月", "回退12个月"]
    x = np.arange(len(folds))
    for ax, task in zip(axes, (1, 2, 3)):
        z = man[man.task == task].set_index("fold").loc[folds]
        ax.bar(x - 0.25, z.train_sessions, 0.25, label="训练场次", color=GREEN)
        ax.bar(x, z.val_sessions, 0.25, label="验证场次", color=BLUE)
        ax.bar(x + 0.25, z.dev_sessions, 0.25, label="开发场次", color=ORANGE)
        for i, rec in enumerate(z.itertuples()):
            ax.text(i + 0.25, rec.dev_sessions + 1.5, f"{int(rec.dev_windows)}窗", ha="center", fontsize=8, color=INK)
        ax.set_xticks(x, labels)
        ax.set_title(f"任务 {task}")
        ax.set_ylabel("场次")
        ax.grid(axis="y", alpha=0.25, color=LINE)
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("每个切分实际用了多少场、多少窗口", fontsize=13, color=INK)
    fig.text(
        0.5, -0.03,
        "任务 3 原切分开发集只有 4 场。回退后开发场次变成 16 和 40，比较的不是同一批恢复会话。任务 3 回退 12 个月的验证集只剩 2 场。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "04_split_coverage.png")


def causal_load():
    t = pd.read_csv(PACKAGE / "EXP-10_task2_causal_load" / "task2_load_ablation.csv")
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    splits = ["validation", "historical_development"]
    labels = ["验证集", "历史开发集"]
    x = np.arange(len(splits))
    locked = [float(t[(t.variant == "locked") & (t.split == s)].mae.iloc[0]) for s in splits]
    load = [float(t[(t.variant == "locked_plus_causal_load") & (t.split == s)].mae.iloc[0]) for s in splits]
    ax.bar(x - 0.18, locked, 0.36, label="锁定特征", color=BLUE)
    ax.bar(x + 0.18, load, 0.36, label="加上截至当前负荷", color=ORANGE)
    for i, (a, b) in enumerate(zip(locked, load)):
        ax.text(i, max(a, b) + 0.03, f"改善 {a - b:.3f} bpm", ha="center", fontsize=9, color=INK)
    ax.set_xticks(x, labels)
    ax.set_ylim(9.4, 11.7)
    ax.set_ylabel("MAE（bpm）")
    ax.set_title("任务 2 因果负荷：验证期刚过线，后期几乎没兑现")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25, color=LINE)
    fig.text(0.5, -0.02, "验证集改善 0.110 bpm，历史开发集只剩 0.036 bpm。没有滚动切分，所以先不替换锁定特征。", ha="center", fontsize=9, color=MUTED)
    save(fig, "05_causal_load_two_periods.png")


def pca_pls():
    t = pd.read_csv(PACKAGE / "EXP-14_pca_ablation" / "feature_selection_comparison.csv")
    fig, axes = plt.subplots(1, 3, figsize=(13.0, 4.6))
    for ax, task in zip(axes, (1, 2, 3)):
        val = t[(t.task == task) & (t.split == "validation")]
        locked = float(val[val.variant == "locked"].mae.iloc[0])
        ax.axhline(locked, color=BLUE, linestyle="--", label="锁定特征")
        for method, color in (("PCA", ORANGE), ("PLS", GREEN)):
            xs, ys = [], []
            for k in (2, 4, 8):
                row = val[val.variant == f"{method}_{k}"]
                if len(row):
                    xs.append(k)
                    ys.append(float(row.mae.iloc[0]))
            ax.plot(xs, ys, marker="o", color=color, label=method)
        ax.set(title=f"任务 {task} 验证集", xlabel="成分数", ylabel="MAE（bpm）", xticks=[2, 4, 8])
        ax.grid(alpha=0.25, color=LINE)
        ax.legend(frameon=False, fontsize=8)
    fig.suptitle("PCA / PLS 在验证集上的成分数曲线", fontsize=13, color=INK)
    fig.text(0.5, -0.03, "任务 1、2 的 PLS_8 验证集更好。任务 3 降维没有超过锁定特征。", ha="center", fontsize=9, color=MUTED)
    save(fig, "06_pca_pls_components.png")

    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    labels, locked, pls = [], [], []
    for task in (1, 2, 3):
        dev = t[(t.task == task) & (t.split == "historical_development")]
        labels.append(f"任务 {task}")
        locked.append(float(dev[dev.variant == "locked"].mae.iloc[0]))
        row = dev[dev.variant == "PLS_8"]
        pls.append(float(row.mae.iloc[0]) if len(row) else np.nan)
    x = np.arange(3)
    ax.bar(x - 0.18, locked, 0.36, label="锁定特征", color=BLUE)
    ax.bar(x[:2] + 0.18, pls[:2], 0.36, label="PLS_8", color=ORANGE)
    ax.text(2, locked[2] + 0.25, "验证集未选出\n降维方案", ha="center", fontsize=8, color=MUTED)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 18)
    ax.set_ylabel("历史开发集 MAE（bpm）")
    ax.set_title("验证集最好的 PLS_8，拿到后期没有稳定更好")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25, color=LINE)
    fig.text(0.5, -0.03, "任务 1 开发集 PLS_8 为 9.78，锁定特征为 9.55。任务 2 两者几乎一样。任务 3 验证集没有选出降维方案。", ha="center", fontsize=9, color=MUTED)
    save(fig, "06b_pca_pls_development.png")


def availability():
    t = pd.read_csv(PACKAGE / "EXP-09_feature_contract" / "feature_availability_matrix.csv")
    labels = {
        "minute.hr_bpm": "分钟心率",
        "minute.steps": "分钟步数",
        "minute.distance_m": "分钟距离",
        "minute.altitude_m": "分钟海拔",
        "daily.rhr_median": "日静息心率",
        "daily.sleep_duration_min": "日睡眠时长",
        "daily.night_rmssd_median": "夜间 RMSSD",
        "HRmax": "最大心率",
    }
    t = t.copy()
    t["coverage"] = np.where(t.n > 0, t.non_null / t.n, 0.0)
    t["label"] = t.field.map(labels).fillna(t.field)
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    colors = [GREEN if bool(u) else ORANGE for u in t.used_in_v1]
    ax.barh(t.label[::-1], t.coverage[::-1], color=colors[::-1])
    for y, rec in enumerate(t.iloc[::-1].itertuples()):
        ax.text(min(rec.coverage + 0.02, 0.98), y, f"{rec.non_null}/{rec.n}" if rec.n else "无来源", va="center", fontsize=8, color=INK)
    ax.set_xlim(0, 1.18)
    ax.set_xlabel("非空比例")
    ax.set_title("字段能不能用：绿=已进入 v1，橙=本轮不用")
    ax.grid(axis="x", alpha=0.25, color=LINE)
    fig.text(
        0.5, -0.04,
        "日表静息心率覆盖高，但 v1 锁定列按契约恒缺失。夜间 RMSSD 只有 75/1465 天。截至当前提供的数据与协议，未获得可靠最大心率，所以 HRR 停做。距离和海拔覆盖与步数相同，但 v1 没用；EXP-10 只把截至当前的负荷当候选。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "07_feature_availability.png")


def efficiency():
    test = pd.read_csv(PACKAGE / "EXP-15_classical_models" / "test_comparison.csv")
    rows = []
    for rec in test.itertuples():
        path = PACKAGE / "EXP-15_classical_models" / rec.family / f"task_{rec.task}" / "model.joblib"
        rows.append({
            "task": rec.task,
            "family": rec.family,
            "practical_model_mae": rec.practical_model_mae,
            "seconds": rec.seconds,
            "model_size_mb": path.stat().st_size / 1e6 if path.exists() else np.nan,
        })
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "efficiency.csv", index=False, encoding="utf-8-sig")
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.8))
    for ax, task in zip(axes, (1, 2, 3)):
        z = t[t.task == task]
        for rec in z.itertuples():
            size = 40 + 90 * (0 if pd.isna(rec.model_size_mb) else rec.model_size_mb)
            ax.scatter(
                rec.seconds, rec.practical_model_mae, s=size, color=FAMILY_COLOR[rec.family],
                alpha=0.85, zorder=3, label=rec.family,
            )
        ax.set(title=f"任务 {task}", xlabel="训练秒数", ylabel="历史开发 MAE（bpm）")
        ax.grid(alpha=0.25, color=LINE)
    handles, labels_ = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels_, frameon=False, fontsize=8, loc="upper center", ncol=7, bbox_to_anchor=(0.5, 1.02))
    fig.suptitle("精度、训练耗时和模型大小：点越大，文件越大", fontsize=13, color=INK, y=1.08)
    fig.text(
        0.5, -0.14,
        "训练秒数是本机训练加预测的实测约值，不是部署延迟。HistGB 文件更小。任务 2 上 HistGB_squared 的 MAE 略低于 ExtraTrees，但优势不到稳定替换的程度，而且没有做滚动切分。任务 1 仍是 ExtraTrees 更准。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "08_accuracy_time_size.png")


def tuning_decision():
    log = pd.read_csv(PACKAGE / "EXP-08_light_tuning" / "hyperparameter_log.csv")
    selection = pd.read_csv(PACKAGE / "EXP-08_light_tuning" / "validation_selection.csv")
    adoption = pd.read_csv(PACKAGE / "EXP-08_light_tuning" / "adoption_summary.csv")
    fig, axes = plt.subplots(1, 3, figsize=(12.8, 4.8))
    for ax, task in zip(axes, (1, 2, 3)):
        z = log[log.task == task].sort_values("mae")
        selected = selection[selection.task == task].iloc[0].selected_variant
        val_best = z.iloc[0].variant
        colors = []
        for variant in z.variant:
            if variant == "locked":
                colors.append(BLUE)
            elif variant == selected:
                colors.append(GREEN)
            elif variant == val_best:
                colors.append(ORANGE)
            else:
                colors.append("#2F6F8F")
        y = np.arange(len(z))[::-1]
        ax.barh(y, z.delta_vs_locked, color=colors, height=0.68)
        ax.axvline(0, color=INK, linewidth=1)
        ax.set_yticks(y, z.variant)
        span = max(0.12, float(z.delta_vs_locked.abs().max()) + 0.06)
        ax.set_xlim(-span, span)
        decision_label = {1: "冻结为后续对照", 2: "保留 locked", 3: "保留 locked"}
        ax.set_title(f"任务 {task}｜{decision_label[task]}")
        ax.set_xlabel("候选 MAE - locked（bpm）")
        ax.grid(axis="x", alpha=0.25, color=LINE)
    fig.suptitle("EXP-08：验证最优和滚动复核候选不是同一个", fontsize=13, color=INK)
    fig.text(
        0.5, -0.05,
        "负值表示候选比 locked 更好。蓝=locked，橙=验证最优，绿=进入滚动复核的候选。任务 2 验证最优是 leaf_6，滚动复核的是 leaf_24。任务 1 只冻结为后续对照，不替换主方案。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "09_tuning_decision.png")


def huber_convergence():
    huber = pd.read_csv(PACKAGE / "EXP-15_classical_models" / "huber_convergence.csv")
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    split_label = {"validation": "验证", "refit": "重拟合"}
    labels, values, colors = [], [], []
    for rec in huber.itertuples():
        labels.append(f"任务 {int(rec.task)}\n{split_label.get(rec.split, rec.split)}")
        values.append(int(rec.n_iter))
        colors.append(GREEN if rec.converged else ORANGE)
    x = np.arange(len(labels))
    ax.bar(x, values, color=colors, width=0.68)
    for i, value in enumerate(values):
        ax.text(i, value + 40, str(value), ha="center", fontsize=8)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, max(values) * 1.18)
    ax.set_ylabel("Huber 迭代次数")
    ax.set_title("Huber 在尺度检查后已收敛")
    ax.grid(axis="y", alpha=0.25, color=LINE)
    fig.text(
        0.5, -0.05,
        "旧汇报写任务 3 Huber 未收敛，与当前诊断不符。三个任务验证和重拟合都已收敛；未收敛候选不进入选型。任务 3 仍因只有 4 场而不发布。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "10_huber_convergence.png")


def write_readmes():
    (OUT / "README.md").write_text(
        """# 跨实验总图

各 EXP 已经分别给出模型曲线、种子、树数量、基线、滚动切分、消融、Bias/P90 和误差分布。这里不再重复那些图。这组图只回答三件事：不同结果能不能互相印证，结论建立在多少样本上，以及最差的场次到底错在哪里。

图的风格对齐闭环评估 PPT：米色底、中文标题、每张图下面用一句话写原因。数字来自已交付 CSV 和 v1 逐点预测，不重新训练。

## 先看哪几张

1. `figures/03_trace_task1_sid62431.png`、`03_trace_task2_sid64029.png`、`03_trace_task3_sid64029.png`：异常场次逐分钟证据。
2. `figures/02_rolling_delta_forest.png`：改善能不能跨时期复现。
3. `figures/01_val_vs_development_scatter.png`：验证集更好，后期是否还更好。
4. `figures/04_split_coverage.png`：每个结论背后有多少场、多少窗口。

其余图解释特征、降维、成本、EXP-08 调参决策和 Huber 收敛。

## 这些图合在一起说明什么

- 任务 2 的 ExtraTrees 在三个滚动切分上都超过历史开练曲线，这是目前最稳的模型结论。
- 任务 1 只在原切分上超过历史曲线，换时期后简单曲线更好。不能把原测试集上的小幅优势写成稳定结论。
- 任务 1 验证集选中 RandomForest，历史开发集却是 ExtraTrees 更好。验证期更好，不等于后期更好。
- PLS_8 和因果负荷都在验证集上刚过 0.1 bpm，拿到历史开发集后没有同样改善。
- 任务 3 原切分开发集只有 4 场。任务 3 的模型排序不能当成已经解决。
- 最大误差不是平均意义上的“模型差一点”，而是个别场次的心率轨迹和训练时见过的跑步曲线对不上。

## 本轮没有画的图

HistGB、因果负荷和 PLS 没有做滚动切分，所以森林图只比较 ExtraTrees 和最强简单基线。设备切换分层、GAP 1/3/5/10、心率覆盖 70/80/90、任务 3 结束确认延迟，都要重新构造样本，不能只靠现有预测表。

## 2026-12-23 修正

- 异常轨迹 MAE 改为从 `test_points.csv` 动态计算，不再在调用处写死。
- 任务 2 图题同时写出全场次多窗口 MAE 38.99 和开场窗口 MAE 34.53。
- 复现命令同时给出 `p001_experiments/` 和 `DAY 1/` 两种路径。
- `efficiency.csv` 由本脚本读取 EXP-15 秒数和 `model.joblib` 文件大小后生成。训练秒数是本机实测约值，不是部署延迟。
- 特征可用性图注明：日表静息心率覆盖高，但 v1 锁定列按契约恒缺失。
- 本轮只重画综合图，没有重训模型。
- 补了 EXP-08 调参决策图和 Huber 收敛图。旧汇报里“任务 3 Huber 未收敛”已经过时。

## 复现

在 `p001_experiments/` 下执行：

```bash
.venv/bin/python "DAY 1/SYNTHESIS/make_figures.py"
```

若当前目录已经是 `DAY 1/`，也可以运行 `.venv/bin/python SYNTHESIS/make_figures.py`。

需要先有 EXP-02、EXP-06、EXP-08、EXP-09、EXP-10、EXP-14、EXP-15 的结果表。`run_all.py` 会在这些实验之后自动画这组图。
""",
        encoding="utf-8",
    )
    (FIG / "README.md").write_text(
        """# 总图说明

每张图只回答一个问题。下面用简单的话写原因。

## 2026-12-23 修正

轨迹图的 MAE 现在由脚本从逐点表计算。任务 2 标题同时给出全场次多窗口 MAE 和开场窗口 MAE，避免把 38.99 读成开场窗口自己的误差。

## 01 验证集—历史开发集散点图

问的是：验证期更好的模型，换到后期是否还更好。

任务 1 里 RandomForest 验证集最好，所以按规则被选中；到历史开发集，ExtraTrees 的 MAE 更低。这说明原切分对模型排序敏感。任务 2 所有模型都在对角线上方，后期整体更难；树模型挤在一起，线性模型略差。任务 3 开发集只有 4 场，点的位置不能当成稳定排序。

## 02 滚动切分 ΔMAE 森林图

问的是：ExtraTrees 相对最强简单基线的改善，能不能在别的时期重复出现。

负值表示模型更好。任务 1 原切分是 -0.28 bpm，回退 6 个月变成 +0.26，回退 12 个月变成 +0.86。任务 2 三个切分都是负的，大约好 0.8 到 1.4 bpm。任务 3 原切分模型更差，后两个切分看起来更好，但场次从 4 变成 16 和 40，不是同一批会话。图上同时标了开发场次。

HistGB、因果负荷和 PLS 没有滚动结果，这张图不能替它们说话。

## 03 异常场次逐分钟轨迹

问的是：MAE 很高，到底是生理变化、设备问题、缺测、运动码，还是模型按平常跑步去套一场不像平常跑步的记录。

`sid=62431` 任务 1 MAE 由 `test_points.csv` 动态计算，约 40.52 bpm。2026-06-02 19:36 这场被标成跑步，前 30 分钟步数大约 110 到 119，距离大约 85 米/分钟，看起来像在慢跑。心率却停在 100 到 110，只有第 5 分钟到过 123。模型按平常跑步把心率抬到 145 左右。持久性停在开练前的 88，前一分钟参照能跟上实测。两块心率设备几乎每分钟切换。第 29、30 分钟步数掉下去，心率掉到 79 和 71，运动码仍是跑步。这不是缺测造成的主误差，而是这场心率水平和模型学到的跑步曲线对不上，同时存在设备切换。

`sid=64029` 任务 2 全场次多窗口 MAE 约 38.99 bpm，开场窗口 MAE 约 34.53 bpm。图上粗线是开场窗口，标题同时写出两种口径。2026-07-06 20:17 这场只有 19 分钟。前 12 分钟心率升到 125，步数大约 110。随后步数掉到 50、27、缺测、0，心率掉到 72、68、65，运动码仍是跑步。模型从开场就预测 124 到 139，没有跟上这次骤降。设备没有切换。后几分钟步数缺测，但心率还在。图上第三、四栏分别画运动码，以及设备和缺测。

同一场进入任务 3 后，MAE 约 21.45 bpm。心率没有停在恢复低位，而是回到 80 到 116，中间到过 116。模型按恢复曲线预测 65 到 68。所以任务 3 的高误差和任务 2 是同一件事：这场在记录上结束后，人并没有按“跑完就恢复”走。

只看 MAE 排行榜看不出这些原因。后续要修的是：低心率但仍被标成跑步的场次、运动码晚结束、以及结束后心率再次升高的恢复样本。

## 04 样本量与窗口覆盖

问的是：滚动结论建立在多少场上，任务 3 是不是总在同一批会话上比较。

任务 1 开发场次从 31 增到 61、93。任务 2 从 44 场 / 614 窗增到 86 场 / 1285 窗、138 场 / 2097 窗。任务 3 从 4 场增到 16、40 场。任务 3 回退 12 个月时验证集只剩 2 场，不能用来选型。

## 05 因果负荷双期增量

问的是：验证集改善 0.110 bpm，为什么历史开发集只剩 0.036 bpm。

加上截至当前的距离、爬升和步数后，验证集刚过 0.1 bpm 线，后期几乎没有同样的改善。小幅验证优势没有在另一时期兑现，所以先保留锁定特征。

## 06 PCA / PLS

问的是：降维是验证期偶然获益，还是稳定改善；PCA 和 PLS 哪个更值得留。

验证集上 PLS 通常好于 PCA。任务 1、2 的 PLS_8 验证集最好。拿到历史开发集后，任务 1 的 PLS_8 比锁定特征差 0.23 bpm，任务 2 几乎一样。任务 3 验证集没有选出降维方案。所以不替换手工特征。

## 07 特征可用性

问的是：为什么 HRR、RMSSD、整场计划字段不能用，现有字段哪些可用。

分钟心率覆盖约 84%。步数、距离、海拔大约只有 40% 分钟非空。日表静息心率覆盖高，但任务 1 的 6 个锁定列按契约恒缺失，不能把日表覆盖写成 v1 已验证可用。睡眠大部分可用。夜间 RMSSD 只有 75 天。截至当前提供的数据与协议，未获得可靠最大心率，不能用 220 减年龄去造 HRR。距离和海拔本轮没有进入 v1，因为任务 1 发生在开练前，任务 2 若用整场总量会泄漏未来。

## 08 精度—耗时—模型大小

问的是：多出来的精度是否值得训练时间和存储。

点越大，模型文件越大。训练秒数来自 EXP-15 的本机实测约值，`efficiency.csv` 由本脚本读取这些秒数和 `model.joblib` 文件大小后自动生成。线性模型又快又小，但任务 1、2 明显更不准。HistGB 文件大约 0.18 MB，ExtraTrees 在任务 2 大约 3.9 MB。任务 2 上 HistGB_squared 的历史开发 MAE 略低，但没有滚动切分，也没有超过“稳定替换”所需的证据。任务 1 仍是 ExtraTrees 更准。

## 09 EXP-08 调参决策

问的是：验证最优和进入滚动复核的候选是不是同一个，最终有没有替换主方案。

任务 2 验证最优是 leaf_6，滚动复核的是 leaf_24，不能把两者写成一行。任务 1 达到形式阈值，但原切分反向且配对区间跨 0，只冻结为后续对照。任务 2/3 保留 locked。

## 10 Huber 收敛

问的是：旧汇报里的 Huber 未收敛是否还成立。

尺度检查后把 max_iter 提到 8000，三个任务的验证和重拟合都已收敛。未收敛候选不进入选型。任务 3 仍因只有 4 场而不发布。
""",
        encoding="utf-8",
    )


def main():
    dual_period_scatter()
    rolling_forest()
    trajectory(
        1, 62431,
        "",
        "这场被标成跑步，步数也像慢跑，但心率停在 100 左右。模型按平常跑步抬到 145。两块心率设备几乎每分钟切换。",
        "03_trace_task1_sid62431.png",
        "模型",
    )
    trajectory(
        2, 64029,
        "",
        "",
        "03_trace_task2_sid64029.png",
        "模型（开场窗口）",
    )
    trajectory(
        3, 64029,
        "",
        "同一场结束后心率回到 80–116，并没有按恢复曲线掉下去。模型却预测在 66 附近。",
        "03_trace_task3_sid64029.png",
        "模型",
    )
    coverage()
    causal_load()
    pca_pls()
    availability()
    efficiency()
    tuning_decision()
    huber_convergence()
    write_readmes()
    print("SYNTHESIS figures done")


if __name__ == "__main__":
    main()
