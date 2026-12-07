# LangGraph 案例：Agent Skills —— 领域知识按需加载

## 学什么
- **索引 + 按需加载**：system prompt 只放"遇政策问题先 list_skills"的路由规则，模型按需 `read_skill` 加载 SOP，省 token、改政策不动代码。
- **技能文件共享**：直接读主线 `cases/case19_agent_skills/skills/`，两框架案例共用一份领域知识。
- **create_agent 原生工具循环**：`@tool` 定义的 list_skills/read_skill 传给 `create_agent`，图的 tools 节点负责执行并回填。
- 对比 OpenAI Agents SDK（cases/case19_agent_skills）：机制完全相同，只是工具定义换成 `@tool`、调度换成 LangGraph 图。

## 怎么运行
    uv run python langgraph-cases/case19_agent_skills/main.py

## 预期输出
首轮闲聊不加载技能；后三轮打印 `[工具调用] [...]`，客服按技能文档回答。
