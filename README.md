# Agent Cookbook

一套基于 [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) 的 Agent 开发教程，通过循序渐进的案例帮助有编程基础、但没做过 Agent 开发的工程师掌握 Agent 开发的核心概念与工程实践。

## 环境准备

```bash
cp .env.example .env   # 填入 OPENAI_API_KEY，如走自定义网关还需填 OPENAI_BASE_URL / DEFAULT_MODEL
uv sync
```

每个案例都可以独立运行：

```bash
uv run python cases/<case_dir>/main.py
```

部分案例含测试，运行方式见各案例 README。

## 案例索引

| 编号 | 目录 | 主题 |
| --- | --- | --- |
| 0 | [case0_openai_basics](cases/case0_openai_basics) | 直连 OpenAI 基础接口：models / chat / 流式（SDK 之下的底层排障，建议最先跑） |
| 0 | [case0_skeleton](cases/case0_skeleton) | 最小可运行的 Agent + Runner 骨架 |
| 1 | [case1_instructions](cases/case1_instructions) | 动态 instructions（基于上下文生成系统提示） |
| 2 | [case2_tools_basic](cases/case2_tools_basic) | `@function_tool` 基础用法 |
| 3 | [case3_tools_advanced](cases/case3_tools_advanced) | 多工具协作 + 结构化输出（并记录了单 Agent 多职责的稳定性坑与拆分方案） |
| 4 | [case4_context_memory](cases/case4_context_memory) | context（业务数据） vs 对话历史的区分与使用 |
| 5 | [case5_agents_as_tools](cases/case5_agents_as_tools) | 用 `agent.as_tool` 把 Agent 组合成多专家协作 |
| 6 | [case6_handoff](cases/case6_handoff) | Agent 间的 handoff（移交控制权） |
| 7 | [case7_guardrails](cases/case7_guardrails) | 输入安全护栏（input guardrail） |
| 8 | [case8_tracing](cases/case8_tracing) | 自定义 TracingProcessor，接入可观测性 |
| 9 | [case9_project](cases/case9_project) | 综合小产品：订单客服工作台（整合前面所有能力） |
| 10 | [case10_streaming](cases/case10_streaming) | 流式输出（`Runner.run_streamed`） |
| 11 | [case11_mcp_tools](cases/case11_mcp_tools) | 通过 MCP（Model Context Protocol）接入外部工具 |
| 12 | [case12_human_approval](cases/case12_human_approval) | 人工审批流程（高风险工具调用的 human-in-the-loop） |
| 13 | [case13_session_persistence](cases/case13_session_persistence) | 会话持久化（`SQLiteSession`，跨进程保留对话历史） |
| 14 | [case14_retry_fallback](cases/case14_retry_fallback) | 重试与降级策略 |
| 15 | [case15_evaluation](cases/case15_evaluation) | 评估与测试（纯逻辑单测 + Agent 行为测试分层） |
| 16 | [case16_interfaces](cases/case16_interfaces) | 产品化界面：CLI 与 Web（复用同一个 Agent，界面只是壳子） |
| 17 | [case17_coding_agent](cases/case17_coding_agent) | 编程 Agent：Claude Code / Cursor 的最小复刻（沙盒内自主写码-运行-修复） |
| 18 | [case18_data_transform](cases/case18_data_transform) | 批量数据转换管道：杂乱工单 -> 严格 schema（部分成功/失败隔离/汇总报告） |
| 19 | [case19_agent_skills](cases/case19_agent_skills) | Agent Skills：领域知识写成 SKILL.md 按需加载（Claude Code Skill 机制复刻） |
| 20 | [case20_reasoning_paradigms](cases/case20_reasoning_paradigms) | 推理范式：ReAct / Plan-and-Execute / Reflexion 三种解法对比 |
| 21 | [case21_docker_sandbox](cases/case21_docker_sandbox) | Docker 容器级沙盒：文件/网络/资源系统级隔离（需本机装有 Docker） |
| 22 | [case22_ai_calculator](cases/case22_ai_calculator) | AI 计算器：4 个基础运算工具，严禁模型直接心算，强制走工具调用 |

## LangChain / LangGraph 对照案例

与上面 OpenAI Agents SDK 案例平行，用 LangChain / LangGraph 实现同样的核心概念，方便对照学习。
两套对照目录均已覆盖上面**所有与框架相关的主题**；纯框架无关的排障/Docker 沙盒只在主线条目里保留（表中注明）。

### LangChain 案例

