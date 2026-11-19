"""
案例：人机审批（human-in-the-loop）
目标：高风险工具执行前用 interrupt() 暂停图，等人确认后从断点继续——LangGraph 的招牌能力。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from common.env import load_env

load_env()


class State(dict):
    """简单状态：question（用户问题）+ decision（审批结果）+ answer（最终回答）。"""


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )


def draft_refund(state: State) -> State:
    """先根据用户描述生成退款申请（比如要退多少钱、理由）。"""
    rsp = build_model().invoke(
        [HumanMessage(content=f"用户申请退款：{state['question']}。请用一句话生成退款申请摘要，含金额。")]
    )
    return {**state, "refund_draft": rsp.content}


def human_approval(state: State) -> State:
    # interrupt()：把当前执行"冻结"在这里，向调用方抛出一个中断值。
    # 有 checkpointer 才能暂停——状态被保存，之后用 Command(resume=...) 恢复。
    decision = interrupt(
        {
            "question": "是否批准这笔退款？",
            "refund_draft": state["refund_draft"],
            "提示": "在 Command(resume=...) 里传 True/False",
        }
    )
    return {**state, "decision": decision}


def execute(state: State) -> State:
    if state["decision"]:
        answer = f"退款已批准并执行。{state['refund_draft']}"
    else:
        answer = "退款被人工驳回，未执行。"
    return {**state, "answer": answer}


def main() -> None:
    builder = StateGraph(dict)
    builder.add_node("draft_refund", draft_refund)
    builder.add_node("human_approval", human_approval)
    builder.add_node("execute", execute)
    builder.add_edge(START, "draft_refund")
    builder.add_edge("draft_refund", "human_approval")
    builder.add_edge("human_approval", "execute")
    builder.add_edge("execute", END)

    # interrupt 依赖 checkpointer：暂停时状态必须先落盘。
    graph = builder.compile(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": "refund-001"}}

    # 第一次调用：到 human_approval 处暂停
    result = graph.invoke(
        {"question": "上周买的耳机右边没声音了，申请退 299 元。"}, config
    )
    print("暂停点拿到的东西：", result.get("__interrupt__")[0].value)
    print()

    # 模拟人工看了一眼，批准。
    decision = True
    print(f"人工决策：{'批准' if decision else '驳回'}\n")
    result = graph.invoke(Command(resume=decision), config)
    print("最终结果：", result["answer"])


if __name__ == "__main__":
    main()
