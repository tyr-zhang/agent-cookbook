# LangGraph 案例：多 Agent 协作（supervisor）

## 学什么
- **supervisor 模式**：调度节点看全部消息决定 `next`，条件边把控制权交给专家，专家回填后**回到 supervisor**——循环由"回到起点"这条边天然产生。
- **reducer**：`Annotated[list, operator.add]` 声明状态合并策略——每个专家返回的消息自动 append，而不是覆盖。
- 对比 OpenAI Agents SDK 的 `agent.as_tool` / handoff：思路相同，但 LangGraph 把调度关系画成了显式的图，谁在什么条件下把球传给谁一目了然。
- supervisor 判断"做完了"返回 FINISH → END，避免死循环。

## 怎么运行
```bash
uv run python langgraph-cases/case3_multi_agent/main.py
```

## 预期输出
消息依次出现：human(任务) → supervisor 派 writing → 写作专家 → supervisor 派 math → 数学专家 → FINISH 结束。

## 下一步
case4 讲流式：图执行过程中实时把 token 吐出来。
