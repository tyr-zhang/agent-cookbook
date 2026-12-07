# LangGraph 案例：动态指令（Instructions）

## 学什么
- **动态指令是图里的一个节点**：`make_instructions` 读 State 里的 `role`，生成 system 消息放进 `messages`，下一个 `model` 节点拿到的就是按上下文定制的提示。
- 对比 OpenAI Agents SDK（cases/case1_instructions）：主线把 instructions 写成回调交给 SDK 自动执行；这里把同一件事显式建模成节点——粒度更细，可以任意插入条件、分支、多次改写。
- 这是理解 LangGraph 心智模型的好起点：**流程里的每一步都是节点，数据都在 State 里流动**。

## 怎么运行
    uv run python langgraph-cases/case1_instructions/main.py

## 预期输出
同一问题在"工程师"和"小白用户"两种身份下得到风格截然不同的回答。

## 下一步
case4_context_memory 会引入 `add_messages` reducer 与 `thread_id`，看 LangGraph 怎么把"状态"变成跨轮记忆。
