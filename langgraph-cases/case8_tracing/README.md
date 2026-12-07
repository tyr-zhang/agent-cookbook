# LangGraph 案例：可观测性（Tracing）

## 学什么
- **两种观察入口**：`graph.invoke(..., config={"callbacks": [handler]})` 用自定义 `BaseCallbackHandler` 观察 chain/LLM 生命周期；`astream_events(version="v2")` 则把节点、工具的事件以流的形式吐出来，边跑边看。
- **数据自持**：回调里可以把事件写到文件、发 Kafka、推 Prometheus——不依赖 LangSmith 云端（对应主线网关 key 无法上报官方 tracing 的痛点）。
- 对比 OpenAI Agents SDK（cases/case8_tracing）：主线 `TracingProcessor` + `set_trace_processors` 是全局替换；LangGraph 的 callbacks 是按调用注入，粒度更细。

## 怎么运行
    uv run python langgraph-cases/case8_tracing/main.py

## 预期输出
第一段打印 callbacks 的 `[chain start]` → `[llm start]` → `[llm end]` → `[chain end]`；第二段打印 `astream_events` 的 `on_chain_start/on_chain_end` 事件流。
