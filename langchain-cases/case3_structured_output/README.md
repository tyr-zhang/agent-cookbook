# LangChain 案例：结构化输出

## 学什么
- `model.with_structured_output(PydanticClass)`：把 Pydantic 类变成输出约束，返回**直接是类实例**，不是文本。
- `Field(description=...)` 会进入 JSON Schema 帮模型理解字段语义——描述写得越清楚抽取越准。
- 对比 OpenAI Agents SDK 的 `output_type`：两者机制相同（都走 tool_calls / json mode），LangChain 的优势是可以把抽取器作为一个环节接进 LCEL 链（`prompt | extractor`）。

## 怎么运行
```bash
uv run python langchain-cases/case3_structured_output/main.py
```

## 预期输出
打印 `<class 'OrderInfo'>` 与 4 个抽取好的字段（3 / 空气净化器 / 上海 / True）。

## 下一步
case4 讲 Runnable 分支：根据条件把请求调度给不同的处理链。
