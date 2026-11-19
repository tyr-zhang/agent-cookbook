# LangGraph 案例：流式输出

## 学什么
- `astream_events(version=2)`：LangChain/LangGraph 统一的异步流式接口，图里**每个节点、每次模型调用**都产生事件。
- `on_chat_model_stream`：token 级事件，`chunk.content` 就是增量文本——拿它就能做打字机效果。
- `on_tool_start / on_tool_end`：工具调用事件，可以在 UI 上实时显示"正在查询天气…"。
- 同一个接口，模型链和图都通用——这是 Runnable 抽象红利的又一体现。
- 对比 OpenAI Agents SDK 的 `Runner.run_streamed`：能力对应，LangGraph 事件粒度更细（带节点名和 tag）。

## 怎么运行
```bash
uv run python langgraph-cases/case4_streaming/main.py
```

## 预期输出
先逐 token 流式打印上海天气回答；再打印北京问题的 tool_start/tool_end 事件。

## 下一步
case5 是 LangGraph 的招牌能力：human-in-the-loop，工具执行前暂停等人审批。
