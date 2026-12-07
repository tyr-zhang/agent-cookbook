# LangChain 案例：产品化界面（CLI 与 Web）

## 学什么
- **界面只是壳子**：`agent.py` 暴露唯一入口 `reply(session_id, user_input)`，`cli.py` 和 `web.py` 复用同一份逻辑——换个前端不用动 Agent。
- **同步调用的优势**：`ChatOpenAI.invoke` 是同步的，不需要主线 case16 那套"长期 event loop + run_coroutine_threadsafe"的复杂机制（那是 OpenAI 异步客户端连接池绑定 loop 带来的约束）。
- 对话历史按 `session_id` 存在进程内 dict；跨进程持久化见 langgraph-cases/case13_session_persistence。

## 文件
| 文件 | 作用 |
| --- | --- |
| `agent.py` | 共享业务入口 `reply()` + 工具 + 历史 |
| `cli.py` | 终端 REPL |
| `web.py` | 标准库 `http.server` 聊天页（POST `/api/chat`） |

## 怎么运行
```bash
# 终端版
uv run python langchain-cases/case16_interfaces/cli.py

# 网页版
uv run python langchain-cases/case16_interfaces/web.py
# 浏览器打开 http://127.0.0.1:8765
```

## 预期输出
CLI 里连续问两轮（第二轮问"我叫什么"类问题）能感觉到历史生效；网页版同样，刷新页面历史仍在（同进程内）。
