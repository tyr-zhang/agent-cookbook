"""
案例：可观测性（Tracing，LangGraph 版）
目标：用自定义 BaseCallbackHandler + astream_events 观察图的运行——
每个节点的开始/结束、LLM 调用、工具事件都能被看到，把事件发到自己的监控系统。

对照 cases/case8_tracing：主线用 TracingProcessor + set_trace_processors；
LangGraph 里 tracing 通过 callbacks（同步/异步）与 astream_events（流式事件）两种入口提供。
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import Annotated, TypedDict

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from common.env import load_env

load_env()


class LoggingHandler(BaseCallbackHandler):
    def on_chain_start(self, serialized, inputs, **kwargs):
        print(f"[chain start] {kwargs.get('name', 'unnamed')}")

    def on_chain_end(self, outputs, **kwargs):
        print(f"[chain end]   {kwargs.get('name', 'unnamed')}")

    def on_llm_start(self, serialized, prompts, **kwargs):
        print(f"  [llm start] {kwargs.get('name', 'ChatOpenAI')}")

    def on_llm_end(self, response, **kwargs):
        print(f"  [llm end]   {kwargs.get('name', 'ChatOpenAI')}")


class State(TypedDict):
    messages: Annotated[list, add_messages]


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


def step_one(state: State) -> dict:
    resp = build_model().invoke([*state["messages"], HumanMessage(content="请只回答：收到。")])
    return {"messages": [resp]}


def build_graph():
    g = StateGraph(State)
    g.add_node("step_one", step_one)
    g.add_edge(START, "step_one")
    g.add_edge("step_one", END)
    return g.compile()


async def main() -> None:
    graph = build_graph()
    handler = LoggingHandler()

    print("=== 1. callbacks（同步观察）===")
    result = graph.invoke(
        {"messages": [HumanMessage(content="你好")]},
        config={"callbacks": [handler]},
    )
    print("回答:", result["messages"][-1].content)

    print("\n=== 2. astream_events（流式事件）===")
    async for event in graph.astream_events(
        {"messages": [HumanMessage(content="你好")]},
        config={"callbacks": [handler]},
        version="v2",
    ):
        kind = event["event"]
        if kind in ("on_chain_start", "on_chain_end", "on_tool_start", "on_tool_end"):
            print(f"  [{kind}] {event['name']}")


if __name__ == "__main__":
    asyncio.run(main())
