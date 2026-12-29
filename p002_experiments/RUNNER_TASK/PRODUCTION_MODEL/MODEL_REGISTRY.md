# F01–F13｜正式模型注册表

> 状态描述当前可引用证据，不表示本目录已经训练。超参的完整候选范围见上游各模块；本表规定正式调用顺序和发布阶段。

| ID | 正式功能 | 主模型／基线顺序 | 当前证据 | 交付阶段 |
|---|---|---|---|---|
| F01 | 赛前历史成绩与情景 | 上一场→近3场中位数→残差校准（后期） | `RESULT_LOCKED`：开发 MAE 7.373／9.433 min；深圳单场 19.600／23.650 min | P1 |
| F02 | 训练负荷与心率赛前增量 | 历史基线→Ridge 训练负荷→心率增量；Huber 对照 | `PLANNED` | P3 |
| F03 | 目标 T 参考分段 | 均匀分配→历史比例→Huber＋ridge 约束 | `REFERENCE_ONLY`：冻结 16345 s，不用实际回调 | P1 |
| F04 | 下一赛段配速／时间 | 累计配速→上一段→近3场历史曲线→Ridge 候选 | `PLANNED` | P1 |
| F05 | 完赛／检查点 ETA 与余量 | 累计外推→历史剩余比例→逐段前推 | `COVERAGE_ONLY`：Official 覆盖不是精度 | P1/P2 |
| F06 | 未来心率曲线 | persistence→历史曲线→recent5→阻尼趋势→ET 候选 | `PLANNED`；P001 只作迁移依据 | P3 |
| F07 | 配速疲劳与心率漂移 | 历史分位规则→Ridge 残差解释 | `PLANNED` | P3 |
| F08 | 运动后预测—实际复盘 | 规则误差分解→下一场历史更新 | `PLANNED`（已有部分描述性结果） | P1 |
| F09 | 运动后恢复心率 | persistence→历史恢复→recent5→ET 候选 | `BLOCKED`：恢复流与结束语义不足 | P4 |
| F10 | 下一次准备度 | 无标签只提示→有标签后规则／Ridge | `BLOCKED`：无可靠恢复 Label | P4 |
| F11 | 情景模拟与敏感性 | 冻结模型原输出→单因素情景对照 | `PLANNED` | P4 |
| F12 | 日常训练目标与强度 | 问卷保守规则→近5次同类中位数→Ridge 候选 | `PLANNED` | P1 |
| F13 | 跑步目标导航 | 当前／历史／目标所需候选→统一求值→约束筛选 | `PLANNED` | P2 |

## 正式默认参数与调参边界

- 历史：`history_n=3`（比赛）／`lookback_sessions=5`（日常训练）；负荷窗口 42 天与 16 周。
- Ridge：`alpha ∈ {0.1,1,10,100}`，新特征最多 2–3 个。
- Huber：`epsilon=1.35`；目标分配加权 Huber `delta=0.005`＋ridge `0.1`。
- ExtraTrees：心率候选 `trees{48,256}`、`leaf{6,12,24}`、`depth{13,None}`、`features{.8,1}`、`seed=42`。
- F13：候选 `current、historical_reference、required、conservative、challenge`；±5% 仅为敏感性设计，不是最优步长。

这些默认值是工程起点，不是已在 P002 验证的最优超参。冻结值必须写入模型注册记录。

## 模型版本记录

每次正式冻结必须保存：

```text
model_version、function_id、training_data_hash、feature_version、label_version
baseline_versions、hyperparameters、split_manifest、metrics_by_case
quality_rules、evidence_level、fallback_version、created_at、approved_by
```

缺任一项只能作为开发候选，不得进入 S4。
