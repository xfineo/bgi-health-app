# EXP-02｜Raw＋Official：在锁定基线上做增量

## 实验定义与意义

本实验先原样读取 EXP-01 的冻结预测，再加入网上检索到的官方竞赛信息。它不重新定义主任务，也不改写证书净计时标签。

要回答的是两件事：

1. **准确率：** 官方信息有没有改变同一批公路全马的赛前净计时预测。
2. **功能：** 官方信息让哪些原来做不到的输出变得可登记。

官方信息是按证书上的赛事名称检索到的公开竞赛资料，不是这个人当天的 GPS 轨迹，也没有官方 GPX 文件。

## 输入

- `EXP-01_raw_only/raw_race_labels.csv`
- `EXP-01_raw_only/baseline_predictions.csv`：锁定基线
- `analysis/race_official_course_settings.csv`：官方日期、距离、关门、检查点、来源
- `analysis/race_tcx_candidate_matches.csv`：TCX 匹配状态

主标签仍是证书净计时。越野官方实际距离只并列保存，不覆盖证书组别距离。

## 操作

1. 用官方日期重排公路全马，按同一 T−7d 规则重算上一场和近 3 场中位数，作为日期敏感性。
2. 表 A 只比较同一批全马、同一净计时标签。
3. 检查公路官方距离是否恒为 42.195，以及赛道字段能否进入预测。
4. 表 B 登记 15 场的日期补齐、关门、检查点、TCX、关门余量和检查点 ETA 覆盖。
5. 深圳目标分段使用 EXP-01 冻结的中位数预测 4:32:25，不用该场实际完赛 4:52:01。

本实验不重跑赛中 MAE，也不把功能覆盖写进主准确率。

## 实际结果

### 表 A：同场净计时准确率

官方日期与 EXP-01 的 raw／TCX 日期给出同一全马顺序。9 场历史集合都没有改变，中位数预测 0 场改变。因此 Official 日期敏感性与锁定基线数字相同。

| 路线 | 模型 | 开发期 MAE（分钟） | 最终测试 MAE（分钟） |
|---|---|---:|---:|
| Raw 锁定基线 | 上一场全马净成绩 | 9.433 | 23.650 |
| Raw 锁定基线 | 近3场全马净成绩中位数 | 7.373 | 19.600 |
| Official 日期敏感性 | 上一场全马净成绩 | 9.433 | 23.650 |
| Official 日期敏感性 | 近3场全马净成绩中位数 | 7.373 | 19.600 |

公路全马证书距离和官方距离都恒为 42.195。证书爬升大多缺失。赛道字段不能形成可识别的回归增量，预测保持 EXP-01 原值。当前没有证据说官方信息提高了净计时 MAE。

### 表 B：功能覆盖（15 场）

| 功能 | 可用场数 |
|---|---:|
| 官方补齐不全日期 | 7 |
| 官方日期与 Raw 日期不同 | 4 |
| 数值关门可用 | 11 |
| 检查点公里点或具名 CP 可用 | 6 |
| 有匹配 TCX | 13 |
| 可做关门余量 | 9 |
| 可做检查点 ETA | 5 |

日期补齐的 7 场是西安、瑞丽、宁波，以及 4 场证书只给日期区间的越野。官方日期与 Raw 日期不同的 4 场都是越野区间起始日对官方开赛日。深圳 2026 有官方关门和检查点，但没有匹配 TCX，因此不能做该场赛中关门余量或检查点 ETA。

### 目标分段

`target_split_from_frozen_m1.csv` 把杨凌 2025 证书分段比例映射到深圳冻结预测 16345 秒，并附上深圳官方检查点说明。`reference_only=True`，`used_test_race_actual_time=False`。这是目标分解参考，不是最优配速，也不证明该目标可实现。

## 图与结果文件

- [表 A：Raw 基线与 Official 日期敏感性](figures/table_a_raw_vs_official_m1.png)
- [表 B：Official 功能覆盖](figures/table_b_function_coverage.png)
- `table_a_same_race_accuracy.csv`：同场预测对照
- `table_a_summary.csv`：表 A 汇总
- `table_b_function_coverage.csv`：15 场功能覆盖
- `date_distance_audit.csv`：Raw 与 Official 日期、距离并列
- `course_increment_identifiability.csv`：赛道增量是否可识别
- `target_split_from_frozen_m1.csv`：冻结预测上的参考分段
- `run_metadata.json`：输入和边界
- `run_experiment.py`：可复现脚本；必须先跑 EXP-01

## 边界

- EXP-02 的基线预测来自 EXP-01，本实验不重新定义主任务。
- 官方路线说明不是用户真实轨迹。
- 功能覆盖增加的是可做事项，不是 MAE 改善。
- 关门余量和检查点 ETA 在本轮只登记覆盖，不作为赛中精度结果。
- 最终测试仍只有深圳 1 场赛前成绩。

## 复现

```bash
p001_experiments/.venv/bin/python "p002_experiments/EXP-01_raw_only/run_experiment.py"
p001_experiments/.venv/bin/python "p002_experiments/EXP-02_raw_official/run_experiment.py"
```
