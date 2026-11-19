"""
案例20 共享模块：模拟数据工具 + 任务定义。
三种推理范式（react.py / plan_execute.py / reflexion.py）都复用这一份，
保证跑的是同一个任务、同样的工具，才能公平对比范式本身的差异。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agents import function_tool

from common.env import default_model, load_env

load_env()

TASK = (
    "帮我规划一个北京出差行程：11月20日到21日（2天1晚），从深圳出发。"
    "预算总共 3000 元（含往返交通和住宿）。"
    "请查询需要的信息，给出：往返航班选择、酒店选择、每天的日程安排，以及总花费。"
)


# ---------- 模拟工具：返回固定的假数据，稳定可复现 ----------

@function_tool
def search_flights(departure: str, arrival: str, date: str) -> str:
    """查询指定日期两个城市之间的航班（模拟数据）。"""
    print(f"    [工具] search_flights({departure}->{arrival}, {date})")
    return (
        f"{departure}->{arrival} {date} 可选航班:\n"
        "  1. ZH9101 08:00-11:15 经济舱 850 元\n"
        "  2. CA1306 12:00-15:10 经济舱 720 元\n"
        "  3. CZ3151 19:00-22:15 经济舱 650 元（红眼）"
    )


@function_tool
def search_hotels(city: str, checkin: str, nights: int) -> str:
    """查询指定城市入住 N 晚的酒店（模拟数据）。"""
    print(f"    [工具] search_hotels({city}, {checkin}, {nights}晚)")
    return (
        f"{city} {checkin} 入住 {nights} 晚 可选酒店:\n"
        "  1. 如家快捷（国贸店） 320 元/晚 距地铁500米\n"
        "  2. 全季酒店（望京店） 480 元/晚 含早餐\n"
        "  3. 北京东方君悦 1600 元/晚 五星级"
    )


@function_tool
def get_weather(city: str, date: str) -> str:
    """查询指定城市日期的天气预报（模拟数据）。"""
    print(f"    [工具] get_weather({city}, {date})")
    return f"{city} {date}: 晴转多云，2~12°C，西北风4级，傍晚降温明显"

__all__ = ["TASK", "search_flights", "search_hotels", "get_weather", "default_model"]
