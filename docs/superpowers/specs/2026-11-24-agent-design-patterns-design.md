# Agent 设计模式案例集设计文档（OpenAI Agents SDK & LangGraph 双轨对照）

- **日期**：2026-11-24
- **目标**：在 `agent-cookbook` 中系统补齐 10 种经典 Agent 设计模式，采用 **OpenAI Agents SDK（`cases/`）** 与 **LangGraph（`langgraph-cases/`）** 成对对照实现，覆盖从确定性工作流、单 Agent 推理规划范式到高级编排与多 Agent 协作的完整知识图谱。

---

## 1. 设计原则

1. **双轨成对对照**：每个模式都在 OpenAI Agents SDK 和 LangGraph 下用各自最地道（idiomatic）的写法实现，突出两者在控制流、状态管理、并行扇出与环路建模上的核心差异。
2. **分组复用场景**：同类模式共享确定性 mock 工具与任务，方便横向对比轨迹与调用成本；差异较大的模式配最能凸显其架构价值的独立场景。
3. **无外部基础设施依赖**：全部工具均为本地确定性 mock 数据，不依赖外部 HTTP API、数据库或 Docker；支持通过 `common/env.py` 走自定义网关（`OPENAI_BASE_URL` / `DEFAULT_MODEL`）。
4. **硬上限与可测试性**：所有带循环或分支的模式都有明确硬上限（步数/轮次/深度/宽度）；所有确定性核心逻辑与图路由函数都抽离为纯函数，配零 LLM 依赖的 `pytest` 单元测试。
5. **命名规避冲突与双轨自包含**：案例目录内共享模块统一命名为 `shared.py`（绝不命名为 `common.py`，避免遮蔽仓库根目录 `common/` 包）；`cases/` 与 `langgraph-cases/` 各自独立、仅共同依赖根目录 `common/env.py`，不互相跨目录 import，方便读者单独阅读任一技术栈。

---

## 2. 总体目录与文件规划

```text
common/
  env.py                                    # 新增懒加载 build_chat_model(temperature=0.0)

# ============ 第 1 对：推理与规划范式（4 模式，共用差旅规划任务） ============
cases/case20_reasoning_paradigms/           # 原地增强
  ├── shared.py                             # 差旅模拟工具 + Stats 计数器 + ReWOO 工具表
  ├── rewoo_parser.py                       # 纯逻辑：ReWOO #En 变量解析替换与执行引擎
  ├── react.py                              # 范式 1：ReAct（补充 Stats 输出）
  ├── plan_execute.py                       # 范式 2：Plan-and-Execute + 动态 Replan
  ├── reflexion.py                          # 范式 3：Reflexion（补充 Stats 输出）
  ├── rewoo.py                              # 范式 4：ReWOO（仅 2 次 LLM 调用）
  ├── test_paradigms_logic.py               # 纯逻辑单测
  └── README.md                             # 4 种范式对比与选型指南

langgraph-cases/case8_reasoning_paradigms/  # 新增对应 LangGraph 实现
  ├── shared.py                             # @tool 差旅模拟工具 + Stats + ReWOO 工具表
  ├── react.py                              # StateGraph: agent <-> tools
  ├── plan_execute.py                       # StateGraph: planner -> executor -> replanner -> summarizer
  ├── reflexion.py                          # StateGraph: generator <-> critic
  ├── rewoo.py                              # StateGraph: planner -> worker -> solver
  ├── test_graph_logic.py                   # 纯逻辑 & 路由 & 图编译单测
  └── README.md                             # ASCII 状态图 + 与 Agents SDK case20 对照

# ============ 第 2 对：基础工作流模式（3 模式，Anthropic Workflow 三件套） ============
cases/case22_workflow_patterns/             # 新增
  ├── shared.py                             # 示例数据、纯逻辑门禁 check_changelog_gate、多数投票 majority_vote
  ├── chaining.py                           # 模式 1：Prompt Chaining + Programmatic Gate
  ├── routing.py                            # 模式 2：Structured Routing + 差异化专家 Agent
  ├── parallelization.py                    # 模式 3：Sectioning（多维并行审查）+ Voting（多数表决）
  ├── test_workflow_logic.py                # 纯逻辑单测
  └── README.md

langgraph-cases/case9_workflow_patterns/    # 新增
  ├── shared.py                             # 示例数据、专家工具、门禁与多数表决纯函数
  ├── chaining.py                           # StateGraph 串行节点 + Gate 条件边短路
  ├── routing.py                            # StateGraph 枚举路由 + 专家分支节点
  ├── parallelization.py                    # StateGraph Fan-out/Fan-in（Sectioning）+ Voting 聚合
  ├── test_workflow_graph.py                # 纯逻辑 & 路由 & 图编译单测
  └── README.md

# ============ 第 3 对：高级编排与多 Agent 协作（3 模式） ============
cases/case23_advanced_agent_patterns/       # 新增
  ├── shared.py                             # 主题定义、ToT beam_select 剪枝、Debate 记录格式化
  ├── orchestrator_workers.py               # 模式 1：动态章节拆解 + asyncio.gather 并发 Worker + 综合
  ├── tree_of_thoughts.py                   # 模式 2：Beam Search（深 2 / 宽 2 / 初始 3 路）
  ├── debate.py                             # 模式 3：正反方 2 轮辩论 + Judge 结构化裁决
  ├── test_advanced_logic.py                # 纯逻辑单测
  └── README.md

langgraph-cases/case10_advanced_agent_patterns/  # 新增
  ├── shared.py                             # 共享数据结构与纯逻辑函数
  ├── orchestrator_workers.py               # StateGraph + LangGraph Send API 动态并行扇出 + reducer 归并
  ├── tree_of_thoughts.py                   # StateGraph: expand -> evaluate_and_prune 循环直到 max_depth -> finalize
  ├── debate.py                             # StateGraph: pro -> con 循环直到 max_rounds -> judge -> END
  ├── test_advanced_graph.py                # 纯逻辑 & Send 派发 & 路由 & 图编译单测
  └── README.md
```

