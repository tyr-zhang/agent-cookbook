"""
案例：上下文与记忆（Context vs Memory，LangChain 版）
目标：区分两个极易混淆的概念——
  1. context（业务数据）：当前用户的订单、权限等，随请求注入，不进对话历史；
  2. memory（对话历史）：过去几轮的问答，跨请求累积。

LCEL 里：业务 context 是每次请求注入的字段，历史是显式的 messages 列表。
两者都进 prompt，但生命周期完全不同。

对照 cases/case4_context_memory：主线用 RunContextWrapper 注入 context、result.to_input_list() 拼历史；
这里用 Runnable 管道显式摆弄 dict 和 messages，概念一致但更"手工"。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )


def make_chain():
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "你是订单客服。当前订单：{order_info}。只依据订单信息回答，不要编造。"),
            ("placeholder", "{history}"),
            ("human", "{question}"),
        ]
    )
    return prompt | build_model() | StrOutputParser()


def main() -> None:
    chain = make_chain()

    # context：业务数据，每次请求从系统查出来注入，不会累积到对话历史。
    order_context = {"order_info": "订单#1234，状态=已发货，金额=299元，物流=顺丰 SF123"}

    # memory：对话历史，随轮次累积（这里手动维护，等价于主线 case4 的 to_input_list）。
    history: list = []

    turns = [
        "我的订单发货了吗？",
        "用的是哪家快递？",
        "那大概几天能到？",  # 需要依赖历史（"那"指代上一轮的快递）
    ]
    for q in turns:
        result = chain.invoke({**order_context, "history": history, "question": q})
        print(f"Q: {q}")
        print(f"A: {result}")
        # 把这一轮追加进历史——注意 context 没有被追加进去。
        history.extend([HumanMessage(content=q), AIMessage(content=result)])
        print(f"   [history 现有 {len(history)} 条消息；order_info 不进历史]\n")


if __name__ == "__main__":
    main()
