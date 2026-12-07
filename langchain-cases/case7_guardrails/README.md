# LangChain 案例：安全护栏（Guardrails）

## 学什么
- **语义护栏**：用轻量分类链（`with_structured_output(TopicCheck)`）判断用户是否离题，比关键词匹配更能识别语义上的偏离。
- **短路拦截**：护栏放在链的最前面（`RunnableLambda(guard_input) | ...`），抛异常就让主链根本不执行——等价于主线的 tripwire 触发后 Agent 不运行。
- **对比 OpenAI Agents SDK**（cases/case7_guardrails）：主线有 `@input_guardrail` / `GuardrailFunctionOutput` / `InputGuardrailTripwireTriggered` 一整套原语；LCEL 里就是一个前置 Runnable + 普通异常。少一层框架魔法，多一分"自己掌控"的透明。

## 怎么运行
    uv run python langchain-cases/case7_guardrails/main.py

## 预期输出
第一问（退款）正常回答；第二问（写诗）打印 `[护栏] is_off_topic=True` 后被拦截，主链不执行。

## 下一步
case8_tracing 会给这条链加上可观测性，看清每个 Runnable 节点的开始/结束与耗时。
