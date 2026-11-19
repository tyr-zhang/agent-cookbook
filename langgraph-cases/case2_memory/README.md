# LangGraph 案例：记忆（checkpointer）

## 学什么
- **checkpointer**：图每走一步自动持久化状态。`MemorySaver` 存内存，生产换 `SqliteSaver` 即可跨进程。
- **thread_id**：会话隔离的 key——同一个 thread 共享完整消息历史，不同 thread 互不可见。
- 这正是"消息即状态"心智模型的回报：记忆不用额外做，把状态存下来就自然有了多轮记忆。
- 对比 OpenAI Agents SDK 的 `SQLiteSession`：机制几乎同构（session_id ↔ thread_id）。
- `get_state_history`：可以回放、甚至从任意历史点"时间旅行"重跑。

## 怎么运行
```bash
uv run python langgraph-cases/case2_memory/main.py
```

## 预期输出
第2轮答出"小明 / 蓝色"；换 thread_id 后不知道名字；最后打印 checkpoint 数量。

## 下一步
case3 讲多 Agent 协作：supervisor 模式把任务分给专家 Agent。
