# LangChain 案例：LCEL 链式组合

## 学什么
- **LCEL（| 语法）**：`prompt | model | parser` 把多个 Runnable 串成流水线，这是 LangChain 最独特的语法。
- `ChatPromptTemplate`：声明式的消息模板，变量填充 + 角色管理。
- `StrOutputParser`：从 `AIMessage` 剥出字符串。
- 链本身就是 Runnable：自动获得 `invoke / batch / stream` 三个接口，`batch` 直接并发调用（对比手写循环）。

## 怎么运行
```bash
uv run python langchain-cases/case2_lcel_chain/main.py
```

## 预期输出
先输出一个公司名，然后 batch 并发输出 3 个不同风格的名字。

## 下一步
case3 讲结构化输出：不靠解析文本，直接让模型吐 Pydantic 对象。
