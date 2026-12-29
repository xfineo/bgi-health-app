"""P001 running cohort: session-weighted direct residual models and an independent test report."""
import hashlib
import json
import platform
import shutil
import sys
from importlib.metadata import version
from pathlib import Path

sys.dont_write_bytecode = True
import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Noto Sans SC']
matplotlib.rcParams['axes.unicode_minus'] = False
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import Ridge
from threadpoolctl import threadpool_limits

from p001_running_samples import (DAILY, DATES, DIST, EDGES, GROUPS, H, HERE, MINUTE, PROJECT,
                                  RUN_CODE, RUN_NAME, SLEEP, SLEEP_FIELDS, Samples, audit_samples, ref)

SEED = 42
GROUP_NAMES = ('context', 'activity', 'daily', 'sleep')
RIDGE = {'alpha': 0.01, 'solver': 'cholesky', 'random_state': SEED}
TREES = {'n_estimators': 48, 'max_depth': 13, 'min_samples_leaf': 12, 'max_features': 0.8,
         'n_jobs': 2, 'random_state': SEED}
TASK_DIR = {1: 'task_1_before', 2: 'task_2_during', 3: 'task_3_recovery'}
METHODS = ('model', 'persistence', 'previous_minute')
DISPLAY = {'model': '模型（一次前推）', 'persistence': '持久性基线（最近有效实测）',
           'previous_minute': '前一分钟参照（滚动，回溯）', 'actual': '实测心率'}
COLORS = dict(model='#1872b6', persistence='#c76920', previous_minute='#458752', actual='#222222')


def fit_transform_spec(x, features):
    numeric = [c for c in features if c != 'sport_code']
    a = x[numeric].to_numpy(float)
    present = np.isfinite(a)
    med = np.array([np.median(col[ok]) if ok.any() else 0 for col, ok in zip(a.T, present.T)])
    filled = np.where(present, a, med)
    scale = filled.std(0)
    return {'numeric': numeric, 'median': med, 'mean': filled.mean(0), 'scale': np.where(scale > 0, scale, 1),
            'categories': sorted(x.sport_code.unique()) if 'sport_code' in features else []}


def design(bundle, x, rows, steps):
    spec = bundle['transform']
    a = x[spec['numeric']].to_numpy(float)[rows]
    miss = ~np.isfinite(a)
    a = np.where(miss, spec['median'], a)
    cats = (x.sport_code.to_numpy()[rows, None] == np.array(spec['categories'])[None, :]) if spec['categories'] else np.empty((len(rows), 0))
    h = (steps + 1) / 30
    if bundle['family'] == 'Ridge':
        a = (a - spec['mean']) / spec['scale']
        basis = np.column_stack([h, h * h, h * h * h, *[np.maximum(h - k / 30, 0) ** 3 for k in (5, 10, 15, 20, 25)]])
        interactions = np.column_stack([a[:, spec['numeric'].index('anchor')], cats])
        return np.column_stack([a, miss, cats, basis, (interactions[:, :, None] * basis[:, None, :]).reshape(len(rows), -1)])
    return np.column_stack([a, miss, cats, h])


def fit(f, x, y, features, family):
    rows, steps = np.where(np.isfinite(y))
    windows = f.groupby('sid').sid.transform('size').to_numpy()
    weights = 1 / (windows[rows] * np.isfinite(y).sum(1)[rows])
    totals = pd.Series(weights).groupby(f.sid.to_numpy()[rows]).sum()
    assert len(totals) == f.sid.nunique() and np.allclose(totals, 1)
    estimator = Ridge(**RIDGE) if family == 'Ridge' else ExtraTreesRegressor(**TREES)
    b = {'family': family, 'features': features, 'transform': fit_transform_spec(x, features),
         'estimator': estimator, 'fit_sessions': len(totals), 'fit_windows': len(f), 'fit_labeled_points': len(rows)}
    estimator.fit(design(b, x, rows, steps), y[rows, steps] - f.anchor.to_numpy()[rows], sample_weight=weights)
    if family == 'ExtraTrees':
        estimator.set_params(n_jobs=1)  # Sum tree predictions in a fixed order.
    return b


