# LangChain 案例

用 LangChain 实现智能体的渐进式教程。与仓库根目录的 OpenAI Agents SDK 案例平行，可对照学习。

## LangChain 是什么

一个把'模型调用'变成'可组合积木'的框架：所有组件（prompt、model、parser、tool、retriever）都实现同一个 `Runnable` 接口，用 `|` 串起来、用 `batch` 并发、用 `stream` 流式。

**它的独特价值**：链式组合（LCEL）与检索生态（RAG）。它本身没有'循环'和'记忆'——想画带环的执行图，就是 LangGraph 的事了。

## 学习路径

目录名里的编号与 `cases/caseN_*` 主线主题对齐；`case1_tools_basic`、`case2_lcel_chain` 等是早期的本地编号，保留不动。

### 基础积木（建议先跑）

| 案例 | 学什么 | 对照主线 |
| --- | --- | --- |
| case0_skeleton | 裸模型调用：ChatOpenAI + Message 抽象 | case0_openai_basics |
| case1_tools_basic | 工具调用 + **手动**执行 tool_calls 循环 | case2_tools_basic |
| case2_lcel_chain | LCEL 管道：prompt → model → parser + batch 并发 | —（LangChain 独有） |
| case3_structured_output | 让模型直接输出 Pydantic 对象 | case3_tools_advanced |
| case4_runnable_branch | RunnableBranch/Passthrough/Lambda 条件路由 | —（LangChain 独有） |
| case5_rag_basic | RAG：文档分块、关键词检索、注入上下文 | —（LangChain 独有） |

### 进阶主题（与主线逐项对齐）

| 案例 | 学什么 | 对照主线 |
| --- | --- | --- |
| case1_instructions | RunnableLambda 依上下文动态生成 system 指令 | case1_instructions |
| case4_context_memory | 业务 context vs 对话历史（两者生命周期不同） | case4_context_memory |
| case5_agents_as_tools | StructuredTool 包装子链，主 Agent 按需调用 | case5_agents_as_tools |
| case7_guardrails | 前置分类链 + 自定义 Tripwire 异常拦截 | case7_guardrails |
| case8_tracing | 自定义 BaseCallbackHandler 自建可观测性 | case8_tracing |
| case11_mcp_tools | mcp 客户端 + 手写 StructuredTool 适配（无新依赖） | case11_mcp_tools |
| case14_retry_fallback | with_retry 自动重试 + RunnableLambda 手动降级 | case14_retry_fallback |
| case15_evaluation | 纯逻辑单测 + `@pytest.mark.llm` 行为测试分层 | case15_evaluation |
| case16_interfaces | agent.py / cli.py / web.py —— 界面只是壳子 | case16_interfaces |
| case18_data_transform | with_structured_output + batch + 失败隔离 | case18_data_transform |
| case19_agent_skills | SKILL.md 按需加载（复用主线技能文件） | case19_agent_skills |
| case20_reasoning_paradigms | Plan-and-Execute / Reflexion（LCEL 里循环写在链外） | case20_reasoning_paradigms |
| case22_ai_calculator | 4 个运算工具 + 严禁心算，强制执行工具 | case22_ai_calculator |
| case6_sandbox_tool | 沙盒工具：路径限制 + 命令白名单 + 人工审批 | case17_coding_agent / case21_docker_sandbox |

> 主线 `case6_handoff`、`case13_session_persistence` 需要图的循环/暂停原语，LangChain 侧不单独建目录（handoff 概念见 case4_runnable_branch；持久化见 langgraph-cases/case13）。
> 主线 `case0_openai_basics`、`case17_coding_agent`、`case21_docker_sandbox` 与框架无关，已由 case0_skeleton / case6_sandbox_tool 覆盖。

## 运行方式

    uv run python langchain-cases/case0_skeleton/main.py

环境配置见仓库根目录的 .env.example（内部网关需设置 OPENAI_BASE_URL 与 DEFAULT_MODEL）。
