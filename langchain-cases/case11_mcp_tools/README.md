# LangChain 案例：MCP 工具接入

## 学什么
- **MCP 是跨语言标准**：服务器（这里是 `mcp_server.py`）用 `mcp` 包实现，提供 `search_faq` / `get_server_time` 两个工具；客户端通过 stdio 子进程通信，不关心工具内部是 Python 还是别的语言。
- **手写适配器的本质**：`adapt_mcp_tool()` 把 MCP 工具枚举出来（`session.list_tools()`），用 `pydantic.create_model` 按 `input_schema` 动态生成参数模型，再用 `StructuredTool.from_function` 包成 LangChain 工具。这就是 `langchain-mcp-adapters` 替你做的事——本案例刻意不加那个依赖，把原理摊开。
- **异步桥接**：mcp 客户端是异步的、LangChain 工具 invoke 是同步的，用 `run_coroutine_threadsafe` 把调用丢给后台事件循环。
- **对比 OpenAI Agents SDK**（cases/case11_mcp_tools）：主线 `MCPServerStdio` + `Agent(mcp_servers=[...])` 一行接入；这里手写桥接，能看清 SDK 藏起来的适配层。

## 怎么运行
    uv run python langchain-cases/case11_mcp_tools/main.py

## 预期输出
先打印 `MCP 服务器提供的工具: ['search_faq', 'get_server_time']`，随后两问各自触发 `[MCP 工具] ...` 调用轨迹并给出最终回答。

## 延伸
生产环境推荐直接用 `langchain-mcp-adapters`（一行 `MultiServerMCPClient` 完成适配），
以及通过网络接入远程 MCP（SSE / Streamable HTTP），对标主线的 `MCPServerSse`。