def predict(bundle, x):
    rows = np.repeat(np.arange(len(x)), 30)
    steps = np.tile(H, len(x))
    return bundle['estimator'].predict(design(bundle, x, rows, steps)).reshape(-1, 30) + x.anchor.to_numpy()[:, None]


def score(f, y, p):
    i, h = np.where(np.isfinite(y))
    error = pd.DataFrame({'sid': f.sid.to_numpy()[i], 'step': h + 1, 'model': np.abs(p[i, h] - y[i, h]),
                           'persistence': np.abs(f.anchor.to_numpy()[i] - y[i, h])})
    session = error.groupby(['step', 'sid'])[list(METHODS[:2])].mean()
    means = session.groupby(level=0).mean().reindex(range(1, 31))
    means['sessions'] = session.groupby(level=0).size().reindex(range(1, 31), fill_value=0)
    means['windows'] = error.groupby('step').size().reindex(range(1, 31), fill_value=0)
    means['model_minus_persistence'] = means.model - means.persistence
    return means


def points(samples, f, y, p):
    t = f.t.to_numpy()[:, None] + H
    j, record = samples.locate(t - 1)
    prior = np.where(record & (t - 1 >= EDGES[f.split.to_numpy(), None]) & (t - 1 < EDGES[f.split.to_numpy() + 1, None]), samples.hr[j], np.nan)
    n = len(f)
    result = f.loc[f.index.repeat(30), ['sid', 'group', 'code', 'split', 'start', 'end', 'c', 'anchor_min', 'length', 'quiet']].reset_index(drop=True)
    result['step'] = np.tile(H + 1, n)
    result['target_min'] = t.ravel()
    result['actual'] = y.ravel()
    result['model'] = p.ravel()
    result['persistence'] = np.repeat(f.anchor.to_numpy(), 30)
    result['previous_minute'] = prior.ravel()
    result['label_mask'] = result.actual.notna()
    result['practical_mask'] = result.label_mask & result[['model', 'persistence']].notna().all(axis=1)
    result['intersection_mask'] = result.practical_mask & result.previous_minute.notna()
    assert result.practical_mask.equals(result.label_mask)
    assert (result.target_min - result.c == result.step).all()
    for col in ('start', 'end', 'c', 'anchor_min', 'target_min'):
        result[f'{col}_beijing'] = pd.to_datetime(result[col], unit='m', utc=True).dt.tz_convert('Asia/Shanghai')
    return result


def report(point, task):
    groups = {g: point[point.group.eq(g)] for g in point.group.unique()}
    if task == 3:
        groups['quiet'] = point[point.quiet]
    mae, quant = [], []
    for g, z in groups.items():
        for h in H + 1:
            a = z[z.step.eq(h)]
            lab = a[a.label_mask]
            both = a[a.practical_mask]
            inter = a[a.intersection_mask]
            row = dict(group=g, step=int(h), label_sessions=lab.sid.nunique(), label_windows=len(lab),
                       practical_sessions=both.sid.nunique(), practical_windows=len(both),
                       intersection_sessions=inter.sid.nunique(), intersection_windows=len(inter),
                       lost_sessions=lab.sid.nunique() - inter.sid.nunique(), lost_windows=len(lab) - len(inter))
            for method in METHODS:
                row[f'{method}_mae'] = (inter[method] - inter.actual).abs().groupby(inter.sid).mean().mean()
            for method in METHODS[:2]:
                row[f'practical_{method}_mae'] = (both[method] - both.actual).abs().groupby(both.sid).mean().mean()
            mae.append(row)
            session = inter.groupby('sid')[['actual', *METHODS]].median()
            for method in ('actual', *METHODS):
                p25, p50, p75 = session[method].quantile([.25, .5, .75])
                quant.append(dict(group=g, step=int(h), method=method, sessions=len(session), windows=len(inter),
                                  p25=p25, p50=p50, p75=p75))
    return pd.DataFrame(mae), pd.DataFrame(quant)


def text_width_in(text, fontsize):
    """按中文字宽约等于字号、英文约 0.55 倍字号估算文本宽度（英寸）。"""
    points = sum(fontsize if ord(c) > 0x7F else fontsize * 0.55 for c in text)
    return points / 72


