# LangChain 案例：动态指令（Instructions）

## 学什么
- `RunnableLambda` 把运行时的业务上下文（这里是用户身份 `role`）转换成 system 指令——提示不再是写死的字符串，而是**数据**。
- `ChatPromptTemplate` 用 `{instructions}` 占位符接收动态生成的指令，拼出最终给模型的消息列表。
- 对比 OpenAI Agents SDK（cases/case1_instructions）：主线用 `instructions=(wrapper, agent) -> str` 回调，SDK 在调用前自动执行；LCEL 里这一步是一个显式的 Runnable 节点——更啰嗦，但每一步都在管道里看得见。

## 怎么运行
    uv run python langchain-cases/case1_instructions/main.py

## 预期输出
同一个问题"什么是 API 网关"，工程师身份下得到简洁专业的要点回答，小白身份下得到通俗类比解释。

## 下一步
case4_context_memory 会把"业务上下文"和"对话历史"分开处理，这是 Agent 里另一组容易混淆的概念。
