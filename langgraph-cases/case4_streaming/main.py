"""
案例：流式输出
目标：图执行过程中实时拿到 token / 节点事件——astream_events 是 LangChain/LangGraph 统一的流式接口。
"""

import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()


@tool
def get_weather(city: str) -> str:
    """查询指定城市的天气。

    Args:
        city: 城市名称，例如"北京"。
    """
    fake_weather = {"北京": "晴，18°C", "上海": "多云，22°C"}
    return fake_weather.get(city, f"没有{city}的天气数据")


async def main() -> None:
    model = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )
    agent = create_agent(model, [get_weather], system_prompt="你是天气助手，用中文简洁回答。")

    # astream_events 是所有 Runnable/Graph 通用的流式接口（默认 v2）：
    # 每个事件带 name/tag，可以精确区分"哪个节点/哪次模型调用"产生的 token。
    print("--- 只看最终回答的 token 流（on_chat_model_stream） ---")
    async for event in agent.astream_events(
        {"messages": [HumanMessage(content="上海天气怎么样？适合跑步吗？")]},
    ):
        if event["event"] == "on_chat_model_stream":
            chunk = event["data"]["chunk"]
            if chunk.content:  # 空 chunk 跳过
                print(chunk.content, end="", flush=True)
    print()

    print("\n--- 看工具事件（观察图内部在干什么） ---")
    async for event in agent.astream_events(
        {"messages": [HumanMessage(content="北京天气怎么样？")]},
    ):
        kind = event["event"]
        if kind in ("on_tool_start", "on_tool_end"):
            print(f"[{kind}] name={event['name']} data={str(event['data'])[:150]}")


if __name__ == "__main__":
    asyncio.run(main())
