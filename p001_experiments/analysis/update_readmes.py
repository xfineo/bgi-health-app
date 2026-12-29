"""Add experiment-specific definitions and meaning to every project README."""
from pathlib import Path
import json
import os
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'DAY 1' / 'REPORT' / '_build_v2'))
from experiment_content import EXPERIMENTS

MARKER = '## 定义与意义（2026-12-23 更新）'
GLOSSARY = ROOT / 'GLOSSARY.md'
EXP = {exp['slug']: exp for exp in EXPERIMENTS}
TASK = {
    1: '开练前预测：用开练前信息预测开练后最多 30 分钟心率',
    2: '运动中预测：用截点 c 及以前信息预测之后最多 30 分钟心率',
    3: '运动后恢复：用记录结束及以前信息预测恢复曲线',
}
FIGURE_DEFS = {
    'EXP-00_env_manifest': ('输入指纹与环境图', 'SHA256 是输入版本指纹；哈希一致只证明输入相同，不证明模型有效。'),
    'EXP-01_sample_audit': ('样本、切分与覆盖图', '场次是独立会话，窗口是预测样本；coverage 必须结合分母和预测步理解。'),
    'EXP-02_v1_reproduce': ('归档指标与回读图', '差值为 0 表示归档回读一致，不表示从零重训一致或预测准确。'),
    'EXP-03_eval_baselines': ('可部署基线与误差图', 'practical MAE 是主指标；Bias 看方向，P90 看尾部，胜率看逐场一致性。'),
    'EXP-04_seed_stability': ('随机种子稳定性图', 'seed range 是不同种子的指标极差，用来识别随机波动，不是跨期置信区间。'),
    'EXP-05_tree_count': ('树数量对照图', '同时看种子极差和平均 MAE；增树用于降方差，不保证精度提高。'),
    'EXP-06_rolling_splits': ('滚动前向切分图', 'ΔMAE=模型−最强基线，负值更好；每个 fold 的队列和基线必须一起读。'),
    'EXP-07_strong_baselines': ('强基线裁决图', '最强简单基线随任务和切分确定；平均 MAE 与逐场胜率是不同证据。'),
    'EXP-08_light_tuning': ('轻量调参与采纳图', '验证最优、滚动候选和最终冻结是不同决策层；形式阈值通过不等于生产替换。'),
    'EXP-09_feature_contract': ('特征组、缺失率与来源覆盖图', '缺失率与覆盖率互为补集但必须注明分母；名义锁定列不等于有效信息列。'),
    'EXP-10_task2_causal_load': ('因果负荷双期图', '只比较截点前累计负荷；load_speed_m_per_min 单位是 m/min，验证改善需跨期复核。'),
    'EXP-11_hrr_audit': ('HRR 通道与 HRmax 扫描图', 'non_null 只表示非空；usable 还要求定义、覆盖和 as-of 合法，rhr_max 不是 HRmax。'),
    'EXP-12_task1_curves': ('历史开练曲线与 Bias 图', '历史曲线只用拟合集已发生标签；Bias 正负表示高估或低估，不能直接常数校正。'),
    'EXP-13_recovery_baselines': ('恢复基线与队列图', '恢复曲线比较必须带主分析场次数；4 场只作观察，不能用于替换模型。'),
    'EXP-14_pca_ablation': ('PCA/PLS 双期图', '成分数不是最终列数；只把验证最优与 locked 送入历史开发，增益需跨期复现。'),
    'EXP-15_classical_models': ('模型选型、开发与收敛图', '固定家族优先级不是按复杂度；收敛状态先约束候选资格，再看验证 MAE。'),
}
MODEL_DEFS = {
    'Ridge': '带 L2 正则的线性模型，用作快速、可解释的线性对照',
    'Huber': '使用 Huber 损失的稳健线性模型，必须先确认优化收敛',
    'ElasticNet': '结合 L1/L2 正则的线性模型，用于共线特征的稀疏对照',
    'ExtraTrees': '使用极端随机划分的树集成，是 v1 与当前主要对照模型',
    'RandomForest': '使用袋装样本和随机特征的森林，用于比较不同随机划分方式',
    'HistGB_squared': '平方误差直方图提升树，文件较小但仍需滚动复核',
    'HistGB_absolute': '绝对误差直方图提升树，更贴近 MAE 目标但不保证跨期稳定',
}


