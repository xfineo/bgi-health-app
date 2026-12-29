"""从 P001 原始分钟表统计三项心率预测任务的样本覆盖。"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from summarize_session_duration import DEFAULT_INPUT, DEFAULT_OUTPUT as DURATION_OUTPUT
from summarize_session_duration import EXCLUDED, HERE, SPORT_ORDER, STAND, WALK

DEFAULT_OUTPUT = HERE / 'heart_rate_task_coverage.csv'
GAP = 3
HORIZONS = np.arange(30)
UNKNOWN = 9999


def session_bounds(minutes, codes):
    if not len(minutes):
        return minutes, minutes, codes
    starts = np.flatnonzero(np.r_[True, (np.diff(minutes) != 1) | (np.diff(codes) != 0)])
    ends = np.r_[starts[1:] - 1, len(minutes) - 1]
    join = ((codes[starts[1:]] == codes[ends[:-1]])
            & (minutes[starts[1:]] - minutes[ends[:-1]] - 1 <= GAP))
    first = np.flatnonzero(np.r_[True, ~join])
    last = np.r_[first[1:] - 1, len(starts) - 1]
    return minutes[starts[first]], minutes[ends[last]], codes[starts[first]]


def has_record(minutes, lo, hi):
    return np.searchsorted(minutes, hi, side='right') > np.searchsorted(minutes, lo)


def summarize(input_path):
    tcol, ccol, ncol = 'minute_start_ms', 'sport_type_merged', 'sport_type_merged_cn'
    data = pd.read_csv(input_path, usecols=[tcol, ccol, ncol, 'hr_bpm']).sort_values(tcol)
    times = data[tcol]
    if times.empty or times.isna().any() or (times % 60000 != 0).any() or times.duplicated().any():
        raise ValueError('输入须有非空、唯一且按 60000 毫秒对齐的时间戳。')
    minutes = times.to_numpy(np.int64) // 60000
    codes = data[ccol].to_numpy(float)
    hr = np.isfinite(data.hr_bpm.to_numpy(float))
    eligible = np.isfinite(codes) & ~np.isin(codes, (*EXCLUDED, STAND))
    exercise = eligible & (codes != WALK)
    hr_minutes, exercise_minutes = minutes[hr], minutes[exercise]
    unknown_minutes = minutes[codes == UNKNOWN]
    start, end, session_code = session_bounds(minutes[eligible], codes[eligible])
    labels = data.loc[eligible, [ccol, ncol]].drop_duplicates().set_index(ccol)[ncol]
    if not labels.index.is_unique or labels.isna().any():
        raise ValueError('纳入统计的运动编码须各自对应一个非空中文名称。')
    names = labels.replace({'探险模式(户外探险)': '户外探险'}).reindex(session_code).to_numpy()

    def locate(query):
        idx = np.minimum(np.searchsorted(minutes, query), len(minutes) - 1)
        return idx, (minutes[idx] == query) & hr[idx]

    def exercise_targets(points, ids):
        idx, measured = locate(points[:, None] + HORIZONS)
        length = np.minimum(end[ids] - points + 1, 30)
        valid = measured & (codes[idx] == session_code[ids, None]) & (HORIZONS < length[:, None])
        return valid, (length > 10) & (5 * valid.sum(axis=1) > 4 * length)

    ids = np.arange(len(start))
    before, q_before = exercise_targets(start, ids)
    q_before &= (has_record(hr_minutes, start - 15, start - 1)
                 & ~has_record(exercise_minutes, start - 15, start - 1)
                 & ~has_record(unknown_minutes, start - 15, start - 1))

    # 起点偏移为 1、4、7…；剩余不足 11 分钟的窗口必不达标。
    counts = np.maximum(0, (end - start - 11) // 3 + 1)
    window_ids = np.repeat(ids, counts)
    offset = np.arange(len(window_ids)) - np.repeat(counts.cumsum() - counts, counts)
    points = start[window_ids] + 1 + 3 * offset
    during, q_during = exercise_targets(points, window_ids)
    q_during &= has_record(hr_minutes, points - 15, points - 1)

    next_idx = np.searchsorted(exercise_minutes, end, side='right')
    next_exercise = np.r_[exercise_minutes, np.iinfo(np.int64).max][next_idx]
    after_minutes = end[:, None] + 1 + HORIZONS
    idx, measured = locate(after_minutes)
    after = measured & (codes[idx] != UNKNOWN) & (after_minutes < next_exercise[:, None])
    prior = end[:, None] - np.arange(5)
    idx, measured = locate(prior)
    anchor = (measured & (codes[idx] == session_code[:, None]) & (prior >= start[:, None])).any(axis=1)
    # 分母为结束后至再次锻炼前的分钟数（最多 30 分钟），包含缺测。
    after_length = np.minimum(30, next_exercise - end - 1)
    after_count = after.sum(axis=1)
    q_after = anchor & (after_length > 5) & (5 * after_count > 4 * after_length)
    quiet = next_exercise > end + 15

    walk = session_code == WALK
    q_after &= ~walk
    periods = np.column_stack([after[:, :5].any(1), after[:, 5:15].any(1), after[:, 15:].any(1)])
    covered = periods.sum(axis=1)
    curve_train = q_after & (after.sum(axis=1) >= 3) & (covered >= 2)
    auxiliary = q_after & ~curve_train
    curve_test = q_after & (covered == 3)
    present = set(names[~walk])
    order = [name for name in SPORT_ORDER if name in present]
    order += sorted(present - set(order))
    groups = [('锻炼型运动小计', '锻炼型', ~walk)]
    groups += [(name, '锻炼型', (names == name) & ~walk) for name in order]
    groups.append(('走路（单列）', '非锻炼型', walk))
    # Unix 分钟加 8 小时后按自然日取整；集合范围为左闭右开。
    day = 1440
    tz = 480
    first_day, last_day = (minutes[[0, -1]] + tz) // day
    n_days = int(last_day - first_day + 1)
    if n_days < 7:
        raise ValueError('按 70/15/15 切分至少需要 7 个自然日。')
    edges = (first_day + np.array([0, 7 * n_days // 10, 17 * n_days // 20, n_days])) * day - tz
    splits = [('切分前', edges[0], edges[-1], True)]
    splits += [(name, lo, hi, False) for name, lo, hi in
               zip(('训练', '验证', '测试'), edges[:-1], edges[1:])]

    rows = []
    for split, lo, hi, unsplit in splits:
        whole = np.ones(len(start), dtype=bool) if unsplit else (start >= lo) & (end < hi)
        bx_ok = q_before if unsplit else q_before & (start - 15 >= lo)
        dy_ok = q_during if unsplit else q_during & (points - 15 >= lo)
        # 若 30 分钟内再次锻炼，判定截断也必须能看到再次锻炼的当分钟。
        ar_ok = q_after if unsplit else q_after & (end - 4 >= lo) & (np.minimum(end + 30, next_exercise) < hi)
        quiet_ok = quiet if unsplit else quiet & (end + 15 < hi)
        first_date, last_date = pd.to_datetime([lo + tz, hi - day + tz], unit='m').strftime('%Y-%m-%d')
        for name, kind, group in groups:
            mask = group & whole
            x, y, r = bx_ok & mask, dy_ok & mask[window_ids], ar_ok & mask
            for step in ['全部', *range(1, 31), '30步全部有效']:
                if step == '全部':
                    bx, dy, ar = x, y, r
                elif step == '30步全部有效':
                    bx, dy, ar = x & before.all(1), y & during.all(1), r & after.all(1)
                else:
                    col = step - 1
                    bx, dy, ar = x & before[:, col], y & during[:, col], r & after[:, col]
                rows.append((split, first_date, last_date, GAP, name, kind, step, int(mask.sum()), int(bx.sum()),
                             len(np.unique(window_ids[dy])), int(dy.sum()), int(ar.sum()), int((ar & quiet_ok).sum()),
                             int((ar & curve_train).sum()), int((ar & auxiliary).sum()),
                             int((ar & curve_test).sum()), int((ar & curve_test & quiet_ok).sum())))
    return pd.DataFrame(rows, columns=['数据集', '开始日期（含）', '结束日期（含）',
                                       '归并间隔（分钟）', '运动类别', '活动分类', '预测步或汇总',
                                       '归并会话数', '任务1运动前（场）', '任务2运动中（场）', '任务2运动中（窗口）',
                                       '任务3运动后（场）', '运动后前15分钟未检出锻炼亚组（场）',
                                       '恢复主训练候选（场）', '恢复仅辅助训练候选（场）',
                                       '恢复主测试候选（场）', '恢复主测试未检出锻炼亚组（场）'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=DEFAULT_INPUT)
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if args.output.resolve() in {args.input.resolve(), DURATION_OUTPUT.resolve()}:
        parser.error('输出不能覆盖原始输入或已有时长统计。')
    result = summarize(args.input)
    result.to_csv(args.output, index=False, encoding='utf-8-sig')
    print(f'已保存 {len(result)} 行统计：{args.output}')


if __name__ == '__main__':
    main()
