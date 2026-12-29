from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

ROOT = Path('/Users/gracelin/BGI copy')
ANALYSIS = ROOT / 'p002_experiments/analysis'
activities = pd.read_csv(ANALYSIS / 'tcx_activity_summary.csv')
labels = pd.read_csv(ANALYSIS / 'race_labels_normalized.csv')
settings = pd.read_csv(ANALYSIS / 'race_official_course_settings.csv')

activities['start_utc'] = pd.to_datetime(activities.start_utc, utc=True, errors='coerce')
activities['lap_duration_sec'] = pd.to_numeric(activities.duration_sec, errors='coerce')
activities['distance_km'] = pd.to_numeric(activities.distance_m, errors='coerce') / 1000
activities['hr_efficiency'] = np.where(
    (activities.hr_mean > 30) & (activities.hr_mean < 220) & (activities.lap_duration_sec > 0),
    activities.distance_km * 1000 / activities.lap_duration_sec / activities.hr_mean,
    np.nan,
)

# Use the official date only to establish chronology. Raw certificate labels remain the target.
settings['official_start'] = pd.to_datetime(settings.date_official, errors='coerce')
settings['start_time_official'] = settings.start_time_official.fillna('00:00')
settings['official_start'] = settings.official_start + pd.to_timedelta(settings.start_time_official + ':00', errors='coerce')
labels = labels.merge(
    settings[['event','official_start','official_actual_distance_km','official_climb_m','official_cutoff','checkpoint_details','aid_stations','alignment_status','notes']],
    on='event', how='left', validate='one_to_one'
)
labels['race_start'] = labels.official_start.dt.tz_localize('Asia/Shanghai')
labels['cutoff'] = labels.race_start - pd.Timedelta(days=7)

rows = []
for race in labels.itertuples(index=False):
    hist = activities[(activities.sport == 'Running') & (activities.start_utc < race.cutoff)].copy()
    recent = hist[hist.start_utc >= race.cutoff - pd.Timedelta(days=42)]
    long_runs = recent[recent.distance_km >= 15]
    row = {
        'event': race.event,
        'race_family': race.race_family,
        'event_type': race.event_type,
        'race_start': race.race_start,
        'cutoff': race.cutoff,
        'actual_sec': race.official_time_sec,
        'certificate_distance_km': race.distance_km,
        'certificate_climb_m': getattr(race, 'climb_certificate_m', np.nan),
        'official_actual_distance_km': race.official_actual_distance_km,
        'official_climb_m': race.official_climb_m,
        'official_cutoff': race.official_cutoff,
        'raw_n_runs_42d': len(recent),
        'raw_distance_42d_km': recent.distance_km.sum(),
        'raw_duration_42d_h': recent.lap_duration_sec.sum() / 3600,
        'raw_longest_42d_km': recent.distance_km.max() if len(recent) else np.nan,
        'raw_hr_efficiency_median': recent.hr_efficiency.median(),
        'raw_hr_activity_coverage': float(recent.hr_n.gt(0).mean()) if len(recent) else np.nan,
        'raw_days_since_15k_run': (race.cutoff - long_runs.start_utc.max()).days if len(long_runs) else np.nan,
        'official_checkpoint_details': race.checkpoint_details,
        'official_aid_stations': race.aid_stations,
        'alignment_status': race.alignment_status,
        'notes': race.notes,
    }
    rows.append(row)
features = pd.DataFrame(rows).sort_values('race_start').reset_index(drop=True)

# Raw-only history features are computed separately for every race without future labels.
previous_times, previous_distances = [], []
for i, row in features.iterrows():
    past = features.iloc[:i]
    past_same = past[(past.race_family == row.race_family) & (past.event_type == row.event_type)]
    previous_times.append(past_same.actual_sec.iloc[-1] if len(past_same) else np.nan)
    previous_distances.append(past_same.certificate_distance_km.iloc[-1] if len(past_same) else np.nan)
    features.loc[i, 'm0_previous_sec'] = previous_times[-1]
    features.loc[i, 'm1_median3_sec'] = past_same.actual_sec.tail(3).median() if len(past_same) else np.nan
    features.loc[i, 'm0_previous_pace_sec_km'] = previous_times[-1] / previous_distances[-1] if previous_distances[-1] else np.nan

