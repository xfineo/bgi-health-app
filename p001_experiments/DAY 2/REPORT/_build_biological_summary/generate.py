from pathlib import Path
import shutil
import yaml

ROOT = Path('/Users/gracelin/BGI copy/p001_experiments')
OUT = ROOT / 'DAY 2/REPORT/P001_DAY1-2_生理问题与实验证据'
PAGES = OUT / 'pages'
MEDIA = OUT / 'media'
PAGES.mkdir(parents=True, exist_ok=True)
MEDIA.mkdir(parents=True, exist_ok=True)

media_sources = {
    'rolling.png': ROOT / 'DAY 1/SYNTHESIS/figures/02_rolling_delta_forest.png',
    'trace_t1.png': ROOT / 'DAY 1/SYNTHESIS/figures/03_trace_task1_sid62431.png',
    'trace_t2.png': ROOT / 'DAY 1/SYNTHESIS/figures/03_trace_task2_sid64029.png',
    'trace_t3.png': ROOT / 'DAY 1/SYNTHESIS/figures/03_trace_task3_sid64029.png',
    'coverage.png': ROOT / 'DAY 1/SYNTHESIS/figures/04_split_coverage.png',
    'task2_baselines.png': ROOT / 'DAY 1/EXP-03_eval_baselines/task_2/figures/mae_vs_strong_baseline.png',
    'tuning.png': ROOT / 'DAY 1/SYNTHESIS/figures/09_tuning_decision.png',
    'val_dev.png': ROOT / 'DAY 1/SYNTHESIS/figures/01_val_vs_development_scatter.png',
    'features.png': ROOT / 'DAY 1/SYNTHESIS/figures/07_feature_availability.png',
    'task1_blocks.png': ROOT / 'DAY 2/EXP-17_single_block_ablation/figures/task_1_single_block_delta.png',
    'task2_h1.png': ROOT / 'DAY 2/EXP-17_single_block_ablation/figures/task_2_h1.png',
    'mlp.png': ROOT / 'DAY 2/EXP-21_sequence_models/figures/validation_mlp_comparison.png',
}
for name, src in media_sources.items():
    shutil.copy2(src, MEDIA / name)

C = {'bg':'#F7F4ED','ink':'#202622','muted':'#6E756F','primary':'#1F5A4C','accent':'#C76435','line':'#D5D8D0','pale':'#E9ECE5','white':'#FFFFFF'}
FONT = 'MiSans'
pages = []

def fill(color): return {'type':'solid','color':color}
def txt(eid,x,y,w,h,text,size=16,color='$ink',bold=False,align='left',valign='top',lh=1.25):
    return {'elementId':eid,'elementType':'text','bounds':[x,y,w,h],'content':{'text':text,'fontSize':size,'fontFamily':FONT,'color':color,'bold':bold,'lineHeight':lh,'align':[align,valign]}}
def shape(eid,x,y,w,h,color,name='rect',border=None):
    d={'elementId':eid,'elementType':'shape','bounds':[x,y,w,h],'shapeName':name,'fill':fill(color)}
    if border: d['border']=border
    return d
def rule(eid,x,y,w,color='$line',width=1):
    return {'elementId':eid,'elementType':'line','bounds':[x,y,w,1],'viewBox':[w,1],'points':f'0,0 {w},0','curve':'sharp','border':{'style':'solid','width':width,'color':color}}
def img(eid,x,y,w,h,src,crop=None,fitmode='contain'):
    d={'elementId':eid,'elementType':'image','bounds':[x,y,w,h],'src':src,'fit':{'mode':fitmode}}
    if crop: d['crop']=crop
    return d
def table(eid,x,y,w,h,rows,widths,size=13):
    return {'elementId':eid,'elementType':'table','bounds':[x,y,w,h],'columnWidths':widths,'rowHeights':[1/len(rows)]*len(rows),'rows':[[{'text':str(v),'fontSize':size,'fontFamily':FONT,'align':['left','middle']} for v in row] for row in rows],'style':'$default'}
def base(title,section,source=''):
    n=len(pages)+1
    els=[txt('title',48,25,850,48,title,28,bold=True),rule('head-rule',48,78,864,'$primary',2),txt('section',48,500,420,18,section,10,'$muted'),txt('source',410,500,450,18,source,9,'$muted',align='right'),txt('page',875,500,38,18,f'{n:02d}',10,'$primary',bold=True,align='right')]
    return els
def add(title,section,elements,source='',pageType='content',background='$bg'):
    n=len(pages)+1
    name=f'pages/{n:02d}.page'
    pages.append(name)
    data={'pageType':pageType,'background':fill(background),'elements':base(title,section,source)+elements}
    (OUT/name).write_text(yaml.safe_dump(data,allow_unicode=True,sort_keys=False,width=120),encoding='utf-8')
def add_raw(name,data):
    pages.append(name)
    (OUT/name).write_text(yaml.safe_dump(data,allow_unicode=True,sort_keys=False,width=120),encoding='utf-8')
