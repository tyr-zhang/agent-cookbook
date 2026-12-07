# LangChain 案例：重试与降级策略

## 学什么
- **自动重试**：`model.with_retry(stop_after_attempt=3, wait_exponential_jitter=True)` 让单次调用失败（超时/5xx）后自动重试，指数退避避免把抖动的网关打得更崩。
- **手动降级**：主模型名故意写错模拟不可用，`RunnableLambda` 里 try/except 捕获异常后换备用模型再问一次——"宁可降级也不整个挂掉"。
- **都是 Runnable 积木**：重试是模型 Runnable 的装饰器，降级是一个包装 Runnable，和 LCEL 的其他组件无缝组合。
- **对比 OpenAI Agents SDK**（cases/case14_retry_fallback）：主线在 `ModelSettings` 里配 `ModelRetrySettings(max_retries=...)`；这里落在 Runnable 层，粒度更细（可以对链里某一个模型单独配）。

## 怎么运行
    uv run python langchain-cases/case14_retry_fallback/main.py

## 预期输出
第一段展示自动重试后的回答与耗时；第二段必然走到降级分支，打印 `[主模型失败 ...] 降级到备用模型` 后给出备用模型的回答。

## 下一步
case15_evaluation 会把"怎么验证 Agent 没退化"系统化——纯逻辑单测 + LLM 行为测试分层。
