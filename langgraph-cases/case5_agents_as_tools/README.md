# LangGraph 案例：子 Agent 作为工具（Agents as Tools）

## 学什么
- **图即 Runnable**：`doc_expert` 是一个编译好的 ReAct Agent（`CompiledStateGraph`），它本身实现了 Runnable 接口；`StructuredTool.from_function` 包一层 `invoke` 就成了主 Agent 可调用的工具。
- **封装边界**：主 Agent 只看得到工具名和描述，子专家的 prompt、消息循环全在内部——与主线的 `agent.as_tool()` 是同一个设计模式。
- 对比 OpenAI Agents SDK（cases/case5_agents_as_tools）：主线 `agent.as_tool(tool_name, tool_description)` 一行；这里手动包装，但多一个优势——子图可以自带 checkpointer、interrupt 等图级能力。

## 怎么运行
    uv run python langgraph-cases/case5_agents_as_tools/main.py

## 预期输出
消息轨迹里出现主 Agent 的 `tool_calls=[ask_doc_expert]`，随后是工具结果和最终回答。
