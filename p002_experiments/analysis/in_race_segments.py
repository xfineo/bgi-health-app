"""P001-style as-of lap windows for P002 in-race pace and finish prediction.

One completed Lap is one cutoff. Only current/past laps and earlier races are used.
The target is the next lap pace and device-based remaining finish time. Races, not
windows, are equally weighted in the metrics. No final in-race test is claimed.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

ROOT = Path('/Users/gracelin/BGI copy')
TCX_DIR = ROOT / 'data/data_p002/原始数据/数据'
NS = {'t': 'http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2'}
FULL_DISTANCE_KM = 42.195
MIN_HISTORY = 3

RACE_TCX = {
    '杨凌2025': '481787742668226584_71fb8e9cb6.tcx',
    '太原2025': '481787743741968483_bf53ffeff2.tcx',
    '西安2025': '481787744010403856_7f8417ed4f.tcx',
    '桂林2025': '481787744278839307_5851f53cf3.tcx',
    '瑞丽2026': '481787745084145676_8f36410f3f.tcx',
    '宁波2026': '481787745084145679_c589a7cc7c.tcx',
    '武汉2026': '481787745084145763_70cca7906f.tcx',
    '杨凌半程2026': '481787745352581132_e41a1bb4f4.tcx',
    '烟台2026': '481787746963193870_fc8ed53cce.tcx',
    '北京100_2026': '481787745621016577_3cbb26bc7e.tcx',
    '大连100_2026': '481787745889452036_862257cd1e.tcx',
    '喜马拉雅2026': '481787745889452044_df8b8d6268.tcx',
    '松花湖2026': '481787746694758404_f605755258.tcx',
}
WARMUP_LAPS = {'杨凌2025': 1}
FINAL_CUTOFF_SEC = {
    '杨凌2025': 6.25 * 3600,
    '西安2025': 6.25 * 3600,  # 07:30 start, official finish cutoff 13:45.
    '瑞丽2026': 6 * 3600,
    '武汉2026': 6.25 * 3600,
    '烟台2026': 6 * 3600,
}
METHODS = {
    'cumulative': '累计配速延续',
    'last_lap': '上一公里配速延续',
    'historical': '近3场历史分段曲线',
}
PHASES = ['0–25%', '25–50%', '50–75%', '75–100%']
COLORS = {'cumulative': '#426B78', 'last_lap': '#C76435', 'historical': '#1F5A4C'}


def _float(text):
    try:
        value = float(text)
        return value if np.isfinite(value) else np.nan
    except (TypeError, ValueError):
        return np.nan


def parse_full_marathon_laps(race_id, filename):
    """Read Lap metadata; recover missing duration only from adjacent raw starts."""
    path = TCX_DIR / filename
    root = ET.parse(path).getroot()
    activity = root.find('.//t:Activity', NS)
    if activity is None:
        raise ValueError(f'{race_id}: no Activity in {filename}')
    source_laps = activity.findall('./t:Lap', NS)
    rows = []
    for index, lap in enumerate(source_laps):
        seconds = _float(lap.findtext('./t:TotalTimeSeconds', namespaces=NS))
        distance_m = _float(lap.findtext('./t:DistanceMeters', namespaces=NS))
        start = pd.Timestamp(lap.attrib['StartTime'])
        duration_source = 'lap_total_time_seconds'
        if not np.isfinite(seconds) or seconds <= 0:
            if index + 1 < len(source_laps):
                next_start = pd.Timestamp(source_laps[index + 1].attrib['StartTime'])
                derived = (next_start - start).total_seconds()
                if derived > 0:
                    seconds = derived
                    duration_source = 'derived_from_adjacent_lap_start'
        rows.append({
            'race_id': race_id, 'source_file': filename, 'source_lap_index': index,
            'lap_start_utc': start, 'lap_time_sec': seconds,
            'lap_distance_km': distance_m / 1000 if np.isfinite(distance_m) else np.nan,
            'duration_source': duration_source,
        })
    frame = pd.DataFrame(rows)
    warmup = WARMUP_LAPS.get(race_id, 0)
    frame = frame.iloc[warmup:].copy().reset_index(drop=True)
    frame.insert(1, 'lap_index', np.arange(1, len(frame) + 1))
    frame['warmup_laps_excluded'] = warmup
    frame['quality_status'] = np.where(
        frame.lap_time_sec.gt(0) & frame.lap_distance_km.gt(0),
        'valid_lap_metadata', 'S0_invalid_lap_metadata',
    )
    frame['lap_pace_sec_km'] = frame.lap_time_sec / frame.lap_distance_km
    frame['cumulative_time_sec'] = frame.lap_time_sec.cumsum()
    frame['cumulative_distance_km'] = frame.lap_distance_km.cumsum()
    if frame.quality_status.ne('valid_lap_metadata').any():
        raise ValueError(f'{race_id}: unresolved Lap metadata; stop instead of imputing')
    return frame


def build_lap_ledger(baseline):
    baseline = baseline.copy()
    baseline['date'] = pd.to_datetime(baseline.date)
    full = baseline[baseline.event_type.eq('全程')].sort_values('date')
    parts = []
    for race in full.itertuples():
        if race.race_id not in RACE_TCX:
            continue
        part = parse_full_marathon_laps(race.race_id, RACE_TCX[race.race_id])
        part['date'] = race.date
        part['role'] = race.role
        parts.append(part)
    laps = pd.concat(parts, ignore_index=True)

    coverage = []
    for race in baseline.sort_values('date').itertuples():
        has_tcx = race.race_id in RACE_TCX
        if race.event_type == '全程' and has_tcx:
            status = 'lap_windows_ready'
        elif race.event_type == '全程':
            status = 'no_race_tcx'
        elif has_tcx:
            status = 'linkage_only_not_scored'
        else:
            status = 'no_race_tcx'
        coverage.append({
            'race_id': race.race_id, 'event_type': race.event_type,
            'race_family': race.race_family, 'date': race.date,
            'source_file': RACE_TCX.get(race.race_id, ''),
            'in_race_status': status,
            'note': '主评估限全马；半马与越野不混入全马窗口模型',
        })
    return laps, pd.DataFrame(coverage)


def _history_ratio(history_laps, cutoff_index):
    """Historical next-lap and remaining-time ratios at the same lap cutoff."""
    next_ratios, remaining_ratios, used = [], [], []
    for race_id, group in history_laps:
        if len(group) <= cutoff_index + 1:
            continue
        elapsed = float(group.cumulative_time_sec.iloc[cutoff_index])
        distance = float(group.cumulative_distance_km.iloc[cutoff_index])
        if elapsed <= 0 or distance <= 0:
            continue
        cumulative_pace = elapsed / distance
        next_pace = float(group.lap_pace_sec_km.iloc[cutoff_index + 1])
        remaining = float(group.cumulative_time_sec.iloc[-1] - elapsed)
        next_ratios.append(next_pace / cumulative_pace)
        remaining_ratios.append(remaining / elapsed)
        used.append(race_id)
    return next_ratios, remaining_ratios, used


def make_window_predictions(laps):
    rows = []
    race_groups = [(race_id, g.reset_index(drop=True)) for race_id, g in laps.groupby('race_id', sort=False)]
    for target_id, target in race_groups:
        target_date = target.date.iloc[0]
        history = [(race_id, g) for race_id, g in race_groups if g.date.iloc[0] < target_date]
        if len(history) < MIN_HISTORY:
            continue
        actual_finish = float(target.cumulative_time_sec.iloc[-1])
        for i in range(len(target) - 1):
            elapsed = float(target.cumulative_time_sec.iloc[i])
            distance = float(target.cumulative_distance_km.iloc[i])
            cumulative_pace = elapsed / distance
            last_pace = float(target.lap_pace_sec_km.iloc[i])
            remaining_km = max(0.0, FULL_DISTANCE_KM - distance)
            next_ratios, remaining_ratios, used = _history_ratio(history[-3:], i)
            if len(used) < MIN_HISTORY:
                continue
            historical_next = cumulative_pace * float(np.median(next_ratios))
            historical_finish = elapsed * (1.0 + float(np.median(remaining_ratios)))
            progress = distance / FULL_DISTANCE_KM * 100
            phase_index = min(3, int(progress // 25))
            row = {
                'race_id': target_id, 'date': target_date, 'role': target.role.iloc[0],
                'source_file': target.source_file.iloc[0], 'cutoff_lap': i + 1,
                'completed_distance_km': distance, 'elapsed_sec': elapsed,
                'progress_pct': progress, 'progress_phase': PHASES[phase_index],
                'history_n': len(history), 'history_used': '|'.join(history[j][0] for j in range(len(history)) if history[j][0] in used[-3:]),
                'actual_next_lap_index': i + 2,
                'actual_next_pace_sec_km': float(target.lap_pace_sec_km.iloc[i + 1]),
                'actual_finish_device_sec': actual_finish,
                'actual_remaining_device_sec': actual_finish - elapsed,
                'cumulative_next_pace_pred_sec_km': cumulative_pace,
                'last_lap_next_pace_pred_sec_km': last_pace,
                'historical_next_pace_pred_sec_km': historical_next,
                'cumulative_finish_pred_sec': elapsed + cumulative_pace * remaining_km,
                'last_lap_finish_pred_sec': elapsed + last_pace * remaining_km,
                'historical_finish_pred_sec': historical_finish,
            }
            rows.append(row)
    windows = pd.DataFrame(rows)
    if windows.empty:
        raise ValueError('No forward in-race windows were produced')
    for key in METHODS:
        windows[f'{key}_next_pace_error_sec_km'] = (
            windows[f'{key}_next_pace_pred_sec_km'] - windows.actual_next_pace_sec_km
        )
        windows[f'{key}_finish_error_sec'] = (
            windows[f'{key}_finish_pred_sec'] - windows.actual_finish_device_sec
        )
    return windows


def add_official_cutoffs(windows):
    windows = windows.copy()
    windows['final_cutoff_sec'] = windows.race_id.map(FINAL_CUTOFF_SEC)
    for key in METHODS:
        windows[f'{key}_cutoff_buffer_sec'] = (
            windows.final_cutoff_sec - windows[f'{key}_finish_pred_sec']
        )
    return windows


def summarize_windows(windows):
    rows = []
    scopes = [('overall', '全部赛段', windows)]
    scopes += [('progress_phase', phase, windows[windows.progress_phase.eq(phase)]) for phase in PHASES]
    for scope, phase, subset in scopes:
        for key, method in METHODS.items():
            per_race = subset.groupby('race_id').agg(
                next_mae=(f'{key}_next_pace_error_sec_km', lambda x: x.abs().mean()),
                next_bias=(f'{key}_next_pace_error_sec_km', 'mean'),
                finish_mae_min=(f'{key}_finish_error_sec', lambda x: x.abs().mean() / 60),
                finish_bias_min=(f'{key}_finish_error_sec', lambda x: x.mean() / 60),
                n_windows=('cutoff_lap', 'size'),
            )
            rows.append({
                'method': method, 'scope': scope, 'progress_phase': phase,
                'n_races': len(per_race), 'n_windows': int(per_race.n_windows.sum()),
                'next_pace_mae_sec_km': float(per_race.next_mae.mean()),
                'next_pace_bias_sec_km': float(per_race.next_bias.mean()),
                'finish_mae_min': float(per_race.finish_mae_min.mean()),
                'finish_bias_min': float(per_race.finish_bias_min.mean()),
            })
    return pd.DataFrame(rows)


def make_segment_figures(out_dir, summary):
    plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'Arial Unicode MS', 'SimHei', 'DejaVu Sans']
    for metric, ylabel, filename, title in [
        ('next_pace_mae_sec_km', '下一公里配速 MAE（秒／公里）', 'in_race_next_km_mae.png', '逐公里截点｜下一公里配速误差'),
        ('finish_mae_min', '预计完赛 MAE（分钟）', 'in_race_finish_mae.png', '逐公里截点｜预计完赛误差'),
    ]:
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
        overall = summary[summary.scope.eq('overall')]
        values = [overall[overall.method.eq(name)][metric].iloc[0] for name in METHODS.values()]
        bars = axes[0].bar(list(METHODS.values()), values, color=list(COLORS.values()), width=.58)
        for bar, value in zip(bars, values):
            axes[0].text(bar.get_x() + bar.get_width() / 2, value + max(values) * .025,
                         f'{value:.2f}', ha='center', fontsize=10.5)
        axes[0].set_ylim(0, max(values) * 1.18)
        axes[0].set_ylabel(ylabel)
        axes[0].set_title('全部赛段｜赛事等权')
        axes[0].tick_params(axis='x', rotation=12)
        axes[0].grid(axis='y', alpha=.25)
        for key, name in METHODS.items():
            z = summary[(summary.scope.eq('progress_phase')) & summary.method.eq(name)].set_index('progress_phase').reindex(PHASES)
            axes[1].plot(PHASES, z[metric], marker='o', lw=2, label=name, color=COLORS[key])
        axes[1].set_ylabel(ylabel)
        axes[1].set_title('按比赛进度｜不使用未来赛段')
        axes[1].legend(frameon=False, fontsize=9)
        axes[1].grid(alpha=.25)
        fig.suptitle(title)
        fig.tight_layout()
        fig.savefig(Path(out_dir) / 'figures' / filename, dpi=160)
        plt.close(fig)


def make_full_journey_figure(out_dir, baseline, windows, route):
    """Race-equal aggregate prediction/actual curves with an IQR distribution."""
    plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'Arial Unicode MS', 'SimHei', 'DejaVu Sans']
    baseline = baseline.copy()
    actual_official_col = 'official_time_sec' if 'official_time_sec' in baseline else 'actual_sec'
    distance_col = 'official_actual_distance_km' if 'official_actual_distance_km' in baseline else 'distance_km'
    races = list(dict.fromkeys(windows.race_id))
    pre = baseline[baseline.race_id.isin(races)].copy()
    pre['reference_h'] = pre.m1_pred_pace_sec_km * pre[distance_col] / 3600
    pre['actual_official_h'] = pre[actual_official_col] / 3600

    rows = []
    for cutoff, z in windows.groupby('cutoff_lap'):
        pred = z.historical_finish_pred_sec / 3600
        actual = z.actual_finish_device_sec / 3600
        rows.append({
            'cutoff_lap': cutoff, 'n_races': z.race_id.nunique(),
            'pred_mean': pred.mean(), 'pred_q1': pred.quantile(.25), 'pred_q3': pred.quantile(.75),
            'actual_mean': actual.mean(), 'actual_q1': actual.quantile(.25), 'actual_q3': actual.quantile(.75),
        })
    agg = pd.DataFrame(rows).sort_values('cutoff_lap')
    last = windows.sort_values('cutoff_lap').groupby('race_id').tail(1)
    last_pred = last.historical_finish_pred_sec / 3600
    last_actual = last.actual_finish_device_sec / 3600
    overall_mae = windows.assign(ae=windows.historical_finish_error_sec.abs() / 60).groupby('race_id').ae.mean().mean()
    last_mae = (last_pred - last_actual).abs().mean() * 60

    fig, ax = plt.subplots(figsize=(14, 7.2))
    ax.axvspan(-4, 0, color='#C76435', alpha=.055)
    ax.axvspan(42.195, 45.5, color='#1F5A4C', alpha=.045)
    ax.axvline(0, color='#B8C0BA', lw=.9)
    ax.axvline(42.195, color='#B8C0BA', lw=.9)

    ax.fill_between([-3.5, -.4], pre.actual_official_h.quantile(.25), pre.actual_official_h.quantile(.75), color='#202622', alpha=.08)
    ax.plot([-3.5, -.4], [pre.actual_official_h.mean()] * 2, color='#202622', ls='--', lw=1.8)
    ax.scatter([-2], [pre.reference_h.mean()], color='#C76435', marker='D', s=65, zorder=4)

    ax.fill_between(agg.cutoff_lap, agg.pred_q1, agg.pred_q3, color='#1F5A4C', alpha=.13, label='赛事间 IQR')
    ax.plot(agg.cutoff_lap, agg.pred_mean, color='#1F5A4C', lw=2.4, marker='o', ms=3.5)
    ax.fill_between(agg.cutoff_lap, agg.actual_q1, agg.actual_q3, color='#66716B', alpha=.09)
    ax.plot(agg.cutoff_lap, agg.actual_mean, color='#66716B', ls=':', lw=2.0)

    post_x = {'official': 43.1, 'device': 43.9, 'eta': 44.7}
    ax.vlines(post_x['official'], pre.actual_official_h.quantile(.25), pre.actual_official_h.quantile(.75), color='#202622', lw=5, alpha=.18)
    ax.scatter(post_x['official'], pre.actual_official_h.mean(), color='#202622', marker='s', s=58, zorder=4)
    ax.vlines(post_x['device'], last_actual.quantile(.25), last_actual.quantile(.75), color='#66716B', lw=5, alpha=.20)
    ax.scatter(post_x['device'], last_actual.mean(), color='#66716B', marker='o', s=54, zorder=4)
    ax.vlines(post_x['eta'], last_pred.quantile(.25), last_pred.quantile(.75), color='#1F5A4C', lw=5, alpha=.22)
    ax.scatter(post_x['eta'], last_pred.mean(), color='#1F5A4C', marker='o', s=54, zorder=4)

    ax.text(-2, 1.025, '赛前｜5 场集合', transform=ax.get_xaxis_transform(), ha='center', fontsize=11, color='#C76435')
    ax.text(21, 1.025, '赛中｜逐公里集合 ETA', transform=ax.get_xaxis_transform(), ha='center', fontsize=11, color='#426B78')
    ax.text(43.9, 1.025, '赛后｜末次集合', transform=ax.get_xaxis_transform(), ha='center', fontsize=11, color='#1F5A4C')
    ax.text(.02, .96, '1–41 km：每场截点均为 5 场；42 km：4 场\n阴影与竖线为赛事间四分位范围（IQR）',
            transform=ax.transAxes, va='top', fontsize=10.5, color='#66716B',
            bbox=dict(facecolor='white', edgecolor='none', alpha=.85, pad=4))
    ax.text(.02, .04, f'全窗口预计完赛 MAE：{overall_mae:.2f} 分钟｜末次 ETA MAE：{last_mae:.2f} 分钟',
            transform=ax.transAxes, fontsize=11.5, color='#1F5A4C', fontweight='bold')
    ax.set(xlim=(-4, 45.5), xlabel='已完成 Lap（公里截点）', ylabel='完赛时间（小时）')
    ax.set_xticks([0, 10, 20, 30, 40])
    ax.grid(axis='y', alpha=.22)
    ax.spines[['top', 'right']].set_visible(False)

    handles = [
        Line2D([0], [0], color='#C76435', marker='D', lw=0, markersize=8, label='赛前近3场参考均值（净计时）'),
        Line2D([0], [0], color='#202622', ls='--', marker='s', lw=1.8, label='实际官方净成绩均值'),
        Line2D([0], [0], color='#1F5A4C', marker='o', lw=2.2, label='历史曲线 ETA 均值'),
        Line2D([0], [0], color='#66716B', ls=':', marker='o', lw=1.8, label='实际设备完赛均值'),
    ]
    fig.legend(handles=handles, loc='lower center', ncol=4, frameon=False, fontsize=10.5, bbox_to_anchor=(.5, .015))
    fig.suptitle(f'{route}｜总体集合的全流程预测与实际曲线', fontsize=20, fontweight='bold', x=.055, ha='left', y=.985)
    fig.text(.055, .915, '5 场前向赛事，209 个窗口；每个截点按可用赛事等权汇总，不展示单场小图，也不把窗口当独立样本', fontsize=11.5, color='#66716B')
    fig.tight_layout(rect=[.045, .075, .985, .875])
    fig.savefig(Path(out_dir) / 'figures' / 'full_journey_prediction_vs_actual.png', dpi=160, facecolor='white')
    plt.close(fig)


def run_in_race_segmentation(out_dir, baseline, official=False):
    out_dir = Path(out_dir)
    (out_dir / 'figures').mkdir(exist_ok=True)
    laps, coverage = build_lap_ledger(baseline)
    windows = make_window_predictions(laps)
    if official:
        windows = add_official_cutoffs(windows)
    summary = summarize_windows(windows)
    laps.to_csv(out_dir / 'in_race_lap_segments.csv', index=False, encoding='utf-8-sig')
    coverage.to_csv(out_dir / 'in_race_data_coverage.csv', index=False, encoding='utf-8-sig')
    windows.to_csv(out_dir / 'in_race_window_predictions.csv', index=False, encoding='utf-8-sig')
    summary.to_csv(out_dir / 'in_race_summary.csv', index=False, encoding='utf-8-sig')
    make_segment_figures(out_dir, summary)
    route = 'EXP-02 Raw＋Official' if official else 'EXP-01 Raw-only'
    make_full_journey_figure(out_dir, baseline, windows, route)

    assert laps.race_id.nunique() == 8
    assert windows.race_id.nunique() == 5
    assert set(windows.role) == {'development_forward_validation'}
    assert (windows.actual_next_lap_index == windows.cutoff_lap + 1).all()
    assert (windows[[f'{key}_finish_pred_sec' for key in METHODS]] > 0).all().all()
    metadata = {
        'methodology': 'P001-style as-of windows: one completed Lap per cutoff; next-lap pace and finish prediction; race-equal metrics',
        'full_marathon_tcx_races': int(laps.race_id.nunique()),
        'forward_evaluation_races': int(windows.race_id.nunique()),
        'forward_windows': int(len(windows)),
        'history_only_full_races': int(laps.race_id.nunique() - windows.race_id.nunique()),
        'warmup_laps_excluded': WARMUP_LAPS,
        'derived_lap_durations': int(laps.duration_source.eq('derived_from_adjacent_lap_start').sum()),
        'official_cutoff_used': bool(official),
        'cutoff_races_with_numeric_rule': sorted(FINAL_CUTOFF_SEC) if official else [],
        'forward_evaluation_races_with_cutoff': int(windows.loc[windows.final_cutoff_sec.notna(), 'race_id'].nunique()) if official else 0,
        'final_forward_test': 'not available: Shenzhen 2026 has no matched race TCX',
        'evaluation_boundary': 'five development forward-validation full marathons only; windows are not independent races',
    }
    return {'laps': laps, 'coverage': coverage, 'windows': windows, 'summary': summary, 'metadata': metadata}
