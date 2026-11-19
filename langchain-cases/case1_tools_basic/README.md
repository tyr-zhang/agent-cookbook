# LangChain 案例：工具（基础）

## 学什么
- `@tool` 把普通 Python 函数变成 LangChain 工具：自动读取签名 + docstring 生成 JSON Schema（和 Agents SDK 的 `@function_tool` 类似）。
- `model.bind_tools([...])`：把工具 schema 绑到模型上，模型决定"调不调、调哪个"。
- **手动工具循环**（LangChain 和 Agents SDK 最大的不同）：
  1. 模型返回 `tool_calls`
  2. 自己执行工具：`get_weather.invoke(tc["args"])`
  3. 把结果包成 `ToolMessage`（必须带 `tool_call_id`）拼回消息列表
  4. 再喂给模型拿最终回答
- Agents SDK 的 `Runner` 把这个循环自动化了；LangChain（不带 LangGraph）让你亲手做一遍，正好理解 Runner 在干什么。

## 怎么运行
```bash
uv run python langchain-cases/case1_tools_basic/main.py
```

## 预期输出
先打印模型给出的 `tool_calls`（含 get_weather 与参数），再打印基于"晴，18°C"组织的最终回答。

## 下一步
LangGraph 案例会用 `create_react_agent` 把这个手工循环自动化成图。
