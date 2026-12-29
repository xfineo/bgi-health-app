"""EXP-02 raw+official increment on the locked EXP-01 baseline.

Reads frozen EXP-01 predictions. Official web metadata may complete dates and
enable extra functions. Main labels stay certificate net time. Official course
fields do not rewrite the raw baseline.
"""
from pathlib import Path
import json
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
EXP01 = ROOT / 'p002_experiments/EXP-01_raw_only'
LABELS = EXP01 / 'raw_race_labels.csv'
FROZEN = EXP01 / 'baseline_predictions.csv'
COURSE = ROOT / 'p002_experiments/analysis/race_official_course_settings.csv'
TCX_MATCH = ROOT / 'p002_experiments/analysis/race_tcx_candidate_matches.csv'
MIN_HISTORY = 3
CUTOFF_DAYS = 7
FINAL_TEST_RACE_ID = '深圳2026'
YANGLING_SPLITS = {
    5.0: 1838, 10.0: 3539, 15.0: 5272, 20.0: 7005,
    21.0975: 7372, 25.0: 8799, 30.0: 10810, 35.0: 12816, 40.0: 14815,
}
YANGLING_FINISH = 15700.0
INK = '#202622'
GREEN = '#1F5A4C'
ORANGE = '#C76435'
BLUE = '#426B78'


def clock(sec):
    if pd.isna(sec):
        return ''
    sec = int(round(float(sec)))
    sign = '-' if sec < 0 else ''
    sec = abs(sec)
    return f'{sign}{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}'


def has_numeric_cutoff(text):
    value = '' if pd.isna(text) else str(text)
    if not value or '未核实' in value:
        return False
    if '小时' in value:
        return True
    if any(token in value for token in ('全程', '全马', '关门')) and any(ch.isdigit() for ch in value) and (':' in value or '分' in value):
        return '未文本化' not in value
    return False


def has_checkpoint_detail(text):
    value = '' if pd.isna(text) else str(text)
    if not value:
        return False
    if re.search(r'\d+(?:\.\d+)?\s*km', value, flags=re.I):
        return True
    if re.search(r'CP\d+', value):
        return True
    return False


def predict_full_marathon(full):
    full = full.sort_values('date').reset_index(drop=True)
    if full.iloc[-1].race_id != FINAL_TEST_RACE_ID:
        raise ValueError(f'Official chronology final test is {full.iloc[-1].race_id}')
    rows = []
    for i, row in full.iterrows():
        history = full.iloc[:i]
        cutoff = row.date - pd.Timedelta(CUTOFF_DAYS, unit='D')
        usable = history[history.date < cutoff]
        role = 'history_only' if len(usable) < MIN_HISTORY else (
            'final_forward_test' if row.race_id == FINAL_TEST_RACE_ID else 'development_forward_validation'
        )
        rows.append({
            'race_id': row.race_id,
            'official_date': row.date,
            'official_role': role,
            'official_history_n': int(len(usable)),
            'official_history_race_ids': '|'.join(usable.race_id.tolist()),
            'official_m0_pred_sec': float(usable.iloc[-1].actual_sec) if len(usable) else np.nan,
            'official_m1_pred_sec': float(usable.actual_sec.tail(3).median()) if len(usable) else np.nan,
        })
    return pd.DataFrame(rows)


def summarize(frame, pred_m0, pred_m1, role):
    z = frame[frame.role.ne('history_only')].copy()
    if role != 'all_evaluated':
        z = z[z.role.eq(role)]
    rows = []
    for model, pred_col in (('M0_previous_full', pred_m0), ('M1_median3_full', pred_m1)):
        error_min = (z[pred_col] - z.actual_sec) / 60
        absolute = error_min.abs()
        rows.append({
            'model': model,
            'role': role,
            'n_races': int(len(z)),
            'mae_min': float(absolute.mean()) if len(z) else np.nan,
            'bias_min': float(error_min.mean()) if len(z) else np.nan,
            'median_ae_min': float(absolute.median()) if len(z) else np.nan,
            'max_ae_min': float(absolute.max()) if len(z) else np.nan,
        })
    return rows