def glossary_link(file):
    return os.path.relpath(GLOSSARY, file.parent).replace(os.sep, '/')


def insert(file, body):
    text = file.read_text(encoding='utf-8')
    block = f'{MARKER}\n\n{body.strip()}\n\n统一术语与完整定义见 [`GLOSSARY.md`]({glossary_link(file)})。\n'
    if MARKER in text:
        start = text.index(MARKER)
        glossary_start = text.index('统一术语与完整定义见', start)
        end = text.index('\n', glossary_start) + 1
        current = text[start:end]
        if current == block:
            return False
        text = text[:start] + block + text[end:]
        file.write_text(text, encoding='utf-8')
        return True
    lines = text.splitlines()
    if lines and lines[0].startswith('# '):
        lines.insert(1, '\n' + block)
    else:
        lines.insert(0, block + '\n')
    file.write_text('\n'.join(lines).rstrip() + '\n', encoding='utf-8')
    return True


def experiment_body(exp):
    return f'''- **实验定义：** {exp['question']}
- **输入与操作的意义：** {exp['inputs']}。脚本按“{ ' → '.join(exp['steps']) }”执行，目的是控制变量，而不是只增加运行次数。
- **输出与指标的意义：** {exp['outputs']}。当前结果为：{exp['key']}
- **结果边界：** {exp['interpretation']}
- **决策含义：** {exp['answer']}'''


def task_values(task):
    practical = {1: 9.571, 2: 11.369, 3: 15.638}[task]
    intersection = {1: 9.443, 2: 11.343, 3: 16.064}[task]
    return practical, intersection


