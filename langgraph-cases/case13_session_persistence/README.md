# LangGraph 案例：会话持久化（Session Persistence）

## 学什么
- **记忆 = checkpointer + thread_id**：同一份 graph，不同 `thread_id` 就是互不干扰的会话；checkpointer 决定"记忆存在哪"。
- **存储后端可替换**：主线 cases/case13_session_persistence 用 `SQLiteSession`；本案例用 stdlib `pickle` 把 `MemorySaver` 的内部存储落盘到 `conversations.pkl`——不引入 `langgraph-checkpoint-sqlite` 也能演示跨进程续聊。
- **跨进程验证**：连跑两次脚本，第二次问"我叫什么名字？"，Agent 应能回忆起第一次说的名字。
- 对比 OpenAI Agents SDK：主线在 `Runner.run(..., session=SQLiteSession(...))` 里自动读写；这里手动 `load_saver()` / `save_saver()`，看清"会话持久化"其实就是状态的存与取。

## 怎么运行
```bash
uv run python langgraph-cases/case13_session_persistence/main.py "你好，我叫小明"
uv run python langgraph-cases/case13_session_persistence/main.py "我叫什么名字？"
```

## 预期输出
第二轮的回答里能说出"小明"——证明对话历史跨进程保留。换一个 `thread_id`（改 main.py 里的 config）则是全新会话。

## 延伸
生产环境推荐 `langgraph-checkpoint-sqlite` 或 PostgreSQL checkpointer，支持并发、查询与过期策略；pickle 仅用于教学演示。
