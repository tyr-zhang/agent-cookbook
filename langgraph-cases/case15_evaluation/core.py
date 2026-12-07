"""
案例15：评估与测试（LangGraph 版）
两层回归测试：纯逻辑层（不碰模型）+ Agent 行为层（真调模型，断言行为/结构）。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import Annotated, TypedDict

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel

from common.env import load_env

load_env()


# ---------- 1. 纯逻辑层 ----------
def calc_shipping_fee(order_amount: float) -> float:
    """订单满99元免运费，否则收8元运费。"""
    return 0.0 if order_amount >= 99 else 8.0


get_shipping_fee = StructuredTool.from_function(
    func=lambda order_amount: f"{calc_shipping_fee(order_amount)}元" if calc_shipping_fee(order_amount) else "免运费",
    name="get_shipping_fee",
    description="根据订单金额计算运费（满99免运费，否则8元）。",
)


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


shipping_agent = create_agent(
    build_model(),
    tools=[get_shipping_fee],
    system_prompt="你是购物助手，涉及运费必须调用 get_shipping_fee 工具获取真实运费，不要自己估算。",
)


def ask_shipping(question: str) -> str:
    result = shipping_agent.invoke({"messages": [HumanMessage(content=question)]})
    return result["messages"][-1].content


# ---------- 2. 结构化输出 ----------
class OrderSummary(BaseModel):
    order_amount: float
    shipping_fee: float
    free_shipping: bool


summary_agent = create_agent(
    build_model(),
    system_prompt="根据订单金额和运费信息整理摘要，free_shipping 表示运费为0。",
    response_format=OrderSummary,
)


# ---------- 3. 护栏 ----------
class OffTopicCheck(BaseModel):
    is_off_topic: bool


guard_model = build_model().with_structured_output(OffTopicCheck)


class GuardrailTripwire(Exception):
    pass


class GuardState(TypedDict):
    messages: Annotated[list, add_messages]
    blocked: bool


def guard_node(state: GuardState) -> dict:
    check: OffTopicCheck = guard_model.invoke(
        [HumanMessage(content="判断问题是否与购物无关。"), *state["messages"]]
    )
    return {"blocked": check.is_off_topic}


def agent_node(state: GuardState) -> dict:
    result = shipping_agent.invoke({"messages": state["messages"]})
    return {"messages": [result["messages"][-1]]}


def blocked_node(state: GuardState) -> dict:
    return {"messages": [AIMessage(content="抱歉，这个问题不在服务范围内。")]}


def build_guarded_graph():
    g = StateGraph(GuardState)
    g.add_node("guard", guard_node)
    g.add_node("agent", agent_node)
    g.add_node("blocked", blocked_node)
    g.add_edge(START, "guard")
    g.add_conditional_edges("guard", lambda s: "blocked" if s["blocked"] else "agent")
    g.add_edge("agent", END)
    g.add_edge("blocked", END)
    return g.compile()


guarded_graph = build_guarded_graph()


def guarded_ask(question: str) -> str:
    result = guarded_graph.invoke({"messages": [HumanMessage(content=question)], "blocked": False})
    return result["messages"][-1].content
