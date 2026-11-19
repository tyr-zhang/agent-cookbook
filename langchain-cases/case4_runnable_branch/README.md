# LangChain 案例：Runnable 分支（Router）

## 学什么
- `RunnableBranch`：LCEL 的条件分支，`(条件函数, 分支链)` 列表 + 默认分支。
- `RunnablePassthrough`：把输入原样传下去（这里用来在并行 dict 里保留原始问题）。
- `RunnableLambda`：把任意普通函数变成 Runnable，从而接进 `|` 流水线。
- **并行 dict 输入**：`{"category": ..., "question": ...}` 一个 key 一条链，同时执行。
- 对比 LangGraph 的条件边：LCEL 分支适合"链内小路由"；一旦分支节点本身还要多步循环、跨轮记忆，就该升级成 LangGraph 的图。

## 怎么运行
```bash
uv run python langchain-cases/case4_runnable_branch/main.py
```

## 预期输出
3 个问题分别路由到 math（比大小） / code（读文件方案） / chat（闲聊回应）。

## 下一步
LangGraph 案例讲 LCEL 做不了的事：循环、跨轮记忆、人机审批。
