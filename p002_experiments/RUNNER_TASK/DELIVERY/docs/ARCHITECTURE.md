# 正式模型架构｜数据、推理、反馈与发布

## 1. 核心原则

1. 一个共享数据与评估内核，三种模式扩展，不写三套互相矛盾的基础设施。
2. 配速／时间表现轴与心率／恢复生理轴分开建模，在 F13 中联合求值。
3. 简单基线是长期回退路径，复杂模型必须通过前向增量才能替换。
4. 目标变化生成新 `plan_version`，旧预测不可回写。
5. 无数据或无可行解是正式输出，不是异常页面。

## 2. 运行时分层

整体数据流与功能关系如下；这与视觉化 PDF 的“模型图解 01｜最新正式整体框架”一致：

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

F13 位于共享基线与三种模式管线之后，统一完成目标反算、候选求值、约束筛选和动态重规划；它不替代底层的配速、心率或恢复模型。离线训练与在线推理解耦，真实结果赛后才读取，旧预测不被新数据回写。

### L0 输入适配

- `RawActivityAdapter`：TCX Activity／Lap／Trackpoint。
- `RaceLabelAdapter`：证书净成绩、枪声、日期和项目。
- `OfficialCourseAdapter`：路线文字、检查点、关门；不冒充 GPX。
- `RealtimeStreamAdapter`：APP GPS、地图、心率和设备状态。
- `SessionPlanAdapter`：模式、目标、检查点、版本和用户修改。

### L1 契约与质量

统一执行：

- 主键、时间、单位、来源和 `available_time <= prediction_time` 校验；
- Activity／Lap／Trackpoint 分层质量；
- GPS／心率／日期／标签／路线覆盖；
- 设备用时与官方净计时分离；
- `S0` 和 `reason_codes` 生成。

### L2 特征构建

- `HistoryFeatures`：上一场、近3场、近5次、历史波动与覆盖。
- `LoadFeatures`：42 天与 16 周训练负荷。
- `StreamFeatures`：当前／上一段配速、心率统计、锚点、进度和负荷。
- `RouteFeatures`：检查点、坡度、技术路段、偏航和停留（有则）。
- `ContextFeatures`：睡眠、RHR、天气、RPE（有则，缺失不补）。

### L3 基线与模式管线

共享基线：

- 历史上一场／近3场／近5次；
- 累计配速、上一段配速、历史分段曲线；
- persistence、历史心率曲线、recent5、阻尼趋势。

模式扩展：

- `FreeRunPipeline`：F12 日常目标，F04 下一段，F05 动态目标，F06/F07 心率与疲劳，F08 复盘。
- `PlannedRoutePipeline`：自由跑＋F03 路线分配、检查点／终点 ETA、计划余量。
- `RacePipeline`：路线＋F01/F02 赛前成绩、官方检查点、官方关门和净成绩复盘。

### L4 F13 目标导航

```text
navigation_request
      ↓
候选生成：current／historical／required／conservative／challenge
      ↓
候选配速与分段 → ETA／剩余时间／里程点
      ↓
候选心率曲线 → 参考约束与触限时间
      ↓
可行／需调整／无可行解／数据不足
      ↓
选中候选＋原因＋备选＋边界
```

F13 不绕过配速和心率模型直接给“最佳答案”。长时程心率预测需要滚动重预测，预测视野内未触限不等于全程不触限。

### L5 证据与输出

- S0：缺数据／标签／质量，不出数；
- S1：历史参考；
- S2：个体化开发期增量成立；
- S3：动态回放成立；
- S4：冻结后经新活动独立确认。

每次输出写入 `prediction_log`；真实结果进入 `outcome_log`，只能在赛后读取。

### L6 反馈与发布

`outcome_log → 分情况指标 → 配对检验 → 保留／回退／冻结 → 新版本`。

任何新模式或模型版本都必须带回退到上一稳定规则的能力。

## 3. 训练与在线推理分离

```text
离线：Raw→样本→前向切分→基线／候选→评估→模型注册与冻结
在线：当前输入→契约／质量→冻结特征→冻结模型→输出与日志
赛后：真实结果→预测对齐→复盘与下一活动历史
```

推荐 Python 模型离线或后端推理。简单规则可以在前端回退，但必须有相同版本和一致性测试。

## 4. 模式与功能关系

| 共享／模式 | 功能 |
|---|---|
| 全部共享 | F04/F06/F07/F08/F13；GPS／地图／心率／疲劳／复盘 |
| 自由跑 | F12 日常目标＋临时检查点＋可选 F09/F10 |
| 规划路线 | 自由跑＋F03＋路线终点与计划余量 |
| 正式比赛 | 规划路线＋F01/F02＋官方关门与净成绩 |
| 数据充分后 | F09 恢复心率、F10 准备度、F11 情景与校准 |

## 5. 失败与降级路径

- GPS 失效：距离类输出 S0，心率模型可独立运行。
- 心率失效：心率输出 S0，配速／ETA 可保留。
- 无目标点：只关闭对应 ETA。
- 无目标时刻：只关闭计划余量。
- 无官方规则：只关闭官方关门余量。
- 所有候选违反约束：返回 `no_feasible_solution`。
- 模型不可用：回退到已注册简单基线并标记 `fallback_used`。
