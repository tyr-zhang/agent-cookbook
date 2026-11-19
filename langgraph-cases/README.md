# LangGraph 案例

用 LangGraph 实现智能体的渐进式教程——在 LangChain 的基础上，把'执行流'建模成**状态图**。

## LangGraph 是什么

LangChain 的组件是'链'（DAG、无环）；LangGraph 把组件组织成'图'（**可以有环**）：State + Node + Edge。
一旦你需要：循环（工具反复调用）、跨轮记忆、人机审批、多 Agent 协作——就该用 LangGraph。

**心智模型**：状态就是一个 dict（通常 `{'messages': [...]}`），每个节点读它、返回增量，框架自动合并、自动落盘。

## 学习路径

| 顺序 | 案例 | 学什么 |
| --- | --- | --- |
| 0 | case0_react_agent | 预置 ReAct Agent（langchain 1.x `create_agent`）、消息即状态 |
| 1 | case1_state_graph | StateGraph 手写状态图：State / Node / 条件路由 |
| 2 | case2_memory | checkpointer + thread_id：多轮记忆与会话隔离 |
| 3 | case3_multi_agent | supervisor 多专家协作：reducer、循环派活直到 FINISH |
| 4 | case4_streaming | `astream_events`：token 级流式 + 工具事件 |
| 5 | case5_human_interrupt | `interrupt()` + `Command(resume)`：人机审批断点续跑 |
| 6 | case6_mini_product | 综合实战：订单客服（记忆 + 工具 + 审批 + 流式） |

每跑完一个案例，对照各案例 README 里的'对比 Agents SDK'一栏，可以体会同一概念在两个框架里的不同表达。

## 运行方式

    uv run python langgraph-cases/case0_react_agent/main.py

环境配置见仓库根目录的 .env.example（内部网关需设置 OPENAI_BASE_URL 与 DEFAULT_MODEL）。