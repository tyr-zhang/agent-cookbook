# LangGraph 案例：AI 计算器

## 学什么
- **工具 = 确定性外部能力**：4 个 `@tool` 是 Python 真算；system prompt 显式禁止模型心算，哪怕 `7+3` 也要走工具。
- **消息轨迹可审计**：`create_agent` 跑完后逐条打印消息，`[tool]` 消息里的 tool_calls 证明 AI 没有直接给结果——这正是主线案例要传达的"推理/调度与计算分离"。
- 对比 OpenAI Agents SDK（cases/case22_ai_calculator）：主线 `@function_tool` + `Runner`，这里 `@tool` + 图 tools 节点；工具契约（名称/描述/参数）完全同构。

## 怎么运行
    uv run python langgraph-cases/case22_ai_calculator/main.py

## 预期输出
工具调用轨迹 `add(7,3)` → `multiply(12,10)` → `divide(45,9)` → `subtract(120,5)`，最终回答 115。
