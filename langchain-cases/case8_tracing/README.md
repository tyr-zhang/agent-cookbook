# LangChain 案例：可观测性（Tracing）

## 学什么
- **回调即观察器**：自定义 `BaseCallbackHandler` 实现 `on_chain_start/on_chain_end/on_llm_start/on_llm_end`，通过 `config={"callbacks": [handler]}` 注册到本次调用——链的每个节点生命周期都会通知它。
- **数据留在自己手里**：回调里可以把事件写到文件、发 Kafka、推 Prometheus；不需要把数据上报给第三方（对照主线 case0/case8 里网关 key 无法上报官方 tracing 的痛点）。
- 链里有工具调用时，`on_tool_start/on_tool_end` 同样会触发，所以这套机制能覆盖完整 Agent 轨迹。
- **对比 OpenAI Agents SDK**（cases/case8_tracing）：主线用 `TracingProcessor` + `set_trace_processors` 全局替换处理器；LCEL 用 `config` 按调用注入——粒度更细（可以按请求开关），但需要自己传递到每次 invoke。

## 怎么运行
    uv run python langchain-cases/case8_tracing/main.py

## 预期输出
按时间顺序打印 `[chain start]` → `[llm start]` → `[llm end]` → `[chain end]`，最后是模型回答与耗时。

## 下一步
case11_mcp_tools 会把外部 MCP 服务器的工具接进链里，继续扩展 Agent 的能力边界。
