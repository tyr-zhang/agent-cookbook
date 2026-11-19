"""
案例：LangGraph 骨架（ReAct Agent）
目标：用一个预置的 ReAct Agent 把"模型 <-> 工具"循环自动化——对比 LangChain 案例1的手工循环。
"""

import sys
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


def main() -> None:
    model = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )
    # langchain 1.x 新 API（旧版叫 langgraph.prebuilt.create_react_agent）：
    # 一行等于 LangChain 案例1 整个手工循环。图里有 agent 节点和 tools 节点，
    # 模型要调工具就路由到 tools 节点执行、回填，直到模型不再要工具为止。
    agent = create_agent(model, [get_weather], system_prompt="你是天气助手，必须用工具获取真实数据，用中文简洁回答。")

    result = agent.invoke({"messages": [HumanMessage(content="北京今天天气怎么样？适合出门吗？")]})
    # 消息按角色追加在 messages 列表：Human -> AI(tool_calls) -> Tool -> AI(最终回答)
    print("--- 消息轨迹 ---")
    for m in result["messages"]:
        print(f"[{m.type}] {getattr(m, 'content', '')[:120]}")
    print("--- 最终回答 ---")
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
