# LangChain 案例

用 LangChain 实现智能体的渐进式教程。与仓库根目录的 OpenAI Agents SDK 案例平行，可对照学习。

## LangChain 是什么

一个把'模型调用'变成'可组合积木'的框架：所有组件（prompt、model、parser、tool、retriever）都实现同一个 `Runnable` 接口，用 `|` 串起来、用 `batch` 并发、用 `stream` 流式。

**它的独特价值**：链式组合（LCEL）与检索生态（RAG）。它本身没有'循环'和'记忆'——想画带环的执行图，就是 LangGraph 的事了。

## 学习路径

| 顺序 | 案例 | 学什么 |
| --- | --- | --- |
| 0 | case0_skeleton | 裸模型调用：ChatOpenAI + Message 抽象 |
| 1 | case1_tools_basic | 工具调用 + **手动**执行 tool_calls 循环（理解 Runner 自动化了什么） |
| 2 | case2_lcel_chain | LCEL 管道：prompt → model → parser + batch 并发 |
| 3 | case3_structured_output | 让模型直接输出 Pydantic 对象 |
| 4 | case4_runnable_branch | RunnableBranch/Passthrough/Lambda 条件路由 |
| 5 | case5_rag_basic | RAG：文档分块、向量检索、注入上下文 |

## 运行方式

    uv run python langchain-cases/case0_skeleton/main.py

环境配置见仓库根目录的 .env.example（内部网关需设置 OPENAI_BASE_URL 与 DEFAULT_MODEL）。