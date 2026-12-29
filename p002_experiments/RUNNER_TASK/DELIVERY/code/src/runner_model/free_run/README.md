# free_run｜后续独立模块预留

本目录用于后续拆分自由跑专用功能，不是缺失代码或待补文件。

当前自由跑基础实现统一位于：

- `common/pipeline.py`：F12 日常训练建议、F04 下一赛段、F05 动态目标 ETA、F08 复盘。
- `common/baselines.py`：历史与 Lap 规则。
- `evaluation/placeholder_eval.py`：活动等权评估。

后续只有当自由跑模块需要独立维护时，才将对应实现迁移或拆分到本目录。
