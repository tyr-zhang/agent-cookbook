# LangChain 案例：评估与测试

## 学什么
两层回归测试，与主线 cases/case15_evaluation 同构：

| 层 | 文件 | 内容 | 运行频率 |
| --- | --- | --- | --- |
| 纯逻辑 | `test_core_logic.py` | `calc_shipping_fee` 等纯函数，不碰模型 | 每次改代码 |
| Agent 行为 | `test_agent_behavior.py` | 真调模型，断言工具有没有被调用、输出 schema、护栏该不该拦 | 改完 prompt/工具后手动 |

**断言行为而非文字**：断言数字"8"、断言 `isinstance(summary, OrderSummary)`、断言"正常问题没被误拦"——模型每次措辞都不同，断言文案会让测试极不稳定。

对照 OpenAI Agents SDK：主线用 `output_type` + `@input_guardrail` + `GuardrailFunctionOutput`；这里用 `with_structured_output` + 前置校验 Runnable + 自定义异常。

## 怎么运行
```bash
# 只跑快的（纯逻辑层）
uv run pytest langchain-cases/case15_evaluation/test_core_logic.py -v

# 跑慢的（Agent 行为层，需要模型网关）
uv run pytest langchain-cases/case15_evaluation/test_agent_behavior.py -v

# 全部一起跑
uv run pytest langchain-cases/case15_evaluation/ -v
```

## 预期输出
9 个测试全部通过（4 个纯逻辑 + 5 个 Agent 行为）。

## 关键坑
`core.py` 被 import 时就会创建模型对象，所以 `load_env()` 必须在 `core.py` **内部**调用——
不能依赖"调用方记得先加载 .env"这种脆弱的顺序假设。
