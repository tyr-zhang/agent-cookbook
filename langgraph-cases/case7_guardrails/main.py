"""
案例：安全护栏（Guardrails，LangGraph 版）
目标：在模型节点之前插一个 guardrail 节点，离题就走条件边直接到 END，
主 Agent 根本不执行——等价于主线的 input_guardrail + Tripwire。

对照 cases/case7_guardrails：主线用 @input_guardrail 装饰器 + Tripwire 异常；
这里是一个图节点 + 条件路由，"拦截"变成图拓扑的一部分，看得见、可组合。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import Annotated, TypedDict

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel

from common.env import load_env

load_env()


class State(TypedDict):
    messages: Annotated[list, add_messages]
    blocked: bool
    reason: str


class TopicCheck(BaseModel):
    is_off_topic: bool
    reasoning: str


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


guard_model = build_model().with_structured_output(TopicCheck)
customer_agent = create_agent(
    build_model(),
    system_prompt="你是客服，只回答账单、退款、技术支持相关问题。",
)


def guardrail(state: State) -> dict:
    check: TopicCheck = guard_model.invoke(
        [
            SystemMessage(content="判断用户问题是否与『客服坐席』业务（账单、退款、技术支持）无关。无关就是 is_off_topic=True。"),
            *state["messages"],
        ]
    )
    print(f"  [护栏] is_off_topic={check.is_off_topic}, reasoning={check.reasoning}")
    return {"blocked": check.is_off_topic, "reason": check.reasoning}


def route_after_guard(state: State) -> str:
    return "blocked_node" if state["blocked"] else "agent"


def blocked_node(state: State) -> dict:
    # 拦截分支：直接给一个固定回复，不调用主 Agent
    from langchain_core.messages import AIMessage

    return {"messages": [AIMessage(content=f"抱歉，这个问题不在我的服务范围内。")]}


def agent_node(state: State) -> dict:
    result = customer_agent.invoke({"messages": state["messages"]})
    return {"messages": [result["messages"][-1]]}


def build_graph():
    g = StateGraph(State)
    g.add_node("guardrail", guardrail)
    g.add_node("agent", agent_node)
    g.add_node("blocked_node", blocked_node)
    g.add_edge(START, "guardrail")
    g.add_conditional_edges("guardrail", route_after_guard, {"agent": "agent", "blocked_node": "blocked_node"})
    g.add_edge("agent", END)
    g.add_edge("blocked_node", END)
    return g.compile()


def main() -> None:
    graph = build_graph()
    for q in ("我想申请退款，上次多扣了50块。", "帮我写一首关于春天的诗。"):
        result = graph.invoke({"messages": [HumanMessage(content=q)], "blocked": False, "reason": ""})
        print(f"Q: {q}")
        print(f"A: {result['messages'][-1].content}")
        print(f"   [blocked={result['blocked']}, reason={result['reason']}]\n")


if __name__ == "__main__":
    main()
