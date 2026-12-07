"""
案例：重试与降级策略（LangGraph 版）
目标：在图的模型节点里做自动重试 + 手动降级——
主模型失败就切到备用模型的节点，保证"宁可降级也不挂掉"。

对照 cases/case14_retry_fallback：主线用 ModelSettings(retry=ModelRetrySettings(...))；
这里用 LCEL 的 with_retry 加在节点内的模型上，降级用条件边转去 backup_model 节点。
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import Annotated, TypedDict

from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from common.env import load_env

load_env()

PROMPT = ChatPromptTemplate.from_messages([("human", "{question}")])


class State(TypedDict):
    question: str
    messages: Annotated[list, add_messages]
    failed: bool


def build_model(model: str | None = None, retries: int = 0) -> ChatOpenAI:
    m = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=model or os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        timeout=20,
    )
    return m.with_retry(stop_after_attempt=retries, wait_exponential_jitter=True) if retries > 0 else m


def run_model(state: State, model: str | None = None, retries: int = 0) -> dict:
    """模型节点：带自动重试；失败时标记 failed 走降级分支。"""
    chain = PROMPT | build_model(model, retries=retries) | StrOutputParser()
    try:
        answer = chain.invoke({"question": state["question"]})
        return {"messages": [HumanMessage(content=answer)], "failed": False}
    except Exception as e:
        print(f"  [主模型失败 {type(e).__name__}] 走降级分支")
        return {"failed": True}


def backup_model(state: State) -> dict:
    chain = PROMPT | build_model(os.getenv("DEFAULT_MODEL") or "gpt-4o-mini") | StrOutputParser()
    answer = chain.invoke({"question": state["question"]})
    return {"messages": [HumanMessage(content=f"[备用模型] {answer}")], "failed": False}


def route(state: State) -> str:
    return "backup_model" if state["failed"] else END


def demo_auto_retry() -> None:
    print("=== 1. 自动重试 ===")
    chain = PROMPT | build_model(retries=3) | StrOutputParser()
    t0 = time.time()
    print(chain.invoke({"question": "用一句话介绍重试机制的作用。"}))
    print(f"(耗时 {time.time() - t0:.1f}s)")


def demo_fallback() -> None:
    print("\n=== 2. 手动降级：主模型不行就转备用节点 ===")
    # 故意用不存在的模型名触发失败，保证每次都演示到降级分支
    g = StateGraph(State)
    g.add_node("primary_model", lambda s: run_model(s, model="hy4-does-not-exist"))
    g.add_node("backup_model", backup_model)
    g.add_edge(START, "primary_model")
    g.add_conditional_edges("primary_model", route, {"backup_model": "backup_model", END: END})
    g.add_edge("backup_model", END)
    graph = g.compile()
    result = graph.invoke({"question": "用一句话介绍你自己。", "messages": [], "failed": False})
    print(result["messages"][-1].content)


def main() -> None:
    demo_auto_retry()
    demo_fallback()


if __name__ == "__main__":
    main()