---

## 3. 公共基础设施改动：`common/env.py`

在 `common/env.py` 中新增一个面向 LangChain / LangGraph 的工厂函数，采用**函数内懒加载导入**（不改变现有 Agents SDK 案例的导入依赖与启动行为）：

```python
def build_chat_model(temperature: float = 0.0):
    """构造 LangChain ChatOpenAI 实例，自动继承 .env 的网关与默认模型配置。"""
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=temperature,
    )
```

---

## 4. 第 1 对详设：推理与规划范式

- **目录**：`cases/case20_reasoning_paradigms/` ↔ `langgraph-cases/case8_reasoning_paradigms/`
- **统一任务**：预算 3000 元、11 月 20–21 日（2 天 1 晚）、深圳出发的北京出差规划（需给出往返航班、酒店、每日日程和总花费明细）。
- **统一模拟工具**（3 个函数，数据完全一致，同时记录工具调用次数）：
  - `search_flights(departure: str, arrival: str, date: str) -> str`
  - `search_hotels(city: str, checkin: str, nights: int) -> str`
  - `get_weather(city: str, date: str) -> str`
- **统一可观测输出**：`Stats` 轻量计数器，记录并在程序末尾打印 `LLM 调用次数` 与 `工具调用次数`，量化呈现 4 种范式的成本差异。

### 4.1 ReAct（`react.py`）
- **Agents SDK**：保留现有单 `Agent` + `Runner.run_sync(agent, TASK, max_turns=15)`，通过 `len(result.raw_responses)` 统计 LLM 调用次数并输出。
- **LangGraph**：不用 `create_agent` 黑盒，直接用 `StateGraph` 手写经典双节点闭环：
  - `State`: `messages: Annotated[list[BaseMessage], add_messages]`、`llm_calls: int`
  - `Nodes`: `agent`（调用 `model.bind_tools(TOOLS)`）与 `tools`（自定义工具执行节点，递增 `Stats` 计数并返回 `ToolMessage`）
  - `Edges`: `START -> agent`；`agent` 条件边（有 `tool_calls` → `tools`，否则 `END`）；`tools -> agent`
  - `recursion_limit=20`

### 4.2 Plan-and-Execute + 动态 Replan（`plan_execute.py`）
- **数据结构（扁平 Pydantic Schema）**：
  - `Plan(steps: list[str])`（`min_length=2`）
  - `ReplanDecision(action: Literal["continue", "replan", "finish"], updated_steps: list[str], reason: str)`
