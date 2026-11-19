# LangGraph 案例：骨架（ReAct Agent）

## 学什么
- `create_react_agent`：LangGraph 预置的 ReAct 模式 Agent，一行顶替 LangChain 案例1 的整个手工工具循环。
  图结构：`agent 节点 ->（要调工具？）-> tools 节点 -> 回到 agent ->（不再调）-> 结束`。
- **状态就是消息列表**：输入输出都是 `{"messages": [...]}`，LangGraph 会自动把新消息 append 进去。
  这个"消息即状态"的心智模型是 LangGraph 一切高级能力（多轮、记忆、checkpoint）的基础。
- 对比 OpenAI Agents SDK 的 `Agent + Runner.run_sync`：`create_react_agent` + `invoke` 几乎是同构的，
  只是控制粒度更细（图里每个节点都可以自定义）。

## 怎么运行
```bash
uv run python langgraph-cases/case0_react_agent/main.py
```

## 预期输出
消息轨迹：Human -> ai(含 tool_calls) -> tool(晴，18°C) -> ai(最终中文回答)。

## 下一步
case1 会不用预置 Agent，直接用 StateGraph 手写一个多节点图，理解 LangGraph 的"图"到底长什么样。
