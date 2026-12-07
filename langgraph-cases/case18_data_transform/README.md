# LangGraph 案例：批量数据转换管道

## 学什么
- **结构化输出**：`create_agent(..., response_format=TicketInfo)` 把工单文本直接转成受 Enum/Field/validator 约束的 Pydantic 对象。
- **校验与分流是图节点**：`extract` 节点提取 → `validate` 节点按业务规则判定 → 条件边把 ok/failed 分流；坏数据进 `failed.json` 隔离区，不拖垮整批。
- 对比主线 cases/case18_data_transform：主线逐条 `Runner.run_sync` + try/except；这里把失败处理变成图的拓扑，更容易观察与扩展（比如失败节点自动重试或转人工）。

## 怎么运行
    uv run python langgraph-cases/case18_data_transform/main.py

## 预期输出
2 条成功记录，1 条无关工单进隔离区；汇总 `总数 3，成功 2，失败 1`。
