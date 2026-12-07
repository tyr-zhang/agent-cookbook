"""
案例：安全护栏（Guardrails，LangChain 版）
目标：在模型处理用户输入之前插一道语义校验——用一个轻量分类链判断问题是否离题，
命中就抛自定义 GuardrailTripwire 异常，主链根本不会被调用。

LCEL 的做法：把校验做成链前面的 RunnableLambda，抛异常即可让 invoke 短路。
对照 cases/case7_guardrails：主线用 @input_guardrail + GuardrailFunctionOutput + Tripwire 异常，
这里用普通 Python 异常达到同样的"拦截"效果——框架原语 vs 自己写一层，差异一目了然。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from common.env import load_env

load_env()


class GuardrailTripwire(Exception):
    """护栏被触发：输入不该交给主链处理。"""

    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(reason)


class TopicCheck(BaseModel):
    is_off_topic: bool
    reasoning: str


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )


# 护栏分类链：用结构化输出让模型返回"是否离题 + 理由"
guard_chain = (
    ChatPromptTemplate.from_messages(
        [
            ("system", "判断用户问题是否与『客服坐席』业务（账单、退款、技术支持）无关。无关就是 is_off_topic=True。"),
            ("human", "{question}"),
        ]
    )
    | build_model().with_structured_output(TopicCheck)
)


def guard_input(state: dict) -> dict:
    """前置护栏：离题就抛异常，主链不会被调用。"""
    check: TopicCheck = guard_chain.invoke({"question": state["question"]})
    print(f"  [护栏] is_off_topic={check.is_off_topic}, reasoning={check.reasoning}")
    if check.is_off_topic:
        raise GuardrailTripwire(check.reasoning)
    return state


main_chain = (
    RunnableLambda(guard_input)
    | ChatPromptTemplate.from_messages(
        [("system", "你是客服，只回答账单、退款、技术支持相关问题。"), ("human", "{question}")]
    )
    | build_model()
    | StrOutputParser()
)


def ask(question: str) -> None:
    print(f"Q: {question}")
    try:
        print(f"A: {main_chain.invoke({'question': question})}")
    except GuardrailTripwire as e:
        print(f"[被护栏拦截] 原因: {e.reason}")


def main() -> None:
    ask("我想申请退款，上次多扣了50块。")
    print()
    ask("帮我写一首关于春天的诗。")  # 离题问题，被护栏拦下


if __name__ == "__main__":
    main()