def function_coverage(labels, settings, tcx_matches):
    tcx = tcx_matches.set_index('event')
    rows = []
    merged = labels.merge(settings, on='event', how='left', suffixes=('', '_official'))
    for row in merged.itertuples(index=False):
        match = tcx.loc[row.event] if row.event in tcx.index else None
        has_tcx = bool(match is not None and match.match_status != 'no_same_day_tcx' and int(match.candidate_count) > 0)
        if row.date_status == 'tcx_inferred':
            has_tcx = True
        cutoff_ok = has_numeric_cutoff(row.official_cutoff)
        checkpoint_ok = has_checkpoint_detail(row.checkpoint_details)
        official_date = pd.Timestamp(row.date_official)
        raw_date = pd.Timestamp(row.date) if pd.notna(row.date) else pd.NaT
        rows.append({
            'race_id': row.race_id,
            'event': row.event,
            'cohort': row.cohort,
            'raw_date': raw_date,
            'raw_date_status': row.date_status,
            'official_date': official_date,
            'date_completed_by_official': row.date_status in {'tcx_inferred', 'S0_date_incomplete', 'certificate_range'},
            'date_version_differs': bool(pd.notna(raw_date) and pd.notna(official_date) and raw_date.normalize() != official_date.normalize()),
            'certificate_distance_km': row.distance_km,
            'official_actual_distance_km': row.official_actual_distance_km,
            'distance_versions_differ': abs(float(row.distance_km) - float(row.official_actual_distance_km)) > 1e-6,
            'official_cutoff': row.official_cutoff,
            'official_cutoff_available': cutoff_ok,
            'checkpoint_details': row.checkpoint_details,
            'official_checkpoint_available': checkpoint_ok,
            'has_matched_tcx': has_tcx,
            'raw_can_do_in_race_eta': has_tcx,
            'official_can_do_cutoff_buffer': has_tcx and cutoff_ok,
            'official_can_do_checkpoint_eta': has_tcx and checkpoint_ok,
            'official_source_url': row.source_url,
            'alignment_status': row.alignment_status,
            'notes': row.notes,
        })
    return pd.DataFrame(rows)


def target_split(frozen_pred, settings):
    final = frozen_pred[frozen_pred.race_id.eq(FINAL_TEST_RACE_ID)].iloc[0]
    target = float(final.m1_pred_sec)
    course = settings[settings.race_id.eq(FINAL_TEST_RACE_ID)].iloc[0]
    rows = []
    previous = 0.0
    for checkpoint, certificate_sec in YANGLING_SPLITS.items():
        ratio = certificate_sec / YANGLING_FINISH
        template = target * ratio
        even = target * checkpoint / 42.195
        rows.append({
            'race_id': FINAL_TEST_RACE_ID,
            'checkpoint_km': checkpoint,
            'target_source': 'EXP-01 frozen M1 predicted net time',
            'target_T_sec': target,
            'target_T_clock': clock(target),
            'used_test_race_actual_time': False,
            'historical_template': '杨凌2025 certificate cumulative split ratios',
            'template_elapsed_sec': template,
            'template_interval_sec': template - previous,
            'even_elapsed_sec': even,
            'official_checkpoint_details': course.checkpoint_details,
            'reference_only': True,
        })
        previous = template
    return pd.DataFrame(rows)


