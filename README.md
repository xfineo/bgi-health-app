# BGI Health APP

跑者预测模型、APP 原型、数据契约、实验记录与交付材料。

## 主要目录

- `p001_experiments/`：心率与恢复预测实验、算法评估和分析代码。
- `p002_experiments/APP_p002/`：当前 HTML／CSS／JavaScript APP 原型。
- `p002_experiments/APP_onboarding_hr/`：问卷与心率参考流程。
- `p002_experiments/RUNNER_TASK/`：自由跑、规划路线、正式比赛的模型框架、生产基线和完整交付包。
- `p002_experiments/EXP-01_raw_only/`：仅使用原始数据的赛前基线实验。
- `p002_experiments/EXP-02_raw_official/`：原始数据与官方赛事记录联合实验。
- `p002_experiments/analysis`、`p002_experiments/plan`、`p002_experiments/RP`：分析结果、产品规划和研究计划。

## 当前状态

当前为 `RAW_READY_BASELINE`，不是 `LAUNCH_READY`。基础规则与真实 CSV 替换链路可运行，但动态模型真实前向性能、独立 challenge、APP 联调和商用发布验收尚未完成。

## 验证

```bash
cd p002_experiments/RUNNER_TASK/DELIVERY/code
python3 run_tests.py
python3 run_placeholder.py
```

当前 15 项测试通过。占位验证使用 3 个独立活动、123 个窗口，只证明工程链路，不代表真实用户性能。

## 数据与隐私

原始健康数据、`.env`、密钥、依赖、工作副本和大型重建材料不纳入版本控制。Raw 收集模板仅用于说明数据含义、格式和缺口，EXAMPLE 行均为虚构示例。

正式数据请通过受控渠道传输，并分别确认产品功能使用与模型训练授权。
## 源码压缩包

当前仓库同时保存 `bgi-health-app-code-docs.zip`，包含 650 个代码与文档文件，便于整体下载。PDF、PPTX、图片和其他二进制产物保留在本地完整提交中，并随后续 Git 推送同步。
