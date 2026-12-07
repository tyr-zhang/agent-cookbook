"""
案例16 共享模块（LangGraph 版）：一个带工具的 Agent + 按 session_id 持久化对话。
CLI 和 Web 复用这一份，体现"界面只是壳子"。

用 MemorySaver + thread_id 做会话隔离（持久化版见 case13_session_persistence）。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from datetime import datetime

from langchain.agents import create_agent
from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver

from common.env import load_env

load_env()


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


get_current_time = StructuredTool.from_function(
    func=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    name="get_current_time",
    description="获取当前时间，格式 YYYY-MM-DD HH:MM:SS。",
)

agent = create_agent(
    build_model(),
    tools=[get_current_time],
    system_prompt="你是友善的助手，记得住用户之前说过的话。问时间就调用 get_current_time。",
    checkpointer=MemorySaver(),
)


def reply(session_id: str, user_input: str) -> str:
    """唯一业务入口：thread_id = session_id，自动隔离并累积历史。"""
    from langchain_core.messages import HumanMessage

    result = agent.invoke(
        {"messages": [HumanMessage(content=user_input)]},
        config={"configurable": {"thread_id": session_id}},
    )
    return result["messages"][-1].content