def bullets(items): return '\n'.join('• '+x for x in items)

# 01 Cover
add_raw('pages/01.page',{'pageType':'cover','background':fill('$bg'),'elements':[
    shape('cover-band',0,0,28,540,'$primary'),
    img('cover-trace',515,0,445,540,'media/trace_t2.png',crop={'top':0.12,'bottom':0.63},fitmode='cover'),
    shape('cover-shade',500,0,15,540,'$accent'),
    txt('kicker',58,54,400,24,'P001｜DAY 1–2 研究汇总',13,'$primary',True),
    txt('cover-title',58,112,420,150,'从心率生理反应\n到分钟级预测',42,bold=True,lh=1.15),
    txt('cover-sub',58,285,390,75,'运动开始、运动中与恢复期的\n生物学问题、实验分类和证据边界',19,'$muted',lh=1.4),
    rule('cover-rule',58,390,350,'$primary',2),
    txt('cover-foot',58,414,390,52,'核心关注：下一分钟心率是否更接近真实值，\n同时保持未来 30 分钟曲线不退化',15,'$ink',lh=1.4),
    txt('cover-date',58,490,300,20,'实验范围：EXP-00～23｜2026-12',11,'$muted')
]})

add('先回答：模型学到了什么，还缺什么','研究结论',[
    txt('lead',55,100,850,52,'模型已能描述部分典型心率轨迹，但下一分钟预测仍未稳定超过简单生理惯性。',23,'$primary',True),
    table('summary',55,176,850,220,[
        ['生理阶段','当前证据','研究判断'],
        ['运动开始','原切分仅领先历史曲线 0.28 bpm；回退后落后 0.26／0.86','历史典型反应仍很强，个体模型未稳定增益'],
        ['运动中','full-30 三折 ΔMAE −1.43／−0.79／−1.40；h=1 为 8.26 vs 8.30','中长视野有效，下一分钟基本打平 persistence'],
        ['停止运动后','F0 历史开发仅 4 场；模型 15.48 vs 历史恢复曲线 12.44','恢复标签与队列不足，不能选模型'],
    ],[0.19,0.42,0.39],13),
    txt('bottom',55,425,850,52,'两天主要贡献：建立可信比较口径，排除未复现的增益；尚未形成新的生产模型。',17,'$ink',True)
],'DAY 1 EXP-06／EXP-12／EXP-13；DAY 2 EXP-17')

add('生物学总问题：心率如何随运动刺激变化','生物学问题',[
    txt('q1',60,108,250,36,'① 运动开始',21,'$primary',True),
    txt('q1b',60,150,250,95,'心血管系统从静息状态进入运动状态。历史曲线描述“通常怎样上升”，模型尝试识别“这次是否不同”。',16,lh=1.4),
    txt('q2',365,108,250,36,'② 运动过程中',21,'$primary',True),
    txt('q2b',365,150,250,95,'心率受强度、惯性和短时波动共同影响。下一分钟更依赖当前状态，30 分钟更依赖典型轨迹。',16,lh=1.4),
    txt('q3',670,108,240,36,'③ 停止运动后',21,'$primary',True),
    txt('q3b',670,150,240,95,'心率通常下降，但设备结束不代表生理恢复。再运动、缺测和个体差异常改变恢复曲线。',16,lh=1.4),
    rule('bio-line',60,275,850,'$line',1),
    txt('bigq',60,305,850,80,'能否只用预测截点以前的可穿戴记录，预测之后 1～30 分钟的心率，并在不同时间和场次中保持可信？',25,'$ink',True,lh=1.35),
    txt('caution',60,420,850,48,'本项目评估预测关联，不据此证明自主神经、心脏适应或其他生理机制。',15,'$accent',True)
],'P001 三个任务的统一生物学框架')

add('三个任务：同一心率目标，不同生理阶段','任务与标签',[
    table('tasks',48,105,864,305,[
        ['任务','预测截点 c','可用信息','预测目标','生物学含义'],
        ['1｜开练前','运动开始分钟','开始前心率、活动与日级背景','开始后 1～30 分钟','运动刺激的早期心率上升与个体偏差'],
        ['2｜运动中','当前运动分钟 c','截至 c 的心率、运动和背景','c+1～c+30','运动中心率惯性、强度反应与短时波动'],
        ['3｜结束后','设备记录结束分钟','结束前 5 分钟及既有背景','结束后 1～30 分钟','恢复下降轨迹；但设备结束不等于恢复完成'],
    ],[0.13,0.17,0.25,0.18,0.27],13),
    txt('note',55,438,850,45,'标签 y(c+h) 是 c 后第 h 分钟的实测心率；预测只能使用 c 及以前已经观测的信息。',16,'$primary',True)
],'DAY 1 样本与任务定义')

