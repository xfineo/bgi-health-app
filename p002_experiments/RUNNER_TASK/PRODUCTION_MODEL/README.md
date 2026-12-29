# PRODUCTION_MODEL｜跑者正式版模型工程

> 版本：`runner-model-v1-spec`  
> 定位：正式实现与发布的工程基线，不是新的实验结果包。
>
> 本目录将上游架构讨论固化为**可实施的目录、接口、模型注册、测试和发布协议**。未训练的模块只能登记为 `PLANNED／BLOCKED`，不得写成正式模型能力。

## 1. 正式版范围

支持三种用户模式，能力按数据条件累加：

- `free_run`：日常训练、GPS／心率／配速、临时目标和复盘。
- `planned_route`：自由跑全部能力＋路线、检查点、目标 T 和计划余量。
- `race`：规划路线全部能力＋官方成绩、检查点和关门余量。

共享 F13 目标导航统一完成剩余时间、里程点 ETA、目标反算、可行配速和心率参考约束。

## 2. 工程架构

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
  shared baselines → mode pipelines → F13 goal navigation
                         ↓
证据层
  S0–S4＋quality_flags＋reason_codes＋scenarios＋calibration
                         ↓
服务层
  prediction_log＋API＋state.predictions＋回退策略
                         ↓
评估层
  outcome_log→分情况指标→发布门槛→冻结／回退／新活动 challenge
```

详细定义：

- [正式模型架构](ARCHITECTURE.md)
- [F01–F13 模型注册](MODEL_REGISTRY.md)
- [API 与错误契约](API_CONTRACT.md)
- [实验、发布与回退协议](RELEASE_PROTOCOL.md)

## 3. 目录约定

```text
PRODUCTION_MODEL/
├── README.md                     # 工程入口
├── ARCHITECTURE.md               # 端到端模型架构
├── MODEL_REGISTRY.md             # 功能、基线、状态和发布阶段
├── API_CONTRACT.md               # 请求、响应、错误和版本兼容
├── RELEASE_PROTOCOL.md           # 测试、验收、冻结、回退和监控
├── configs/
│   └── production.yaml           # 正式默认配置；不是调参结果
├── schemas/
│   ├── session_plan.schema.json
│   ├── prediction_request.schema.json
│   └── prediction_response.schema.json
└── src/runner_model/
    ├── README.md                 # 代码模块边界与实现顺序
    ├── common/                   # 契约、质量、特征、基线、证据
    ├── free_run/                 # 日常训练与动态目标
    ├── planned_route/            # 路线、检查点和计划余量
    ├── race/                     # 官方成绩、比赛和关门
    ├── navigation/               # F13 候选生成、求值与筛选
    ├── evaluation/               # 切分、指标、分情况和配对检验
    └── serving/                  # 推理接口、日志和回退
```

代码目录当前只定义边界，不创建空模型或伪造 `predict()` 已完成的状态。

## 当前可运行基线

[实现状态与真实 Raw 替换指南](IMPLEMENTATION_STATUS.md)：当前为 `RAW_READY_BASELINE`，不是 `LAUNCH_READY`。

```bash
cd "/Users/gracelin/BGI copy/p002_experiments/RUNNER_TASK/PRODUCTION_MODEL"
python3 run_placeholder.py
python3 run_tests.py
```

占位管线已跑通，15 项测试全部通过；真实 CSV 可用 `run_real.py` 替换。所有输出均标记 `production_ready=false`。

## 4. 正式输出统一原则

每次预测必须返回：

- 预测值、单位和必要的曲线／候选情景；
- `session_mode、plan_version、model_version、feature_version`；
- `evidence_level、quality_flags、reason_codes、coverage`；
- `reference／conservative／challenge`（适用时）；
- `user_boundary`；
- 无结果时的 `insufficient_data` 与具体缺失原因。

只有当前目标点不存在、目标时刻不存在、官方规则不存在、质量不合格或安全筛查限制时，才关闭对应输出。GPS、地图、心率、疲劳与复盘不按模式关闭。

## 5. 分阶段交付

| 阶段 | 内容 | 允许宣称 |
|---|---|---|
| P0 契约 | schemas、数据版本、模式、质量、日志、API 外壳 | 工程契约完成，不是模型有效 |
| P1 基础基线 | 日常强度、历史成绩、下一赛段、目标 ETA | 仅历史／简单规则结果 |
| P2 目标导航 | F13 候选、目标反算、计划／官方余量、不可行解 | 经回放验证的动态参考 |
| P3 心率与疲劳 | F06 心率曲线、F07 漂移；训练负荷增量 | 仅在超过强基线后保留 |
| P4 恢复与高级情景 | F09/F10、天气地形、校准区间 | 数据与标签充分后才启用 |

正式实现从 **P0＋P1** 开始，不同时开发所有模块。

## 6. 当前结果引用

正式工程只引用当前锁定实验，不混入旧版数值：

- F01 赛前净计时基线：`RESULT_LOCKED`；
- F03 目标 T：`REFERENCE_ONLY`；
- F05 Official：`COVERAGE_ONLY`；
- 其余：`PLANNED` 或 `BLOCKED`。

上游架构与模式说明：[RUNNER_TASK](../README.md)、[三种模式](../modes/README.md)。

## 7. 外部参考与独立实现

PHA 等外部健康 Agent 仅作概念参考，不进入运行依赖，不复制代码、提示词或示例数据。正式商用实现以自主数据契约、预测模型、评估、文案和接口为准；可选健康 Agent 层必须在确定性模型完成前向验证后再讨论，不能成为核心预测的前置依赖。

许可说明：Apache 2.0 并不禁止商用，但本项目选择独立实现。若未来引入任何第三方代码、模型、数据或文本，仍需单独完成许可、署名、修改声明和隐私审查。


## 8. Mentor：Raw 收集与入库

- [Mentor 版 Raw 数据需求与收集优先级](MENTOR_RAW_REQUIREMENTS.md)：可直接用于沟通近期需要收集的数据、功能对应关系和隐私边界。
- [Raw collection manifest](raw_collection_manifest.csv)：每个文件／活动／赛事的关联键、来源、版本、覆盖、质量和授权登记模板。
- [机器可读收集计划](configs/raw_collection_plan.yaml)：P0–P4 优先级、格式、单位和 F01–F13 数据映射。

当前最优先：更多比赛 TCX＋官方净成绩／分段、官方 GPX／检查点／关门、连续 GPS／心率原始流、恢复后心率，以及 42 天／16 周训练与日级背景。缺恢复标签前不启动准备度模型。
