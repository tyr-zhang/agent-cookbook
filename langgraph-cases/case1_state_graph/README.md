# LangGraph 案例：状态图（StateGraph）

## 学什么
- **State**：一个 `TypedDict`。每个节点函数接收完整 state、返回"增量"，LangGraph 自动合并——这是它和"一条消息链"最本质的区别。
- **Node**：普通函数，签名是 `(state) -> dict`。本例有 4 个节点：classify + 3 个应答节点。
- **条件边**：`add_conditional_edges("classify", route)`。路由函数根据 state 返回下一个节点名，
  实现了 ReAct 之外的另一种控制流（显式分支，而不是靠模型自己循环）。
- 这个"分类 -> 分支处理"模式对应 OpenAI Agents SDK 里的 handoff / 多专家路由，但 LangGraph 把路由写成图，看得见、可测试。

## 怎么运行
```bash
uv run python langgraph-cases/case1_state_graph/main.py
```

## 预期输出
3 个问题分别路由到 technical / smalltalk / other 并给出不同风格的回答。（装了 grandalf 会先打印 ASCII 图结构，没装跳过不影响运行。）

## 延伸
- 给 State 加 `reducer`（如 `operator.add`）可以自定义合并策略。
- `MemorySaver` checkpointer 可以把 state 持久化，实现跨轮记忆。