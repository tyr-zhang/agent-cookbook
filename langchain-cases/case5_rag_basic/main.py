"""
案例：RAG（检索增强生成）基础
目标：知识不塞进 prompt，而是"检索相关片段 -> 注入上下文 -> 让模型回答"。
这是 LangChain 生态最经典的应用形态，也是"外挂知识库"类智能体的地基。

知识库用极简的全文检索模拟（不依赖向量库），聚焦 RAG 的流程本身：
分块 -> 检索 -> 组装 prompt -> 生成。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_text_splitters import RecursiveCharacterTextSplitter

from common.env import load_env
from langchain_openai import ChatOpenAI

load_env()

# ---- 1. 知识库：一段杂乱的长文本（真实场景里可能来自 PDF / 网页 / 工单） ----
WIKI = """
退货政策：自签收之日起 7 天内可申请无理由退货，商品需保持未使用状态且包装完整。
退款将在审核通过后 3 个工作日内原路退回支付账户。
保修政策：电子产品自购买之日起享受 1 年保修，人为损坏不在保修范围内。
保修期内维修免收工时费，配件费用需用户承担。
会员体系：银卡会员享受 95 折，金卡会员享受 9 折，黑卡会员享受 85 折并免运费。
会员等级每自然年重置一次，依据上一年消费金额重新评定。
配送说明：一线城市次日达，其他地区 2-5 个工作日。大促期间配送可能延迟 1-2 天。
不支持修改配送地址的时点：订单已出库后无法修改。
"""


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )


def simple_retriever(query: str, docs: list[str], k: int = 2) -> list[str]:
    """极简检索：按关键词重叠打分。生产会换成语义检索（向量相似度），
    但"给 query 找相关片段"这个接口形态是一样的。"""
    def score(doc: str) -> int:
        return sum(1 for w in query if w in doc and not w.isspace())
    return sorted(docs, key=score, reverse=True)[:k]


def main() -> None:
    # ---- 2. 分块：把长文本切成独立、大小适中的片段 ----
    splitter = RecursiveCharacterTextSplitter(chunk_size=64, chunk_overlap=16)
    chunks = [c.strip() for c in splitter.split_text(WIKI) if c.strip()]
    print(f"知识库切成 {len(chunks)} 块：")
    for i, c in enumerate(chunks):
        print(f"  [{i}] {c[:30]}...")

    # ---- 3. RAG prompt：回答只允许依据检索到的上下文 ----
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "你是客服助手。只根据下面的上下文回答问题；上下文里没有的信息，"
                "就坦诚说不知道，不要编造。\n\n上下文：\n{context}",
            ),
            ("human", "{question}"),
        ]
    )
    model = build_model()

    # ---- 4. 组装成 LCEL 链：检索 -> 拼上下文 -> prompt -> model -> parser ----
    rag_chain = (
        {
            # RunnableLambda 接进链里：负责"检索"这个非模型步骤
            "context": RunnableLambda(lambda q: "\n".join(simple_retriever(q, chunks))),
            "question": RunnablePassthrough(),  # 原始问题原样传下去
        }
        | prompt
        | model
        | StrOutputParser()
    )

    for q in ["退款多久到账？", "金卡会员打几折？", "你们公司上市了吗？"]:
        print(f"\nQ: {q}")
        print("A:", rag_chain.invoke(q))


if __name__ == "__main__":
    main()
