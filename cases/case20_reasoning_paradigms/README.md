# 案例20：推理范式 —— 同一任务的三种解法

## 学什么
前面所有案例其实都在用同一种范式（ReAct）而没有点破。这个案例用**同一个任务、同一组工具**，
分别跑三种经典推理范式，直观对比它们的思考轨迹和产出差异：

| 脚本 | 范式 | 核心思想 |
|---|---|---|
| `react.py` | **ReAct**（Reason + Act） | 单 Agent 边想边做：每轮要么推理、要么调工具，结果回传再决定下一步。SDK 的默认循环就是它的工程化 |
| `plan_execute.py` | **Plan-and-Execute** | 先规划后执行：Planner 分解出结构化步骤清单（不碰工具），Executor 拿着计划逐步执行，最后 Summarizer 汇总 |
| `reflexion.py` | **Reflexion** | 生成-批评-修复：Generator 产出方案，Critic 严格评审（预算/完整性/冲突），不过关带着问题清单重来，最多 3 轮 |

任务：预算 3000 元、深圳出发的北京 2 天出差规划（航班/酒店/天气用模拟工具，数据稳定可复现）。

## 关键认知：范式不是 SDK 的功能，是 Agent 的组合方式
SDK 里没有"范式 API"——ReAct 是 `Runner.run` 的默认工具循环；Plan-and-Execute 是
两个 Agent（一个 `output_type=Plan` 不带工具 + 一个带工具）+ 外层 for 循环；
Reflexion 是 Generator/Critic 两个 Agent + 外层 while 循环。
**范式 = 用 Agent/工具/结构化输出这些原语搭出来的架构模式**。

## 怎么运行（三个脚本独立）
```bash
uv run python cases/case20_reasoning_paradigms/react.py
uv run python cases/case20_reasoning_paradigms/plan_execute.py
uv run python cases/case20_reasoning_paradigms/reflexion.py
```

## 怎么对比
跑完三个脚本，重点看：
1. **工具调用轨迹**：ReAct 是模型自由决定查什么；Plan-and-Execute 按计划逐步查；Reflexion 每轮重新查
2. **中间产物**：Plan-and-Execute 有显式的步骤清单（可审计、可暂停续跑）；ReAct 的"计划"只存在于模型脑子里
3. **质量 vs 成本**：Reflexion 多一轮评审就多一倍 token，但能兜住预算算错、行程缺漏这类低级错误

## 选型建议
- 简单任务、交互式对话：**ReAct**（默认选择，前面 0~19 案例都是它）
- 长链路、需要人审核中间步骤、可断点续跑：**Plan-and-Execute**
- 质量敏感、错误代价高（如资金/合规场景）：**Reflexion**（Critic 可用更便宜的模型）

## 踩过的坑
案例内的共享模块最初叫 `common.py`，和项目根的 `common/` 包同名——脚本把案例目录插到
`sys.path` 前面后，`from common.env import ...` 解析到了案例里的 `common.py` 而报
ModuleNotFoundError。改名为 `shared.py` 解决。**案例内模块不要与根目录的包重名**。
