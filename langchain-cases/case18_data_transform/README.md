# LangChain 案例：批量数据转换管道

## 学什么
- **严格 schema**：Pydantic 的 `Enum` 限定枚举值、`Field(ge=1, le=5)` 限定范围、`field_validator` 自定义校验——`with_structured_output(TicketInfo)` 让模型的输出直接被这些约束住。
- **批量并发**：`chain.batch([...])` 一次处理一堆记录，比逐条 invoke 高效；返回顺序与输入一致。
- **失败隔离**：坏数据（这里的"今天天气真不错"）进 `failed.json`，不拖垮整批；最后输出成功/失败汇总。
- 对比 OpenAI Agents SDK（cases/case18_data_transform）：主线用 `output_type` + 逐条 `Runner.run_sync` + try/except 隔离；这里用 `with_structured_output` + `.batch()`，LCEL 原生支持批量。

## 怎么运行
    uv run python langchain-cases/case18_data_transform/main.py

## 预期输出
打印 2 条成功记录（bug / howto），第 3 条无关工单被归入隔离区，汇总 `总数 3，成功 2，失败 1`，并生成 `failed.json`。
