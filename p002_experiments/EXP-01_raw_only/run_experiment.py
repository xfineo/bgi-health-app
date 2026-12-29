"""EXP-01 raw-only locked baseline: road full-marathon pre-race net time.

Reads only certificate transcriptions and raw TCX audit tables. Does not read
official web course settings. Main label is certificate net time in seconds.
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
SOURCE = ROOT / 'data/data_p002/处理后数据/P001_赛事完赛成绩-待矫正.xlsx'
TCX_SUMMARY = ROOT / 'p002_experiments/analysis/tcx_activity_summary.csv'
MIN_HISTORY = 3
CUTOFF_DAYS = 7
FINAL_TEST_RACE_ID = '深圳2026'

RAW_TCX_DATE_INFERENCE = {
    '2025度小满西安马拉松赛': '481787744010403856_7f8417ed4f.tcx',
    '2026中缅瑞丽-木姐跨国马拉松': '481787745084145676_8f36410f3f.tcx',
    '2026膳美师·宁波马拉松': '481787745084145679_c589a7cc7c.tcx',
}
RACE_NAMES = {
    '陕西农信·2025杨凌农科城马拉松赛': '杨凌2025',
    '九牛牧业·2025太原马拉松赛': '太原2025',
    '桂林银行·2025桂林马拉松': '桂林2025',
    '2025度小满西安马拉松赛': '西安2025',
    '2026中缅瑞丽-木姐跨国马拉松': '瑞丽2026',
    '2026膳美师·宁波马拉松': '宁波2026',
    '2026中国银行武汉马拉松': '武汉2026',
    '2026蒙牛·海斯夫杨凌农科城马拉松赛': '杨凌半程2026',
    '2026烟台马拉松': '烟台2026',
    '2026荣耀深圳马拉松': '深圳2026',
    '2025凯乐石深圳100跑山赛': '深圳100_2025',
    '2026凯乐石北京100跑山赛': '北京100_2026',
    '安踏冠军·大连100越野赛': '大连100_2026',
    '自然堂「突破极限」喜马拉雅极限越野跑': '喜马拉雅2026',
    '凯乐石松花湖东北100跑山赛': '松花湖2026',
}
INK = '#202622'
GREEN = '#1F5A4C'
ORANGE = '#C76435'
MUTED = '#66716B'


def seconds(value):
    return pd.to_timedelta(value).total_seconds() if pd.notna(value) else np.nan


def clock(sec):
    if pd.isna(sec):
        return ''
    sec = int(round(float(sec)))
    sign = '-' if sec < 0 else ''
    sec = abs(sec)
    return f'{sign}{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}'


def load_raw_labels():
    tcx = pd.read_csv(TCX_SUMMARY)[['file', 'local_date']].set_index('file').local_date.to_dict()
    rows = []
    road = pd.read_excel(SOURCE, sheet_name='公路马拉松')
    for _, row in road.iterrows():
        date_text = str(row['日期（证书）'])
        tcx_file = ''
        if date_text.startswith('20') and len(date_text) >= 19:
            date, date_status = pd.Timestamp(date_text[:10]), 'certificate_exact'
        elif row['赛事'] in RAW_TCX_DATE_INFERENCE:
            tcx_file = RAW_TCX_DATE_INFERENCE[row['赛事']]
            date, date_status = pd.Timestamp(tcx[tcx_file]), 'tcx_inferred'
        else:
            date, date_status = pd.NaT, 'S0_date_incomplete'
        event_type = row['项目']
        cohort = 'road_full' if event_type == '全程' else 'half_link_check'
        rows.append({
            'event': row['赛事'],
            'race_family': 'road',
            'event_type': event_type,
            'cohort': cohort,
            'date_raw': date_text,
            'date': date,
            'date_status': date_status,
            'date_tcx_file': tcx_file,
            'distance_km': 42.195 if event_type == '全程' else 21.0975,
            'actual_sec': seconds(row['净计时成绩']),
            'gun_time_sec': seconds(row['枪声成绩']) if '枪声成绩' in row.index else np.nan,
            'source_image': row['来源图片'],
            'label_source': 'certificate_transcription',
        })
    trail = pd.read_excel(SOURCE, sheet_name='越野与跑山')
    for _, row in trail.iterrows():
        date_text = str(row['赛事日期（证书）'])
        rows.append({
            'event': row['赛事'],
            'race_family': 'trail',
            'event_type': '越野',
            'cohort': 'trail_exploratory',
            'date_raw': date_text,
            'date': pd.Timestamp(date_text[:10]),
            'date_status': 'certificate_range' if '至' in date_text else 'certificate_exact',
            'date_tcx_file': '',
            'distance_km': float(row['组别距离（km）']),
            'actual_sec': seconds(row['完赛用时']),
            'gun_time_sec': np.nan,
            'source_image': row['来源图片'],
            'label_source': 'certificate_transcription',
        })
    frame = pd.DataFrame(rows)
    frame.insert(0, 'race_id', frame.event.map(RACE_NAMES))
    if frame.race_id.isna().any():
        missing = frame.loc[frame.race_id.isna(), 'event'].tolist()
        raise ValueError(f'Unmapped race names: {missing}')
    frame['actual_pace_sec_km'] = frame.actual_sec / frame.distance_km
    frame['actual_clock'] = frame.actual_sec.map(clock)
    return frame.sort_values(['date', 'race_id'], na_position='last').reset_index(drop=True)


def predict_full_marathon(labels, cutoff_days=CUTOFF_DAYS):
    full = labels[labels.cohort.eq('road_full') & labels.date.notna()].sort_values('date').reset_index(drop=True)
    if full.iloc[-1].race_id != FINAL_TEST_RACE_ID:
        raise ValueError(f'Final test race is {full.iloc[-1].race_id}, expected {FINAL_TEST_RACE_ID}')
    rows = []
    for i, row in full.iterrows():
        history = full.iloc[:i]
        cutoff = row.date - pd.Timedelta(cutoff_days, unit='D')
        usable = history[history.date < cutoff]
        role = 'history_only' if len(usable) < MIN_HISTORY else (
            'final_forward_test' if row.race_id == FINAL_TEST_RACE_ID else 'development_forward_validation'
        )
        m0 = float(usable.iloc[-1].actual_sec) if len(usable) else np.nan
        m1 = float(usable.actual_sec.tail(3).median()) if len(usable) else np.nan
        rows.append({
            **row.to_dict(),
            'cutoff_days': cutoff_days,
            'cutoff_date': cutoff,
            'role': role,
            'history_n': int(len(usable)),
            'history_race_ids': '|'.join(usable.race_id.tolist()),
            'excluded_inside_cutoff': '|'.join(history.loc[history.date >= cutoff, 'race_id'].tolist()),
            'm0_pred_sec': m0,
            'm1_pred_sec': m1,
            'm0_pred_clock': clock(m0),
            'm1_pred_clock': clock(m1),
        })
    pred = pd.DataFrame(rows)
    pred['m0_error_sec'] = pred.m0_pred_sec - pred.actual_sec
    pred['m1_error_sec'] = pred.m1_pred_sec - pred.actual_sec
    pred['m0_ae_sec'] = pred.m0_error_sec.abs()
    pred['m1_ae_sec'] = pred.m1_error_sec.abs()
    pred['m0_error_min'] = pred.m0_error_sec / 60
    pred['m1_error_min'] = pred.m1_error_sec / 60
    pred['m0_ae_min'] = pred.m0_ae_sec / 60
    pred['m1_ae_min'] = pred.m1_ae_sec / 60
    pred['m0_pred_pace_sec_km'] = pred.m0_pred_sec / pred.distance_km
    pred['m1_pred_pace_sec_km'] = pred.m1_pred_sec / pred.distance_km
    return pred


def summarize(pred, model, role):
    z = pred[pred.role.ne('history_only')].copy()
    if role != 'all_evaluated':
        z = z[z.role.eq(role)]
    prefix = 'm0' if model == 'M0_previous_full' else 'm1'
    error_min = z[f'{prefix}_error_min']
    absolute = error_min.abs()
    return {
        'model': model,
        'model_label': '上一场全马净成绩' if prefix == 'm0' else '近3场全马净成绩中位数',
        'cohort': 'road_full',
        'role': role,
        'n_races': int(len(z)),
        'mae_min': float(absolute.mean()) if len(z) else np.nan,
        'bias_min': float(error_min.mean()) if len(z) else np.nan,
        'median_ae_min': float(absolute.median()) if len(z) else np.nan,
        'max_ae_min': float(absolute.max()) if len(z) else np.nan,
        'mae_pace_sec_km': float((z[f'{prefix}_pred_pace_sec_km'] - z.actual_pace_sec_km).abs().mean()) if len(z) else np.nan,
    }


def make_figures(pred, summary):
    fig_dir = OUT / 'figures'
    fig_dir.mkdir(exist_ok=True)
    plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'Arial Unicode MS', 'SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False

    evaluated = pred[pred.role.ne('history_only')].copy()
    x = np.arange(len(evaluated))
    fig, ax = plt.subplots(figsize=(11.5, 4.8))
    ax.plot(x, evaluated.actual_sec / 3600, marker='o', color=INK, linewidth=2.2, label='实际净计时')
    ax.plot(x, evaluated.m0_pred_sec / 3600, marker='s', color=ORANGE, label='上一场全马净成绩')
    ax.plot(x, evaluated.m1_pred_sec / 3600, marker='^', color=GREEN, label='近3场全马净成绩中位数')
    ax.set_xticks(x, evaluated.race_id, rotation=40, ha='right')
    ax.set_ylabel('净计时（小时）')
    ax.set_title('EXP-01 Raw-only｜公路全马评估场实际净计时与历史基线')
    ax.legend(frameon=False)
    ax.grid(alpha=.25)
    fig.tight_layout()
    fig.savefig(fig_dir / 'full_marathon_actual_vs_baseline.png', dpi=160)
    plt.close(fig)

    width = .38
    fig, ax = plt.subplots(figsize=(11.5, 4.8))
    ax.bar(x - width / 2, evaluated.m0_ae_min, width, label='上一场全马净成绩', color=ORANGE)
    ax.bar(x + width / 2, evaluated.m1_ae_min, width, label='近3场全马净成绩中位数', color=GREEN)
    ax.set_xticks(x, evaluated.race_id, rotation=40, ha='right')
    ax.set_ylabel('绝对误差（分钟）')
    ax.set_title('EXP-01 Raw-only｜公路全马逐场净计时绝对误差')
    ax.legend(frameon=False)
    ax.grid(axis='y', alpha=.25)
    fig.tight_layout()
    fig.savefig(fig_dir / 'full_marathon_errors_by_race.png', dpi=160)
    plt.close(fig)

    roles = ['development_forward_validation', 'final_forward_test']
    labels = ['开发期前向验证', '最终前向测试']
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    xpos = np.arange(len(roles))
    width = .34
    for i, (model, color) in enumerate((('M0_previous_full', ORANGE), ('M1_median3_full', GREEN))):
        values = [summary[(summary.model == model) & (summary.role == role)].mae_min.iloc[0] for role in roles]
        ax.bar(xpos + (i - .5) * width, values, width, color=color,
               label='上一场全马净成绩' if model.startswith('M0') else '近3场全马净成绩中位数')
    ax.set_xticks(xpos, labels)
    ax.set_ylabel('MAE（分钟）')
    ax.set_title('EXP-01 Raw-only｜公路全马净计时 MAE')
    ax.legend(frameon=False)
    ax.grid(axis='y', alpha=.25)
    fig.tight_layout()
    fig.savefig(fig_dir / 'full_marathon_mae.png', dpi=160)
    plt.close(fig)


def cohort_register(labels, pred):
    role_map = pred.set_index('race_id').role.to_dict()
    history_map = pred.set_index('race_id').history_n.to_dict()
    rows = []
    for row in labels.itertuples(index=False):
        if row.cohort == 'road_full':
            role = role_map[row.race_id]
            history_n = history_map[row.race_id]
        elif row.cohort == 'half_link_check':
            role, history_n = 'link_check_only', 0
        else:
            role, history_n = 'exploratory_excluded_from_main_mae', np.nan
        rows.append({
            'race_id': row.race_id,
            'event': row.event,
            'cohort': row.cohort,
            'date': row.date,
            'date_status': row.date_status,
            'distance_km': row.distance_km,
            'actual_sec': row.actual_sec,
            'actual_clock': row.actual_clock,
            'role': role,
            'history_n': history_n,
            'in_main_mae': role in {'development_forward_validation', 'final_forward_test'},
        })
    return pd.DataFrame(rows)


def main():
    labels = load_raw_labels()
    labels.to_csv(OUT / 'raw_race_labels.csv', index=False, encoding='utf-8-sig')
    pred = predict_full_marathon(labels, cutoff_days=7)
    pred.to_csv(OUT / 'baseline_predictions.csv', index=False, encoding='utf-8-sig')
    pred_t28 = predict_full_marathon(labels, cutoff_days=28)
    pred_t28.to_csv(OUT / 'sensitivity_t28_predictions.csv', index=False, encoding='utf-8-sig')
    summary = pd.DataFrame([
        summarize(pred, model, role)
        for model in ('M0_previous_full', 'M1_median3_full')
        for role in ('development_forward_validation', 'final_forward_test', 'all_evaluated')
    ])
    summary.insert(0, 'cutoff', 'T-7d')
    summary_t28 = pd.DataFrame([
        summarize(pred_t28, model, role)
        for model in ('M0_previous_full', 'M1_median3_full')
        for role in ('development_forward_validation', 'final_forward_test', 'all_evaluated')
    ])
    summary_t28.insert(0, 'cutoff', 'T-28d')
    summary = pd.concat([summary, summary_t28], ignore_index=True)
    for col in ('mae_min', 'bias_min', 'median_ae_min', 'max_ae_min', 'mae_pace_sec_km'):
        summary[col] = summary[col].round(3)
    summary.to_csv(OUT / 'baseline_summary.csv', index=False, encoding='utf-8-sig')
    register = cohort_register(labels, pred)
    register.to_csv(OUT / 'cohort_register.csv', index=False, encoding='utf-8-sig')
    metadata = {
        'experiment': 'EXP-01_raw_only',
        'locked_baseline': True,
        'official_supplement_used': False,
        'inputs': [str(SOURCE), str(TCX_SUMMARY)],
        'main_question': 'Using only certificates and TCX, what is the next road full-marathon net time?',
        'main_cohort': 'road_full',
        'main_label': 'certificate net time in seconds',
        'auxiliary_metric': 'pace seconds per kilometre',
        'cutoff': 'T-7d primary; previous full-marathon labels must be dated strictly before this cutoff',
        'sensitivity_cutoff': 'T-28d reported separately and does not replace the locked T-7d baseline',
        'models': {
            'M0_previous_full': 'previous road full-marathon certificate net time',
            'M1_median3_full': 'median certificate net time of up to 3 previous road full marathons',
        },
        'minimum_history_races': MIN_HISTORY,
        'final_forward_test_race_id': FINAL_TEST_RACE_ID,
        'n_raw_races': int(len(labels)),
        'n_road_full': int(labels.cohort.eq('road_full').sum()),
        'date_status_counts': labels.date_status.value_counts().to_dict(),
        'development_validation_races': int(pred.role.eq('development_forward_validation').sum()),
        'final_forward_test_races': int(pred.role.eq('final_forward_test').sum()),
        'history_only_races': int(pred.role.eq('history_only').sum()),
        'half_marathon_role': 'link_check_only',
        'trail_role': 'listed in raw labels; excluded from main MAE',
        'in_race_included': False,
        'limitations': [
            'Three road dates are inferred from matched raw TCX files and flagged tcx_inferred.',
            'Half marathon is link-check only.',
            'Trail races are not mixed into the main MAE.',
            'Final forward test is one road full marathon.',
            'This experiment does not use official web dates, distances, cutoffs, or checkpoints.',
        ],
    }
    (OUT / 'run_metadata.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
    make_figures(pred, summary[summary.cutoff.eq('T-7d')])
    print(summary.to_string(index=False))
    print(pred[['race_id', 'date', 'date_status', 'role', 'history_n', 'excluded_inside_cutoff', 'actual_clock', 'm0_pred_clock', 'm1_pred_clock', 'm0_ae_min', 'm1_ae_min']].to_string(index=False))
    print('T-28d roles:')
    print(pred_t28[['race_id', 'role', 'history_n', 'excluded_inside_cutoff', 'm0_pred_clock', 'm1_pred_clock']].to_string(index=False))


if __name__ == '__main__':
    main()
