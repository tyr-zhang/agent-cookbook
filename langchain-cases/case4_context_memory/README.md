# LangChain 案例：上下文与记忆（Context vs Memory）

## 学什么
- **context（业务数据）**：订单信息这类随请求查出来的数据，用 `{order_info}` 注入 system prompt，**不进对话历史**。
- **memory（对话历史）**：`history` 是显式的 `messages` 列表，每轮把 Human/AI 消息追加进去，用 `("placeholder", "{history}")` 插入模板。
- 第三轮"那大概几天能到？"里的"那"指代上一轮的快递——模型必须看到历史才能理解；而订单信息始终由 context 提供，不需要重复塞进历史。
- 对比 OpenAI Agents SDK（cases/case4_context_memory）：主线用 `RunContextWrapper` + `Runner.run(..., context=...)` 和 `result.to_input_list()`；LCEL 这边一切都摊在 dict 上，更直观但也更啰嗦。

## 怎么运行
    uv run python langchain-cases/case4_context_memory/main.py

## 预期输出
三轮问答，每轮后打印 `[history 现有 N 条消息；order_info 不进历史]`，清楚展示两类数据的不同命运。

## 下一步
case5_agents_as_tools 会把一个完整的子 Agent 包装成工具，让主 Agent 调用——继续拆解"组合"这件事。
