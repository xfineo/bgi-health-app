"""One-sentence, data-aligned captions for every current DAY 1 figure."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

CUSTOM = {
    'EXP-00_env_manifest/figures/input_fingerprint_and_environment.png': '3/3 核心输入哈希通过；Python 3.12.6，输入与依赖已固定。',
    'EXP-01_sample_audit/figures/sample_counts_by_split.png': '三任务场次按切分展示；任务 3 历史开发主分析仅 4 场。',
    'EXP-01_sample_audit/figures/cross_split_sessions.png': '三个任务跨切分会话均为 0，未见同场跨集合。',
    'EXP-01_sample_audit/figures/label_coverage_by_step.png': '逐步有效会话数随标签覆盖变化，长预测步样本会减少。',
    'EXP-02_v1_reproduce/figures/archive_mae_and_reload.png': '归档 MAE 重算差与模型回读差均为 0，证明归档回读一致。',
    'EXP-03_eval_baselines/figures/deployable_baseline_mae.png': '任务 2 v1 明显优于历史曲线；任务 1 差距小，任务 3 历史曲线更好。',
    'EXP-04_seed_stability/figures/seed_range_and_mae.png': '任务 2 种子波动最小；任务 1/3 波动超过 0.1 bpm。',
    'EXP-05_tree_count/figures/tree_count_range_and_mae.png': '任务 1/2 可采用 256 棵；任务 3 平均 MAE 变差，保留 48 棵。',
    'EXP-06_rolling_splits/figures/rolling_delta_forest.png': '任务 2 三个切分均胜出；任务 1 后期翻转，任务 3 队列与基线变化。',
    'EXP-07_strong_baselines/figures/model_vs_strongest_baseline.png': '复杂模型必须相对最强简单基线判断，任务 2 优势最明确。',
    'EXP-07_strong_baselines/figures/rolling_delta_vs_strongest.png': '任务 2 跨期均为负差值；任务 1 仅原切分胜出。',
    'EXP-07_strong_baselines/figures/session_win_rate.png': '逐场胜率提醒：平均 MAE 占优不等于每场都占优。',
    'EXP-08_light_tuning/figures/validation_candidates.png': '任务 1 max_features=1.0 验证最佳；任务 2 验证最优与滚动候选不同。',
    'EXP-08_light_tuning/figures/rolling_candidate_delta.png': '任务 1 两个后期切分改善、原切分反向；任务 2/3 未达采纳阈值。',
    'EXP-08_light_tuning/figures/adoption_decision.png': '任务 1 仅冻结为后续对照，任务 2/3 保留 locked，不作最终替换。',
    'EXP-09_feature_contract/figures/locked_groups_by_task.png': '任务 1 使用四组、任务 2 两组、任务 3 仅 context，特征按 as-of 锁定。',
    'EXP-09_feature_contract/figures/locked_missing_rates.png': '任务 1 有 6 个名义锁定列按契约恒缺失，不回填 v1。',
    'EXP-09_feature_contract/figures/source_coverage.png': '日表 RHR 覆盖高不等于已验证可用；RMSSD 覆盖过低。',
    'EXP-10_task2_causal_load/figures/causal_load_two_periods.png': '因果负荷验证改善 0.110，历史开发仅 0.036，暂不替换。',
    'EXP-11_hrr_audit/figures/hrmax_scan_result.png': '扫描仅命中 rhr_max，它是静息心率日最大值，不是 HRmax。',
    'EXP-11_hrr_audit/figures/hrr_channel_coverage.png': 'RHR 日表覆盖高，分钟 rest_bpm 和 RMSSD 不足，HRR 停止。',
    'EXP-12_task1_curves/figures/task1_curve_mae_bias.png': 'v1 原切分仅比历史曲线好 0.26 bpm，且跨期优势翻转。',
    'EXP-13_recovery_baselines/figures/recovery_mae_bias.png': '历史恢复曲线 12.44 低于 v1 15.64，但仅 4 场，不能下结论。',
    'EXP-14_pca_ablation/figures/pca_pls_validation_components.png': '任务 1/2 的 PLS_8 验证最优，任务 3 降维未超过 locked。',
    'EXP-14_pca_ablation/figures/pca_pls_development.png': 'PLS_8 验证增益未在历史开发复现，保留手工特征。',
    'EXP-15_classical_models/figures/validation_selection_mae.png': '任务 1 选 RF、任务 2 保留 ET、任务 3 按固定优先级选 Huber。',
    'EXP-15_classical_models/figures/development_family_mae.png': '任务 1 开发 ET 更好；任务 2 HistGB 略低但未滚动复核；任务 3 仅 4 场。',
    'EXP-15_classical_models/figures/huber_convergence.png': 'Huber 验证与重拟合均收敛，旧“未收敛”表述已失效。',
    'SYNTHESIS/figures/01_val_vs_development_scatter.png': '验证更好不等于后期更好；任务 1 的模型排序发生翻转。',
    'SYNTHESIS/figures/02_rolling_delta_forest.png': '任务 2 跨期优势最一致；任务 3 的队列与基线变化，−5.91 不横比。',
    'SYNTHESIS/figures/03_trace_task1_sid62431.png': '任务 1 异常场 MAE 40.52：低心率跑步与设备切换共同造成大误差。',
    'SYNTHESIS/figures/03_trace_task2_sid64029.png': '任务 2 异常场多窗口 MAE 38.99、开场窗口 34.53，边界语义是关键。',
    'SYNTHESIS/figures/03_trace_task3_sid64029.png': '同一异常场恢复 MAE 21.45，结束后心率未按恢复曲线下降。',
    'SYNTHESIS/figures/04_split_coverage.png': '样本覆盖决定结论强度；任务 3 原历史开发主分析仅 4 场。',
    'SYNTHESIS/figures/05_causal_load_two_periods.png': '因果负荷验证改善 0.110，历史开发仅 0.036，未跨期兑现。',
    'SYNTHESIS/figures/06_pca_pls_components.png': 'PLS_8 在任务 1/2 验证最优，任务 3 未超过 locked。',
    'SYNTHESIS/figures/06b_pca_pls_development.png': 'PLS_8 历史开发未复现验证增益，继续保留手工特征。',
    'SYNTHESIS/figures/07_feature_availability.png': '字段覆盖与 as-of 共同决定可用性；日表 RHR 不直接回填 v1。',
    'SYNTHESIS/figures/08_accuracy_time_size.png': 'HistGB 文件更小但训练更慢；训练秒数是本机实测，不是部署延迟。',
    'SYNTHESIS/figures/09_tuning_decision.png': 'EXP-08 验证最优与滚动候选分开；任务 1 只冻结为后续对照。',
    'SYNTHESIS/figures/10_huber_convergence.png': 'Huber 三个任务验证与重拟合均收敛，未收敛候选排除规则已生效。',
}

ARCHIVE_MAE = {1: 9.443, 2: 11.343, 3: 16.064}
PRACTICAL_MAE = {1: 9.571, 2: 11.369, 3: 15.638}
STRONGEST = {1: ('historical_curve', 9.833), 2: ('historical_curve', 12.793), 3: ('historical_curve', 12.444)}
BIAS = {1: 2.779, 2: 4.002, 3: -10.558}
P90 = {1: 21.434, 2: 17.494, 3: 26.083}
SESSIONS = {1: 31, 2: 44, 3: 4}


def _task_from(rel):
    for part in Path(rel).parts:
        if part.startswith('task_'):
            return int(part.split('_')[1])
    if rel.startswith('SYNTHESIS/'):
        return None
    return None


def _rolling_caption(task):
    table = pd.read_csv(ROOT / 'EXP-06_rolling_splits' / 'rolling_summary.csv')
    z = table[table.task.eq(task)]
    deltas = '／'.join(f'{v:+.2f}' for v in z.delta_vs_baseline)
    return f'任务 {task} 三个切分 ΔMAE 为 {deltas} bpm；负值表示模型优于最强基线。'


def _exp08_caption(rel, task):
    selection = pd.read_csv(ROOT / 'EXP-08_light_tuning' / 'validation_selection.csv').set_index('task').loc[task]
    rolling = pd.read_csv(ROOT / 'EXP-08_light_tuning' / 'rolling_tuning.csv')
    z = rolling[rolling.task.eq(task)]
    if rel.endswith('validation_mae.png'):
        return f'任务 {task}：locked 验证 MAE {selection.locked_validation_mae:.3f}，{selection.selected_variant} 为 {selection.selected_validation_mae:.3f}。'
    if rel.endswith('rolling_mae.png') or rel.endswith('rolling_delta.png'):
        return f'任务 {task}：{selection.selected_variant} 滚动 ΔMAE 为 ' + '／'.join(f'{v:+.3f}' for v in z.delta_vs_locked) + '。'
    f0 = z[z.fold.eq('F0_original')].iloc[0]
    return f'任务 {task} 原历史开发：候选 {f0.candidate_mae:.3f} vs locked {f0.locked_mae:.3f}，Δ={f0.delta_vs_locked:+.3f}。'


def _exp15_caption(rel):
    parts = Path(rel).parts
    test = pd.read_csv(ROOT / 'EXP-15_classical_models' / 'test_comparison.csv')
    if len(parts) >= 4 and parts[0] == 'EXP-15_classical_models' and parts[1] != 'figures':
        family, task = parts[1], int(parts[2].split('_')[1])
        row = test[test.task.eq(task) & test.family.eq(family)].iloc[0]
        if rel.endswith('hr_quantiles.png'):
            return f'任务 {task}｜{family}：展示实测与预测心率分位轨迹；历史开发 practical MAE {row.practical_model_mae:.3f}。'
        return f'任务 {task}｜{family}：历史开发 intersection MAE {row.model_mae:.3f}，practical MAE {row.practical_model_mae:.3f}。'
    task = _task_from(rel)
    if task is not None:
        z = test[test.task.eq(task)].sort_values('practical_model_mae')
        best = z.iloc[0]
        return f'任务 {task} 七模型逐步对照：历史开发 practical MAE 最低为 {best.family} {best.practical_model_mae:.3f}。'
    return '七类传统模型的验证与历史开发对照，固定样本、特征、切分和会话权重。'


def caption_for(rel):
    if rel in CUSTOM:
        return CUSTOM[rel]
    task = _task_from(rel)
    name = Path(rel).name
    if rel.startswith('EXP-02_') and task:
        if name == 'mae.png':
            return f'任务 {task} 归档逐步 MAE；intersection MAE {ARCHIVE_MAE[task]:.3f}，practical MAE {PRACTICAL_MAE[task]:.3f}。第 1 步需单独读，不能只看 30 步平均。'
        return f'任务 {task} 实测与归档模型心率分位轨迹；分位带表示会话间离散，不是置信区间。'
    if rel.startswith('EXP-03_') and task:
        base, value = STRONGEST[task]
        if name == 'mae_vs_strong_baseline.png':
            return f'任务 {task}：v1 practical MAE {PRACTICAL_MAE[task]:.3f}，最强基线 {base} {value:.3f}。这是 30 步平均，h=1 需另报。'
        if name == 'bias_by_step.png':
            return f'任务 {task}：v1 整体 Bias {BIAS[task]:+.3f} bpm；逐步曲线用于观察高估或低估。'
        if name == 'p90_by_step.png':
            return f'任务 {task}：v1 整体 P90 AE {P90[task]:.3f} bpm，关注尾部误差而非仅看均值。'
        return f'任务 {task}：{SESSIONS[task]} 场历史开发会话的逐场 MAE 分布，v1 均值为 {PRACTICAL_MAE[task]:.3f}。'
    if rel.startswith('EXP-04_') and task:
        table = pd.read_csv(ROOT / 'EXP-04_seed_stability' / 'seed_summary.csv').set_index('task').loc[task]
        return f'任务 {task} 三种子验证 MAE 均值 {table.val_mae_mean:.3f}，极差 {table.val_mae_range:.3f} bpm。'
    if rel.startswith('EXP-05_') and task:
        row = pd.read_csv(ROOT / 'EXP-05_tree_count' / 'tree_count_comparison.csv').set_index('task').loc[task]
        return f'任务 {task}：256 棵验证 MAE 均值 {row.mean_256:.3f}，种子极差 {row.range_256:.3f} bpm。'
    if rel.startswith('EXP-06_') and task:
        return _rolling_caption(task)
    if rel.startswith('EXP-08_') and task:
        return _exp08_caption(rel, task)
    if rel.startswith('EXP-10_'):
        return '因果负荷验证改善 0.110 bpm，历史开发仅改善 0.036 bpm；后段未同步下降。'
    if rel.startswith('EXP-12_'):
        return '任务 1：v1 原切分 MAE 9.571 vs 历史曲线 9.833，滚动切分优势翻转。'
    if rel.startswith('EXP-13_'):
        return '任务 3：历史恢复曲线 12.444 vs v1 15.638；仅 4 场，曲线只作观察。'
    if rel.startswith('EXP-14_') and task:
        if task == 3:
            return '任务 3：locked 验证 MAE 12.644，降维未超过 locked；历史开发仅 4 场。'
        values = {1: (9.931, 9.782, 9.553), 2: (9.721, 11.375, 11.367)}
        val, pls, locked = values[task]
        return f'任务 {task}：PLS_8 验证 {val:.3f}；历史开发 {pls:.3f} vs locked {locked:.3f}，增益未复现。'
    if rel.startswith('EXP-15_'):
        return _exp15_caption(rel)
    return f'{Path(rel).parts[0]}｜{name}：展示该实验对应结果，解释口径以同目录 CSV 为准。'
