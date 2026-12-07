# LangGraph 案例：上下文与记忆（Context vs Memory）

## 学什么
- **State 里的两类字段**：`order_info`（无 reducer，每轮覆盖）vs `messages: Annotated[list, add_messages]`（有 reducer，自动追加）——一眼看清"业务数据"和"对话历史"的不同命运。
- **system 提示不进历史**：`call_model` 每轮由 `order_info` 重新拼 system 消息，但不写回 `messages`——避免把每轮变化的数据变成永久历史。
- **`thread_id` 隔离会话**：同一个 graph 用不同 thread_id 跑就是不同用户，历史互不干扰（这里复用 case2_memory 的 checkpointer 模式）。
- 对比 OpenAI Agents SDK（cases/case4_context_memory）：主线用 `RunContextWrapper` 注入 context、`to_input_list()` 拼历史；LangGraph 把两者都放进 State，由 reducer 决定累加还是覆盖。

## 怎么运行
    uv run python langgraph-cases/case4_context_memory/main.py

## 预期输出
三轮问答，每轮后打印 `[messages 累积 N 条；order_info 每轮覆盖、不进历史]`。
