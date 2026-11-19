"""
范式3：Reflexion —— 生成 -> 批评 -> 反思修复
Generator 先产出行程（带工具），Critic 专门挑毛病（预算超支/时间冲突/信息缺失），
不过关就把问题清单反馈给 Generator 修复，循环直到通过或到达上限。
运行: uv run python cases/case20_reasoning_paradigms/reflexion.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pydantic import BaseModel, Field

from agents import Agent, ModelSettings, Runner

from shared import TASK, default_model, get_weather, search_flights, search_hotels


class Review(BaseModel):
    """Critic 的评审结论。"""
    passed: bool = Field(description="规划是否合格（预算内、完整、无明显冲突）")
    issues: list[str] = Field(default_factory=list, description="发现的问题清单；通过时为空")


generator = Agent(
    name="Generator",
    instructions=(
        "你是差旅规划助手。需要信息就调用工具（航班/酒店/天气）。"
        "如果有上一轮的批评意见，必须逐条修复后再输出。"
        "输出完整规划：往返航班、酒店、每日日程、总花费明细和合计。"
    ),
    tools=[search_flights, search_hotels, get_weather],
    model=default_model(),
    model_settings=ModelSettings(temperature=0),
)

critic = Agent(
    name="Critic",
    instructions=(
        "你是严格的评审。检查这份差旅规划：\n"
        "1. 总花费是否算对、是否超预算 3000 元\n"
        "2. 往返航班/酒店/日程是否齐全，时间是否冲突\n"
        "3. 有没有明显的低级问题（比如只规划了单程）\n"
        "必要时可以调用工具核实价格。合格就 passed=true，否则列出具体问题。"
    ),
    tools=[search_flights, search_hotels, get_weather],
    output_type=Review,
    model=default_model(),
    model_settings=ModelSettings(temperature=0),
)

MAX_ROUNDS = 3


def main() -> None:
    print("=" * 60)
    print("范式3：Reflexion —— 生成 -> 批评 -> 反思修复\n")
    print(f"任务: {TASK}")

    feedback = ""
    for round_no in range(1, MAX_ROUNDS + 1):
        print(f"\n--- 第 {round_no} 轮 ---")
        print(f"[Generator] {'根据批评意见修复' if feedback else '生成初版'}...")
        gen_result = Runner.run_sync(generator, f"{TASK}\n\n上一轮批评意见：\n{feedback or '（无）'}", max_turns=20)
        plan_text = gen_result.final_output
        print(f"[Critic] 评审中...")
        review: Review = Runner.run_sync(critic, f"任务：{TASK}\n\n待评审的规划：\n{plan_text}", max_turns=10).final_output

        if review.passed:
            print(f"[Critic] 通过！（无遗留问题）")
            print("\n--- 最终规划 ---")
            print(plan_text)
            return
        print(f"[Critic] 不通过，问题:")
        for issue in review.issues:
            print(f"  - {issue}")
        feedback = "\n".join(f"- {i}" for i in review.issues)

    print("\n到达最大轮数，输出最后一版（仍带问题）：")
    print(plan_text)


if __name__ == "__main__":
    main()