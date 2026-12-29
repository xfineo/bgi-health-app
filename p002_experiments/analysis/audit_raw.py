from pathlib import Path
import json
import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd

ROOT = Path('/Users/gracelin/BGI copy')
P002 = ROOT / 'data/data_p002'
OUT = ROOT / 'p002_experiments/analysis'
OUT.mkdir(parents=True, exist_ok=True)
TCX_DIR = P002 / '原始数据/数据'
NS = {'t': 'http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2'}

def seconds(value):
    if pd.isna(value):
        return np.nan
    return pd.to_timedelta(value).total_seconds()

def audit_tcx(path):
    records = []
    for _, activity in ET.iterparse(path, events=('end',)):
        if activity.tag.rsplit('}', 1)[-1] != 'Activity':
            continue
        sport = activity.attrib.get('Sport')
        id_node = activity.find('./t:Id', NS)
        activity_id = id_node.text if id_node is not None else None
        times, hrs, dists, alts, speeds, cadences = [], [], [], [], [], []
        lap_distances, lap_seconds = [], []
        for lap in activity.findall('./t:Lap', NS):
            lap_node = lap.find('./t:DistanceMeters', NS)
            if lap_node is not None:
                try: lap_distances.append(float(lap_node.text))
                except (TypeError, ValueError): pass
            time_node = lap.find('./t:TotalTimeSeconds', NS)
            if time_node is not None:
                try: lap_seconds.append(float(time_node.text))
                except (TypeError, ValueError): pass
        for point in activity.findall('.//t:Trackpoint', NS):
            def number(xpath):
                node = point.find(xpath, NS)
                if node is None or node.text is None:
                    return np.nan
                try: return float(node.text)
                except ValueError: return np.nan
            time_node = point.find('./t:Time', NS)
            if time_node is not None:
                try: times.append(pd.Timestamp(time_node.text))
                except (TypeError, ValueError): pass
            hrs.append(number('./t:HeartRateBpm/t:Value'))
            dists.append(number('./t:DistanceMeters'))
            alts.append(number('./t:AltitudeMeters'))
            speeds.append(number('./t:Extensions/t:Speed'))
            cadences.append(number('./t:Cadence'))
        start = pd.Timestamp(activity_id) if activity_id else (min(times) if times else pd.NaT)
        end = max(times) if times else pd.NaT
        hr_raw = np.asarray(hrs, dtype=float)
        hr = np.where((hr_raw >= 30) & (hr_raw <= 220), hr_raw, np.nan)
        alt = np.asarray(alts, dtype=float)
        spd = np.asarray(speeds, dtype=float)
        cad = np.asarray(cadences, dtype=float)
        distance = float(np.nansum(lap_distances)) if lap_distances else (float(np.nanmax(dists)) if np.isfinite(dists).any() else np.nan)
        duration = float(np.sum(lap_seconds)) if lap_seconds else ((end - start).total_seconds() if pd.notna(start) and pd.notna(end) else np.nan)
        alt_gain = float(np.nansum(np.maximum(np.diff(alt), 0))) if len(alt) > 1 else np.nan
        records.append({
            'file': path.name, 'activity_index': len(records), 'sport': sport, 'start_utc': start, 'end_utc': end,
            'local_date': (start.tz_convert('Asia/Shanghai').date().isoformat() if pd.notna(start) and start.tzinfo else pd.NaT),
            'duration_sec': duration, 'distance_m': distance,
            'pace_sec_per_km': duration / (distance / 1000) if duration and distance > 0 else np.nan,
            'hr_n': int(np.isfinite(hr).sum()), 'hr_raw_n': int(np.isfinite(hr_raw).sum()),
            'hr_invalid_share': float((np.isfinite(hr_raw) & ~np.isfinite(hr)).sum() / max(1, np.isfinite(hr_raw).sum())),
            'hr_mean': float(np.nanmean(hr)) if np.isfinite(hr).any() else np.nan,
            'hr_max': float(np.nanmax(hr)) if np.isfinite(hr).any() else np.nan,
            'hr_p90': float(np.nanquantile(hr[np.isfinite(hr)], .9)) if np.isfinite(hr).any() else np.nan,
            'speed_mean_mps': float(np.nanmean(spd)) if np.isfinite(spd).any() else np.nan,
            'cadence_mean': float(np.nanmean(cad)) if np.isfinite(cad).any() else np.nan,
            'altitude_gain_raw_m': alt_gain,
            'altitude_min_m': float(np.nanmin(alt)) if np.isfinite(alt).any() else np.nan,
            'altitude_max_m': float(np.nanmax(alt)) if np.isfinite(alt).any() else np.nan,
            'trackpoints': len(times),
        })
        activity.clear()
    return records

activities = pd.DataFrame([record for path in sorted(TCX_DIR.glob('*.tcx')) for record in audit_tcx(path)])
activities.to_csv(OUT / 'tcx_activity_summary.csv', index=False, encoding='utf-8-sig')

