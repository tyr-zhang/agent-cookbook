# LangGraph 案例：Agent 间移交（Handoff）

## 学什么
- **移交 = 图里的路由**：`router` 节点用结构化输出判断下一个处理者，`add_conditional_edges` 把 State 里的 `next_agent` 映射到 general/refund/tech 三个节点——控制权转移完全显式。
- **`last_agent` 像主线一样可追踪**：每个处理节点回答时写入自己名字，最后打印"最后处理者"，等价于主线的 `result.last_agent`。
- **循环可扩展**：这里一次移交即结束；把回答节点指回 router 就是多轮移交，这正是 LCEL 做不到而状态图天然支持的能力。
- 对比 OpenAI Agents SDK（cases/case6_handoff）：主线 `Agent(handoffs=[...])` 把移交藏进 SDK；这里展开成图节点 + 条件边，便于插审批、日志、回退。

## 怎么运行
    uv run python langgraph-cases/case6_handoff/main.py

## 预期输出
三个问题分别经过 `[路由] -> general/refund/tech`，打印各自专家风格的回答与"最后处理者"。
