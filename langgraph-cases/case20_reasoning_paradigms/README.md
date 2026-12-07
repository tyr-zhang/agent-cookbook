# LangGraph 案例：推理范式（Plan-and-Execute / Reflexion）

## 学什么
ReAct 已由 case0_react_agent 覆盖，本案例聚焦另外两种范式在状态图里的表达：

| 范式 | 文件 | 做法 |
| --- | --- | --- |
| Plan-and-Execute | `plan_execute.py` | Planner 用 `response_format=Plan` 出计划 → Executor（ReAct Agent）逐步执行 → Summarizer 汇总 |
| Reflexion | `reflexion.py` | `StateGraph` 的 `generate → reflect` 循环边：Critic 用 `response_format=Review` 评审，不通过就按 feedback 重生成，直到通过或达最大轮次 |

**LangGraph 的优势在这里显现**：Reflexion 本质是"带环流程"，LCEL 是 DAG 无法表达，而状态图一条 `add_conditional_edges("reflect", route, {"generate": "generate"})` 就搞定——这正是两个框架的分野。

## 怎么运行
```bash
uv run python langgraph-cases/case20_reasoning_paradigms/plan_execute.py
uv run python langgraph-cases/case20_reasoning_paradigms/reflexion.py
```

## 预期输出
前者打印计划与逐步执行；后者打印每轮"生成 → 评审"，并在通过或 3 轮后输出最终方案。
