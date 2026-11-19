"""
范式1：ReAct（Reason + Act）—— 单 Agent 边想边做
这其实就是 SDK 的默认工作方式：模型每一轮要么"推理"，要么"调用工具"，
工具结果回传给模型，如此循环直到给出最终答案。前面所有案例都是它。
运行: uv run python cases/case20_reasoning_paradigms/react.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from agents import Agent, ModelSettings, Runner

from shared import TASK, default_model, get_weather, search_flights, search_hotels

agent = Agent(
    name="ReActAgent",
    instructions=(
        "你是差旅规划助手。需要信息就调用工具查（航班/酒店/天气），"
        "查够之后给出完整规划：往返航班、酒店、日程、总花费（必须算清不能超预算）。"
    ),
    tools=[search_flights, search_hotels, get_weather],
    model=default_model(),
    model_settings=ModelSettings(temperature=0),
)


def main() -> None:
    print("=" * 60)
    print("范式1：ReAct —— 单 Agent 边想边做（SDK 默认循环）\n")
    print(f"任务: {TASK}\n")
    print("--- 模型自主决定每一步（观察下面的工具调用轨迹） ---")
    result = Runner.run_sync(agent, TASK, max_turns=20)
    print("\n--- 最终规划 ---")
    print(result.final_output)


if __name__ == "__main__":
    main()