add('时间轴术语：窗口、anchor、horizon 与残差','核心定义',[
    rule('timeline',90,205,750,'$ink',2),
    shape('point-c',470,188,18,18,'$accent','ellipse'),
    txt('c-label',430,150,100,30,'预测截点 c',16,'$accent',True,align='center'),
    txt('past',90,235,300,40,'c 及以前：允许进入特征',17,'$primary',True),
    txt('future',560,235,300,40,'c+1～c+30：只允许作为标签',17,'$accent',True),
    table('terms',60,305,840,145,[
        ['术语','在本任务中的含义'],
        ['会话 session','一次运动或恢复过程；是独立性和会话等权的主要单位'],
        ['窗口 window','某个 c 上截取的一次预测样本；同一会话可贡献多个相关窗口'],
        ['anchor','c 时最近可用心率；表示当前生理状态参照'],
        ['anchor_age','anchor 的实际观测时刻距 c 的分钟数；越大表示当前状态参照越陈旧'],
        ['horizon h／残差','h 为未来第几分钟；残差＝未来心率−anchor，即预期变化量'],
    ],[0.24,0.76],13)
],'DAY 1 code／GLOSSARY')

add('基线术语：每种基线对应一种生理假设','基线与参照',[
    table('baselines',45,100,870,330,[
        ['名称','预测方式','对应的生理假设与用途'],
        ['persistence／持久性','未来心率都等于 anchor','短时惯性；任务 2 的 h=1 是合法、可部署强基线'],
        ['previous_minute_posthoc','h≥2 时使用真实的前一分钟心率','事后 oracle 参照；使用未来实测，不能部署'],
        ['historical_curve','历史同期心率的逐 h 中位数','典型运动／恢复轨迹；任务 1 和任务 3 的关键对照'],
        ['historical_median','anchor＋历史残差中位数','当前状态叠加典型变化量，区别于直接历史心率曲线'],
        ['recent5_median','最近至多 5 次会话的中位轨迹','个体近期习惯；受历史会话数量和时期影响'],
        ['damped_trend','近期斜率随 h 指数衰减','短时趋势不能长期外推'],
    ],[0.24,0.28,0.48],12),
    txt('warn',55,452,850,36,'h=1 时 previous_minute＝persistence；h=2～30 不能把 previous_minute 当可部署方案。',15,'$accent',True)
],'DAY 1 EXP-03／EXP-12／EXP-13')

add('误差术语：数值如何对应生理偏差','评估指标',[
    table('metrics',50,100,860,265,[
        ['指标','定义','在本任务中的解释'],
        ['MAE（bpm）','预测−真实绝对误差的平均','下一分钟或整条曲线平均差多少次／分'],
        ['Bias（bpm）','预测−真实的带符号平均','正值倾向高估心率，负值倾向低估'],
        ['P50 AE','绝对误差中位数','典型误差，不易被少数异常场次拉动'],
        ['P90 AE','绝对误差 90% 分位','较差场次／步长的尾部误差；不是 90% 预测区间'],
        ['会话等权','先平衡会话内窗口，再比较会话','防止长会话或多窗口场次主导结果'],
        ['ΔMAE','候选−对照','负值更好；必须说明对照、点集和预测视野'],
    ],[0.20,0.31,0.49],13),
    txt('pointsets',55,392,850,68,'practical：当前主分析的可评估跑步点集；intersection：模型与基线共同有效点集。二者回答的问题不同，数值不能直接混比。',16,'$primary',True,lh=1.4)
],'DAY 1 EXP-03；GLOSSARY')

add('实验设计术语：怎样避免把未来或噪声当规律','时间与稳定性',[
    table('design',50,100,860,300,[
        ['术语','在本项目中的作用'],
        ['as-of','只使用 c 时已经存在的信息；防止未来配速、日汇总或恢复标签泄漏'],
        ['validation／验证','用于选择候选；不是最终独立证明'],
        ['historical_development','后续时期复核验证选择是否兑现；多轮使用后仍不是最终测试'],
        ['rolling F0／F1／F2','原切分、回退 6／12 个月，检查生理反应关系是否跨期稳定'],
        ['seed／seed 极差','改变随机初始化；极差反映 ExtraTrees 的 Monte Carlo 波动'],
        ['coverage／覆盖率','字段或标签非空比例；必须注明分母是分钟、窗口、会话还是日期'],
        ['bootstrap CI','对会话重采样得到配对差值区间；跨 0 表示当前样本下方向不确定'],
        ['冻结／采纳','冻结仅表示保留候选；采纳还需同点、跨期、强基线和最终前向证据'],
    ],[0.27,0.73],13),
    txt('warning',55,430,850,48,'当前没有仍未触碰的最终前向测试集；后续结果只能称历史开发复核。',16,'$accent',True)
],'DAY 1 EXP-00～08；DAY 2 实验协议')

