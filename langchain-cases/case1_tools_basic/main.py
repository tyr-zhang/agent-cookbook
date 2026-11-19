"""
案例：LangChain 工具（基础）
目标：给模型绑定一个自定义工具（@tool），手动完成"模型要调工具 -> 执行 -> 回填结果"的完整循环。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.messages import HumanMessage, ToolMessage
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
    # 真实项目里这里会调用天气 API；教程里用一个假数据模拟。
    fake_weather = {"北京": "晴，18°C", "上海": "多云，22°C"}
    return fake_weather.get(city, f"没有{city}的天气数据")


def main() -> None:
    model = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )
    # bind_tools 把工具 schema 绑到模型上；模型决定"调不调、调哪个"。
    model_with_tools = model.bind_tools([get_weather])

    question = "北京今天天气怎么样？适合出门吗？"
    response = model_with_tools.invoke([HumanMessage(content=question)])
    print("模型给出的 tool_calls：", response.tool_calls)

    if not response.tool_calls:
        print("模型直接回答了：", response.content)
        return

    # 关键区别：LangChain 不会自动执行工具！需要自己拿 tool_calls 去执行，
    # 再把 ToolMessage 拼回消息列表喂给模型。这是和 Agents SDK 最大的不同。
    messages = [HumanMessage(content=question), response]
    for tc in response.tool_calls:
        result = get_weather.invoke(tc["args"])
        messages.append(ToolMessage(content=str(result), tool_call_id=tc["id"]))

    final = model_with_tools.invoke(messages)
    print("最终回答：", final.content)


if __name__ == "__main__":
    main()
