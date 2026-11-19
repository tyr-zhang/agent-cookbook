"""
案例：多 Agent 协作（supervisor 调度专家）
目标：一个 supervisor 根据用户问题决定下一步交给哪个专家 Agent，做完汇总——LangGraph 的"图即组织架构"。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
import operator
from typing import Annotated, Literal, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

from common.env import load_env

load_env()


class State(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]  # reducer：各节点返回的消息自动追加
    next: str  # supervisor 写入：下一个要去的专家


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )


def make_expert(name: str, persona: str):
    """每个专家就是一个普通节点函数：拿任务、调模型、把回答追加进 messages。"""
    def expert(state: State) -> dict:
        rsp = build_model().invoke(
            [HumanMessage(content=persona)] + state["messages"]
        )
        return {"messages": [AIMessage(content=f"[{name}] {rsp.content}")]}
    return expert


def supervisor(state: State) -> dict:
    rsp = build_model().invoke(
        [
            HumanMessage(
                content=(
                    "你是调度员。根据对话决定下一步：回答 writing（交给写作专家）"
                    "或 math（交给数学专家）；所有工作都做完了就回答 FINISH。只回答一个词。\n\n"
                    f"对话：\n{chr(10).join(m.content for m in state['messages'])}"
                )
            )
        ]
    )
    return {"next": rsp.content.strip()}


def route(state: State) -> Literal["writing", "math", "__end__"]:
    if "writing" in state["next"].lower():
        return "writing"
    if "math" in state["next"].lower():
        return "math"
    return END


def main() -> None:
    builder = StateGraph(State)
    builder.add_node("supervisor", supervisor)
    builder.add_node("writing", make_expert("写作专家", "你是文案专家，用中文给出简洁优美的文案。"))
    builder.add_node("math", make_expert("数学专家", "你是数学专家，用中文简洁解题。"))

    builder.add_edge(START, "supervisor")
    builder.add_conditional_edges("supervisor", route)
    # 专家做完回到 supervisor，由它判断是继续派活还是结束——循环由此产生。
    builder.add_edge("writing", "supervisor")
    builder.add_edge("math", "supervisor")

    graph = builder.compile()

    task = "帮我写一句双 eleven 促销 slogan，并算一下标价 199 打 7 折是多少钱。"
    result = graph.invoke(
        {"messages": [HumanMessage(content=task)], "next": ""}
    )
    for m in result["messages"]:
        print(f"[{m.type}] {m.content[:200]}\n")


if __name__ == "__main__":
    main()