add('EXP 分类：主线回答预测问题，支撑项保证可信度','实验地图',[
    txt('main',55,98,410,28,'主线｜直接回答心率预测问题',20,'$primary',True),
    txt('main-a',55,140,410,28,'A．生理基线与跨期证据',17,bold=True),
    txt('main-a-exp',55,172,410,50,'EXP-03／06／07／12／13／22／23',15,'$muted'),
    txt('main-b',55,230,410,28,'B．模型可靠性与优化',17,bold=True),
    txt('main-b-exp',55,262,410,50,'EXP-04／05／08／15／21',15,'$muted'),
    txt('main-c',55,320,410,28,'C．生理信息与特征增量',17,bold=True),
    txt('main-c-exp',55,352,410,50,'EXP-09／10／11／14／16／17／18／19',15,'$muted'),
    shape('split',500,100,1,310,'$line'),
    txt('support',545,98,365,28,'支撑｜不直接产生生理预测增益',20,'$accent',True),
    txt('support-a',545,140,365,28,'复现、样本与环境',17,bold=True),
    txt('support-a-exp',545,172,365,50,'EXP-00／01／02',15,'$muted'),
    txt('support-b',545,230,365,28,'敏感性与探索性小测试',17,bold=True),
    txt('support-b-exp',545,262,365,65,'EXP-17_48；EXP-20／20_48\n（已停止，不能形成组合结论）',15,'$muted'),
    txt('support-c',545,350,365,28,'图片溯源、日志、路径与归档',17,bold=True),
    txt('support-c-exp',545,382,365,45,'PROVENANCE／REPORT／ARCHIVE',15,'$muted'),
    txt('note',55,450,850,30,'分类依据是“对研究问题的作用”，不是实验重要程度或是否训练。',14,'$muted')
],'EXP-00～23 全量分类')

add('主线 A｜先证明复杂模型超过什么生理参照','生理基线',[
    table('a-exp',48,102,864,290,[
        ['实验','研究动作','对生物学问题的贡献'],
        ['EXP-03','历史曲线、持久性、recent5、阻尼趋势及误差分解','区分惯性、典型轨迹与模型增量'],
        ['EXP-06／07','三个时间切分并综合强基线裁决','判断关联是否跨时期存在'],
        ['EXP-12','任务 1 历史开练曲线专项','检验个体模型是否超过典型运动起始反应'],
        ['EXP-13','任务 3 恢复曲线与队列','比较恢复惯性、典型恢复和模型'],
        ['EXP-22／23','复查任务 1 门槛、任务 3 队列和结束语义','防止把标签或队列问题误认为生理规律'],
    ],[0.19,0.39,0.42],13),
    txt('point',55,425,850,45,'生理基线不是“弱对手”：它们反映了心率惯性和可重复的运动／恢复模式。',17,'$primary',True)
],'DAY 1 EXP-03／06／07／12／13；DAY 2 EXP-22／23')

add('跨期证据：任务 2 稳定，任务 1 翻转，任务 3 队列改变','核心结果',[
    img('rolling',48,100,864,330,'media/rolling.png'),
    txt('read',55,440,850,42,'负值表示模型 MAE 更低。任务 3 回退 12 个月的最强基线变为历史中位数，不能把 −5.91 与其他折直接横比。',14,'$muted')
],'DAY 1 EXP-06 rolling_summary.csv')

add('任务 1：典型开练反应仍是强参照','运动开始',[
    table('task1-roll',50,105,860,190,[
        ['切分','ExtraTrees','历史开练曲线','ΔMAE（bpm）','场次'],
        ['F0 原切分','9.55','9.83','−0.28','31'],
        ['F1 回退 6 个月','9.81','9.55','+0.26','61'],
        ['F2 回退 12 个月','10.53','9.67','+0.86','93'],
    ],[0.25,0.18,0.23,0.20,0.14],14),
    txt('bio',55,330,850,75,'生物学解读：开练时心率常出现较一致的上升模式，因此历史曲线已能解释相当一部分变化。复杂模型只有在不同年份仍超过这条曲线，才说明它捕捉到额外的个体状态。',17,lh=1.45),
    txt('limit',55,430,850,42,'persistence 在任务 1 full-30 的 MAE 约 57.10 bpm，说明开练前心率不能简单外推到运动后。',14,'$accent',True)
],'DAY 1 EXP-06／EXP-12')

add('任务 1 新特征：中长视野改善伴随下一分钟回退','特征增量',[
    img('blocks',48,100,865,225,'media/task1_blocks.png'),
    table('cd',55,335,850,105,[
        ['F0 验证','locked','C 生理扩展','D 日背景扩展'],
        ['h=1 MAE','15.294','15.851（+0.557）','15.953（+0.659）'],
        ['30 步 MAE','10.137','9.968（−0.170）','9.967（−0.171）'],
    ],[0.25,0.20,0.275,0.275],13),
    txt('decision',55,458,850,32,'C／D 只保留为中长步长弱信号；F1／F2 仍输历史开练曲线，不能替换 X。',14,'$accent',True)
],'DAY 2 EXP-17 seed_summary.csv／candidate_blocks.csv')