- **执行流程**：
  1. `Planner`（无工具）生成初始 `steps` 队列。
  2. 循环取出队列首步交给 `Executor`（带工具）执行，记录到 `past_steps: list[tuple[str, str]]`。
  3. 仅当仍有剩余步骤且未达 `MAX_STEPS = 8` 时，调用 `Replanner` 审视 `(task, past_steps, remaining_steps)`：
     - `action == "continue"`：保持剩余步骤继续执行；
     - `action == "replan"`：用 `updated_steps`（若非空）替换剩余步骤（例如裁剪已顺带查完的冗余步骤或补充遗漏查询）；
     - `action == "finish"`：所有必需信息已齐备，直接提前终止执行循环。
  4. `Summarizer` 根据 `past_steps` 生成最终差旅规划。
- **纯逻辑函数**（供双边与单测复用）：`apply_replan(remaining: list[str], decision: ReplanDecision) -> tuple[list[str], bool]`，保证 `replan` 返回空列表时自动视为 `finish`，避免空转。
- **LangGraph 状态图**：
  `START -> planner -> executor -> replanner`；`replanner` 条件边：仍有步骤且未超 `MAX_STEPS` → `executor`，否则 → `summarizer -> END`。

### 4.3 Reflexion（`reflexion.py`）
- **数据结构**：`Review(passed: bool, issues: list[str])`
- **硬上限**：`MAX_ROUNDS = 3`
- **Agents SDK**：保留 `Generator`（带工具）+ `Critic`（带工具、`output_type=Review`）外层 `for` 循环，补充 `Stats` 统计。
- **LangGraph 状态图**：
  - `State`: `task: str`, `draft: str`, `feedback: str`, `passed: bool`, `issues: list[str]`, `round_no: int`
  - `Nodes`: `generator`（内部运行小型工具循环产出 `draft` 并递增 `round_no`）、`critic`（核验预算/完整性并返回 `passed` 与 `issues`）
  - `Edges`: `START -> generator -> critic`；条件边：`passed` 或 `round_no >= MAX_ROUNDS` → `END`，否则回到 `generator`。

### 4.4 ReWOO（`rewoo.py` + `rewoo_parser.py`）
- **核心原理**：Reasoning WithOut Observation —— Planner 一次性生成带占位符变量（`#E1`, `#E2`, ...）的完整工具调用清单，Worker 在本地纯 Python 顺序执行并替换上游变量（零 LLM 调用），最后 Solver 一次性综合所有证据作答。**全程固定 2 次 LLM 调用**。
- **数据结构（扁平结构化输出，避免脆弱正则依赖）**：
  - `ReWOOStep(thought: str, var_name: str, tool_name: str, tool_args_json: str)`
    （用 JSON 字符串 `tool_args_json` 表示参数字典，避免 OpenAI Strict Schema 不允许自由 `dict[str, Any]` 的兼容性问题！）
  - `ReWOOPlan(steps: list[ReWOOStep])`
- **纯逻辑执行引擎（`rewoo_parser.py`）**：
  - `parse_args_json(raw: str) -> dict[str, Any]`：安全解析 JSON 对象（解析失败返回明确错误而非崩溃）。
  - `substitute_vars(args: dict[str, Any], evidence: dict[str, str]) -> dict[str, Any]`：把字符串参数中的 `#E1`、`#E2` 等占位符替换为已执行的证据文本；若引用未定义变量则保留原占位符并记录告警。
  - `execute_rewoo_plan(steps: list[ReWOOStep], tool_registry: dict[str, Callable]) -> dict[str, str]`：按序执行每个步骤，若 `tool_name` 不在注册表或调用抛异常，则将 `[错误] ...` 写入对应 `var_name` 证据槽，保障流程不中断。
- **LangGraph 状态图**：`START -> planner -> worker -> solver -> END`（纯无环 DAG，与 ReAct/Reflexion 的有环图形成鲜明对照）。

---

## 5. 第 2 对详设：基础工作流模式

- **目录**：`cases/case22_workflow_patterns/` ↔ `langgraph-cases/case9_workflow_patterns/`

