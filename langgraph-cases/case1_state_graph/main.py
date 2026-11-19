"""
案例：LangGraph 状态图（StateGraph）
目标：不用预置的 create_react_agent，直接用 StateGraph 手写一个"分类 -> 分支处理"的图，
理解 LangGraph 的核心抽象：State / Node / Edge / 条件路由。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import Literal, TypedDict

from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

from common.env import load_env

load_env()


class State(TypedDict):
    # State 是一个 TypedDict：每个节点接收它、返回它的"增量"部分，LangGraph 自动合并。
    messages: list
    category: str  # 路由节点写入，决定后续走哪条边


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )


def classify(state: State) -> dict:
    """路由节点：判断用户问题属于哪个类别，写入 state["category"]。"""
    model = build_model()
    rsp = model.invoke(
        [
            HumanMessage(
                content=(
                    "把用户问题分类，只回答一个词：technical（技术）、smalltalk（闲聊）、other（其他）。\n"
                    f"用户问题：{state['messages'][-1].content}"
                )
            )
        ]
    )
    return {"category": rsp.content.strip()}


def answer_technical(state: State) -> dict:
    model = build_model()
    rsp = model.invoke(state["messages"] + [HumanMessage(content="请从工程师视角，简洁准确地回答。")])
    return {"messages": state["messages"] + [AIMessage(content=rsp.content)]}


def answer_smalltalk(state: State) -> dict:
    model = build_model()
    rsp = model.invoke(state["messages"] + [HumanMessage(content="请轻松幽默地回应。")])
    return {"messages": state["messages"] + [AIMessage(content=rsp.content)]}


def answer_other(state: State) -> dict:
    model = build_model()
    rsp = model.invoke(state["messages"] + [HumanMessage(content="请礼貌回应并说明你能帮什么。")])
    return {"messages": state["messages"] + [AIMessage(content=rsp.content)]}


def route(state: State) -> Literal["technical", "smalltalk", "other"]:
    """条件边：根据 state["category"] 决定下一个节点。LangGraph 路由的核心机制。"""
    cat = state["category"].lower()
    if "technical" in cat:
        return "technical"
    if "smalltalk" in cat:
        return "smalltalk"
    return "other"


def main() -> None:
    builder = StateGraph(State)
    builder.add_node("classify", classify)
    builder.add_node("technical", answer_technical)
    builder.add_node("smalltalk", answer_smalltalk)
    builder.add_node("other", answer_other)

    builder.add_edge(START, "classify")
    builder.add_conditional_edges("classify", route)  # 条件路由：按返回值走对应节点的边
    for n in ("technical", "smalltalk", "other"):
        builder.add_edge(n, END)

    graph = builder.compile()
    # draw_ascii 需要额外安装 grandalf；没装也不影响运行。
    try:
        print("图结构：\n", graph.get_graph().draw_ascii())
    except ImportError:
        pass

    for q in ["什么是死锁，怎么避免？", "今天心情不错呀", "帮我订个外卖"]:
        result = graph.invoke({"messages": [HumanMessage(content=q)], "category": ""})
        print(f"\nQ: {q}\n类别: {result['category']}\nA: {result['messages'][-1].content[:200]}")


if __name__ == "__main__":
    main()