# DAYWEAVE｜连续活动日独立原型

这是连续活动游戏页面的独立前端原型，位于 `p002_experiments/APP_activity_day/`。**没有修改现有 `APP_p002` 主体，也没有连接主体数据。**

## 已实现

- 三步目标问卷：目标、时长、偏好、经验、物品栏与演示授权。
- 游戏化首页：第三人称 SVG 数字跑者、随行教练、体力估计、物品栏、合成氛围音。
- 连续活动日：开始、左侧快速切换、模拟推进、暂停、继续、结束。
- 生活事件：喝水、小吃、疲劳与文字模拟语音指令。
- 动态任务图：主目标、恢复、习惯、探索多链进度；恢复信号可抢占冲突任务。
- 回顾确认：修改活动类型、重算热量、删除事件、确认加入历史。
- 历史与成就：代币结算、6 类勋章、详细归档分段和事件。
- 本地持久化：IndexedDB，失败后回退到 localStorage。
- 数据桥接：版本化 `activity-day-v1` JSON 快照和导出。

## 明确未实现

- 真实 GPS、手表、蓝牙、后台原生采集；
- 真实 ASR 语音识别和 LLM 服务；
- 高德地图、真实路线、AR 摄像头和 AI 照片生成形象；
- 账号、服务端同步和主体 APP 连接；
- 医疗诊断、真实体力测量或道路安全保证。

活动、热量、体力和奖励均为演示逻辑。文字指令是语音交互的前端模拟。

## 运行

```bash
npm install
npm run dev
```

Vite 支持 CLI 参数：

```bash
npm run dev -- --host 127.0.0.1 --port 7100
```

打开 `http://127.0.0.1:7100/`。

## 检查与构建

```bash
npm test
npm run lint
npm run build
npm run preview
```

核心测试覆盖：暂停排除、切换不重复计算、一次活动多链进度、任意恢复对象改派、桥接深拷贝。

## 主体数据桥接

页面注册：

```js
window.ActivityDayBridge.schemaVersion
window.ActivityDayBridge.getSnapshot()
window.ActivityDayBridge.exportJson()
```

`getSnapshot()` 返回深拷贝，避免调用方直接修改页面状态。快照包含：

- `profile`：目标与版本、偏好、物品栏；
- `day`：当前状态、分段、事件和暂停区间；
- `tasks`：多任务链、进度、状态和来源 ID；
- `recoveryFocus`：当前恢复对象；
- `tokens / achievements`：奖励状态；
- `history`：确认后的汇总及完整分段、事件；
- `coachMessages`：教练消息。

后续接主体时，应先冻结字段映射和迁移策略，再决定采用只读快照、事件同步或正式 API；当前没有隐式双向同步。

## 结构

```text
src/
  App.tsx                     # 页面编排与操作入口
  types.ts                    # 快照与领域类型
  data/content.ts             # 目标、运动、任务、勋章
  lib/engine.ts               # 纯状态规则与计算
  lib/engine.test.ts          # 核心规则测试
  lib/store.ts                # IndexedDB 与桥接
  lib/sound.ts                # 用户主动开启的合成氛围音
  components/                 # 问卷、场景、教练、任务、回顾与视图
```

图标使用 `lucide-react`。场景为项目内 SVG，无外部照片、IP 角色或版权音乐。
