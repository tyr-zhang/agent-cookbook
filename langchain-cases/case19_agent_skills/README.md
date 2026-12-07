# LangChain 案例：Agent Skills —— 领域知识按需加载

## 学什么
- **技能索引 vs 完整知识**：system prompt 只放"遇到政策问题先 list_skills"的路由规则，不放具体 SOP；模型按需 `read_skill` 加载完整内容。省 token、减少注意力稀释、改政策不用动代码。
- **SKILL.md frontmatter**：`_parse_skill` 用 stdlib `re` 解析 `name`/`description`，无需 yaml 依赖。
- **技能文件复用主线**：直接读 `cases/case19_agent_skills/skills/`，两框架案例共享同一份领域知识。
- 对比 OpenAI Agents SDK（cases/case19_agent_skills）：主线 `@function_tool` + Agent；这里 `@tool` + `bind_tools` 手动循环——Skills 机制与框架无关，核心是"索引 + 按需加载"这个设计模式。

## 怎么运行
    uv run python langchain-cases/case19_agent_skills/main.py

## 预期输出
第一轮闲聊不加载技能；后三轮分别打印 `[工具] list_skills` 与 `[工具] read_skill(...)` 轨迹，客服按技能文档回答。
