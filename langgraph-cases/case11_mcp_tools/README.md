# LangGraph 案例：MCP 工具接入

## 学什么
- **LangGraph 不绑定 MCP**：MCP 工具经手写适配（`session.list_tools()` + `create_model` + `StructuredTool`）后就是普通 Tool，直接传给 `create_agent`——与 LC case11 的适配层完全共用思路。
- **跨语言标准**：服务器 `mcp_server.py` 用 stdio 提供 `search_faq`/`get_server_time`，Agent 侧不关心它用什么语言实现。
- **异步桥接**：mcp 客户端异步、LangChain 工具同步，用 `run_coroutine_threadsafe` 桥到后台事件循环。惯用法可换 `langchain-mcp-adapters`（本案例不加依赖）。
- 对比 OpenAI Agents SDK（cases/case11_mcp_tools）：主线 SDK 内置 `MCPServerStdio` 自动管理生命周期；这里手写适配看清了底层协议。

## 怎么运行
    uv run python langgraph-cases/case11_mcp_tools/main.py

## 预期输出
打印 `MCP 工具: ['search_faq', 'get_server_time']`，两问各自触发 MCP 工具并给出回答。
