"""
案例：动态指令（Instructions，LangChain 版）
目标：系统提示不是写死的字符串，而是根据运行时的业务上下文动态生成——
用 RunnableLambda 把上下文转成 system 指令字符串，再注入 ChatPromptTemplate。

对照 cases/case1_instructions：主线用 instructions=(wrapper, agent) -> str 回调，
这里用 LCEL 的 RunnableLambda 达到同样效果，且更显式地暴露"提示也是数据"这一点。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )


def build_instructions(ctx: dict) -> dict:
    """根据业务上下文生成 system 指令，并把 question 一起透传给下一步。"""
    role = ctx["role"]
    tone = "简洁专业，用要点回答" if role == "工程师" else "通俗易懂，像给新手解释"
    instructions = f"你是一位客服助手。当前用户身份：{role}。回答风格：{tone}。"
    return {"instructions": instructions, "question": ctx["question"]}


def make_chain():
    """构造一个"指令由上下文决定"的链。"""
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "{instructions}"),
            ("human", "{question}"),
        ]
    )
    return (
        RunnableLambda(build_instructions).with_config(run_name="build_dynamic_instructions")
        | prompt
        | build_model()
        | StrOutputParser()
    )


def main() -> None:
    chain = make_chain()
    q = "请解释一下什么是 API 网关。"
    for role in ("工程师", "小白用户"):
        print(f"--- 用户身份：{role} ---")
        print(chain.invoke({"role": role, "question": q}))
        print()


if __name__ == "__main__":
    main()
