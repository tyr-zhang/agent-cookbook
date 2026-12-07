# LangChain 案例：推理范式（Plan-and-Execute / Reflexion）

## 学什么
对比三种推理范式在 LCEL 里的表达（ReAct 已由 case1_tools_basic 覆盖，这里聚焦后两种）：

| 范式 | 文件 | 做法 |
| --- | --- | --- |
| Plan-and-Execute | `plan_execute.py` | Planner 用 `with_structured_output(Plan)` 出结构化计划 → Executor 逐步调工具 → Summarizer 汇总；计划显式可审计 |
| Reflexion | `reflexion.py` | Generator 出草稿 → Critic 用 `with_structured_output(Review)` 评审 → 按 feedback 重写，循环直到通过 |

`shared.py` 提供同一组工具与任务，保证对比公平。

**对比 OpenAI Agents SDK**（cases/case20_reasoning_paradigms）：主线用 `output_type=Plan/Review` + `Runner.run_sync`；
这里用 `with_structured_output` + LCEL 链 + 显式 Python for/while 循环——
差别在于：LCEL 本身无环，所以"循环"必须写在链外的 Python 代码里，这正是 LangChain 与 LangGraph 的分野。

## 怎么运行
```bash
uv run python langchain-cases/case20_reasoning_paradigms/plan_execute.py
uv run python langchain-cases/case20_reasoning_paradigms/reflexion.py
```

## 预期输出
前者打印 Planner 的 3-6 步计划、逐步执行轨迹、最终规划；后者打印每轮"生成 → 评审"轨迹，评审通过后输出最终方案。