add('任务 2：full-30 的优势不能替代下一分钟','运动中预测',[
    img('curve',45,105,565,335,'media/task2_baselines.png'),
    txt('h1',640,115,270,32,'下一分钟',21,'$primary',True),
    txt('h1-num',640,155,270,85,'模型 8.26\npersistence 8.30',29,'$ink',True,lh=1.3),
    txt('h1-note',640,245,270,62,'practical 几乎打平；\nintersection 为 7.97 vs 7.27，模型更差。',15,'$muted',lh=1.35),
    rule('side-rule',640,325,240,'$line',1),
    txt('full',640,350,270,65,'full-30：模型 11.37\npersistence 17.49',18,'$primary',True,lh=1.35),
    txt('meaning',640,425,270,48,'模型优势主要出现在更长的预测视野。',14,'$accent',True)
],'DAY 1 EXP-03；v1 practical 口径')

add('任务 2：模型学到典型轨迹，但异常场次仍是挑战','运动中预测',[
    img('trace',45,95,570,390,'media/trace_t2.png'),
    txt('case',640,105,275,35,'单场 64029',21,'$primary',True),
    txt('case-text',640,150,270,175,'实测心率先升至约 125 bpm，随后快速降到 65–75 bpm；步数下降并缺测，但运动码仍为跑步。模型延续了较常见的上升轨迹。',16,lh=1.45),
    txt('case-bio',640,345,270,90,'生物学问题：运动标签、实际强度和心率反应可能暂时不一致。单场只能提出假设，不能外推平均表现。',15,'$accent',True,lh=1.4)
],'DAY 1 SYNTHESIS 异常轨迹；非总体指标')

add('任务 3：恢复问题首先是队列和标签问题','恢复队列',[
    table('cohort',50,105,510,210,[
        ['队列／切分','有效场次','意义'],
        ['F0 训练主分析','149','可拟合恢复轨迹'],
        ['F0 验证主分析','15','候选比较仍需谨慎'],
        ['F0 历史开发主分析','4','不能据此调参或选模型'],
        ['F2 验证主分析','2',' seed 与单场影响极大'],
    ],[0.44,0.18,0.38],14),
    txt('end',600,115,310,40,'设备结束 ≠ 生理恢复',22,'$accent',True),
    txt('end-text',600,175,310,140,'全部保留会话中，结束后 15 分钟内再次检出运动约 58%。主分析更偏向安静、标签完整的子集。',16,lh=1.45),
    rule('bottom-line',50,355,860,'$line',1),
    txt('decision',55,385,850,70,'当前问题不是“哪个恢复模型最好”，而是“哪些场次代表真实恢复、标签是否完整、再运动如何处理”。',20,'$primary',True,lh=1.4)
],'DAY 1 EXP-13；DAY 2 EXP-23')

add('任务 3 异常轨迹：设备结束后心率仍可再次上升','恢复语义',[
    img('trace3',45,95,570,390,'media/trace_t3.png'),
    txt('case3',640,110,270,35,'同一场次的另一种误读',20,'$primary',True),
    txt('case3-text',640,160,270,160,'设备记录结束后，实测心率回到 80–116 bpm，而模型预测约 66 bpm。若结束后再运动，单一“恢复下降曲线”不再符合实际过程。',16,lh=1.45),
    txt('case3-note',640,355,270,80,'应先区分恢复、再运动、缺测和设备边界，再讨论 HRR 或恢复模型。',15,'$accent',True,lh=1.4)
],'DAY 1 SYNTHESIS；DAY 2 EXP-23')

add('主线 B｜稳定性实验：减少随机波动，不改变生物问题','模型可靠性',[
    table('trees',48,100,864,235,[
        ['任务','48 棵 MAE／seed 极差','256 棵 MAE／seed 极差','决策'],
        ['1','10.312／0.265','10.137／0.109','采用 256：波动下降且均值改善'],
        ['2','9.855／0.015','9.780／0.014','采用 256：收益很小，主要保持精度'],
        ['3','12.563／0.697','12.810／0.143','保留 48：平均 MAE 变差'],
    ],[0.12,0.31,0.32,0.25],13),
    txt('definitions',55,370,850,68,'树数控制随机森林集成规模；seed 极差只衡量随机波动。它不证明心率更准，也不解释生理机制。',17,lh=1.4),
    txt('exp',55,455,850,28,'EXP-04 多 seed；EXP-05 树数对照。',14,'$muted')
],'DAY 1 EXP-04／EXP-05')

add('轻量调参：候选改善也必须经过跨期复核','模型优化',[
    table('tune',48,100,864,245,[
        ['任务','验证期候选','滚动／开发证据','最终决策'],
        ['1','max_features=1.0；验证 Δ−0.168','滚动均值 −0.130；F0 开发 +0.099，CI 跨 0','仅冻结候选，不作为稳定提升'],
        ['2','leaf=6 验证最优；leaf=24 近似并列','替换门槛未通过','保留 leaf=12、depth=13、max_features=0.8'],
        ['3','leaf=6 等候选','验证与滚动改善不足','保留 48 棵原参数'],
    ],[0.12,0.30,0.36,0.22],12),
    txt('params',55,375,850,68,'leaf 控制叶节点最少样本，depth 控制树深度，max_features 控制每次分裂候选特征比例；它们调节拟合灵活度，不代表生理参数。',16,lh=1.4)
],'DAY 1 EXP-08 adoption_summary.csv')

