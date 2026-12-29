# RUNNER_TASK｜跑者预测模型模块化框架

> 目的：为 APP 的跑者任务建立可实现、可验证、可降级的预测模型框架。以 P002 当前实验为起点，同时保留 P001 心率任务和未来数据接口。
>
> 本目录是**架构、数据契约和实验注册层**，不伪造新模型结果，也不改写 EXP-01／EXP-02。所有未运行模块均标为规划；缺数据与缺标签分开处理。

## 正式工程入口

[PRODUCTION_MODEL｜跑者正式版模型工程](PRODUCTION_MODEL/README.md)：固定的代码目录、配置、JSON Schema、模型注册、API 和发布协议。架构讨论与正式实现基线分开，未训练模块仍只登记。

## 1. 产品问题与模型边界

跑者任务不是单一“成绩模型”，也不只服务正式比赛。开跑前可以选择模式，但模式只决定**增量能力**，不裁减其他跑者功能。

**所有模式共享的核心能力：** GPS 实时跟踪与地图、当前配速／强度、历史与日常训练参考、下一赛段表现、未来心率、疲劳与心率漂移、运动后复盘，以及数据和标签足够时的恢复与准备度。自由跑不等于无 GPS、无地图或无检查点。

| 模式 | 共享核心 | 模式增量输出 | 仅因互斥／缺证据而不输出 |
|---|---|---|---|
| `free_run` 自由跑 | 全部核心能力 | 自由目标、日常强度、运动中临时检查点 | 当前没有目标点时不计算对应 ETA；无目标时刻／官方规则时不给对应余量 |
| `planned_route` 规划路线跑 | 全部核心能力 | 核心＋预设路线、检查点 ETA、路线终点预计、计划余量 | 无目标时间时不给计划余量；无官方规则时不叫关门余量 |
| `race` 正式比赛 | 全部核心能力 | 路线能力＋官方成绩参考、官方检查点、目标分段、官方关门余量 | 不同项目不混用标签；官方字段缺失时降级 |

包含关系固定为：`planned_route = free_run + route_extensions`，`race = planned_route + official_race_extensions`。进入路线跑或比赛不会关闭心率、疲劳、日常训练、赛后复盘或恢复功能。

自由跑中可以随时添加、移动或删除检查点、距离、时长和强度目标；每次变化生成新的 `plan_version` 和预测，不覆盖当时的旧预测。只有“当前目标不存在、目标时刻不存在、官方规则不存在、数据质量不合格或安全筛查限制”等具体条件才关闭对应输出，不能按模式预先排除功能。

```text
输入层
  Raw files／Official records／APP realtime stream／User plan
                         ↓
契约层
  schemas＋数据版本＋as-of＋质量门控＋plan_version
                         ↓
特征层
  activity_ledger／activity_stream／race_labels／route_checkpoints
                         ↓
模型层
  shared baselines → free_run／planned_route／race pipelines
                   → F13 goal navigation
                         ↓
证据层
  S0–S4＋quality_flags＋reason_codes＋scenarios＋calibration
                         ↓
服务层
  prediction_log＋API＋state.predictions＋回退策略
                         ↓
评估层
  outcome_log → 分情况指标 → 发布门槛 → 冻结／回退 → 新活动 challenge
```

F13 位于共享基线与三种模式管线之后，统一完成目标反算、候选求值、约束筛选和动态重规划；它不替代底层的配速、心率或恢复模型。

**两条预测轴必须分开：**

- 表现轴：配速、分段时间、完赛时间、检查点 ETA、关门余量。
- 生理轴：心率曲线、心率漂移、恢复心率、准备度代理。

心率可以辅助解释表现，但不能未经独立验证就硬转成完赛时间；表现预测也不能替代医疗安全判断。

## 2. 模块索引

