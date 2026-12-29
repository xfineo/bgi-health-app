# serving｜后续服务层预留

本目录用于后续实现 HTTP 推理服务、APP 接入、模型注册与回退，不是缺失代码。

当前交付通过以下 CLI 运行，不启动 HTTP 服务：

- `run_placeholder.py`：占位完整管线；
- `run_real.py`：真实 CSV 替换；
- `run_tests.py`：15 项自动化测试。

HTTP 服务、预测日志持久化和 APP 联调属于 launch 前工作，当前尚未完成。