def make_figures(table_a, coverage):
    fig_dir = OUT / 'figures'
    fig_dir.mkdir(exist_ok=True)
    plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'Arial Unicode MS', 'SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False

    evaluated = table_a[table_a.role.ne('history_only')].copy()
    x = np.arange(len(evaluated))
    fig, ax = plt.subplots(figsize=(11.5, 4.8))
    ax.plot(x, evaluated.actual_sec / 3600, marker='o', color=INK, linewidth=2.2, label='实际净计时')
    ax.plot(x, evaluated.raw_m1_pred_sec / 3600, marker='^', color=GREEN, label='EXP-01 M1')
    ax.plot(x, evaluated.official_m1_pred_sec / 3600, marker='s', color=ORANGE, linestyle='--', label='Official 日期排序后 M1')
    ax.set_xticks(x, evaluated.race_id, rotation=40, ha='right')
    ax.set_ylabel('净计时（小时）')
    ax.set_title('EXP-02｜同场公路全马：Raw 基线与 Official 日期敏感性')
    ax.legend(frameon=False)
    ax.grid(alpha=.25)
    fig.tight_layout()
    fig.savefig(fig_dir / 'table_a_raw_vs_official_m1.png', dpi=160)
    plt.close(fig)

    flags = [
        ('date_completed_by_official', '官方补齐不全日期'),
        ('date_version_differs', '官方日期与 Raw 日期不同'),
        ('official_cutoff_available', '数值关门可用'),
        ('official_checkpoint_available', '检查点信息可用'),
        ('has_matched_tcx', '有匹配 TCX'),
        ('official_can_do_cutoff_buffer', '可做关门余量'),
        ('official_can_do_checkpoint_eta', '可做检查点 ETA'),
    ]
    counts = [int(coverage[col].sum()) for col, _ in flags]
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    ax.barh([label for _, label in flags][::-1], counts[::-1], color=BLUE)
    ax.set_xlabel('场次数／15')
    ax.set_xlim(0, 15)
    ax.set_title('EXP-02｜Official 功能覆盖，不进入主 MAE')
    ax.grid(axis='x', alpha=.25)
    fig.tight_layout()
    fig.savefig(fig_dir / 'table_b_function_coverage.png', dpi=160)
    plt.close(fig)


