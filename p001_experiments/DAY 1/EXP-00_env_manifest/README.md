# EXP-00 环境、输入指纹与归档边界

## 定义与意义（2026-12-23 更新）

- **实验定义：** 后续实验是否使用同一份数据、依赖和只读归档？
- **输入与操作的意义：** 分钟表、日表、任务覆盖表。脚本按“定位三份核心输入与睡眠占位 → 逐文件计算 SHA256 并比对固定值 → 记录 Python 与依赖版本 → 通过后才写清单并允许后续实验”执行，目的是控制变量，而不是只增加运行次数。
- **输出与指标的意义：** environment.json；input_manifest.csv。当前结果为：3/3 核心输入哈希通过；Python 3.12.6；scikit-learn 1.9.1。
- **结果边界：** 输入与依赖固定保证可比，但共享 sleep_events 仍是占位，不能宣称外部依赖完整恢复。
- **决策含义：** 基础环境可复用，后续新增数据必须先更新指纹。

统一术语与完整定义见 [`GLOSSARY.md`](../../GLOSSARY.md)。


## 做了什么

确认后续实验读的是同一份 P001 宽表，并固定依赖版本。本实验不训练模型。

## 交付物

| 文件 | 用途 |
|---|---|
| `check_env.py` | 核对输入哈希并写出环境版本 |
| `plot_input_fingerprint.py` | 画出输入指纹和环境版本 |
| `environment.json` | Python 和库版本 |
| `input_manifest.csv` | 分钟表、日表、任务覆盖表的字节数和 SHA256 |
| `figures/` | 输入是否固定、依赖版本是否登记 |
| `../manifests/sleep_events_stub.csv` | 原 `sleep_events.csv` 不在本压缩包。这个文件只有表头，只为让旧审计代码启动 |

## 结果

分钟表、日表、任务覆盖表的 SHA256 与 v1 `run.json` 一致。依赖版本见 `requirements.txt`：scikit-learn 1.9.1、pandas 2.3.3、numpy 2.5.4。归档 Python 是 3.12.10。

## 2026-12-23 修正

本轮没有改输入文件、哈希闸门或环境脚本。EXP-00 的结论保持不变：后续实验仍必须先通过同一份输入指纹。

后来补了 `plot_input_fingerprint.py`，按汇报 PPT 的画法同时看输入文件大小、SHA256 是否登记，以及 Python 和依赖版本。

## 复现

在压缩包根目录执行：

```bash
.venv/bin/python EXP-00_env_manifest/check_env.py
.venv/bin/python EXP-00_env_manifest/plot_input_fingerprint.py
```