| 案例 | 主题 | 对照主线 |
| --- | --- | --- |
| case0_skeleton | 裸模型调用：ChatOpenAI + Message 抽象 | case0_openai_basics |
| case1_tools_basic | 工具调用 + 手动执行 tool_calls 循环（揭示 Agents SDK 的 Runner 自动化了什么） | case2_tools_basic |
| case2_lcel_chain | LCEL 管道：prompt → model → parser，及 batch/stream 通用接口 | — |
| case3_structured_output | `with_structured_output`：让模型直接输出 Pydantic 对象 | case3_tools_advanced |
| case4_runnable_branch | RunnableBranch / RunnablePassthrough / RunnableLambda 条件路由 | — |
| case5_rag_basic | RAG：文档分块 -> 检索 -> 注入上下文生成（防幻觉） | — |
| case6_sandbox_tool | 沙盒工具：命令白名单 + 手动循环人工审批 | case17 / case21 |
| case1_instructions | RunnableLambda 依上下文动态生成 system 指令 | case1 |
| case4_context_memory | 业务 context vs 对话历史，两者生命周期不同 | case4 |
| case5_agents_as_tools | StructuredTool 包装子链，主 Agent 按需调用 | case5 |
| case7_guardrails | 前置分类链 + 自定义 Tripwire 异常拦截 | case7 |
| case8_tracing | 自定义 BaseCallbackHandler 自建可观测性 | case8 |
| case11_mcp_tools | mcp 客户端 + 手写 StructuredTool 适配（无新依赖） | case11 |
| case14_retry_fallback | with_retry 自动重试 + 手动降级到备用模型 | case14 |
| case15_evaluation | 纯逻辑单测 + `@pytest.mark.llm` 行为测试分层 | case15 |
| case16_interfaces | agent.py / cli.py / web.py —— 界面只是壳子 | case16 |
| case18_data_transform | with_structured_output + batch + 失败隔离 | case18 |
| case19_agent_skills | SKILL.md 按需加载（复用主线技能文件） | case19 |
| case20_reasoning_paradigms | Plan-and-Execute / Reflexion（LCEL 里循环写在链外） | case20 |
| case22_ai_calculator | 4 个运算工具 + 严禁心算，强制执行工具 | case22 |

### LangGraph 案例

| 案例 | 主题 | 对照主线 |
| --- | --- | --- |
| case0_react_agent | 预置 ReAct Agent（langchain 1.x `create_agent`）与“消息即状态” | case2 / case20(ReAct) |
| case1_state_graph | StateGraph 手写状态图：State / Node / 条件路由 | — |
| case1_instructions | 动态指令是图里的一个节点 | case1 |
| case2_memory | checkpointer + thread_id：多轮记忆与会话隔离 | case4 / case13 |
| case3_multi_agent | supervisor 多专家协作：reducer、循环派活直到 FINISH | case5 / case6 |
| case4_context_memory | 业务 context 覆盖 vs messages reducer 累加 | case4 |
| case4_streaming | `astream_events`：token 级流式 + 工具事件 | case10 |
| case5_agents_as_tools | 编译好的 subgraph 当工具用（图即 Runnable） | case5 |
| case5_human_interrupt | `interrupt()` + `Command(resume)`：人机审批断点续跑 | case12 |
| case6_handoff | router 节点 + 条件边：Agent 间移交，last_agent 可追踪 | case6 |
| case6_mini_product | 综合实战：订单客服（记忆 + 工具 + 审批闭环） | case9 |
| case7_guardrails | 前置 guardrail 节点 + 条件边直达 END | case7 |
| case7_sandbox_coding_agent | 沙盒编程 Agent：路径限制 + interrupt 危险命令审批 | case17 / case21 |
| case8_tracing | callbacks + astream_events 自建可观测性 | case8 |
| case11_mcp_tools | mcp 客户端 + 手写适配，工具传给 create_agent | case11 |
| case13_session_persistence | pickle 落盘 MemorySaver，跨进程 thread_id 续聊 | case13 |
| case14_retry_fallback | 节点内 with_retry + 条件边转备用模型节点 | case14 |
| case15_evaluation | 纯逻辑单测 + structured_response schema 断言 | case15 |
| case16_interfaces | agent.py / cli.py / web.py（thread_id = session_id） | case16 |
| case18_data_transform | response_format + 校验分流节点 + 失败隔离 | case18 |
| case19_agent_skills | SKILL.md 按需加载（复用主线技能文件） | case19 |
| case20_reasoning_paradigms | Reflexion 用图的循环边表达（LCEL 做不到） | case20 |
| case22_ai_calculator | 4 个运算工具 + 严禁心算，消息轨迹可审计 | case22 |

运行方式相同：`uv run python <case_dir>/main.py`（多脚本案例如 evaluation / interfaces / reasoning_paradigms 见各自 README）。

## 学习建议

- 按编号顺序学习：0→9 是核心概念主线，10→15 是进阶与工程化主题，彼此相对独立，可按需跳读。
- 每个案例目录下的 README 会说明：这个案例要讲什么概念、关键代码片段、运行方法、以及（如果有）踩过的坑与解决方式。
- 走自定义网关（非官方 OpenAI API）时需要在 `.env` 配置 `OPENAI_BASE_URL` 与 `DEFAULT_MODEL`，详见 `common/env.py`。