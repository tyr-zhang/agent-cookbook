"""
案例20 共享模块（LangChain 版）：工具 + 任务定义 + 工具循环。
三种范式复用同一份工具，公平对比范式差异。
ReAct 已由 case1_tools_basic 覆盖，这里聚焦 Plan-and-Execute 与 Reflexion。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()

TASK = (
    "帮我规划一个北京出差行程：11月20日到21日（2天1晚），从深圳出发。"
    "预算总共 3000 元（含往返交通和住宿）。"
    "请查询需要的信息，给出：往返航班选择、酒店选择、每天的日程安排，以及总花费。"
)


@tool
def search_flights(departure: str, arrival: str, date: str) -> str:
    """查询指定日期两个城市之间的航班（模拟数据）。"""
    print(f"    [工具] search_flights({departure}->{arrival}, {date})")
    return (
        f"{departure}->{arrival} {date} 可选航班:\n"
        "  1. ZH9101 08:00-11:15 经济舱 850 元\n"
        "  2. CA1306 12:00-15:10 经济舱 720 元\n"
        "  3. CZ3151 19:00-22:15 经济舱 650 元（红眼）"
    )


@tool
def search_hotels(city: str, checkin: str, nights: int) -> str:
    """查询指定城市入住 N 晚的酒店（模拟数据）。"""
    print(f"    [工具] search_hotels({city}, {checkin}, {nights}晚)")
    return (
        f"{city} {checkin} 入住 {nights} 晚 可选酒店:\n"
        "  1. 如家快捷（国贸店） 320 元/晚 距地铁500米\n"
        "  2. 全季酒店（望京店） 480 元/晚 含早餐\n"
        "  3. 北京东方君悦 1600 元/晚 五星级"
    )


@tool
def get_weather(city: str, date: str) -> str:
    """查询指定城市日期的天气预报（模拟数据）。"""
    print(f"    [工具] get_weather({city}, {date})")
    return f"{city} {date}: 晴转多云，2~12°C，西北风4级，傍晚降温明显"


TOOLS = [search_flights, search_hotels, get_weather]
TOOL_MAP = {t.name: t for t in TOOLS}


def build_model(temperature: float = 0):
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=temperature,
    )


def run_with_tools(system_prompt: str, user_input: str, max_turns: int = 10) -> str:
    """通用手动工具循环（同 case1_tools_basic），范式里的执行步骤复用它。"""
    model = build_model().bind_tools(TOOLS)
    messages = [SystemMessage(content=system_prompt), HumanMessage(content=user_input)]
    for _ in range(max_turns):
        ai: AIMessage = model.invoke(messages)
        messages.append(ai)
        if not ai.tool_calls:
            break
        for tc in ai.tool_calls:
            result = TOOL_MAP[tc["name"]].invoke(tc["args"])
            messages.append(ToolMessage(content=result, tool_call_id=tc["id"]))
    return messages[-1].content


__all__ = ["TASK", "TOOLS", "build_model", "run_with_tools"]
