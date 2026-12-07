"""
案例：Agent 间移交（Handoff，LangGraph 版）
目标：客服场景里，一线 Agent 判断问题超出职责后把控制权交给专家 Agent——
用 StateGraph 的 `next_agent` 字段 + 条件边在两个模型节点间转移。

对照 cases/case6_handoff：主线用 Agent(handoffs=[...]) + result.last_agent；
这里把"移交"显式建模成图里的路由，转移过程完全可见、可插人为逻辑。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import Literal, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel
from typing import Annotated

from common.env import load_env

load_env()


class HandoffDecision(BaseModel):
    next_agent: Literal["general", "refund", "tech"]
    reason: str


class State(TypedDict):
    messages: Annotated[list, add_messages]
    next_agent: str
    last_agent: str


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


def router(state: State) -> dict:
    """路由节点：判断该由谁处理。"""
    decision: HandoffDecision = build_model().with_structured_output(HandoffDecision).invoke(
        [
            SystemMessage(content="你是客服调度员。判断问题该由 general（普通客服）/ refund（退款专家）/ tech（技术支持）谁处理。"),
            *state["messages"],
        ]
    )
    print(f"  [路由] -> {decision.next_agent} ({decision.reason})")
    return {"next_agent": decision.next_agent}


def general(state: State) -> dict:
    return _respond(state, "你是普通客服。友善回答一般问题；退款/技术问题说明会转交专家。", "general")


def refund(state: State) -> dict:
    return _respond(state, "你是退款专家。按公司政策处理退款问题，给出明确的处理步骤和时效。", "refund")


def tech(state: State) -> dict:
    return _respond(state, "你是技术支持。排查技术问题，给出具体操作步骤。", "tech")


def _respond(state: State, prompt: str, name: str) -> dict:
    response = build_model().invoke([SystemMessage(content=prompt), *state["messages"]])
    return {"messages": [response], "last_agent": name}


def build_graph():
    g = StateGraph(State)
    g.add_node("router", router)
    g.add_node("general", general)
    g.add_node("refund", refund)
    g.add_node("tech", tech)
    g.add_edge(START, "router")
    g.add_conditional_edges("router", lambda s: s["next_agent"], {"general": "general", "refund": "refund", "tech": "tech"})
    # 专家回答后结束；真实系统可以改成"回到 router"形成多轮移交循环。
    for name in ("general", "refund", "tech"):
        g.add_edge(name, END)
    return g.compile()


def main() -> None:
    graph = build_graph()
    for q in (
        "你们几点关门？",
        "我上周买的耳机想退款，多久能到账？",
        "系统一直报 500 错误，怎么排查？",
    ):
        result = graph.invoke({"messages": [HumanMessage(content=q)], "next_agent": "general", "last_agent": ""})
        print(f"Q: {q}")
        print(f"A: {result['messages'][-1].content}")
        print(f"   [最后处理者: {result['last_agent']}]\n")


if __name__ == "__main__":
    main()
