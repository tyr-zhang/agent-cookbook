# LangGraph 案例：安全护栏（Guardrails）

## 学什么
- **护栏是图里的节点**：`guardrail` 节点先跑结构化分类（`with_structured_output(TopicCheck)`），把结论写进 State 的 `blocked`/`reason` 字段。
- **拦截是拓扑的一部分**：`add_conditional_edges` 根据 `blocked` 决定走 `agent` 还是 `blocked_node`——离题时主 Agent 根本不执行。比主线 Tripwire 异常更直观，也更容易加多级护栏。
- 对比 OpenAI Agents SDK（cases/case7_guardrails）：主线 `@input_guardrail` 是装饰器 + 异常机制；这里把同一逻辑显式画进图里，可观察、可分支、可扩展。

## 怎么运行
    uv run python langgraph-cases/case7_guardrails/main.py

## 预期输出
退款问题正常回答；写诗问题触发 `[护栏] is_off_topic=True`，走拦截分支得到固定拒答。

## 下一步
case8_tracing 会给这张图接上回调，看清每个节点的开始/结束。