add('传统模型比较：验证排序也可能在后续时期翻转','模型家族',[
    table('models',48,100,864,220,[
        ['任务','验证期选择','后续证据','研究结论'],
        ['1','RandomForest practical MAE 10.047','历史开发 ExtraTrees 更稳','不能凭验证排名替换'],
        ['2','ExtraTrees','滚动三折均优于历史曲线','继续作为主线'],
        ['3','Huber practical MAE 12.669','主开发只有 4 场','不作模型采纳'],
    ],[0.12,0.29,0.31,0.28],13),
    txt('model-def',55,355,850,78,'ExtraTrees／RandomForest 用多棵树拟合非线性关联；Huber 是稳健线性模型。模型更灵活并不自动意味着能区分运动强度、心率惯性和个体状态。',16,lh=1.4),
    txt('exp',55,455,850,25,'EXP-15 统一同样本、特征、切分和会话权重。',13,'$muted')
],'DAY 1 EXP-15')

add('小规模神经对照：当前 MLP 没有增加预测信息','模型家族',[
    img('mlp',48,105,490,340,'media/mlp.png'),
    table('mlp-table',570,115,340,150,[
        ['模型','验证','历史开发'],
        ['ExtraTrees','9.782','11.329'],
        ['同特征 MLP','10.030','11.495'],
        ['序列 MLP','11.665','13.146'],
    ],[0.42,0.28,0.30],13),
    txt('mlp-note',570,300,340,105,'MLP 是全连接神经网络；序列 MLP 使用过去 30 分钟网格。该结果仅来自 seed=42，不能推广为所有深度学习无效。',15,lh=1.4),
    txt('mlp-decision',570,425,340,45,'暂不扩模；先解决短步长目标和校准。',15,'$accent',True)
],'DAY 2 EXP-21')

add('主线 C｜锁定特征 X 对应哪些生理信息','特征定义',[
    table('x',48,100,864,265,[
        ['特征组','示例','在生理预测中的角色'],
        ['context','anchor、近期心率、斜率、缺测','当前心血管状态与短时惯性'],
        ['activity','运动码、步数、距离、已发生负荷','外部运动刺激与强度 proxy'],
        ['daily','既往日级活动、静息状态等','日常背景与潜在准备状态；只允许已完成历史日'],
        ['sleep','既往睡眠时长、时刻、质量等','恢复背景；覆盖和起床可用时刻必须审计'],
    ],[0.18,0.37,0.45],13),
    txt('missing',55,400,850,55,'任务 1 名义 107 列中 6 列恒缺失。填 0 不会增加生理信息，反而可能制造错误状态。',17,'$accent',True),
    txt('exp',55,462,850,25,'EXP-09 特征契约；as-of 决定变量能否在 c 时使用。',13,'$muted')
],'DAY 1 EXP-09；GLOSSARY')

add('已有特征实验：验证增量多次没有跨期兑现','特征增量',[
    table('feature-results',45,100,870,280,[
        ['实验','研究假设','实际结果与生物学解释'],
        ['EXP-10 因果负荷','已发生距离、爬升、步数反映运动刺激','验证改善 0.110，开发仅 0.036；增量未稳定兑现'],
        ['EXP-11 HRR','恢复心率可反映恢复速度','缺可靠 HRmax；不能用 220−年龄补造'],
        ['EXP-14 消融','当前状态、活动和日背景分别贡献多少','去掉 context 明显伤害任务 1，近期状态最重要'],
        ['EXP-14 PCA／PLS','压缩冗余可能提高泛化','任务 2 PLS_8 验证较好，开发未超过 locked'],
    ],[0.21,0.36,0.43],12),
    txt('definitions',55,400,850,72,'RHR＝静息心率；HRmax＝个人最大心率；HRR＝心率储备，通常为 HRmax−RHR；RMSSD＝心率变异性指标，当前覆盖低。PCA 无监督压缩，PLS 使用训练标签监督压缩；都不提供因果解释。',14,'$muted',lh=1.3)
],'DAY 1 EXP-09～14')

add('新 A–E：每块对应一个信息假设，不全是生物学变量','新特征块',[
    table('blocks-def',45,95,870,335,[
        ['块','信息假设','与心率预测的关系'],
        ['A 运动力学','距离、速度、步幅、步频、海拔','外部运动刺激和力学强度 proxy'],
        ['B 设备质量','设备切换、数量、批次、记录完整性','测量过程；用于识别伪变化，不是生理机制'],
        ['C 生理扩展','夜间心率、血氧、压力、记录数','潜在基础状态；受覆盖率限制'],
        ['D 日背景','RHR、睡眠、午睡、步数目标等','历史恢复和日常准备状态'],
        ['E 缺失质量','缺测原因、窗口覆盖、质量标记','观测机制；不能把缺失本身当生理效应'],
    ],[0.19,0.39,0.42],12),
    txt('rule',55,452,850,35,'缺失保持 NaN；滚动折逐折重建；只用训练段筛选低覆盖和常数列。',14,'$primary',True)
],'DAY 2 EXP-16')