### 5.1 Prompt Chaining + Programmatic Gate（`chaining.py`）
- **场景**：将杂乱的研发「版本更新日志（raw changelog）」转化为对外发布的「用户更新公告」，演示两种输入：
  1. 完整合规的更新日志（通过门禁，走完全部 3 个 LLM 步骤）；
  2. 包含破坏性变更但缺失迁移指南的日志（在代码门禁处**直接拦截短路**，零浪费后续 token）。
- **数据结构**：
  - `ChangeItem(kind: Literal["feature", "fix", "breaking"], summary: str, migration_guide: str)`
  - `ChangeList(version: str, items: list[ChangeItem])`
- **纯逻辑门禁**：`check_changelog_gate(changes: ChangeList) -> tuple[bool, str]`
  - 规则 1：`items` 不能为空；
  - 规则 2：若存在 `kind == "breaking"` 的条目，其 `migration_guide.strip()` 必须非空，否则拦截并返回具体缺失项说明。
- **链路**：`extract_changes` → `check_changelog_gate`（不通过直接返回拦截报告）→ `draft_cn_announcement` → `translate_en_summary`。
- **LangGraph 表达**：`START -> extract -> gate_check` 条件边（`pass -> draft_cn -> translate_en -> END`，`fail -> reject -> END`）。

### 5.2 Routing（`routing.py`）
- **场景**：企业客服/技术工单路由，脚本依次跑 3 条典型工单（退款申请、API 5003 错误排障、私有化报价咨询）。
- **数据结构**：`RouteDecision(intent: Literal["billing", "technical", "sales"], reason: str)`
- **差异化专家**（突出 Routing 的真正价值：不同路由绑定不同提示词和不同工具）：
  - `billing` 专家：携带 `lookup_refund_policy(order_type: str)` 工具，按退款政策核查；
  - `technical` 专家：携带 `lookup_error_code(code: str)` 工具，精准定位错误码；
  - `sales` 专家：无工具，按内置企业报价阶梯模板给出咨询答复与建联引导。
- **Agents SDK 表达**：`router_agent(output_type=RouteDecision)` → 查表 `SPECIALISTS[decision.intent]` → `Runner.run_sync`。
- **LangGraph 表达**：`START -> router` → `add_conditional_edges("router", route_by_intent)` → `billing` / `technical` / `sales`（内部可调用各自专属工具）→ `END`。

### 5.3 Parallelization：Sectioning + Voting（`parallelization.py`）
同一脚本分上下两段，清晰演示并行的两种正交目的：
1. **Sectioning（分治降延迟）**：对一段待上线 API 变更提案，**同时并发**执行 3 个独立审查维度：
   - 安全性审查（鉴权/越权/敏感字段）
   - 向后兼容性审查（字段删除/类型变更/默认行为）
   - 文档清晰度审查（示例完整/错误码明确）
   - 汇聚节点 `aggregator` 合并三方意见输出《上线评审清单》。
2. **Voting（多数表决提置信度）**：对一条边界模糊的用户发言，并发跑 3 个独立审核视角（严格合规视角 / 用户意图视角 / 风险兜底视角），各输出 `SafetyVote(allow: bool, reason: str)` → 纯逻辑函数 `majority_vote(votes: list[SafetyVote]) -> tuple[bool, str]` 按 ≥2/3 多数决定放行或拦截。
- **Agents SDK 表达**：`async def` + `asyncio.gather(Runner.run(...), ...)`。
- **LangGraph 表达**：
  - Sectioning 图：`START` 同时连向 `security`、`compatibility`、`docs` 三个并行节点，三者返回增量到 `Annotated[list[str], operator.add]` 的 `reviews` 字段，全部汇聚至 `aggregator -> END`。
  - Voting 图：`START` 同时扇出 3 个评审节点，写入 `Annotated[list[dict], operator.add]` 的 `votes` 字段，汇聚至纯 Python `tally` 节点执行 `majority_vote` → `END`。

---

## 6. 第 3 对详设：高级编排与多 Agent 协作模式

- **目录**：`cases/case23_advanced_agent_patterns/` ↔ `langgraph-cases/case10_advanced_agent_patterns/`

### 6.1 Orchestrator-Workers（`orchestrator_workers.py`）
- **场景**：开放主题调研报告 —— *"为 20 人研发团队评估核心电商单体是否应该拆分为微服务"*。
- **与 Parallelization 的核心区别**：子任务数量与内容**运行时动态生成**，而非写死在图/代码结构中。
- **数据结构**：
  - `SectionTask(title: str, focus: str, key_questions: list[str])`
  - `ReportPlan(report_title: str, sections: list[SectionTask])`（约束 3–4 个章节，防止无限扇出；代码层亦硬截断 `sections[:4]`）
