# LangGraph 案例：重试与降级策略

## 学什么
- **重试在节点内**：模型节点用 `with_retry(stop_after_attempt=3, wait_exponential_jitter=True)` 自动重试超时/5xx，指数退避避免把网关打得更崩。
- **降级在图上**：主模型节点失败时在 State 里标记 `failed=True`，条件边把流程转到 `backup_model` 节点——降级成为图拓扑的一部分，可视化、可插日志。
- 对比 OpenAI Agents SDK（cases/case14_retry_fallback）：主线在 `ModelSettings` 配 `ModelRetrySettings`，降级靠调用方 try/except；这里重试落在 Runnable、降级落在边，两个机制各自归位。

## 怎么运行
    uv run python langgraph-cases/case14_retry_fallback/main.py

## 预期输出
第一段展示自动重试后的回答与耗时；第二段必然打印 `[主模型失败 ...] 走降级分支`，由备用模型给出带 `[备用模型]` 前缀的回答。
