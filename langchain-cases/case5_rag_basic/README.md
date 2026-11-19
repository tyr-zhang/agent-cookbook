# LangChain 案例：RAG（检索增强生成）基础

## 学什么
- RAG 三步曲：**分块**（RecursiveCharacterTextSplitter）→ **检索** → **注入 prompt 生成**。知识不进系统提示，按需查。180 行 prompt 塞不下的知识，RAG 能装下一个 wiki。
- **检索器也是 Runnable**：这里用 RunnableLambda 包装关键词检索接进 LCEL；生产中替换为向量检索（embedding + 向量库）接口形态不变。
- **防幻觉的关键在 prompt 约束**："只根据上下文回答，没有就说不知道"——第三个问题演示模型坦白不知道。
- 对比 OpenAI Agents SDK：没有内置 RAG 一等公民，通常要自己拼检索工具；LangChain 的检索生态（loader/splitter/vectorstore/retriever）是最成熟的。

## 怎么运行
    uv run python langchain-cases/case5_rag_basic/main.py

## 预期输出
打印分块数量；退款问题答"3 个工作日"、会员问题答"9 折"、上市问题答不知道。

## 延伸
- 生产化：换 embedding 模型 + 向量库（FAISS / Chroma / 内部向量服务），retriever 接口不变。
- 进阶：检索前先让模型改写 query（多轮对话指代消解）、检索后重排序（rerank）。