- **流程**：
  1. `Orchestrator` 输出 `ReportPlan`；
  2. 为每个 `SectionTask` 动态并行启动 `Worker`，产出带章节标题的 Markdown 段落；
  3. `Synthesizer` 汇总全部章节，统一风格、去重并补充执行摘要。
- **Agents SDK 表达**：`Planner` → `asyncio.gather(*[Runner.run(worker, ...) for s in plan.sections[:4]])` → `Synthesizer`。
- **LangGraph 表达**：
  - `orchestrator` 节点写入 `plan`；
  - 条件边 `dispatch_workers(state)` 返回 `[Send("worker", {"section": s}) for s in state["sections"][:4]]`；
  - `worker` 节点并行执行，结果通过 `completed_sections: Annotated[list[str], operator.add]` 自动归并；
  - `worker -> synthesizer -> END`。

### 6.2 Tree of Thoughts（`tree_of_thoughts.py`）
- **场景**：强约束系统设计 —— *"日活 10 万电商秒杀活动，2 周工期、2 名后端人力、低成本预算下落地防超卖方案"*。
- **搜索超参（硬上限）**：`BRANCH_FACTOR = 3`、`BEAM_WIDTH = 2`、`MAX_DEPTH = 2`。
- **数据结构**：
  - `CandidateList(proposals: list[str])`（第 1 层生成 3 个不同方向的高层方案）
  - `BranchScore(feasibility: int, schedule_fit: int, concurrency_safety: int, critique: str)`（每项 1–10 分）
  - `ThoughtNode(node_id: str, depth: int, content: str, total_score: int, critique: str, parent_id: str | None)`
- **纯逻辑剪枝**：`beam_select(nodes: list[ThoughtNode], beam_width: int) -> tuple[list[ThoughtNode], list[ThoughtNode]]`
  - 按 `(-total_score, node_id)` 确定性排序，返回 `(kept, pruned)`，确保平分时结果稳定且可完整打印剪枝树轨迹。
- **流程**：
  1. **Depth 1**：生成 3 个差异化高层方案 → 并行打分 → `beam_select(beam_width=2)` 淘汰最低分 1 条；
  2. **Depth 2**：仅对保留的 Top-2 并行细化（补充落地步骤、故障降级与回滚方案）→ 并行重新打分 → 选出最高分最优解；
  3. 打印完整搜索树与剪枝记录（保留 / 淘汰分支及各维得分）+ 最终胜出方案。
- **Agents SDK 表达**：异步分层循环 + `asyncio.gather` + `beam_select`。
- **LangGraph 表达**：`StateGraph`：`expand -> evaluate_and_prune` 条件边（`depth < MAX_DEPTH` → `expand`，否则 → `finalize -> END`），树的状态（`frontier`, `pruned`, `depth`）全在 `State` 中显式流转。

### 6.3 Multi-Agent Debate（`debate.py`）
- **场景**：经典工程架构权衡 —— *"30 人研发团队启动新核心业务，应采用模块化单体（Modular Monolith）还是微服务（Microservices）？"*
- **硬上限**：`MAX_ROUNDS = 2`（共 4 次发言 + 1 次 Judge 裁决）。
- **数据结构**：
  - `DebateTurn(round_no: int, speaker: Literal["pro", "con"], argument: str)`
  - `Verdict(winner: Literal["pro", "con", "draw"], pro_score: int, con_score: int, consensus_points: list[str], key_tradeoffs: list[str], recommendation: str)`
- **纯逻辑辅助**：`format_transcript(turns: list[DebateTurn]) -> str` 将辩论历史格式化为清晰时间线供对手反驳和裁判审阅。
- **流程**：
  - 第 1 轮：`Pro` 立论（模块化单体优势）→ `Con` 立论（微服务优势并回应正方）；
  - 第 2 轮：`Pro` 针对反方论点精准反驳并补充演进策略 → `Con` 终轮反驳并回应复杂度质疑；
  - `Judge` 审阅全量 transcript，输出结构化 `Verdict`。
