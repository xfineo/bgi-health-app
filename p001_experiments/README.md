# P001 可移植实验包

本包包含 DAY 1（EXP-00～15）和 DAY 2（遗留门槛、新 A–E 契约、两套树数的完整单块消融、MLP 负结果及已停止穷举归档）的代码、数据、模型、图片、CSV 结果与汇报。**所有运行路径均相对于本 README 所在目录自动解析，不需要修改成接收者的本机路径。**

## 直接查看已有结果

不重跑代码也可以直接查看：

1. `DAY 1/README.md`：第一天实验总入口、结果解释和复现顺序。2026-12-23 的修正清单在该文件的“2026-12-23 修正了什么”。
2. `DAY 1/REPORT/P001_简易汇报_v2.pptx`：30 页简易汇报，已补 h=1 口径和 Day 2 边界。
3. `DAY 1/REPORT/P001_实验闭环与稳健性评估_v2.pptx`：47 页技术汇报。
4. `DAY 1/REPORT/P001_EXP00-15_SYNTHESIS_图集.pptx`：129 页全图集，一页一图覆盖 128 张结果图。
5. `DAY 2/REPORT/`：保存早期三份 PPT；它们生成于 EXP-17 完成前，**不是最新结果汇报**，当前以各实验 README 和 CSV 为准。
6. `DAY 1/SYNTHESIS/figures/`：第一天跨实验总图。
7. `DAY 2/README.md`：第二天最新实验状态、两条树数路线、结果解释与停止归档边界。
8. `DAY 2/EXP-16_block_contract/`：新 A–E 的字段、单位、as-of 和覆盖审计。
9. `DAY 2/EXP-22_task1_curve_gate/` 与 `DAY 2/EXP-23_task3_recovery_queue/`：任务 1 和任务 3 的遗留门槛。
10. `DAY 2/EXP-21_sequence_models/`：MLP 与分钟序列神经基线的负结果。
11. `DAY 2/ARCHIVE/`：旧 EXP-16 穷举，以及 `work_notes/EXP-20_partial_2026-12-23/` 中两路已停止探索的日志、89 个检查点和哈希清单。
12. `DAY 1/log_v1.md`：实际运行记录的问题分级、复核结论和修改建议。

## 先读定义与意义

**统一术语表：[`GLOSSARY.md`](GLOSSARY.md)。** 它定义三个任务、窗口与预测截点、as-of、切分、intersection/practical MAE、Bias/P90、特征组、模型参数、冻结与采纳、图片溯源等。阅读任何实验前，先确认四件事：

1. **任务与队列：** 开练前、运动中、运动后恢复不能混用会话和评价标准。
2. **时间与信息边界：** 文件中存在的字段，不等于预测截点已经可用。
3. **指标口径：** intersection 与 practical MAE、窗口与会话、验证与历史开发必须分开。
4. **决策层：** 验证最优、滚动候选、冻结对照、生产替换和不可判定是不同状态。
5. **预测步长：** 30 步平均 MAE、h=1～5 和 h=1 必须分开读。h=1 时 previous_minute 等于 persistence；h=2～30 的 previous_minute 只作事后参照。

各目录 README 会说明本实验的特有定义；若只需要查一个术语，直接打开 `GLOSSARY.md`，不必重复搜索全部实验。

## 命令行复现（可选）

已有结果可直接查看，不需要运行。若确实需要重新训练，先安装 **Python 3.12**，再在本目录执行：

```bash
python3 run_all.py
```

该命令会在包内创建 `.venv`、安装固定版本依赖，依次运行 DAY 1 和 DAY 2，并将输出写入 `reproduction.log`。首次运行需要联网，完整流程可能需要几十分钟，并会更新各实验的结果文件。

## 只检查路径和脚本

不创建环境、不安装依赖、不训练：

```bash
python3 run_all.py --check
```

Windows 可将 `python3` 换成 `py -3.12`。

## 只跑某一天或跳过依赖安装

```bash
python3 run_all.py --only day1
python3 run_all.py --only day2
python3 run_all.py --skip-install
```

`--skip-install` 适合已经成功创建环境后的再次运行。

## 目录与路径约定

```text
p001_experiments/
├── README.md                 # 本文件
├── run_all.py                # 命令行复现入口
├── requirements.txt
├── DAY 1/                    # 冻结数据、共享代码、v1、EXP-00～15
├── DAY 2/                    # 完整单块消融、门槛、MLP 负结果及停止探索归档
└── analysis/                 # 项目整理核对记录
```

DAY 2 复用 `DAY 1/code/` 和 `DAY 1/data/`。移动或解压时保留 `DAY 1` 与 `DAY 2` 的同级关系即可，整个 `p001_experiments` 目录可以放到任意路径。

## EXP-07 和 EXP-08 怎么看

- **EXP-07 已完成，提供独立导航但不复制结果：** `DAY 1/EXP-07_strong_baselines/README.md` 汇总指向 EXP-03、06、12、13 的原始脚本与结果，命令行复现流程执行这些原始脚本。
- **EXP-08 已独立补充：** `DAY 1/EXP-08_light_tuning/` 包含实际轻量调参、滚动复核和冻结配置；命令行复现流程会在 EXP-06 后运行它。

## 失败时怎么看

- 先看 `reproduction.log` 最后一段。
- Python 版本不对：安装 Python 3.12 后重试。
- 依赖安装失败：检查网络，再重新运行；已有环境时可用 `--skip-install`。
- 字体提示 `findfont` 通常只是字体回退，不代表训练失败。
- 实验失败会立即停住，不会跳过错误后伪装成全部完成。
