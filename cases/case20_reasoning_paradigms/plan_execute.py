"""
范式2：Plan-and-Execute —— 先规划，后执行
拆成两个角色：Planner 先把任务分解成结构化的步骤清单（不调用任何工具），
Executor 拿着计划逐步执行（带工具）。计划是显式的、可审计的。
运行: uv run python cases/case20_reasoning_paradigms/plan_execute.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pydantic import BaseModel, Field

from agents import Agent, ModelSettings, Runner

from shared import TASK, default_model, get_weather, search_flights, search_hotels


class Plan(BaseModel):
    """结构化计划：Planner 的产物，Executor 的输入。"""
    steps: list[str] = Field(min_length=2, description="按顺序执行的步骤，每步一句话")


planner = Agent(
    name="Planner",
    instructions=(
        "你是规划专家。把差旅任务分解成 3-6 个按顺序执行的步骤，"
        "每步只做一件事（如：查去程航班 / 选酒店 / 排日程 / 汇总预算）。"
        "只输出计划，不要执行。"
    ),
    output_type=Plan,
    model=default_model(),
    model_settings=ModelSettings(temperature=0),
)

executor = Agent(
    name="Executor",
    instructions=(
        "你是执行助手。给你一个步骤和已完成的上下文，调用所需工具完成这一步，"
        "用两三句话汇报本步结果（关键数据要保留：价格/时间/地点）。"
    ),
    tools=[search_flights, search_hotels, get_weather],
    model=default_model(),
    model_settings=ModelSettings(temperature=0),
)

summarizer = Agent(
    name="Summarizer",
    instructions="根据执行记录，输出最终差旅规划：往返航班、酒店、日程、总花费（不超过预算）。",
    model=default_model(),
    model_settings=ModelSettings(temperature=0),
)


def main() -> None:
    print("=" * 60)
    print("范式2：Plan-and-Execute —— 先规划，后执行\n")
    print(f"任务: {TASK}\n")

    # 第一步：规划（无工具，纯分解）
    print("--- [Planner] 制定计划 ---")
    plan: Plan = Runner.run_sync(planner, TASK).final_output
    for i, step in enumerate(plan.steps, 1):
        print(f"  步骤{i}: {step}")

    # 第二步：逐步执行
    print("\n--- [Executor] 逐步执行 ---")
    done = ""
    for i, step in enumerate(plan.steps, 1):
        print(f"\n  == 执行步骤{i}: {step}")
        result = Runner.run_sync(executor, f"已完成的内容：\n{done or '（无）'}\n\n当前步骤：{step}", max_turns=10)
        done += f"[步骤{i}] {result.final_output}\n"
        print(f"  -> {result.final_output[:80]}...")

    # 第三步：汇总
    print("\n--- [Summarizer] 汇总 ---")
    final = Runner.run_sync(summarizer, f"任务：{TASK}\n\n执行记录：\n{done}").final_output
    print("\n--- 最终规划 ---")
    print(final)


if __name__ == "__main__":
    main()