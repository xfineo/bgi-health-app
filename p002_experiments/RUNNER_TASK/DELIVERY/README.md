# 跑者自主预测模型｜完整交付包

> 目标：向 mentor 说明用户需要、模型与 APP 功能、当前实现状态，以及还需要收集哪些 Raw。
>
> 当前为 `RAW_READY_BASELINE`，不是 `LAUNCH_READY`。真实 EXP-01 与占位工程验证严格分开。

## 1. 演示文稿

### 快速汇报：精简版 PDF（13 页）

- [PDF：跑者数字镜像——13 页精简汇报版](presentation/RUNNER_VISUAL_MENTOR_DECK_BRIEF.pdf)

保留想法、用户需求、Raw 优先级、最新框架、Label／Feature／模型地图、贯穿三种模式的表现预测功能、真实完成度、三模式用户演示、目标反算与复盘，以及现有与缺失 Raw checklist，适合先发给 mentor 快速阅读。

### 完整备查：固定版式 PDF（52 页）

- [PDF：跑者数字镜像——视觉化模型、数据与实现](presentation/RUNNER_VISUAL_MENTOR_DECK_FIXED.pdf)
- 修复版仅保留固定版式 PDF 作为正式发送件，避免继续引用已失效的 PPTX 路径。

PDF 由已逐页检查的 1920×1080 渲染页生成，固定字体、表格、箭头和图形位置，避免 Office 版本或本地字体导致错位。整体框架已按 `runner-model-v1-spec` 更新为“输入层→契约层→特征层→共享基线与三种模式管线→F13 目标导航→证据与服务→评估发布”，不再使用早期的三主线功能关系图；封面与 Raw 脑图连线、路线图、逐段配速图、自由跑架构、目标导航和真实结果柱状图均已单独重画。前 20 页用对话、脑图、流程图和对比图解释用户场景、三种跑法、数据维度、当前进度和 Raw 优先级；后续用优先级金字塔、饼图、整体与模式架构图、状态矩阵、需求清单和发布进程图呈现完整实现。Raw 主体讲宏观数据类型，代码字段名放技术附录。第 23–29 页用时间线、分组矩阵和候选求值流程展示 F01–F13 的 Label、Feature 与模型顺序，其中第 25 页为跨模式表现预测功能，说明自由跑、规划路线和正式比赛如何共享表现轴并按模式增加目标与标签；第 30 页专门解释 F13 的输出语义和失败边界；第 31–35 页展开三种模式与 Raw 映射；第 36–43 页呈现当前实现、真实结果、Raw 需求和技术附录；第 44–49 页统一放置用户视角预期功能演示，包括自由跑、规划路线、正式比赛、目标反算、运动后复盘及降级界面。所有演示均明确标注为示意数据，不冒充真实预测或现有前端截图。第 50–52 页最后总结“我的想法、我做了什么、我还需要啥”，区分真实实验、占位工程验证、后续 Raw 与发布行动，末页为现有与缺失 Raw checklist；全部 52 页及原有细节均保留。

### 完整背景说明

如果 mentor 需要理解完整背景，而不只是看结论，优先阅读：

- [Mentor 完整说明书：想法演进、真实进度、Raw 影响与下一步](docs/MENTOR_COMPLETE_BRIEFING.md)
- [Raw checklist：已有证据与还缺什么](docs/RAW_CHECKLIST.csv)
- [Raw 影响矩阵：每项数据缺失会怎样](docs/RAW_IMPACT_MATRIX.csv)

精简版用于快速沟通，完整版用于技术备查；完整说明书用于理解为什么形成这套方案、哪些想法被修正过，以及当前距离真实上线还差什么。

## 2. 说明文档 `docs/`

- [Mentor Raw 数据需求与优先级](docs/MENTOR_RAW_REQUIREMENTS.md)
- [Raw 字段、单位和格式指南](docs/RAW_COLLECTION_GUIDE.md)：逐字段说明，并区分已有、部分与真正缺口。
- [实现状态与真实 Raw 替换指南](docs/IMPLEMENTATION_STATUS.md)
- [正式模型架构](docs/ARCHITECTURE.md)
- [F01–F13 模型注册](docs/MODEL_REGISTRY.md)
- [F01–F13 完整 Raw／输入／Label／Feature／模型注册表](../runner_function_registry.csv)
- [API 与错误契约](docs/API_CONTRACT.md)
- [实验、发布与回退协议](docs/RELEASE_PROTOCOL.md)

