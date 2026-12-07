# LangChain 案例：子 Agent 作为工具（Agents as Tools）

## 学什么
- **专家链即工具**：`ask_doc_expert` 内部是一段完整的 `prompt | model | parser` 链，外面用 `StructuredTool.from_function` 套一层就变成工具。主 Agent 只看得到工具名和描述，子链的细节被完全封装。
- **多专家协作的最简形式**：想加第二个专家，再包一个工具即可；主 Agent 根据描述自己决定调哪个。
- 对比 OpenAI Agents SDK（cases/case5_agents_as_tools）：主线 `agent.as_tool(tool_name, tool_description)` 一行搞定；这里手动包装，好处是能看清 `as_tool` 背后就是"Runnable -> 工具 schema"的适配，没有任何魔法。

## 怎么运行
    uv run python langchain-cases/case5_agents_as_tools/main.py

## 预期输出
主 Agent 调用 `ask_doc_expert` 拿到技术专家意见，再组织语言回答；打印 `[工具] ask_doc_expert ...` 轨迹。

## 下一步
LangGraph 侧的 case5_agents_as_tools 会把**编译好的 subgraph** 当工具用——图本身就是 Runnable，适配更自然。
