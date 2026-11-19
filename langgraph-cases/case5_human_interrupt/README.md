# LangGraph 案例：人机审批（human-in-the-loop）

## 学什么
- `interrupt()`：在图里"打一个断点"——执行到这里冻结，把中断信息抛给调用方（前端/CLI 弹审批框）。
- `Command(resume=...)`：人工决策后从断点**原地继续**，之前的执行不会重跑（长任务中断不白费）。
- **必须配 checkpointer**：暂停 = 状态落盘 + 进程退出也不丢；恢复 = 从 checkpoint 加载。
- `__interrupt__`：invoke 返回值里的中断信息，包含你在 interrupt() 里传的任何上下文。
- 对比 OpenAI Agents SDK 需要自己把工具实现成"等待确认"的状态机，LangGraph 把暂停/恢复做成了原语。
- 真实生产：approve 接口来自 Web 前端/IM，决策可能发生在几分钟后甚至另一个进程——thread_id + 持久化 checkpointer（SqliteSaver/Postgres）即可实现。

## 怎么运行
```bash
uv run python langgraph-cases/case5_human_interrupt/main.py
```

## 预期输出
先打印暂停点信息（退款摘要 + 提示），然后模拟批准后打印"退款已批准并执行"。

## 全部案例到此结束
跑完 0-5 你已经覆盖 LangGraph 核心：ReAct 循环 → 状态图 → 记忆 → 多 Agent → 流式 → 人机审批。