| 模块 | 文件 | 覆盖功能 | 当前状态 |
|---|---|---|---|
| M00 | [数据、质量与赛道映射](modules/00_data_and_mapping.md) | 活动／Lap／轨迹、标签、赛道、质量分级 | 部分 Raw 可用；官方 GPX、实时流待补 |
| M01 | [开跑前成绩与个体化参考](modules/01_pre_race_performance.md) | F01 历史成绩；F02 训练负荷＋心率增量 | F01 有锁定结果；F02 未运行 |
| M01B | [日常训练目标与开跑建议](modules/01b_daily_training.md) | F12 自由跑／路线跑目标与训练建议 | 协议设计；不依赖比赛历史 |
| M02 | [目标 T 的参考分段](modules/02_target_pacing.md) | F03 检查点目标分配 | 有参考分段；不是最优配速 |
| M03 | [运动中配速、ETA 与计划／关门](modules/03_in_race_eta_cutoff.md) | F04 下一赛段；F05 路线终点／检查点／计划／关门 | 协议设计；Official 仅功能覆盖 |
| M04 | [实时心率与疲劳](modules/04_heart_rate_and_fatigue.md) | F06 未来心率；F07 疲劳／掉速 | 迁移候选；P002 未训练 |
| M05 | [运动后、恢复与准备度](modules/05_post_race_and_recovery.md) | F08 复盘；F09 恢复心率；F10 准备度 | F08 部分可算；F09/F10 数据或标签阻塞 |
| M06 | [证据、情景与部署](modules/06_evidence_deployment.md) | F11 情景模拟、校准、冻结、APP 接口 | 框架待实现 |
| M07 | [跑步目标导航与约束求解](modules/07_goal_navigation.md) | F13 剩余时间、里程点、目标反算、可行配速、心率参考约束 | 共享求值器；未运行 |

横向文件：

- [三种模式的模型具体架构](modes/README.md)：共享内核，以及自由跑、规划路线和正式比赛各自的功能拆分与完整实现循环。
- [统一数据契约](DATA_CONTRACT.md)：输入表、字段、可用时刻和缺失标记。
- [统一实验协议](EXPERIMENT_PROTOCOL.md)：切分、指标、验收、异常情景和冻结规则。
- [功能注册表](runner_function_registry.csv)：每个功能的 Raw、输入、Label、Feature、模型、超参、输出和边界。
- [实验结果模板](templates/EXPERIMENT_RESULT_TEMPLATE.md)：实际运行时逐功能填写，不预先写假结果。

## 3. 状态与缺口标记

| 标记 | 含义 | 允许做什么 |
|---|---|---|
| `[RAW]` | 当前已有原始记录 | 可审计、可追溯使用 |
| `[DERIVED]` | 可由 Raw 合法派生 | 可计算，但必须保留来源和 as-of |
| `[PARTIAL]` | 仅部分赛事／日期／字段可用 | 只在覆盖队列评估，不能外推全体 |
| `[DESIGN]` | 待冻结的协议或工程选择 | 先写契约，不能当实验结论 |
| `[MISSING_DATA]` | 缺输入数据 | 留字段与采集接口，相关特征留空 |
| `[MISSING_LABEL]` | 缺结果标签 | 不训练、不报监督指标 |
| `[BLOCKED]` | 当前不能形成可信功能 | 输出 S0 和原因，不输出貌似精确数字 |
| `RESULT_LOCKED` | 已有当前锁定结果 | 按原切分与口径引用 |
| `REFERENCE_ONLY` | 只有条件参考输出 | 不称性能结果 |
| `COVERAGE_ONLY` | 只证明多少场可做 | 不写 MAE 或准确率 |
| `PLANNED` | 尚未运行 | 不填结果数值 |

## 4. 当前已确认锚点

### F01 赛前净计时基线

最新 EXP-01 使用 T−7d 和证书净计时：

| 方法 | 开发期 MAE | 最终测试 |
|---|---:|---:|
| 上一场全马净成绩 | 9.433 分钟 | 23.650 分钟（1 场） |
| 近3场全马净成绩中位数 | 7.373 分钟 | 19.600 分钟（1 场） |

