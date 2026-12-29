# `runner_model` 代码模块边界

当前已实现 `RAW_READY_BASELINE`：`common/contracts.py` 提供契约，`common/raw_adapter.py` 提供真实 CSV 导入，`common/baselines.py` 提供共享规则，`common/pipeline.py` 提供 F01／F03／F04／F05／F08／F12／F13 基础实现，`evaluation/placeholder_eval.py` 提供活动等权评估，`demo.py` 提供完整占位示例。未实现模块只返回 `PLANNED／BLOCKED`，不伪造结果。

每个可导入模块必须同时提供契约测试、基线、错误处理和结果日志，不能只写一个 `predict()` 就宣称完成。

## 目录职责

- `common/`：schema 校验、as-of、质量门控、历史特征、简单基线、证据等级和版本。
- `free_run/`：F12 日常目标、共享下一段与动态目标、运动后复盘。
- `planned_route/`：F03 路线分配、检查点／终点 ETA、计划余量和路线版本。
- `race/`：F01/F02 赛前成绩、官方关门、净成绩与比赛复盘。
- `navigation/`：F13 请求类型、候选生成、配速／心率联合求值、可行性与重规划。
- `evaluation/`：时间切分、活动等权、多情况指标、配对检验和结果卡生成。
- `serving/`：推理接口、模型注册、预测日志、回退和版本兼容。

## 实现顺序

1. `common`＋schemas＋日志＋S0／回退。
2. `free_run` F12 与共享 F04/F05 基础规则。
3. `race` F01 锁定结果读取和 F03 约束检查。
4. `navigation` F13 先实现剩余时间和里程点，再接心率约束。
5. `evaluation` 与所有已交付功能同步，不允许最后才补评估。
6. 心率、恢复和高级情景只有在数据、标签和发布门槛满足后实现。

## 每个代码模块的最低测试

- 合法输入与缺失输入；
- 预测截点之后的数据被拒绝；
- GPS／心率异常能独立降级；
- 无目标点／目标时刻／官方规则时只关闭对应输出；
- 临时目标增加 `plan_version`，旧预测不变；
- 无可行解与模型回退均明确记录；
- 同输入、同版本得到同输出。
