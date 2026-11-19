"""
案例：Runnable 分支（Router）
目标：用 LCEL 的 RunnablePassthrough + 条件调度，把不同类型的问题分给不同的处理链。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import Literal

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableBranch, RunnableLambda, RunnablePassthrough
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )


def main() -> None:
    model = build_model()

    # 先用一个小分类链判断问题类型（few-shot 让输出稳定）
    classify_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "判断问题类型，只回答一个词：math、code、chat。"),
            ("human", "{question}"),
        ]
    )
    classifier = classify_prompt | model | StrOutputParser()

    math_chain = ChatPromptTemplate.from_messages(
        [("human", "你是数学老师，一步步解这道题：{question}")]
    ) | model | StrOutputParser()

    code_chain = ChatPromptTemplate.from_messages(
        [("human", "你是资深工程师，给出简洁的方案和示例代码：{question}")]
    ) | model | StrOutputParser()

    chat_chain = ChatPromptTemplate.from_messages(
        [("human", "轻松地回应：{question}")]
    ) | model | StrOutputParser()

    # RunnableBranch：按 (条件函数, 分支链) 顺序匹配，都不中走默认分支。
    # 条件函数拿到的是整条链的输入，所以这里先用 RunnablePassthrough 保留原始问题。
    router = RunnableBranch(
        (lambda x: "math" in x["category"], math_chain),
        (lambda x: "code" in x["category"], code_chain),
        chat_chain,  # 默认分支
    )

    # RunnableLambda 让任意普通函数可以接进 LCEL 链。
    full_chain = {
        "category": RunnablePassthrough() | RunnableLambda(lambda q: classifier.invoke({"question": q})),
        "question": RunnablePassthrough(),
    } | router

    for q in ["9.11 和 9.9 哪个大？", "Python 里怎么读文件？", "今天天气真不错！"]:
        print(f"\nQ: {q}")
        print("A:", full_chain.invoke(q)[:300])


if __name__ == "__main__":
    main()
