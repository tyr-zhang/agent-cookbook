# LangGraph 案例

用 LangGraph 实现智能体的渐进式教程——在 LangChain 的基础上，把'执行流'建模成**状态图**。

## LangGraph 是什么

LangChain 的组件是'链'（DAG、无环）；LangGraph 把组件组织成'图'（**可以有环**）：State + Node + Edge。
一旦你需要：循环（工具反复调用）、跨轮记忆、人机审批、多 Agent 协作——就该用 LangGraph。

**心智模型**：状态就是一个 dict（通常 `{'messages': [...]}`），每个节点读它、返回增量，框架自动合并、自动落盘。

## 学习路径

目录名里的编号与 `cases/caseN_*` 主线主题对齐；`case0_react_agent` 等是早期的本地编号，保留不动。

### 基础（建议先跑）

| 案例 | 学什么 | 对照主线 |
| --- | --- | --- |
| case0_react_agent | 预置 ReAct Agent（langchain 1.x `create_agent`）、消息即状态 | case2_tools_basic / case20_reasoning_paradigms(ReAct) |
| case1_state_graph | StateGraph 手写状态图：State / Node / 条件路由 | —（LangGraph 独有） |

### 进阶主题（与主线逐项对齐）

| 案例 | 学什么 | 对照主线 |
| --- | --- | --- |
| case1_instructions | 动态指令是图里的一个节点 | case1_instructions |
| case2_memory | checkpointer + thread_id：多轮记忆与会话隔离 | case4_context_memory / case13_session_persistence |
| case3_multi_agent | supervisor 多专家协作：reducer、循环派活直到 FINISH | case5_agents_as_tools / case6_handoff |
| case4_context_memory | 业务 context 覆盖 vs messages reducer 累加 | case4_context_memory |
| case4_streaming | `astream_events`：token 级流式 + 工具事件 | case10_streaming |
| case5_agents_as_tools | 编译好的 subgraph 当工具用（图即 Runnable） | case5_agents_as_tools |
| case5_human_interrupt | `interrupt()` + `Command(resume)`：人机审批断点续跑 | case12_human_approval |
| case6_handoff | router 节点 + 条件边：Agent 间移交，last_agent 可追踪 | case6_handoff |
| case6_mini_product | 综合实战：订单客服（记忆 + 工具 + 审批闭环） | case9_project |
| case7_guardrails | 前置 guardrail 节点 + 条件边直达 END | case7_guardrails |
| case7_sandbox_coding_agent | 沙盒编程 Agent：路径限制 + interrupt 危险命令审批 | case17_coding_agent / case21_docker_sandbox |
| case8_tracing | callbacks + astream_events 自建可观测性 | case8_tracing |
| case11_mcp_tools | mcp 客户端 + 手写适配，工具传给 create_agent | case11_mcp_tools |
| case13_session_persistence | pickle 落盘 MemorySaver，跨进程 thread_id 续聊 | case13_session_persistence |
| case14_retry_fallback | 节点内 with_retry + 条件边转备用模型节点 | case14_retry_fallback |
| case15_evaluation | 纯逻辑单测 + structured_response schema 断言 | case15_evaluation |
| case16_interfaces | agent.py / cli.py / web.py（thread_id = session_id） | case16_interfaces |
| case18_data_transform | response_format + 校验分流节点 + 失败隔离 | case18_data_transform |
| case19_agent_skills | SKILL.md 按需加载（复用主线技能文件） | case19_agent_skills |
| case20_reasoning_paradigms | Reflexion 用图的循环边表达（LCEL 做不到） | case20_reasoning_paradigms |
| case22_ai_calculator | 4 个运算工具 + 严禁心算，消息轨迹可审计 | case22_ai_calculator |

> 主线 `case0_openai_basics`、`case17_coding_agent`、`case21_docker_sandbox` 与框架无关或已由 case7_sandbox_coding_agent 覆盖。

每跑完一个案例，对照各案例 README 里的'对比 OpenAI Agents SDK'一栏，可以体会同一概念在两个框架里的不同表达。

## 运行方式

    uv run python langgraph-cases/case0_react_agent/main.py

环境配置见仓库根目录的 .env.example（内部网关需设置 OPENAI_BASE_URL 与 DEFAULT_MODEL）。