def main():
    if not FROZEN.exists() or not LABELS.exists():
        raise FileNotFoundError('Run EXP-01 first; EXP-02 reads the frozen raw baseline.')
    labels = pd.read_csv(LABELS, parse_dates=['date'])
    frozen = pd.read_csv(FROZEN, parse_dates=['date', 'cutoff_date'])
    settings = pd.read_csv(COURSE)
    tcx_matches = pd.read_csv(TCX_MATCH)

    date_audit = labels.merge(
        settings[['event', 'race_id', 'date_official', 'official_actual_distance_km', 'alignment_status', 'notes']],
        on=['event', 'race_id'], how='left', validate='one_to_one',
    )
    date_audit['date_official'] = pd.to_datetime(date_audit.date_official)
    date_audit['date_changed'] = date_audit.date.dt.normalize() != date_audit.date_official.dt.normalize()
    date_audit.to_csv(OUT / 'date_distance_audit.csv', index=False, encoding='utf-8-sig')

    full_official = labels[labels.cohort.eq('road_full')].merge(
        settings[['race_id', 'date_official']], on='race_id', how='left', validate='one_to_one',
    )
    full_official['date'] = pd.to_datetime(full_official.date_official)
    official_pred = predict_full_marathon(full_official)

    table_a = frozen.merge(official_pred, on='race_id', how='left', validate='one_to_one')
    table_a['raw_m0_pred_sec'] = table_a.m0_pred_sec
    table_a['raw_m1_pred_sec'] = table_a.m1_pred_sec
    table_a['history_changed_by_official_date'] = table_a.history_race_ids.fillna('') != table_a.official_history_race_ids.fillna('')
    table_a['m0_pred_changed'] = ~np.isclose(table_a.raw_m0_pred_sec.fillna(-1), table_a.official_m0_pred_sec.fillna(-1))
    table_a['m1_pred_changed'] = ~np.isclose(table_a.raw_m1_pred_sec.fillna(-1), table_a.official_m1_pred_sec.fillna(-1))
    table_a['course_features_changed_prediction'] = False
    table_a.to_csv(OUT / 'table_a_same_race_accuracy.csv', index=False, encoding='utf-8-sig')

    raw_summary = pd.DataFrame(
        summarize(table_a, 'raw_m0_pred_sec', 'raw_m1_pred_sec', 'development_forward_validation')
        + summarize(table_a, 'raw_m0_pred_sec', 'raw_m1_pred_sec', 'final_forward_test')
        + summarize(table_a, 'raw_m0_pred_sec', 'raw_m1_pred_sec', 'all_evaluated')
    )
    raw_summary.insert(0, 'route', 'raw_locked_baseline')
    official_eval = table_a.copy()
    official_eval['role'] = official_eval.official_role
    official_summary = pd.DataFrame(
        summarize(official_eval, 'official_m0_pred_sec', 'official_m1_pred_sec', 'development_forward_validation')
        + summarize(official_eval, 'official_m0_pred_sec', 'official_m1_pred_sec', 'final_forward_test')
        + summarize(official_eval, 'official_m0_pred_sec', 'official_m1_pred_sec', 'all_evaluated')
    )
    official_summary.insert(0, 'route', 'official_date_sensitivity')
    summary = pd.concat([raw_summary, official_summary], ignore_index=True)
    for col in ('mae_min', 'bias_min', 'median_ae_min', 'max_ae_min'):
        summary[col] = summary[col].round(3)
    summary.to_csv(OUT / 'table_a_summary.csv', index=False, encoding='utf-8-sig')

    coverage = function_coverage(labels, settings, tcx_matches)
    coverage.to_csv(OUT / 'table_b_function_coverage.csv', index=False, encoding='utf-8-sig')

    road_full = date_audit[date_audit.cohort.eq('road_full')]
    identifiability = pd.DataFrame([
        {
            'check': 'road_full_official_distance_constant',
            'value': bool(road_full.official_actual_distance_km.nunique() == 1),
            'detail': f"unique official distances: {sorted(road_full.official_actual_distance_km.unique().tolist())}",
        },
        {
            'check': 'road_full_certificate_distance_constant',
            'value': bool(road_full.distance_km.nunique() == 1),
            'detail': f"unique certificate distances: {sorted(road_full.distance_km.unique().tolist())}",
        },
        {
            'check': 'official_dates_change_full_marathon_order',
            'value': bool(table_a.history_changed_by_official_date.any()),
            'detail': 'True only if official dates change a full-marathon history set',
        },
        {
            'check': 'official_course_fields_used_in_prediction',
            'value': False,
            'detail': 'Road distance is constant and certificate climb is mostly missing; M3 is not identifiable',
        },
        {
            'check': 'main_label_overwritten_by_official_distance',
            'value': False,
            'detail': 'Table A keeps certificate net time for every race',
        },
    ])
    identifiability.to_csv(OUT / 'course_increment_identifiability.csv', index=False, encoding='utf-8-sig')

    splits = target_split(frozen, settings)
    splits.to_csv(OUT / 'target_split_from_frozen_m1.csv', index=False, encoding='utf-8-sig')

    metadata = {
        'experiment': 'EXP-02_raw_official',
        'reads_frozen_baseline': str(FROZEN),
        'official_supplement_used': True,
        'official_is_web_metadata_not_user_track': True,
        'main_label': 'certificate net time in seconds; official distance does not rewrite labels',
        'table_a': 'same road full-marathon races, same labels, raw locked predictions vs official-date sensitivity',
        'table_b': 'function coverage for dates, cutoffs, checkpoints, TCX, cutoff buffer, checkpoint ETA',
        'n_full_marathon_history_changed': int(table_a.history_changed_by_official_date.sum()),
        'n_m1_predictions_changed': int(table_a.m1_pred_changed.sum()),
        'm3_identifiable': False,
        'target_split_uses_test_actual_time': False,
        'target_split_target_source': 'EXP-01 frozen M1 predicted net time for 深圳2026',
        'in_race_mae_recomputed': False,
        'limitations': [
            'Official course information is retrieved from public race pages, not the athlete GPS track.',
            'Function coverage is not an accuracy improvement.',
            'Cutoff buffer and checkpoint ETA are enabled only as coverage in this experiment.',
            'Shenzhen 2026 has no matched TCX, so in-race official functions cannot be scored on the final test race.',
        ],
    }
    (OUT / 'run_metadata.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
    make_figures(table_a, coverage)
    print(summary.to_string(index=False))
    print('history changed:', int(table_a.history_changed_by_official_date.sum()),
          'm1 changed:', int(table_a.m1_pred_changed.sum()))
    print(coverage[['race_id', 'date_completed_by_official', 'date_version_differs',
                    'official_cutoff_available', 'official_checkpoint_available',
                    'has_matched_tcx', 'official_can_do_cutoff_buffer']].to_string(index=False))


if __name__ == '__main__':
    main()
