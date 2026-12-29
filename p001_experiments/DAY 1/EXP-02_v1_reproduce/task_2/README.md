# EXP-02 任务 2 运动中

## 定义与意义（2026-12-23 更新）

- **任务定义：** 运动中预测：用截点 c 及以前信息预测之后最多 30 分钟心率。
- **文件意义：** `test_points.csv` 保存归档逐点预测，`test_mae_by_step.csv` 保存逐步汇总，`model_running.joblib` 用于回读，不表示当前代码已从零重训。
- **指标意义：** 本任务归档 intersection MAE 为 11.343，EXP-03 practical MAE 为 11.369，不能交叉比较。
- **图片意义：** `mae.png` 看逐步误差，`hr_quantiles.png` 看实测与预测分位轨迹；P25–P75 表示会话间离散，不是预测区间。

统一术语与完整定义见 [`GLOSSARY.md`](../../../GLOSSARY.md)。


本目录保存归档 v1 在历史开发评估集上的标准输出。

- `test_points.csv`：逐点实测、模型、持久性、前一分钟参照
- `test_mae_by_step.csv`：逐步 MAE 和有效场数
- `test_mae_by_segment.csv`：1–5、6–10、11–15、16–20、21–30 分钟分段 MAE
- `test_hr_quantiles.csv`：分位曲线数据
- `figures/`：标准图和读图说明