- **Agents SDK 表达**：`for round_no in range(1, MAX_ROUNDS + 1)` 顺序调用 `pro_agent` / `con_agent` 追加 `turns` → `judge_agent(output_type=Verdict)`。
- **LangGraph 表达**：`START -> pro -> con`；`con` 后条件边 `route_after_con`（`round_no < MAX_ROUNDS` → `pro`，否则 → `judge -> END`），`turns` 用 `Annotated[list[dict], operator.add]` 自动累积。

---

## 7. 容错策略与网关兼容性

| 风险点 | 处理策略 |
| --- | --- |
| 模型死循环 / 过多工具调用 | ReAct 限 `max_turns=15` / `recursion_limit=20`；Plan-Replan 限 `MAX_STEPS=8`；Reflexion 限 `MAX_ROUNDS=3`；ToT 限深 2 宽 2；Debate 限 2 轮 |
| 非官方网关对嵌套 Schema 不兼容 | 全部 Pydantic 输出模型保持扁平（基本类型 + `list[str]` / 简单子对象），ReWOO 参数采用 `tool_args_json: str` 而非任意 `dict` |
| ReWOO 工具名幻觉或参数缺失 | 执行器捕获异常/未知工具，写入 `[错误] ...` 到对应 `#En` 证据槽，不崩溃，由 Solver 兜底说明 |
| Replanner 返回空步骤列表 | `apply_replan` 将空 `updated_steps` 视为 `finish`，直接进入 `Summarizer` |
| Orchestrator 返回过多章节 | 代码层硬截断 `sections[:4]`，防止意外产生大量并行请求 |
| 非官方网关 tracing 401 警告 | 统一复用 `common/env.py` 的 `load_env()`（配置 `OPENAI_BASE_URL` 时自动关闭官方 tracing） |

---

## 8. 测试与验证计划

### 8.1 第一层：纯逻辑 & 图结构单测（零 LLM 调用，`uv run pytest`）
新增 6 个测试文件，全部秒级离线运行：
1. `cases/case20_reasoning_paradigms/test_paradigms_logic.py`：ReWOO `#E1/#E2` 替换、非法 JSON 容错、未知工具降级、`apply_replan`（continue/replan/empty/finish）、`Stats` 计数。
2. `langgraph-cases/case8_reasoning_paradigms/test_graph_logic.py`：4 张图均可正常 `compile()`，所有条件路由函数（`should_continue_react`, `route_after_replanner`, `route_after_critic`）边界分支全覆盖。
3. `cases/case22_workflow_patterns/test_workflow_logic.py`：`check_changelog_gate`（通过/空变更/破坏性变更缺迁移说明）、`majority_vote`（3:0, 2:1, 1:2, 0:3）。
4. `langgraph-cases/case9_workflow_patterns/test_workflow_graph.py`：Chaining/Routing/Parallelization 图编译检查 + Gate 与 Router 条件边路由单测。
5. `cases/case23_advanced_agent_patterns/test_advanced_logic.py`：`beam_select` 排序/剪枝/平分确定性/小于 beam_width、`format_transcript`、章节数量截断逻辑。
6. `langgraph-cases/case10_advanced_agent_patterns/test_advanced_graph.py`：`dispatch_workers` 返回正确数量与 payload 的 `Send` 列表、ToT 深度终止条件、Debate 轮次路由与图编译检查。

### 8.2 第二层：端到端冒烟验证
- 若当前环境 `.env` 配有有效 API Key 与模型网关，运行代表性脚本（每对至少各跑通两边关键模式，如 `rewoo.py`、`plan_execute.py`、`chaining.py`、`orchestrator_workers.py`、`debate.py`）确认真实链路输出正常。

---

## 9. 文档更新清单

- 更新 `cases/case20_reasoning_paradigms/README.md`（补充 Replan 与 ReWOO 对比、调用次数对比表）。
- 新增 5 篇案例 `README.md`（`langgraph-cases/case8`、`cases/case22`、`langgraph-cases/case9`、`cases/case23`、`langgraph-cases/case10`），均包含核心概念、ASCII 流程图/状态图、运行命令、Agents SDK ↔ LangGraph 对照和选型建议。
- 更新根目录 `README.md` 与 `langgraph-cases/README.md` 索引表。