def wrap_text(text, fontsize, width_in):
    """按可用宽度把中文脚注折成多行。"""
    lines, current = [], ''
    for ch in text:
        if text_width_in(current + ch, fontsize) > width_in and current:
            lines.append(current)
            current = ch
        else:
            current += ch
    if current:
        lines.append(current)
    return '\n'.join(lines)


def plots(out, mae, quant, task):
    groups = mae.group.unique()
    titles = dict(running='跑步 / 主测试集', quiet='结束后前 15 分钟未检出锻炼')
    for kind, table, methods in [('mae', mae, METHODS), ('hr_quantiles', quant, ('actual', *METHODS))]:
        fig, axs = plt.subplots(1, len(groups), figsize=(6.4 * len(groups), 4.8), sharey=True, squeeze=False)
        fig.subplots_adjust(top=.80, bottom=.17, wspace=.14)
        fig.suptitle(f'P001 跑步 任务 {task} | ' + ('逐预测步会话等权 MAE' if kind == 'mae' else '会话心率中位数与 P25–P75 分位带'), y=.98)
        for ax, g in zip(axs[0], groups):
            d = table[table.group.eq(g)]
            for method in methods:
                a = d if kind == 'mae' else d[d.method.eq(method)]
                ax.plot(a.step, a[f'{method}_mae'] if kind == 'mae' else a.p50, color=COLORS[method], label=DISPLAY[method], linewidth=1.8)
                if kind != 'mae':
                    ax.fill_between(a.step, a.p25, a.p75, color=COLORS[method], alpha=.12)
            ax.set(title=titles[g], xlabel='预测步长（分钟）', xlim=(1, 30), xticks=[1, 5, 10, 15, 20, 25, 30])
            ax.grid(alpha=.25)
        axs[0, 0].set_ylabel('MAE（bpm）' if kind == 'mae' else '心率（bpm）')
        handles, labels = axs[0, 0].get_legend_handles_labels()
        # 图例按可用宽度决定列数，避免条目被画布边缘裁切；行宽取最宽的一行。
        available = fig.get_size_inches()[0] - .4
        legend_fontsize = 10
        widths = [text_width_in(label, legend_fontsize) + .85 for label in labels]
        while legend_fontsize > 7 and max(widths) > available:
            legend_fontsize -= .5
            widths = [text_width_in(label, legend_fontsize) + .85 for label in labels]
        ncol = len(labels)
        while ncol > 1 and max(sum(widths[i] for i in range(r, min(r + ncol, len(widths))))
                               for r in range(0, len(widths), ncol)) > available:
            ncol -= 1
        rows = -(-len(labels) // ncol)
        fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(.5, .955), ncol=ncol,
                   frameon=False, fontsize=legend_fontsize, handlelength=1.6, columnspacing=1.4)
        fig.subplots_adjust(top=.80 - .035 * (rows - 1))
        note = '每步仅使用三种方法同时有效的同一批测试点；各步有效场数见配套 CSV。'
        if kind != 'mae':
            note += ' 分位带表示会话间离散程度，不是置信区间。'
        wrapped = wrap_text(note, 9, fig.get_size_inches()[0] - .8)
        lines = wrapped.count('\n') + 1
        fig.text(.5, .045, wrapped, ha='center', fontsize=9, linespacing=1.5)
        fig.subplots_adjust(bottom=.17 + .045 * (lines - 1))
        fig.savefig(out / f'{kind}.png', dpi=160)
        plt.close(fig)


def fingerprint(path):
    with path.open('rb') as f:
        value = hashlib.file_digest(f, 'sha256').hexdigest()
    return {'path': str(path.relative_to(PROJECT.parent)), 'bytes': path.stat().st_size, 'sha256': value}


