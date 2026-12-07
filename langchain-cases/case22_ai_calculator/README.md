# LangChain 案例：AI 计算器

## 学什么
- **工具 = 确定性外部能力**：4 个 `@tool`（add/subtract/multiply/divide）是 Python 真算，100% 准确；模型只负责把表达式拆解成调用序列。
- **严禁心算**：system prompt 显式禁止模型自己算——哪怕 `7 + 3` 这种它肯定能蒙对的运算也必须走工具。这就是 Agent 开发的核心纪律：把"推理/调度"和"计算"分开。
- **手动工具循环**：复用 case1_tools_basic 的 `bind_tools` + `ToolMessage` 回填模式，每步打印 `[步骤N]`，直接看到"AI 没有直接算"。
- 对比 OpenAI Agents SDK（cases/case22_ai_calculator）：主线用 `@function_tool` + `Runner` 自动调度；这里手动循环，工具轨迹打印得更细。

## 怎么运行
    uv run python langchain-cases/case22_ai_calculator/main.py

## 预期输出
`12 * (7 + 3) - 45 / 9` 被拆成 `add(7,3)=10` → `multiply(12,10)=120` → `divide(45,9)=5` → `subtract(120,5)=115`，最终回答 115。