## 3. 可运行基线 `code/`

```bash
cd "/Users/gracelin/BGI copy/p002_experiments/RUNNER_TASK/DELIVERY/code"
python3 run_placeholder.py
python3 run_tests.py
```

真实 CSV 替换：

```bash
python3 run_real.py \
  --race-labels /path/to/race_labels.csv \
  --activity-laps /path/to/activity_laps.csv
```

当前已实现 F01／F03／F04／F05／F08／F12／F13 的基础规则；其他模块按 `PLANNED／BLOCKED` 返回，不伪造结果。

`src/runner_model/` 下的模式目录均附有 README，说明它们是后续独立模块的扩展位，以及当前实现实际位于 `common/`；这些目录不是缺失代码。

## 4. 数据模板 `templates/`

- [Raw 数据收集工作簿（可编辑模板）](templates/RAW_COLLECTION_FORM.xlsx)：分工作表、示例行、必填规则、单位、格式和下拉选项。
- [Raw collection manifest](templates/raw_collection_manifest.csv)：原始文件、关联键、版本、覆盖、质量和授权。
- [race_labels 模板](templates/race_labels_template.csv)
- [activity_laps 模板](templates/activity_laps_template.csv)
- [session_plan 示例](templates/session_plan_example.json)

## 5. 验证材料 `validation/`

- [测试摘要](validation/test_summary.json)：15 项测试通过；3 个占位活动、123 个窗口。
- [占位预测示例](validation/placeholder_predictions.json)
- [占位评估结果](validation/placeholder_evaluation.json)
- [视觉化完整版 36 页整体检查图](validation/visual-screenshots/contact_sheet.png)
- [精简版 PDF 13 页复检图](validation/brief-pdf-qa/contact-sheet.png)
- [固定版式 PDF 52 页复检图](validation/visual-pdf-qa/contact-sheet.png)
- [历史完整图解版 30 页整体检查图](validation/legacy/expanded-screenshots/contact_sheet.png)
- [历史基础概念版 24 页整体检查图](validation/legacy/concept-screenshots/contact_sheet.png)
- [历史技术版 16 页整体检查图](validation/legacy/screenshots/contact_sheet.png)
- `rendered_pages/full`：完整版 52 页重建源图；`rendered_pages/brief`：精简合并页源图；`visual-pdf-qa` 与 `brief-pdf-qa` 为当前质检；`legacy/` 为历史版本，不是当前交付稿。

占位材料只证明计算、S0、回退、目标版本和替换链路，不证明真实用户性能或上线资格。

## 6. Mentor 近期优先收集

1. 更多比赛 TCX＋官方净成绩／分段，并明确 `race_id` 对应；
2. 官方 GPX、检查点、开赛与关门时间；
3. 连续 GPS＋心率原始流及设备质量状态；
4. 结束后至少 30 分钟恢复心率与再锻炼记录；
5. 42 天／16 周训练与日级背景，包括睡眠、RHR、HRV、RPE 等。

没有恢复标签时不做恢复天数模型；没有官方 GPX 时不声称精确地形预测；演示人口学假设不作为真实用户数据。

## 7. 目录逻辑与维护

- `presentation/`：只放正式演示 PDF，包括 13 页精简版和 52 页完整版，不放源图或历史 PPT。
- `docs/`：Mentor 说明、正式架构、功能注册、Raw 需求、接口与发布协议。
- `code/`：可运行基线和真实 CSV 替换入口。
- `templates/`：Raw 收集清单与输入模板。
- `validation/rendered_pages/`：PDF 的 1920×1080 重建源图，按 `full` 与 `brief` 分开。
- `validation/visual-pdf-qa`、`validation/brief-pdf-qa`：当前两个 PDF 的逐页质检。
- `validation/legacy/`：旧版渲染材料，仅作历史追溯。
- `reference/`：数字孪生设计参考，只用于表达与风格对照，不是模型输入、训练数据或运行依赖。

从交付根目录重建两份 PDF：

```bash
python3 validation/build_visual_pdf.py
python3 validation/build_brief_pdf.py
```

若重建源图缺失，可先从现有 PDF 完整恢复，再重建：

```bash
python3 validation/restore_rendered_sources.py
```