这是 `RESULT_LOCKED`，不是普遍产品精度。T−28d 的评估队列变化，不能与 T−7d 数字直接替换比较。[EXP-01](../EXP-01_raw_only/README.md)

### F03 目标分段与 Official 覆盖

- 深圳目标分段使用冻结中位数预测 16345 秒，不使用该场实际成绩，为 `REFERENCE_ONLY`。
- Official 日期没有改变全马历史集合，未证明净计时 MAE 改善。
- 数值关门 11 场、检查点／CP 6 场、匹配 TCX 13 场；可登记关门余量 9 场、检查点 ETA 5 场，均为 `COVERAGE_ONLY`。[EXP-02](../EXP-02_raw_official/README.md)

### APP 现状

APP 已有问卷、历史记录、实时 GPS／蓝牙心率和前中后页面，但当前预测主要是历史均值参考，尚未接入本框架模型。实时采集不等于实时预测已经验证。

## 5. 统一输出原则

所有功能共享以下字段；缺值必须给原因：

```text
function_id
subject_id / activity_id / race_id / checkpoint_id
prediction_time / cutoff_time
model_version / feature_version / label_version
prediction_value / prediction_unit
reference_scenario / conservative_scenario / challenge_scenario
evidence_level: S0 / S1 / S2 / S3 / S4
quality_flags / reason_codes / coverage
input_data_status / result_status
user_boundary
```

- **S0：** 不出数，说明缺数据、缺标签或质量异常。
- **S1：** 历史参考，只有简单历史规则。
- **S2：** 个体化参考，开发期稳定超过强基线。
- **S3：** 动态参考，赛中回放成立且信息边界通过。
- **S4：** 冻结后经新赛事独立确认的产品候选。

## 6. 实施优先级

1. **契约先行：** M00、`session_mode`、数据版本、预测截点、设备／官方计时口径。
2. **日常与表现基线：** F12 日常训练建议；F01 比赛成绩；F04/F05 运动中预测，先简单规则再评估增量。
3. **目标与复盘：** F03 约束检查，F08 将预测和实际闭环。
4. **心率迁移：** F06 先做 persistence／历史曲线，再决定 ExtraTrees 是否保留。
5. **数据补全后：** 地形、天气、补给、恢复和准备度。
6. **最后部署：** 校准、证据等级、冻结、APP 接口和在线监控。

## 7. 最终功能实现循环

以下格式同时是开发顺序和最终总结格式。`runner_function_registry.csv` 已按此结构登记 F01–F13。

```text
for (i = 1; i <= n; i++) {
  要实现的功能 i：
    用户问题与产品位置；
    session_mode：free_run／planned_route／race／按功能不适用；

  Raw：
    原始文件／原始流／外部记录及可用状态；

  输入：
    表名、主键、预测截点、字段、单位；

  Label：
    要预测的真实结果；没有则标 [MISSING_LABEL]；

  Feature：
    as-of 特征、质量特征、历史特征、环境特征；

  模型：
    先强基线，再简单模型，最后才是复杂候选；

  超参：
    候选范围、冻结值、随机种子和更新规则；

  输出：
    数值、曲线、区间、证据等级、质量原因和 APP 字段；

  边界条件探索（多情况结果同分析）：
    冷启动／历史充足；
    公路／越野、平路／坡度、早／中／后程；
    GPS／心率／时间正常或异常；
    天气、补给、停留、偏航、设备计时差异；
    每种情况分别列样本数、覆盖率、MAE/Bias、失败原因；

  结果分析：
    总体指标＋分情况指标＋逐场配对结果；
    与强基线比较，确认不是单场或队列变化造成；
    当前状态只能是 RESULT_LOCKED／REFERENCE_ONLY／
    COVERAGE_ONLY／PLANNED／BLOCKED 之一；

  生理意义：
    外部负荷、内部心率反应、耐疲劳和恢复代理；
    不写疾病、伤病、VO₂max 或恢复完成的因果结论；
}
```

**底线：允许留空和不出数，不用未来信息、伪造特征、伪标签或单场好结果把框架填满。**
