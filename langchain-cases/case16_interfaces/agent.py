"""
案例16 共享模块（LangChain 版）：一个带工具的助手链 + 按 session_id 维护对话历史。
CLI 和 Web 两种界面都复用这一份定义，体现"界面只是壳子，核心是链"。

对照 cases/case16_interfaces：主线用 SQLiteSession + 长期 event loop（因为底层是异步客户端）；
这里 ChatOpenAI.invoke 是同步的，不需要管理 event loop——历史用进程内 dict 维护，
文件持久化可以用 LG 版 case13_session_persistence 的 JsonFileSaver。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from datetime import datetime

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI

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

model_with_tools = build_model().bind_tools([get_current_time])

# 进程内历史：key = session_id。生产环境换成持久化存储即可。
_HISTORY: dict[str, list] = {}


def reply(session_id: str, user_input: str) -> str:
    """唯一的业务入口：按 session_id 加载/保存历史，返回助手回复。"""
    history = _HISTORY.setdefault(session_id, [])
    messages = [
        SystemMessage(content="你是友善的助手，记得住用户之前说过的话。问时间就调用 get_current_time 工具。"),
        *history,
        HumanMessage(content=user_input),
    ]
    ai: AIMessage = model_with_tools.invoke(messages)
    messages.append(ai)
    for tc in ai.tool_calls:
        out = get_current_time.invoke(tc["args"])
        messages.append(ToolMessage(content=out, tool_call_id=tc["id"]))
    final = build_model().invoke(messages)
    history.extend([HumanMessage(content=user_input), AIMessage(content=final.content)])
    return final.content