add('EXP-17：单块消融没有通过完整采纳门槛','特征增量',[
    table('ablation',45,100,870,250,[
        ['任务','最接近信号的块','完整证据','结论'],
        ['1','C／D：30 步验证约 −0.17','h=1 回退；F1／F2 输历史曲线','不进入组合'],
        ['2','A：验证 −0.077','三折历史开发 +0.153／+0.029／+0.029','未跨期复现的弱信号'],
        ['3','A 验证 −0.295','样本少、三折方向不一致','只报告，不选块'],
    ],[0.12,0.30,0.38,0.20],13),
    txt('ablation-def',55,385,850,50,'消融＝只增加或移除一个信息块，保持其他条件尽量一致。两套树数各完成 324 次拟合，均为 0 个候选块。',16,'$primary',True),
    txt('gate',55,450,850,35,'门槛同时包含验证、seed、滚动、h=1、切片和强基线，不能只凭最低 MAE。',14,'$muted')
],'DAY 2 EXP-17／EXP-17_48')

add('EXP-18／19：没有候选时停止，也是完整实验决策','组合与冗余',[
    txt('greedy',60,115,380,30,'贪心组合（EXP-18）',21,'$primary',True),
    txt('greedy-text',60,160,380,110,'按验证改善逐个加入已过线块，检验组合是否继续改善。当前无候选，因此不训练，不生成组合 MAE。',16,lh=1.45),
    txt('redundancy',520,115,380,30,'冗余诊断（EXP-19）',21,'$primary',True),
    txt('redundancy-text',520,160,380,110,'移除疑似相关旧组，判断新块是独立信息还是替代旧特征。当前无候选，因此不训练。',16,lh=1.45),
    rule('stop-line',60,310,840,'$line',1),
    txt('stop',60,345,840,70,'“无候选、按协议停止”有候选表和状态文件支撑，不等于漏跑；也不等于证明这些原始变量永远没有价值。',19,'$accent',True,lh=1.4)
],'DAY 2 EXP-18／18_48／19／19_48')

add('支撑块｜复现与审计：保证数字可信，不直接提高预测','基线复现与工程',[
    table('support',48,100,864,270,[
        ['实验','具体工作','与主目标的关系'],
        ['EXP-00','输入文件 SHA256、Python 与依赖版本','保证使用同一数据版本，不产生生理结论'],
        ['EXP-01','会话、窗口、标签、截点和跨集合审计','保证评价单位与信息边界正确'],
        ['EXP-02','归档 MAE 重算、模型回读逐点比较','证明归档可读取；不等于从零重训逐点一致'],
        ['PROVENANCE','图片来源、脚本、哈希与重画比较','保证图可追溯，不自动证明科学解释正确'],
    ],[0.19,0.41,0.40],13),
    txt('support-note',55,405,850,48,'这些工作减少工程和口径错误，是相信实验结果的前提，但不应被包装成模型性能提升。',17,'$primary',True)
],'DAY 1 EXP-00～02／PROVENANCE')

add('支撑块｜敏感性、探索性穷举与停止归档','小测试与归档',[
    table('small',45,100,870,260,[
        ['项目','已有真实进度','能与不能说明什么'],
        ['EXP-17_48','全 48 棵，324 次拟合，0 候选','支持主决策对两种树数不敏感；不证明树数无关'],
        ['EXP-20','38／96 验证组合，114 次拟合','已停止；无滚动复验，不形成组合结论'],
        ['EXP-20_48','51／96 验证组合，153 次拟合','已停止；不与正式路线混合汇总'],
        ['日志与独立归档','终端日志、检查点、SHA256 清单','保留过程证据，不把部分结果包装成完成'],
    ],[0.22,0.34,0.44],13),
    txt('archive',55,400,850,55,'EXP-20 当前不恢复。部分验证最低值存在多重比较偏差，不能用于替换 X。',17,'$accent',True)
],'DAY 2 ARCHIVE／work_notes')

