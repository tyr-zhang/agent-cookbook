"""
案例：动态指令（Instructions，LangGraph 版）
目标：system prompt 根据运行时上下文动态生成——在 StateGraph 里用一个节点
把上下文转成 system 指令写入 state，再交给模型节点。

对照 cases/case1_instructions：主线用 instructions=(wrapper, agent) -> str 回调；
LangGraph 里这就是图里的一个普通节点——动态指令变成显式的一步。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

from common.env import load_env

load_env()


class State(TypedDict):
    role: str
    question: str
    messages: list


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


def make_instructions(state: State) -> dict:
    """节点1：根据业务上下文生成 system 指令，放进 messages。"""
    role = state["role"]
    tone = "简洁专业，用要点回答" if role == "工程师" else "通俗易懂，像给新手解释"
    system = SystemMessage(content=f"你是一位客服助手。当前用户身份：{role}。回答风格：{tone}。")
    # messages 在 State 里没有 reducer 时，节点返回的是"整体替换"；这里只放 system + human。
    return {"messages": [system, HumanMessage(content=state["question"])]}


def call_model(state: State) -> dict:
    """节点2：真正调用模型。"""
    response = build_model().invoke(state["messages"])
    return {"messages": state["messages"] + [response]}


def build_graph():
    g = StateGraph(State)
    g.add_node("instructions", make_instructions)
    g.add_node("model", call_model)
    g.add_edge(START, "instructions")
    g.add_edge("instructions", "model")
    g.add_edge("model", END)
    return g.compile()


def main() -> None:
    graph = build_graph()
    q = "请解释一下什么是 API 网关。"
    for role in ("工程师", "小白用户"):
        result = graph.invoke({"role": role, "question": q})
        print(f"--- 用户身份：{role} ---")
        print(result["messages"][-1].content, "\n")


if __name__ == "__main__":
    main()
