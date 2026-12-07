"""
范式3：Reflexion —— 生成 -> 评审 -> 改进（LangGraph 版）
Generator 出草稿，Critic 用结构化评审给出 passed/feedback，
Loop 节点按反馈重新生成，直到通过或达到最大轮次——循环用 StateGraph 的条件边表达。

运行: uv run python langgraph-cases/case20_reasoning_paradigms/reflexion.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from typing import Annotated, TypedDict

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel

from shared import TASK, TOOLS, build_model


class Review(BaseModel):
    passed: bool
    feedback: str


class State(TypedDict):
    messages: Annotated[list, add_messages]
    feedback: str
    rounds: int
    passed: bool


generator = create_agent(
    build_model(),
    tools=TOOLS,
    system_prompt="你是差旅规划助手。查询信息后给出完整规划；有评审意见时按意见改进。",
)

critic = create_agent(
    build_model(),
    system_prompt="你是严格评审。检查规划是否含往返航班、酒店、每日日程、总花费<=3000。不合格给具体改进意见。",
    response_format=Review,
)

MAX_ROUNDS = 3


def generate(state: State) -> dict:
    print(f"\n--- 第 {state['rounds'] + 1} 轮生成 ---")
    extra = f"\n评审意见：{state['feedback']}\n请按意见改进。" if state["feedback"] else ""
    result = generator.invoke({"messages": [HumanMessage(content=f"任务：{TASK}{extra}")]})
    draft = result["messages"][-1].content
    print(draft[:300], "...")
    return {"messages": [HumanMessage(content=draft)], "rounds": state["rounds"] + 1}


def reflect(state: State) -> dict:
    draft = state["messages"][-1].content
    result = critic.invoke({"messages": [HumanMessage(content=f"任务：{TASK}\n\n待评审方案：\n{draft}")]})
    review: Review = result["structured_response"]
    print(f"[评审] passed={review.passed}, feedback={review.feedback}")
    return {"feedback": review.feedback, "passed": review.passed}


def route(state: State) -> str:
    if state.get("passed", False) or state["rounds"] >= MAX_ROUNDS:
        return END
    return "generate"


def build_graph():
    g = StateGraph(State)
    g.add_node("generate", generate)
    g.add_node("reflect", reflect)
    g.add_edge(START, "generate")
    g.add_edge("generate", "reflect")
    g.add_conditional_edges("reflect", route, {"generate": "generate", END: END})
    return g.compile()


def main() -> None:
    print("=" * 60)
    print("范式3：Reflexion —— 生成 -> 评审 -> 改进\n")
    result = build_graph().invoke({"messages": [], "feedback": "", "rounds": 0, "passed": False})
    print("\n--- 最终方案 ---")
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
