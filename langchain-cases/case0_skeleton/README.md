# LangChain 案例：骨架

## 学什么
- `ChatOpenAI`：LangChain 调用聊天模型的统一入口，兼容所有 OpenAI 协议端点（含内部网关，`base_url`/`model` 从 `.env` 读取）。
- `HumanMessage`：LangChain 的消息抽象。对话就是一个 Message 列表（Human / AI / System / Tool …），后面所有案例都建立在它之上。
- 对比 OpenAI Agents SDK：这一层没有 Agent / Runner 概念，就是"裸模型调用"，最贴近底层排障。

## 怎么运行

```bash
uv run python langchain-cases/case0_skeleton/main.py
```

## 预期输出
模型用一句话自我介绍（中文）。

## 下一步
case1 会给模型加上工具（tool calling），并揭示 LangChain 手动执行工具的完整循环。
