# LangGraph 案例：产品化界面（CLI 与 Web）

## 学什么
- `agent.py` 的 `reply(session_id, user_input)` 是唯一入口——`thread_id = session_id`，LangGraph 自动按会话隔离并累积历史。
- CLI / Web 复用同一份 Agent；Web 用标准库 `http.server`（端口 8766，避免与 LC 版 8765 冲突）。
- 持久化存储可插拔：本例用 `MemorySaver`（进程内），换成 case13 的持久化 saver 即可跨进程保留。

## 怎么运行
```bash
uv run python langgraph-cases/case16_interfaces/cli.py
uv run python langgraph-cases/case16_interfaces/web.py   # http://127.0.0.1:8766
```

## 预期输出
连续两轮对话能记住历史；不同 `session_id` 之间互不干扰。