def json_write(out, name, obj):
    (out / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def csv_write(out, name, obj):
    obj.to_csv(out / name, index=False, encoding='utf-8-sig', na_rep='NA')


def run(task, only_audit=False):
    out = HERE / TASK_DIR[task] / 'v1'
    samples = Samples()
    f, y, raw = samples.extract(task)
    audit = audit_samples(samples, task, f, y, raw)
    if task == 1:
        sensitivity = []
        frozen_gap = ref.GAP
        try:
            for gap in (1, 5, 10):
                ref.GAP = gap
                a = ref.summarize(MINUTE)
                cols = ['数据集', '开始日期（含）', '结束日期（含）', '归并间隔（分钟）', '运动类别', '预测步或汇总', '归并会话数', '任务1运动前（场）']
                sensitivity.append(a[cols])
        finally:
            ref.GAP = frozen_gap
    print(f'Task {task}: all coverage assertions passed', flush=True)
    if only_audit:
        return
    x, blocks = samples.features(task, f)
    # 睡眠输入不得使用预测时刻之后才结束的睡眠记录。
    assert x['sleep_hours_since_wake'].dropna().min() >= 0
    assert x['sleep_dur_last'].notna().mean() > .9, '最近一次已结束睡眠应覆盖绝大多数样本。'
    config = {'task': task, 'version': 'v1', 'cohort': 'running', 'seed': SEED, 'split_edges_beijing_half_open': DATES, 'gap': 3,
              'ridge': RIDGE, 'extra_trees': TREES, 'blas_threads': 1, 'feature_blocks': dict(zip(GROUP_NAMES, blocks)),
              'ridge_basis': 'h/30, square, cube, positive-part cubes at steps 5,10,15,20,25; each interacts with anchor and sport one-hot',
              'training_weight': '1/(session windows * window labeled steps)',
              'selection': 'unrounded mean over supported stepwise session-equal MAEs; pool within strictly <0.1 bpm of minimum; prefer Ridge then fewer features',
              'sleep_inputs': 'P001 日表自带逐日睡眠记录；起床时刻即可用时刻，只使用 wake_time <= 预测时刻的睡眠；'
                              '质量标记不过滤，作为特征列进入模型',
              'recovery_timing': 'offline prediction at inferred session end; no end confirmation delay simulated',
              'background_provenance': samples.provenance,
              'python': platform.python_version(), 'libraries': {k: version(k) for k in ('numpy', 'pandas', 'scikit-learn', 'scipy', 'matplotlib', 'joblib', 'threadpoolctl')},
              'inputs': [fingerprint(p) for p in (MINUTE, DAILY, SLEEP, ref.DEFAULT_OUTPUT, DIST / 'data.md',
                                                 DIST / 'summarize_session_duration.py', DIST / 'summarize_heart_rate_tasks.py',
                                                 Path(ref.__file__))],
              'engine': [fingerprint(p) for p in (Path(__file__), HERE / 'p001_running_samples.py')]}
    assert not (out / 'run.json').exists(), f'Archive already complete: {out}'
    archive_files = list(out.iterdir()) if out.exists() else []
    assert all(p.name == 'run_v1.py' for p in archive_files), f'Refusing to overwrite existing v1 artifacts: {out}'
    validation_rows, validation_steps, final = [], [], {}
    test_inputs = {}
    with threadpool_limits(limits=1):
        # 先锁定全部候选配置，再生成任何测试集预测。
        for group in GROUPS:
            m = f.group.eq(group)
            train = m & f.split.eq(0)
            val = m & f.split.eq(1)
            refit = m & f.split.lt(2)
            test = m & f.split.eq(2)
            if task == 3:
                train &= f.train_ok
                refit &= f.train_ok
                val &= f.test_ok
                test &= f.test_ok
            candidates = []
            for family in ('Ridge', 'ExtraTrees'):
                for level, group_name in enumerate(GROUP_NAMES):
                    features = sum(blocks[:level + 1], [])
                    b = fit(f[train], x[train], y[train], features, family)
                    p = predict(b, x[val])
                    assert np.isfinite(p).all()
                    metrics = score(f[val], y[val], p)
                    info = dict(group=group, family=family, feature_group=group_name, feature_level=level,
                                steps=int(metrics.model.notna().sum()),
                                model_mae=float(metrics.model.mean()), persistence_mae=float(metrics.persistence.mean()),
                                model_minus_persistence=float(metrics.model_minus_persistence.mean()))
                    candidates.append(info)
                    validation_steps.append(metrics.reset_index().assign(group=group, family=family, feature_group=group_name))
            best = min(v['model_mae'] for v in candidates)
            chosen = min((v for v in candidates if v['model_mae'] - best < .1),
                         key=lambda v: (v['family'] != 'Ridge', v['feature_level']))
            for v in candidates:
                v['selected'] = v is chosen
            validation_rows.extend(candidates)
            b = fit(f[refit], x[refit], y[refit], sum(blocks[:chosen['feature_level'] + 1], []), chosen['family'])
            b.update(task=task, group=group, feature_group=chosen['feature_group'], seed=SEED)
            final[group] = b
            test_inputs[group] = test
            print(f'Task {task} {group}: {chosen["family"]}/{chosen["feature_group"]}; refit {b["fit_sessions"]} sessions', flush=True)
        predictions = pd.concat([points(samples, f[mask], y[mask], predict(final[g], x[mask]))
                                 for g, mask in test_inputs.items()], ignore_index=True)
        mae, quant = report(predictions, task)
    summary = {}
    for group, g in mae.groupby('group', sort=False):
        summary[group] = {'intersection_steps': int(g.model_mae.notna().sum()), 'practical_steps': int(g.practical_model_mae.notna().sum()),
                          **{c: float(g[c].mean()) if g[c].notna().any() else None for c in g if c.endswith('_mae')},
                          'label_points': int(g.label_windows.sum()), 'intersection_points': int(g.intersection_windows.sum())}
    out.mkdir(parents=True, exist_ok=True)
    for engine in (Path(__file__), HERE / 'p001_running_samples.py'):
        shutil.copyfile(engine, out / engine.name)
    csv_write(out, 'sample_audit.csv', audit)
    if task == 1:
        csv_write(out, 'session_gap_sensitivity.csv', pd.concat(sensitivity, ignore_index=True))
    val_steps = pd.concat(validation_steps, ignore_index=True)
    keys = ['group', 'family', 'step']
    compare = val_steps[val_steps.feature_group.eq('sleep')].merge(
        val_steps[val_steps.feature_group.eq('daily')][keys + ['model']], on=keys, suffixes=('_sleep', '_daily'), validate='one_to_one')
    compare['sleep_minus_daily_mae'] = compare.model_sleep - compare.model_daily
    csv_write(out, 'sleep_vs_daily_by_step.csv', compare[keys + ['sessions', 'windows', 'model_daily', 'model_sleep', 'sleep_minus_daily_mae']])
    csv_write(out, 'validation_candidates.csv', pd.DataFrame(validation_rows))
    csv_write(out, 'validation_by_step.csv', val_steps)
    csv_write(out, 'test_points.csv', predictions)
    reread = pd.read_csv(out / 'test_points.csv', float_precision='round_trip')
    check_mae, check_quant = report(reread, task)
    pd.testing.assert_frame_equal(mae, check_mae)
    pd.testing.assert_frame_equal(quant, check_quant)
    csv_write(out, 'test_mae_by_step.csv', mae)
    csv_write(out, 'test_hr_quantiles.csv', quant)
    plots(out, pd.read_csv(out / 'test_mae_by_step.csv'), pd.read_csv(out / 'test_hr_quantiles.csv'), task)
    for g, b in final.items():
        joblib.dump(b, out / f'model_{g}.joblib', compress=3)
        mask = test_inputs[g]
        with threadpool_limits(limits=1):
            restored = predict(joblib.load(out / f'model_{g}.joblib'), x[mask]).ravel()
        np.testing.assert_array_equal(restored, predictions.loc[predictions.group.eq(g), 'model'].to_numpy())
    config['selected'] = [v for v in validation_rows if v['selected']]
    config['final_fit'] = {g: {k: v for k, v in b.items() if k.startswith('fit_')} for g, b in final.items()}
    config['quiet_same_as_main'] = bool(predictions.quiet.all()) if task == 3 else None
    config['test_summary'] = summary
    json_write(out, 'run.json', config)
    print(json.dumps(summary, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    args = sys.argv[1:]
    assert args and all(a in ('1', '2', '3', '--audit-only') for a in args)
    for a in args:
        if a != '--audit-only':
            run(int(a), only_audit='--audit-only' in args)
