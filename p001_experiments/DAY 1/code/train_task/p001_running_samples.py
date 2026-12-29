"""Frozen P001 running-cohort sample extraction and causal window features.

口径与 W001 一致（见 data.md），差异仅在：数据源为 data/data_p001，队列限定为跑步会话。
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
HERE = SCRIPT_DIR
# 归档会把本文件复制到各任务的 v1 目录，因此向上查找含统计脚本的 data_dist 目录，
# 使路径解析不依赖文件所在层级。
def find_dist(start):
    for p in [start, *start.parents]:
        candidate = p / 'data_dist'
        if (candidate / 'summarize_heart_rate_tasks.py').exists():
            return candidate
    raise FileNotFoundError('未找到 data_dist 统计目录。')


DIST = find_dist(SCRIPT_DIR)
PROJECT = DIST.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(DIST))
import summarize_heart_rate_tasks as ref

MINUTE = ref.DEFAULT_INPUT
DAILY = MINUTE.with_name('daily_features.csv')
SLEEP = PROJECT.parent / 'output/03_events/sleep_events.csv'
# 左闭右开，按北京时间自然日 70/15/15 切分，与 heart_rate_task_coverage.csv 一致。
DATES = ('2022-11-14', '2025-09-03', '2026-04-10', '2026-11-16')
EDGES = np.array([int(pd.Timestamp(d, tz='Asia/Shanghai').timestamp()) // 60 for d in DATES])
SPLITS = ('训练', '验证', '测试')
GROUPS = ('running',)
GROUP_ZH = ('跑步',)
RUN_CODE = 4
RUN_NAME = '跑步'
H = np.arange(30)
DAY, TZ = 1440, 480
SLEEP_FIELDS = ('sleep_dur_last', 'sleep_deep_last', 'sleep_rem_last', 'sleep_wakecnt_last',
                'sleep_hours_since_wake', 'sleep_dur_same', 'sleep_deep_same', 'sleep_rem_same',
                'sleep_wakecnt_same', 'sleep_dur_prev', 'sleep_deep_prev', 'sleep_rem_prev',
                'sleep_wakecnt_prev', 'sleep_dur_mean3', 'sleep_deep_mean3', 'sleep_rem_mean3',
                'sleep_dur_mean7', 'sleep_deep_mean7', 'sleep_rem_mean7',
                'sleep_q_ok', 'sleep_q_rise_mismatch', 'sleep_q_fallasleep_mismatch',
                'sleep_q_bed_mismatch', 'sleep_q_multi_device')
DAILY_FIELDS = ('sport_minutes', 'sport_n_events', 'steps_actual', 'active_hours',
                'intensity_midhigh_min', 'rhr_median')
EXPECTED = {1: (174, 34, 31),
            2: ((288, 4004), (47, 746), (44, 614)),
            3: (149, 15, 4)}


def finite(values):
    return np.where(np.isfinite(values), values, np.nan)


class Samples:
    def __init__(self):
        df = pd.read_csv(MINUTE, usecols=['minute_start_ms', 'sport_type_merged',
                         'sport_type_merged_cn', 'hr_bpm', 'steps', 'act_deviceCode']).sort_values('minute_start_ms')
        ts = df.minute_start_ms
        assert len(ts) and ts.notna().all() and (ts % 60000 == 0).all() and ts.is_unique
        self.m = ts.to_numpy(np.int64) // 60000
        assert np.all(np.diff(self.m) > 0)
        self.code = df.sport_type_merged.to_numpy(float)
        self.hr = finite(df.hr_bpm.to_numpy(float))
        self.steps = finite(df.steps.to_numpy(float))
        self.eligible = np.isfinite(self.code) & ~np.isin(self.code, (*ref.EXCLUDED, ref.STAND))
        self.exercise = self.eligible & (self.code != ref.WALK)
        labels = df.loc[self.eligible, ['sport_type_merged', 'sport_type_merged_cn']].drop_duplicates()
        assert labels.sport_type_merged.is_unique and labels.sport_type_merged_cn.notna().all()
        self.labels = labels.set_index('sport_type_merged').sport_type_merged_cn.to_dict()
        assert self.labels[RUN_CODE] == RUN_NAME
        self.start, self.end, self.scode = ref.session_bounds(self.m[self.eligible], self.code[self.eligible])
        self.split = np.searchsorted(EDGES, self.start, side='right') - 1
        assert ((0 <= self.split) & (self.split < 3)).all()
        self.whole = self.end < EDGES[self.split + 1]
        self.daily, self.provenance = self.audit_background(df)
        self.sleep = self.load_sleep()

    def locate(self, q):
        i = np.minimum(np.searchsorted(self.m, q), len(self.m) - 1)
        return i, self.m[i] == q

    def audit_background(self, df):
        daily = pd.read_csv(DAILY, low_memory=False).set_index('local_date')
        assert daily.index.is_unique
        day = (self.m + TZ) // DAY
        idx = pd.to_datetime(day, unit='D').strftime('%Y-%m-%d')
        sport = pd.DataFrame({'day': idx[np.isfinite(self.code)], 'm': self.m[np.isfinite(self.code)]})
        sport['segment'] = sport.m.diff().gt(2).add(sport.m.diff().isna()).cumsum()
        active = pd.DataFrame({'day': idx[df.act_deviceCode.notna()],
                               'hour': self.m[df.act_deviceCode.notna()] // 60})
        reconstructed = pd.DataFrame({
            'sport_minutes': sport.groupby('day').size(),
            'sport_n_events': sport.groupby('day').segment.nunique(),
            'steps_actual': pd.Series(self.steps, index=idx).groupby(level=0).sum(min_count=1),
            'active_hours': active.groupby('day').hour.nunique()})
        out = pd.DataFrame(index=daily.index)
        details = {}
        for name in DAILY_FIELDS:
            src = daily[name].to_numpy(float) if name in daily else np.full(len(daily), np.nan)
            if name in reconstructed:
                calc = reconstructed[name].reindex(daily.index).to_numpy(float)
                agree = np.isfinite(src) & np.isfinite(calc) & np.isclose(src, calc, rtol=0, atol=1e-8)
                out[name] = np.where(agree, src, np.nan)
                details[name] = {'method': 'daily CSV values verified against closed minute records',
                                 'verified_days': int(agree.sum()),
                                 'unverified_reported_days': int((np.isfinite(src) & ~agree).sum())}
            else:
                out[name] = np.nan
                details[name] = {'method': 'missing: no verified as-of availability for archived daily field'}
        out.index = np.array([(pd.Timestamp(d) - pd.Timestamp('1970-01-01')).days for d in out.index])
        sleep = pd.read_csv(SLEEP)
        main = sleep[sleep.sleep_type.eq('main')].copy()
        # 核对共享睡眠事件源是否属于 P001：与 P001 日表的就寝/起床/时长键逐一比对。
        def keys(frame, bed, wake, dur):
            a = pd.to_datetime(frame[bed], format='mixed', errors='coerce').dt.strftime('%Y-%m-%d %H:%M:%S')
            b = pd.to_datetime(frame[wake], format='mixed', errors='coerce').dt.strftime('%Y-%m-%d %H:%M:%S')
            return {(x, y, z) for x, y, z in zip(a, b, frame[dur]) if pd.notna(x) and pd.notna(y) and pd.notna(z)}
        mkeys = keys(main, 'bedtime_local', 'wake_local', 'duration_min')
        dkeys = keys(daily, 'bedtime_local', 'wake_time_local', 'sleep_duration_min')
        shared = len(mkeys & dkeys)
        table = self.load_sleep()
        return out, {'daily': details, 'sleep': {
            'rows': len(sleep), 'main_rows': len(main),
            'p001_daily_sleep_rows': int(daily.sleep_duration_min.notna().sum()) if 'sleep_duration_min' in daily else 0,
            'matching_p001_daily_bed_wake_duration_keys': shared,
            'shared_event_source_belongs_to_p001': shared > 100,
            'source_has_subject_column': False, 'columns': list(sleep.columns),
            'source_used': 'P001 日表自带睡眠字段（daily_features.csv）',
            'days_with_sleep': len(table),
            'availability_rule': '睡眠记录的起床时刻即其可用时刻：只有 wake_time <= 预测时刻的睡眠才可用，'
                                 '因此只使用活动前已经结束的睡眠；凌晨活动取前一夜的睡眠。',
            'quality_filter': '不过滤；ok / 起夜不一致 / 入睡时间不一致 / 多设备 等标记作为特征列进入模型。',
            'policy': '共享 sleep_events.csv 与 P001 日表的就寝/起床/时长键几乎不匹配，判定不属于 P001，不使用；'
                      '改用 P001 日表自带的逐日睡眠记录，按起床时刻判定可用性，只使用活动前已结束的睡眠。'}}

    def load_sleep(self):
        """P001 日表自带的逐日睡眠记录，按起床时刻判定可用性。"""
        daily = pd.read_csv(DAILY, low_memory=False)
        z = daily.dropna(subset=['sleep_duration_min']).copy()
        epoch = pd.Timestamp('1970-01-01')
        bed = pd.to_datetime(z.bedtime_local, format='mixed', errors='coerce')
        wake = pd.to_datetime(z.wake_time_local, format='mixed', errors='coerce')
        assert (wake > bed).all(), 'P001 日表睡眠存在起床早于入睡的记录。'
        # (wake - bed) 与 sleep_duration_min 必须一致，否则时长不可信。
        span = (wake - bed).dt.total_seconds() / 60
        assert ((span - z.sleep_duration_min).abs() <= 5).all(), 'P001 日表睡眠时长与起止时刻不一致。'
        assert (wake.dt.date == pd.to_datetime(z.local_date).dt.date).all(), 'P001 睡眠起床时刻必须落在同一自然日。'
        out = pd.DataFrame({
            'day': ((pd.to_datetime(z.local_date) - epoch).dt.total_seconds() // 86400).to_numpy(),
            'wake_min': ((wake - epoch).dt.total_seconds() // 60).to_numpy(),
            'dur': z.sleep_duration_min.to_numpy(float),
            'deep': z.sleep_deep_pct.to_numpy(float),
            'rem': z.sleep_rem_pct.to_numpy(float),
            'wakecnt': z.sleep_wake_count.to_numpy(float),
        })
        flag = z.sleep_quality_flag.fillna('')
        out['q_ok'] = flag.eq('ok').to_numpy(float)
        out['q_rise_mismatch'] = flag.str.contains('rise_mismatch').to_numpy(float)
        out['q_fallasleep_mismatch'] = flag.str.contains('fallasleep_mismatch').to_numpy(float)
        out['q_bed_mismatch'] = flag.str.contains('bed_mismatch').to_numpy(float)
        out['q_multi_device'] = flag.str.contains('multi_device').to_numpy(float)
        return out.sort_values('wake_min').reset_index(drop=True)

    def extract(self, task):
        s, e, k = self.start, self.end, self.scode
        sid = np.arange(len(s))
        vhr = self.m[np.isfinite(self.hr)]
        ex = self.m[self.exercise]
        nxt = np.r_[ex, np.iinfo(np.int64).max][np.searchsorted(ex, e, side='right')]
        if task == 2:
            n = np.maximum(0, (e - s - 11) // 3 + 1)
            sid = np.repeat(sid, n)
            t = s[sid] + 1 + 3 * (np.arange(len(sid)) - np.repeat(n.cumsum() - n, n))
        else:
            t = s.copy() if task == 1 else e + 1
        c = t - 1
        split = self.split[sid]
        lo, hi = EDGES[split], EDGES[split + 1]
        q = t[:, None] + H
        i, record = self.locate(q)
        measured = record & np.isfinite(self.hr[i])
        if task in (1, 2):
            length = np.minimum(e[sid] - t + 1, 30)
            label = measured & (self.code[i] == k[sid, None]) & (H < length[:, None])
            good = (length > 10) & ref.has_record(vhr, t - 15, c)
            if task == 1:
                unk = self.m[self.code == ref.UNKNOWN]
                good &= ~ref.has_record(ex, t - 15, c) & ~ref.has_record(unk, t - 15, c)
            boundary = t - 15 >= lo
            ai = np.searchsorted(vhr, c, side='right') - 1
            anchor_min = vhr[np.maximum(ai, 0)]
        else:
            length = np.minimum(nxt - e - 1, 30)
            label = measured & (self.code[i] != ref.UNKNOWN) & (q < nxt[:, None])
            prev = c[:, None] - np.arange(5)
            j, present = self.locate(prev)
            ok = present & np.isfinite(self.hr[j]) & (self.code[j] == k[:, None]) & (prev >= s[:, None])
            anchor_min = prev[np.arange(len(t)), np.argmax(ok, axis=1)]
            good = (length >= 6) & ok.any(1) & (k != ref.WALK)
            boundary = (e - 4 >= lo) & (np.minimum(e + 30, nxt) < hi)
        good &= 5 * label.sum(1) > 4 * length
        quiet = (nxt[sid] > e[sid] + 15) & (e[sid] + 15 < hi)
        bands = label[:, :5].any(1).astype(int) + label[:, 5:15].any(1) + label[:, 15:].any(1)
        whole = self.whole[sid]
        keep = good & whole & boundary & (k[sid] == RUN_CODE)
        aud = pd.DataFrame({'sid': sid, 'split': split, 'group': 'running',
                            'whole': whole, 'base_quality': good, 'within_boundary': boundary,
                            'in_cohort': k[sid] == RUN_CODE, 'kept': keep})
        j, present = self.locate(anchor_min[keep])
        assert present.all() and np.isfinite(self.hr[j]).all()
        f = aud.loc[keep, ['sid', 'split', 'group']].reset_index(drop=True).assign(
            code=k[sid[keep]].astype(int), t=t[keep], c=c[keep], start=s[sid[keep]],
            end=e[sid[keep]], anchor=self.hr[j], anchor_min=anchor_min[keep],
            length=length[keep], quiet=quiet[keep], bands=bands[keep],
            train_ok=(bands[keep] >= 2) & (label[keep].sum(1) >= 3), test_ok=bands[keep] == 3)
        y = np.where(label[keep], self.hr[i[keep]], np.nan)
        assert (f.anchor_min <= f.c).all() and (f.anchor_min >= EDGES[f.split]).all()
        assert np.all(~np.isfinite(y) | ((f.t.to_numpy()[:, None] + H) < EDGES[f.split.to_numpy() + 1, None]))
        return f, y, aud

    def features(self, task, f):
        context, activity, daily, sl = [], [], [], []

        def stats(v):
            return (np.mean(v), np.std(v, ddof=1) if len(v) > 1 else np.nan, np.ptp(v)) if len(v) else (np.nan,) * 3

        def slope(x, v):
            if len(v) < 2:
                return np.nan
            x = x - x.mean()
            return np.dot(x, v) / np.dot(x, x)

        for r in f.itertuples():
            lo = EDGES[r.split]
            d = (r.c + TZ) // DAY
            hour = ((r.c + TZ) % DAY) / 60
            dow = (d + 3) % 7
            a = {'anchor': r.anchor, 'anchor_age': r.c - r.anchor_min, 'hour_sin': np.sin(2 * np.pi * hour / 24),
                 'hour_cos': np.cos(2 * np.pi * hour / 24), 'dow': dow, 'weekend': int(dow >= 5),
                 **{f'daypart_{j}': int(hour // 6 == j) for j in range(4)}}
            b = {'sport_code': str(r.code)}
            for w in (3, 5, 10, 15):
                ts = np.arange(r.c - w + 1, r.c + 1)
                # 恢复门槛只要求 5 分钟；可选特征不借用相邻切分的数据。
                i, p = self.locate(ts)
                p &= ts >= lo
                v = p & np.isfinite(self.hr[i])
                step = p & np.isfinite(self.steps[i])
                mean, sd, ran = stats(self.hr[i[v]])
                vals = (mean, sd, ran, v.sum() / w, slope(ts[v], self.hr[i[v]])) if ts[0] >= lo else (np.nan,) * 5
                a.update({f'hr_{name}_{w}m': val for name, val in zip(('mean', 'sd', 'range', 'coverage', 'slope'), vals)})
                vals = (self.steps[i[step]].sum() if step.any() else np.nan, step.sum() / w,
                        (p & self.exercise[i]).sum(), (p & (self.code[i] == r.code)).sum()) if ts[0] >= lo else (np.nan,) * 4
                b.update({f'{name}_{w}m': val for name, val in zip(('steps', 'steps_coverage', 'exercise_minutes', 'target_minutes'), vals)})
            if task in (2, 3):
                l, h = np.searchsorted(self.m, [r.start, r.c + 1])
                same = self.code[l:h] == r.code
                v = same & np.isfinite(self.hr[l:h])
                t, vals = self.m[l:h][v], self.hr[l:h][v]
                b.update(elapsed_min=r.c - r.start + 1, observed_same_code_minutes=int(same.sum()),
                         same_hr_n=len(vals))
                b.update(zip(('same_hr_mean', 'same_hr_sd', 'same_hr_range'), stats(vals)))
                if task == 3:
                    tail = t >= r.c - 4
                    b['same_hr_tail_slope_5m'] = slope(t[tail], vals[tail])
                    b['same_hr_tail_change_5m'] = vals[tail][-1] - vals[tail][0] if tail.sum() >= 2 else np.nan
            bg = {}
            for w in (1, 3, 7):
                z = self.daily.reindex(np.arange(d - w, d)) if (d - w) * DAY - TZ >= lo else None
                for col in DAILY_FIELDS:
                    arr = z[col].dropna().to_numpy() if z is not None else []
                    bg[f'{col}_prev{w}d'] = np.mean(arr) if len(arr) else np.nan
                    bg[f'{col}_prev{w}d_n'] = len(arr) if z is not None else np.nan
            context.append(a); activity.append(b); daily.append(bg)
            sl.append(self.sleep_features(r.c, d, lo))
        blocks = [pd.DataFrame(rows) for rows in (context, activity, daily)]
        blocks.append(pd.DataFrame(sl, columns=SLEEP_FIELDS))
        return pd.concat(blocks, axis=1), [list(b.columns) for b in blocks]

    def sleep_features(self, cutoff, day, lo):
        """活动前的睡眠特征：只使用起床时刻早于预测时刻的睡眠记录。

        起床时刻即该记录的可用时刻，因此凌晨活动只能用到前一夜的睡眠。
        质量标记不过滤，作为特征列进入模型。
        """
        s = self.sleep
        # 只保留已结束（wake_min <= cutoff）的睡眠记录。
        k = np.searchsorted(s.wake_min.to_numpy(), cutoff, side='right')
        avail = s.iloc[:k]
        # 与日级背景一致：不借用集合边界之前的日期，避免特征依赖相邻集合。
        avail = avail[avail.day >= (lo + TZ) // DAY]
        same = avail[avail.day == day]
        prev = avail[avail.day == day - 1]
        out = {}
        last = avail.iloc[-1] if len(avail) else None
        for name, row in (('last', last), ('same', same.iloc[-1] if len(same) else None),
                          ('prev', prev.iloc[-1] if len(prev) else None)):
            out[f'sleep_dur_{name}'] = row.dur if row is not None else np.nan
            out[f'sleep_deep_{name}'] = row.deep if row is not None else np.nan
            out[f'sleep_rem_{name}'] = row.rem if row is not None else np.nan
            out[f'sleep_wakecnt_{name}'] = row.wakecnt if row is not None else np.nan
        out['sleep_hours_since_wake'] = (cutoff - last.wake_min) / 60 if last is not None else np.nan
        for w in (3, 7):
            recent = avail[avail.day >= day - w + 1]
            out[f'sleep_dur_mean{w}'] = recent.dur.mean() if len(recent) else np.nan
            out[f'sleep_deep_mean{w}'] = recent.deep.mean() if len(recent) else np.nan
            out[f'sleep_rem_mean{w}'] = recent.rem.mean() if len(recent) else np.nan
        for q in ('ok', 'rise_mismatch', 'fallasleep_mismatch', 'bed_mismatch', 'multi_device'):
            out[f'sleep_q_{q}'] = float(getattr(last, f'q_{q}')) if last is not None else np.nan
        return out


def audit_samples(samples, task, f, y, raw):
    expected = pd.read_csv(ref.DEFAULT_OUTPUT, dtype={'预测步或汇总': str})
    replay = ref.summarize(MINUTE)
    replay['预测步或汇总'] = replay['预测步或汇总'].astype(str)
    pd.testing.assert_frame_equal(expected, replay)
    expected = expected.set_index(['数据集', '运动类别', '预测步或汇总'])
    audits = []
    for split, split_name in enumerate(SPLITS):
        for step in ('全部', *map(str, range(1, 31)), '30步全部有效'):
            z = (f.split == split)
            if step == '全部':
                k = z
            elif step == '30步全部有效':
                k = z & np.isfinite(y).all(1)
            else:
                k = z & np.isfinite(y[:, int(step) - 1])
            row = expected.loc[(split_name, RUN_NAME, step)]
            assert row['开始日期（含）'] == DATES[split]
            assert row['结束日期（含）'] == str(pd.Timestamp(DATES[split + 1]).date() - pd.Timedelta(days=1))
            n, nw = f.loc[k, 'sid'].nunique(), int(k.sum())
            if task == 1:
                assert n == nw == row['任务1运动前（场）']
                main = n
                if step == '全部':
                    assert n == EXPECTED[1][split]
            if task == 2:
                assert (n, nw) == (row['任务2运动中（场）'], row['任务2运动中（窗口）'])
                main = n
                if step == '全部':
                    assert (n, nw) == EXPECTED[2][split]
            if task == 3:
                assert n == nw == row['任务3运动后（场）']
                for cond, col in ((f.quiet, '运动后前15分钟未检出锻炼亚组（场）'),
                                  (f.train_ok, '恢复主训练候选（场）'), (~f.train_ok, '恢复仅辅助训练候选（场）'),
                                  (f.test_ok, '恢复主测试候选（场）'), (f.test_ok & f.quiet, '恢复主测试未检出锻炼亚组（场）')):
                    assert (k & cond).sum() == row[col]
                main = int((k & (f.train_ok if split == 0 else f.test_ok)).sum())
                if step == '全部':
                    assert main == EXPECTED[3][split]
            sess = (samples.split == split) & (samples.scode == RUN_CODE)
            assert (sess & samples.whole).sum() == row['归并会话数']
            base = raw.split.eq(split) & raw.in_cohort
            r = raw[base & raw.base_quality & raw.whole & ~raw.within_boundary]
            audits.append(dict(split=split_name, step=step, sessions=n, windows=nw, main_sessions=main,
                               train_eligible_sessions=int((k & f.train_ok).sum()) if task == 3 else n,
                               final_fit_eligible_sessions=(int((k & f.train_ok).sum()) if task == 3 else n) if split < 2 else 0,
                               auxiliary_sessions=int((k & ~f.train_ok).sum()) if task == 3 else 0,
                               quiet_main_sessions=int((k & f.test_ok & f.quiet).sum()) if task == 3 else None,
                               whole_sessions=int((sess & samples.whole).sum()),
                               cross_split_sessions=int((sess & ~samples.whole).sum()),
                               boundary_rejected_windows=int(len(r)),
                               boundary_rejected_sessions=int(r.sid.nunique())))
    return pd.DataFrame(audits)