def task_figure_body(file, task, family=None):
    purpose = TASK[task]
    if 'EXP-15_classical_models' in file.parts:
        table = pd.read_csv(ROOT / 'DAY 1' / 'EXP-15_classical_models' / 'test_comparison.csv')
        row = table[table.task.eq(task) & table.family.eq(family)].iloc[0]
        model = MODEL_DEFS[family]
        convergence = '；本次优化已收敛' if family == 'Huber' else ''
        return f'''- **模型定义：** {family} 是{model}{convergence}。
- **任务定义：** {purpose}。
- **文件意义：** `model_validation_fit.joblib` 只用于验证选型；`model.joblib` 是 train+validation 后的重拟合模型，均不等于独立前向确认。
- **指标意义：** 历史开发 intersection MAE 为 {row.model_mae:.3f}，practical MAE 为 {row.practical_model_mae:.3f}；两者点集口径不同。
- **图片意义：** `mae.png` 看逐步绝对误差，`hr_quantiles.png` 看实测与预测的心率中位数及 P25–P75 会话间分位带，分位带不是预测置信区间。'''
    practical, intersection = task_values(task)
    if 'EXP-02_v1_reproduce' in file.parts:
        return f'''- **任务定义：** {purpose}。
- **文件意义：** `test_points.csv` 保存归档逐点预测，`test_mae_by_step.csv` 保存逐步汇总，`model_running.joblib` 用于回读，不表示当前代码已从零重训。
- **指标意义：** 本任务归档 intersection MAE 为 {intersection:.3f}，EXP-03 practical MAE 为 {practical:.3f}，不能交叉比较。
- **图片意义：** `mae.png` 看逐步误差，`hr_quantiles.png` 看实测与预测分位轨迹；P25–P75 表示会话间离散，不是预测区间。'''
    if 'EXP-03_eval_baselines' in file.parts:
        return f'''- **任务定义：** {purpose}。
- **指标意义：** v1 practical MAE 为 {practical:.3f}；`mae_vs_strong_baseline.png` 对比可部署最强基线，`bias_by_step.png` 看高估或低估，`p90_by_step.png` 看尾部误差，`session_mae_hist.png` 看场间分布。
- **结果边界：** h=1 时 previous_minute 等于 persistence，是合法下一分钟基线；h=2～30 使用目标前实测，只作事后对照。30 步平均 MAE 不能代替 h=1。'''
    if 'EXP-04_seed_stability' in file.parts:
        row = pd.read_csv(ROOT / 'DAY 1' / 'EXP-04_seed_stability' / 'seed_summary.csv').set_index('task').loc[task]
        return f'''- **任务定义：** {purpose}。
- **指标意义：** 三种子验证 MAE 均值为 {row.val_mae_mean:.3f}，极差为 {row.val_mae_range:.3f} bpm；极差用于判断随机波动，不能据此挑最佳种子。
- **结果边界：** 这是当前代码重训口径，不与归档 v1 逐点一致性混谈。'''
    if 'EXP-05_tree_count' in file.parts:
        row = pd.read_csv(ROOT / 'DAY 1' / 'EXP-05_tree_count' / 'tree_count_comparison.csv').set_index('task').loc[task]
        return f'''- **任务定义：** {purpose}。
- **指标意义：** 256 棵验证 MAE 均值为 {row.mean_256:.3f}，种子极差为 {row.range_256:.3f}；48 棵对应均值为 {row.mean_48:.3f}、极差为 {row.range_48:.3f}。
- **决策意义：** adopt_256 同时要求方差下降且平均 MAE 不明显退步，不是只比较单次最低值。'''
    if 'EXP-06_rolling_splits' in file.parts:
        table = pd.read_csv(ROOT / 'DAY 1' / 'EXP-06_rolling_splits' / 'rolling_summary.csv')
        z = table[table.task.eq(task)]
        deltas = '／'.join(f'{v:+.3f}' for v in z.delta_vs_baseline)
        return f'''- **任务定义：** {purpose}。
- **指标意义：** F0/F1/F2 的模型减最强基线 ΔMAE 分别为 {deltas} bpm，负值更好。
- **结果边界：** 每个 fold 的会话数和最强基线类型必须同时阅读；滚动开发回测不等于新增独立测试。'''
    if 'EXP-14_pca_ablation' in file.parts:
        if task == 3:
            result = 'locked 验证 MAE 为 12.644，降维没有超过 locked；历史开发主分析只有 4 场'
        else:
            values = {1: 'PLS_8 验证 9.931，历史开发 9.782 vs locked 9.553', 2: 'PLS_8 验证 9.721，历史开发 11.375 vs locked 11.367'}
            result = values[task]
        return f'''- **任务定义：** {purpose}。
- **指标意义：** {result}。
- **文件意义：** `development_mae_by_step.csv` 是逐步审计表；PCA/PLS 只压缩数值特征，anchor 和运动编码保留，因此成分数不等于最终列数。'''
    return f'- **任务定义：** {purpose}。\n- **图片意义：** 逐步 MAE 用于看误差随预测步的变化，分位带用于看会话间离散，两者都不是概率预测区间。'


