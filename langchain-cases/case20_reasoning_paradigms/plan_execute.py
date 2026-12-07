"""
范式2：Plan-and-Execute（LangChain 版）—— 先规划，后执行
Planner 用 with_structured_output 输出结构化计划（不调工具）；
Executor 拿计划逐步调用工具；Summarizer 汇总。计划显式、可审计。

运行: uv run python langchain-cases/case20_reasoning_paradigms/plan_execute.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from shared import TASK, build_model, run_with_tools


class Plan(BaseModel):
    steps: list[str] = Field(min_length=2, description="按顺序执行的步骤，每步一句话")


planner = (
    ChatPromptTemplate.from_messages(
        [
            ("system", "你是规划专家。把差旅任务分解成 3-6 个顺序步骤，每步只做一件事。只输出计划，不要执行。"),
            ("human", "{task}"),
        ]
    )
    | build_model().with_structured_output(Plan)
)


def main() -> None:
    print("=" * 60)
    print("范式2：Plan-and-Execute —— 先规划，后执行\n")
    print(f"任务: {TASK}\n")

    print("--- [Planner] 制定计划 ---")
    plan: Plan = planner.invoke({"task": TASK})
    for i, step in enumerate(plan.steps, 1):
        print(f"  步骤{i}: {step}")

    print("\n--- [Executor] 逐步执行 ---")
    done = ""
    for i, step in enumerate(plan.steps, 1):
        print(f"\n  == 执行步骤{i}: {step}")
        result = run_with_tools(
            "你是执行助手。调用所需工具完成当前步骤，用两三句话汇报，保留关键数据（价格/时间/地点）。",
            f"已完成的内容：\n{done or '（无）'}\n\n当前步骤：{step}",
        )
        done += f"[步骤{i}] {result}\n"
        print(f"  -> {result[:80]}...")

    print("\n--- [Summarizer] 汇总 ---")
    final = build_model().invoke(
        [
            ("system", "根据执行记录，输出最终差旅规划：往返航班、酒店、日程、总花费（不超过预算）。"),
            ("human", f"任务：{TASK}\n\n执行记录：\n{done}"),
        ]
    )
    print("\n--- 最终规划 ---")
    print(final.content)


if __name__ == "__main__":
    main()