add('生物学综合：哪些成分较可预测，哪些仍不稳定','结果解析',[
    txt('one',60,105,840,58,'① 典型运动轨迹具有一定可重复性',22,'$primary',True),
    txt('one-b',60,160,840,55,'历史曲线在任务 1 很强，任务 2 的 ExtraTrees 能进一步利用当前状态改善 full-30。',17,lh=1.35),
    rule('r1',60,225,840,'$line',1),
    txt('two',60,250,840,58,'② 下一分钟仍高度依赖惯性和未观测扰动',22,'$primary',True),
    txt('two-b',60,305,840,55,'任务 2 的模型 h=1 几乎不赢 persistence；新增信息没有稳定解决短时变化。',17,lh=1.35),
    rule('r2',60,370,840,'$line',1),
    txt('three',60,395,840,55,'③ 开始与恢复阶段的场次差异和标签语义更突出',22,'$primary',True),
    txt('three-b',60,450,840,42,'异常轨迹和设备边界可产生类似生理变化的误差，需要先区分观测问题与真实反应。',16,lh=1.35)
],'综合 DAY 1–2；预测关联不证明生理因果')

add('遗留问题：下一步先解决哪些研究边界','问题清单',[
    table('issues',45,95,870,335,[
        ['优先级','问题','为什么影响生物学结论'],
        ['P0','训练偏 full-30，核心评价偏 h=1','目标不一致会掩盖下一分钟误差'],
        ['P0','practical 与运动切片主要是跑步 code=4','不能外推到其他运动的生理反应'],
        ['P0','历史开发已被多轮使用','后续结果不是独立最终确认，需要新前向数据'],
        ['P1','locked、48 消融、EXP-08 候选配置不同','不统一命名会误比较模型和特征增益'],
        ['P1','anchor_age、设备切换、覆盖率和异常场次未拆清','无法区分惯性、缺测、标签与真实生理变化'],
        ['P1','恢复队列和结束语义未统一','任务 3 可能学到队列选择而非恢复规律'],
    ],[0.12,0.42,0.46],12),
    txt('report',55,450,850,32,'DAY 2 早期 PPT 不是最新结果；当前以完整 CSV、README 和本汇报为准。',13,'$muted')
],'研究边界与汇报口径')

add('下一步：先定位短时误差，再决定校准或专门模型','研究计划',[
    table('next',45,95,870,300,[
        ['顺序','实验动作','回答的生物学／预测问题','预先约束'],
        ['1','短步长 gap 审计，不重训','误差来自惯性、缺测、设备还是少数异常场次','h=1／1–5／6–15／16–30 分开'],
        ['2','anchor 收缩、偏置校准、历史曲线融合','能否保留轨迹优势同时改善下一分钟','验证段拟合并冻结，滚动复核'],
        ['3','任务 2 h=1／2–5 专门模型','短时目标是否应独立于 full-30','full-30 回退不超过 0.1 bpm'],
        ['并行','任务 3 队列、再运动与标签语义','哪些场次真正代表恢复','先扩样，不在 4 场上调参'],
    ],[0.10,0.30,0.38,0.22],12),
    txt('gate',55,425,850,55,'建议门槛：h=1 改善 >0.1 bpm 且超过 seed 极差，三折同向，配对会话区间支持，并保留最终前向数据确认。',15,'$primary',True,lh=1.35)
],'后续计划；尚未产生新结果')

add('当前研究结论与需要确认的决策','总结',[
    txt('final-main',55,100,850,65,'保留任务 2 的 locked ExtraTrees 作为继续研究起点；不把任何新特征块或神经模型写成已替换方案。',23,'$primary',True,lh=1.35),
    table('decisions',55,190,850,190,[
        ['需要确认','建议口径'],
        ['运动范围','若只研究跑步，明确写入；否则补其他运动的评估与样本审计'],
        ['模型目标','任务 2 以 h=1 为主，h=1～5 和 full-30 为约束'],
        ['任务 1','历史开练曲线继续作为必须超过的生理参照'],
        ['任务 3','先确定恢复与再运动标签，再讨论模型优化'],
        ['最终证据','冻结配置后使用新的前向数据，不反复把历史开发当最终测试'],
    ],[0.25,0.75],13),
    txt('next-action',55,420,850,48,'推荐立即执行：任务 2 短步长 gap 审计；随后再决定校准还是分视野模型。',18,'$accent',True)
],'P001 DAY 1–2 当前可交付结论')

main = {
    'version':'v2','title':'P001 从心率生理反应到分钟级预测','size':[960,540],
    'theme':{
        'colors':C,
        'textStyles':{'body':{'fontSize':16,'fontFamily':FONT,'color':'$ink','lineHeight':1.25}},
        'tableStyles':{'default':{
            'cellStyle':{'fontSize':13,'fontFamily':FONT,'color':'$ink','border':[None,None,{'style':'solid','width':0.7,'color':'$line'},None],'align':['left','middle']},
            'firstRowStyle':{'bold':True,'color':'$primary','fill':fill('$pale'),'border':[None,None,{'style':'solid','width':1.4,'color':'$primary'},None]},
            'bodyStyles':[{'fill':fill('$bg')},{'fill':fill('$bg')}],
        }}
    },
    'pages':pages,
}
(OUT/'P001_DAY1-2_生理问题与实验证据.pptd').write_text(yaml.safe_dump(main,allow_unicode=True,sort_keys=False,width=120),encoding='utf-8')
print(f'generated {len(pages)} pages at {OUT}')