def main():
    updated, skipped = [], []
    files = sorted(
        p for p in ROOT.rglob('README*.md')
        if '.venv' not in p.parts and '_build_v2' not in p.parts
    )
    for file in files:
        rel = file.relative_to(ROOT).as_posix()
        if rel in {'README.md', 'DAY 1/README.md', 'DAY 2/README.md'}:
            skipped.append(rel)
            continue
        if file.name == 'README_original.md':
            body = '''- **版本意义：** 本文件保留早期实验包说明，用于理解当时目录和口径，不作为最新结果的唯一依据。
- **当前阅读方式：** 先读 `DAY 1/README.md` 的最新结果与修正，再查统一术语表；历史数字必须核对数据版本、切分和指标口径。'''
        elif rel == 'DAY 1/SYNTHESIS/README.md':
            body = '''- **综合图定义：** SYNTHESIS 只读取上游 CSV 和逐点结果，不重新训练；用于检查不同实验是否给出一致证据。
- **双期图：** 对角线上方表示历史开发误差更大；滚动 ΔMAE 为负表示 ExtraTrees 更好。
- **异常轨迹：** 用于区分模型误差、设备切换、缺测和运动码边界，不能从单场外推平均表现。
- **覆盖与成本：** 场次数决定证据强度，wall-clock 秒数只表示本机训练与预测耗时，不是部署延迟。'''
        elif rel == 'DAY 1/SYNTHESIS/figures/README.md':
            body = '''- **01 双期散点：** 比较验证和历史开发 MAE，对角线上方表示后期误差变大。
- **02 滚动森林：** ΔMAE 负值更好；不同 fold 的基线和队列不可强行横比。
- **03 异常轨迹：** MAE 动态计算；任务 2 分开全场次多窗口和开场窗口。
- **04 样本覆盖：** 场次和窗口共同说明证据强度。
- **05/06 特征双期：** 因果负荷和 PLS 的验证增益都需历史开发复核。
- **07 字段可用性：** 原始覆盖不等于 v1 已验证可用。
- **08 成本：** 比较精度、训练秒数和模型大小，不把训练秒数当部署延迟。
- **09 调参决策：** 区分验证最优、滚动候选与最终冻结。
- **10 Huber 收敛：** 所有验证和重拟合均收敛，旧“未收敛”结论已失效。'''
        elif rel == 'DAY 1/EXP-03_06_stability/README.md':
            body = '''- **实验定义：** 这是 EXP-03～06 的联合运行目录，不是独立新实验，避免重复保存相同输出。
- **联合意义：** 评估增强、种子、树数量和滚动切分共享相同样本与训练链，用于形成连续稳定性证据。
- **结果边界：** 联合目录中的数值仍需回到对应 EXP 的切分、模型配置和指标口径解释。'''
        elif rel.startswith('DAY 2/'):
            skipped.append(rel)
            continue
        elif file.parent.name in EXP and file.name == 'README.md':
            body = experiment_body(EXP[file.parent.name])
        elif file.parent.parent.name in EXP and file.parent.name == 'figures':
            exp = EXP[file.parent.parent.name]
            purpose, definitions = FIGURE_DEFS[file.parent.parent.name]
            body = f'''- **图片定义：** {purpose}，用于回答“{exp['question']}”
- **指标与图形意义：** {definitions}
- **结果含义：** {exp['key']}
- **边界：** {exp['interpretation']}'''
        elif file.match('*/task_*/README.md') or file.match('*/task_*/figures/README.md'):
            task = int(file.parent.name.split('_')[1]) if file.parent.name.startswith('task_') else int(file.parent.parent.name.split('_')[1])
            family = None
            if 'EXP-15_classical_models' in file.parts:
                family = file.parts[file.parts.index('EXP-15_classical_models') + 1]
            body = task_figure_body(file, task, family)
        elif file.match('*/EXP-15_classical_models/*/README.md'):
            family = file.parent.name
            selection = pd.read_csv(ROOT / 'DAY 1' / 'EXP-15_classical_models' / 'validation_selection.csv')
            roles = []
            for row in selection.itertuples():
                if row.selected_family == family:
                    roles.append(f'任务 {row.task} 按验证规则入选')
            role = '；'.join(roles) if roles else '当前未按验证规则入选，结果仍用于同口径对照'
            convergence = '。本次三个任务验证与重拟合均已收敛' if family == 'Huber' else ''
            body = f'''- **模型定义：** {family} 是{MODEL_DEFS[family]}{convergence}。
- **选型意义：** {role}；验证最优、固定优先级入选和历史开发最优不是同一概念。
- **目录意义：** task_1/2/3 分别保存验证拟合模型、重拟合模型、逐点预测、逐步指标和图片，便于同口径复查。
- **结果边界：** 模型家族优劣必须结合切分、收敛状态和样本量，不能只凭单次 MAE 替换 v1。'''
        else:
            body = '''- **目录意义：** 本目录保存对应实验的说明、结果或图片，不是独立的新实验。
- **阅读口径：** 先确认所属任务、数据切分和指标定义，再解释数值；验证、历史开发与滚动结果不能混用。
- **结果边界：** 图片和 CSV 有脚本支撑不等于科学结论自动成立，仍需检查样本量和信息可用时刻。'''
        if insert(file, body):
            updated.append(rel)
        else:
            skipped.append(rel)
    summary = {'updated_count': len(updated), 'skipped_or_existing_count': len(skipped), 'updated': updated, 'skipped_or_existing': skipped}
    (ROOT / 'analysis' / 'readme_update_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in summary.items() if k != 'updated'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