race_path = P002 / '处理后数据/P001_赛事完赛成绩-待矫正.xlsx'
road = pd.read_excel(race_path, sheet_name='公路马拉松')
trail = pd.read_excel(race_path, sheet_name='越野与跑山')
road_rows = []
for _, row in road.iterrows():
    distance = 42.195 if row['项目'] == '全程' else 21.0975
    road_rows.append({
        'event': row['赛事'], 'date_raw': str(row['日期（证书）']), 'race_family': 'road', 'event_type': row['项目'],
        'distance_km': distance, 'official_time_sec': seconds(row['净计时成绩']),
        'gun_time_sec': seconds(row['枪声成绩']), 'certificate_pace_sec_per_km': seconds(row['平均配速（分:秒/km）']),
        'source_image': row['来源图片'],
    })
trail_rows = []
for _, row in trail.iterrows():
    trail_rows.append({
        'event': row['赛事'], 'date_raw': str(row['赛事日期（证书）']), 'race_family': 'trail', 'event_type': '越野',
        'distance_km': float(row['组别距离（km）']), 'official_time_sec': seconds(row['完赛用时']),
        'gun_time_sec': np.nan, 'certificate_pace_sec_per_km': np.nan,
        'climb_certificate_m': row['累计爬升（m）'], 'source_image': row['来源图片'],
    })
races = pd.concat([pd.DataFrame(road_rows), pd.DataFrame(trail_rows)], ignore_index=True)
races['official_pace_sec_per_km'] = races.official_time_sec / races.distance_km
races['date_precision'] = races.date_raw.map(lambda x: 'range' if '至' in x else ('day' if x.startswith('20') and len(x) >= 19 else ('month' if len(x) == 7 else 'year')))
races.to_csv(OUT / 'race_labels_normalized.csv', index=False, encoding='utf-8-sig')

matches = []
for race in races.itertuples(index=False):
    if race.date_precision not in {'day', 'range'}:
        matches.append({'event': race.event, 'date_raw': race.date_raw, 'match_status': 'date_needs_correction', 'candidate_count': 0, 'candidates': ''})
        continue
    if race.date_precision == 'range':
        start_day = pd.Timestamp(race.date_raw[:10]).date()
        end_day = pd.Timestamp(race.date_raw[-10:]).date()
        day_mask = activities.local_date.map(lambda d: start_day <= pd.Timestamp(d).date() <= end_day if pd.notna(d) else False)
    else:
        day = pd.Timestamp(race.date_raw[:10]).date().isoformat()
        day_mask = activities.local_date.eq(day)
    candidate = activities[day_mask & (activities.sport == 'Running')].copy()
    candidate['distance_ratio'] = candidate.distance_m / 1000 / race.distance_km
    candidate['time_ratio'] = candidate.duration_sec / race.official_time_sec
    candidate['score'] = (candidate.distance_ratio - 1).abs().fillna(10) + (candidate.time_ratio - 1).abs().fillna(10)
    candidate = candidate.sort_values('score')
    names = [f'{r.file}|{r.distance_m/1000:.2f}km|{r.duration_sec/3600:.2f}h' for r in candidate.head(3).itertuples()]
    matches.append({'event': race.event, 'date_raw': race.date_raw, 'match_status': 'review_candidates' if len(candidate) else 'no_same_day_tcx', 'candidate_count': len(candidate), 'candidates': '; '.join(names)})
pd.DataFrame(matches).to_csv(OUT / 'race_tcx_candidate_matches.csv', index=False, encoding='utf-8-sig')

daily = pd.read_csv(P002 / '处理后数据/daily_features_P002.csv')
coverage_columns = ['rhr_median','sleep_duration_min','night_rmssd_median','steps_actual','sport_minutes','intensity_midhigh_min','night_hr_mean','stress_mean','spo2_mean','body_temp_mean']
coverage = []
for col in coverage_columns:
    coverage.append({'field': col, 'non_null_days': int(daily[col].notna().sum()), 'total_days': len(daily), 'coverage': float(daily[col].notna().mean())})
pd.DataFrame(coverage).to_csv(OUT / 'daily_field_coverage.csv', index=False, encoding='utf-8-sig')

summary = {
    'tcx_files': len(activities),
    'sports': activities.sport.value_counts().to_dict(),
    'tcx_start_utc': str(activities.start_utc.min()),
    'tcx_end_utc': str(activities.end_utc.max()),
    'race_counts': races.race_family.value_counts().to_dict(),
    'road_event_types': road['项目'].value_counts().to_dict(),
    'race_date_precision': races.date_precision.value_counts().to_dict(),
    'race_time_range_seconds_by_family': {k: [float(g.official_time_sec.min()), float(g.official_time_sec.max())] for k,g in races.groupby('race_family')},
    'daily_rows': len(daily),
    'note': 'TCX summaries are for cohort and linkage audit, not yet model-ready features.',
}
(OUT / 'audit_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=2))
print('\nDate precision and candidate status:')
print(pd.DataFrame(matches).match_status.value_counts())
print('\nDaily coverage:')
print(pd.DataFrame(coverage).to_string(index=False))
