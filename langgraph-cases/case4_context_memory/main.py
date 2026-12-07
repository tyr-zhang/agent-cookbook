"""
案例：上下文与记忆（Context vs Memory，LangGraph 版）
目标：区分两类数据——
  1. context（业务数据）：订单信息，每轮从系统查出来，不进对话历史；
  2. memory（对话历史）：跨轮累积的 messages，用 add_messages reducer 自动追加。

LangGraph 的 State 把两者都放进去，但生命周期完全不同：context 每轮覆盖，messages 不断累加。

对照 cases/case4_context_memory：主线用 RunContextWrapper + to_input_list()；
这里用 TypedDict State + add_messages reducer，机制不同但概念一致。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from common.env import load_env

load_env()


class State(TypedDict):
    # 业务 context：每轮覆盖，不用 reducer
    order_info: str
    # 对话历史：用 add_messages reducer 自动追加，不会覆盖
    messages: Annotated[list, add_messages]


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


def call_model(state: State) -> dict:
    system = SystemMessage(
        content=f"你是订单客服。当前订单：{state['order_info']}。只依据订单信息回答，不要编造。"
    )
    # 注意：这里把 system 拼在前面调用，但不写回 messages——
    # 系统提示不该变成一个累加的历史消息，每轮由 order_info 重新生成。
    response = build_model().invoke([system, *state["messages"]])
    return {"messages": [response]}


def build_graph():
    g = StateGraph(State)
    g.add_node("model", call_model)
    g.add_edge(START, "model")
    g.add_edge("model", END)
    return g.compile(checkpointer=MemorySaver())


def main() -> None:
    graph = build_graph()
    config = {"configurable": {"thread_id": "order-session-001"}}
    order_context = "订单#1234，状态=已发货，金额=299元，物流=顺丰 SF123"

    for q in (
        "我的订单发货了吗？",
        "用的是哪家快递？",
        "那大概几天能到？",  # "那"指代上一轮，必须看到历史才能理解
    ):
        result = graph.invoke(
            {"order_info": order_context, "messages": [HumanMessage(content=q)]}, config
        )
        print(f"Q: {q}")
        print(f"A: {result['messages'][-1].content}")
        print(f"   [messages 累积 {len(result['messages'])} 条；order_info 每轮覆盖、不进历史]\n")


if __name__ == "__main__":
    main()
