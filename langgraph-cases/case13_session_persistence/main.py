"""
案例：会话持久化（Session Persistence，LangGraph 版）
目标：把 checkpointer 从"进程内内存"变成"跨进程文件"——
同一个 thread_id 在两次独立的 Python 进程里跑，第二次仍记得第一次说过的话。

主线 cases/case13_session_persistence 用 SQLiteSession；本案例不加新依赖
（langgraph-checkpoint-sqlite 未安装），用 stdlib pickle 把 MemorySaver 的
内部存储落盘/恢复，演示同样的"可持久化会话"能力。

关键认识：LangGraph 的"记忆"= checkpointer + thread_id，存储后端是可替换的。
"""

import pickle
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

DB_FILE = Path(__file__).parent / "conversations.pkl"


def load_saver() -> MemorySaver:
    """从文件恢复 checkpointer；首次运行文件不存在就返回空 saver。"""
    saver = MemorySaver()
    if DB_FILE.exists():
        saved = pickle.loads(DB_FILE.read_bytes())
        saver.storage.update(saved.get("storage", {}))
        saver.writes.update(saved.get("writes", {}))
    return saver


def save_saver(saver: MemorySaver) -> None:
    """把 checkpointer 内部状态落盘。"""
    DB_FILE.write_bytes(
        pickle.dumps({"storage": dict(saver.storage), "writes": dict(saver.writes)})
    )


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


def main() -> None:
    saver = load_saver()
    agent = create_agent(build_model(), system_prompt="你是友善的助手，记得住用户之前说过的话。", checkpointer=saver)
    config = {"configurable": {"thread_id": "user-001"}}

    # 用命令行参数模拟"新进程里的新一轮对话"：
    #   uv run python .../main.py "你好，我叫小明"
    #   uv run python .../main.py "我叫什么名字？"   <- 应能回忆起上一轮
    question = " ".join(sys.argv[1:]) or "你好，我叫小明，请记住我。"
    result = agent.invoke({"messages": [HumanMessage(content=question)]}, config)
    print(f"Q: {question}")
    print(f"A: {result['messages'][-1].content}")

    save_saver(saver)
    print(f"\n[检查点已写入 {DB_FILE.name}；换 thread_id 就是全新会话]")


if __name__ == "__main__":
    main()