features.to_csv(ANALYSIS / 'pre_race_feature_comparison.csv', index=False, encoding='utf-8-sig')

predictions = []
for i, target in features.iterrows():
    if target.race_family != 'road' or target.event_type != '全程':
        continue
    split = 'final_forward_test' if i == len(features) - 1 else ('development_forward' if i >= 3 else 'initial_history_only')
    if pd.isna(target.m0_previous_sec):
        continue
    past = features.iloc[:i]
    past = past[(past.race_family == 'road') & (past.event_type == '全程')]
    record = {
        'event': target.event, 'split': split, 'actual_sec': target.actual_sec,
        'm0_previous_sec': target.m0_previous_sec, 'm1_median3_sec': target.m1_median3_sec,
    }
    for name, columns in {
        'm2_raw_ridge': ['m1_median3_sec','raw_distance_42d_km','raw_longest_42d_km'],
        'm3_raw_plus_official_ridge': ['m1_median3_sec','raw_distance_42d_km','raw_longest_42d_km','official_actual_distance_km','official_climb_m'],
    }.items():
        train = past.dropna(subset=['actual_sec'] + columns)
        # Added official fields are used only when present and non-constant in the fit split.
        usable = [c for c in columns if train[c].notna().all() and train[c].nunique(dropna=True) > 1]
        if name.startswith('m3') and len(usable) < 4:
            record[name] = np.nan
            continue
        if len(train) < 3:
            record[name] = np.nan
            continue
        scaler = StandardScaler()
        x_train = scaler.fit_transform(train[usable])
        model = Ridge(alpha=1.0)
        model.fit(x_train, train.actual_sec)
        record[name] = float(model.predict(scaler.transform(target[usable].to_frame().T))[0])
    predictions.append(record)

pred = pd.DataFrame(predictions)
pred.to_csv(ANALYSIS / 'pre_race_ab_predictions.csv', index=False, encoding='utf-8-sig')
models = ['m0_previous_sec','m1_median3_sec','m2_raw_ridge','m3_raw_plus_official_ridge']
metrics = []
for split in ('development_forward','final_forward_test'):
    subset = pred[pred.split == split]
    for model in models:
        valid = subset[subset[model].notna()]
        if not len(valid):
            metrics.append({'split': split, 'model': model, 'n': 0, 'mae_min': np.nan, 'bias_min': np.nan, 'median_ae_min': np.nan, 'max_ae_min': np.nan})
            continue
        error = valid[model] - valid.actual_sec
        metrics.append({
            'split': split, 'model': model, 'n': len(valid),
            'mae_min': float(error.abs().mean() / 60),
            'bias_min': float(error.mean() / 60),
            'median_ae_min': float(error.abs().median() / 60),
            'max_ae_min': float(error.abs().max() / 60),
        })
# Add an intersection-only comparison so every model is scored on identical races.
for model in ('m0_previous_sec','m1_median3_sec','m2_raw_ridge'):
    valid = pred[(pred.split == 'development_forward') & pred[model].notna()]
    valid = valid[valid[model].notna()]
    common = pred[(pred.split == 'development_forward')].dropna(subset=['m0_previous_sec','m1_median3_sec','m2_raw_ridge'])
    error = common[model] - common.actual_sec
    metrics.append({
        'split': 'development_forward_common', 'model': model, 'n': len(common),
        'mae_min': float(error.abs().mean() / 60), 'bias_min': float(error.mean() / 60),
        'median_ae_min': float(error.abs().median() / 60), 'max_ae_min': float(error.abs().max() / 60),
    })
metrics = pd.DataFrame(metrics)
metrics.to_csv(ANALYSIS / 'pre_race_ab_metrics.csv', index=False, encoding='utf-8-sig')
summary = {
    'protocol': 'Raw certificates+TCX vs the same features plus collected official course metadata; same T-7d cutoff and forward races',
    'n_predictions': len(pred),
    'development_predictions': int((pred.split == 'development_forward').sum()),
    'final_test_predictions': int((pred.split == 'final_forward_test').sum()),
    'm3_note': 'Official fields are used only when present and non-constant in each fit split; otherwise M3 is not identifiable.',
    'metrics': metrics.to_dict('records'),
}
(ANALYSIS / 'pre_race_ab_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=2))
