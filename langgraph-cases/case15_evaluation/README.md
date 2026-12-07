# LangGraph 案例：评估与测试

## 学什么
与主线 cases/case15_evaluation 同构的两层测试：

| 层 | 文件 | 内容 |
| --- | --- | --- |
| 纯逻辑 | `test_core_logic.py` | `calc_shipping_fee` 纯函数，秒级，每次改代码都跑 |
| Agent 行为 | `test_agent_behavior.py` | 真调模型，断言数字、`structured_response` schema、护栏该不该拦 |

**LangGraph 特有的断言**：`create_agent(..., response_format=OrderSummary)` 的结构化输出在 `result["structured_response"]`，直接断言类型与字段值——比断言文案稳定得多。护栏图的拦截走 `blocked` 分支，测试断言"固定拒答出现"和"正常问题没被误拦"。

## 怎么运行
```bash
uv run pytest langgraph-cases/case15_evaluation/test_core_logic.py -v
uv run pytest langgraph-cases/case15_evaluation/test_agent_behavior.py -v   # 需网关
```

## 预期输出
9 个测试通过（4 纯逻辑 + 5 Agent 行为）。
