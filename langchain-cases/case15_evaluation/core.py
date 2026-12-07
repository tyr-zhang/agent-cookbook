"""
案例15：评估与测试（LangChain 版）
两层回归测试：
  1. 纯逻辑层：工具函数背后的业务逻辑，和 @tool 包装解耦，秒级运行；
  2. Agent 行为层：真调模型，但断言行为/结构（工具有没有被调用、输出 schema、
     护栏该不该拦），不断言具体措辞。

对照 cases/case15_evaluation：主线用 Agent + output_type + input_guardrail；
这里用 LCEL 链 + with_structured_output + 前置校验 Runnable。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from common.env import load_env

load_env()


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


# ---------- 1. 纯逻辑层：和 @tool 解耦，方便单测 ----------
def calc_shipping_fee(order_amount: float) -> float:
    """订单满99元免运费，否则收8元运费。"""
    return 0.0 if order_amount >= 99 else 8.0


get_shipping_fee = StructuredTool.from_function(
    func=lambda order_amount: f"{calc_shipping_fee(order_amount)}元" if calc_shipping_fee(order_amount) else "免运费",
    name="get_shipping_fee",
    description="根据订单金额计算运费（满99免运费，否则8元）。",
)

shipping_model = build_model().bind_tools([get_shipping_fee])


def ask_shipping(question: str) -> str:
    """带手动工具循环的运费问答链——行为测试的入口。"""
    messages = [
        SystemMessage(content="你是购物助手，涉及运费必须调用 get_shipping_fee 工具获取真实运费，不要自己估算。"),
        HumanMessage(content=question),
    ]
    ai: AIMessage = shipping_model.invoke(messages)
    messages.append(ai)
    for tc in ai.tool_calls:
        result = get_shipping_fee.invoke(tc["args"])
        messages.append(ToolMessage(content=result, tool_call_id=tc["id"]))
    return build_model().invoke(messages).content


# ---------- 2. Agent 行为层：结构化输出 ----------
class OrderSummary(BaseModel):
    order_amount: float
    shipping_fee: float
    free_shipping: bool


summary_chain = (
    ChatPromptTemplate.from_messages(
        [
            ("system", "根据输入的订单金额和运费信息，整理成结构化订单摘要。free_shipping 表示运费是否为0。"),
            ("human", "{input}"),
        ]
    )
    | build_model().with_structured_output(OrderSummary)
)


# ---------- 3. Agent 行为层：护栏 ----------
class OffTopicCheck(BaseModel):
    is_off_topic: bool


guard_chain = (
    ChatPromptTemplate.from_messages(
        [
            ("system", "判断用户的问题是否和购物（下单、运费、商品）无关。"),
            ("human", "{question}"),
        ]
    )
    | build_model().with_structured_output(OffTopicCheck)
)


class GuardrailTripwire(Exception):
    pass


def guarded_ask(question: str) -> str:
    """前置护栏 + 运费问答：离题则抛异常，不调用主链。"""
    check: OffTopicCheck = guard_chain.invoke({"question": question})
    if check.is_off_topic:
        raise GuardrailTripwire(question)
    return ask_shipping(question)
