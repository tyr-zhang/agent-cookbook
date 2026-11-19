"""
案例：记忆（checkpointer）
目标：给图加一个 checkpointer，让同一个 thread_id 的多轮对话共享状态——LangGraph 独有的能力。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver

from common.env import load_env

load_env()


def main() -> None:
    model = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )
    # langchain 1.x 的新 API：create_agent 直接返回编译好的图（旧版叫 create_react_agent）。
    # checkpointer 作为参数传入：每一步执行后自动保存图状态。
    # MemorySaver 存内存里（生产可换 SqliteSaver/PostgresSaver），thread_id 用来隔离不同会话。
    graph = create_agent(
        model,
        system_prompt="你是一个简洁的助手，用中文回答。",
        checkpointer=MemorySaver(),
    )
    config = {"configurable": {"thread_id": "user-001"}}

    # 第一轮：告诉它名字
    r1 = graph.invoke({"messages": [HumanMessage(content="我叫小明，最喜欢蓝色。")]}, config)
    print("第1轮：", r1["messages"][-1].content)

    # 第二轮：不重复任何背景，直接问——它会从 checkpoint 里"记起"你。
    r2 = graph.invoke({"messages": [HumanMessage(content="我叫什么名字？我喜欢什么颜色？")]}, config)
    print("第2轮：", r2["messages"][-1].content)

    # 换一个 thread_id：另一个会话，互相隔离，什么也不记得。
    config_b = {"configurable": {"thread_id": "user-002"}}
    r3 = graph.invoke({"messages": [HumanMessage(content="我叫什么名字？")]}, config_b)
    print("换 thread_id 后：", r3["messages"][-1].content)

    # 还能直接查看历史状态
    states = list(graph.get_state_history(config))
    print(f"user-001 共留下 {len(states)} 个 checkpoint")


if __name__ == "__main__":
    main()
