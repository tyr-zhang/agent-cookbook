"""
范式2：Plan-and-Execute（LangGraph 版）
Planner 用 response_format 输出结构化计划；Executor 是带工具的 ReAct Agent，
外层 Python for 循环逐步执行计划；Summarizer 汇总。

运行: uv run python langgraph-cases/case20_reasoning_paradigms/plan_execute.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field

from shared import TASK, TOOLS, build_model


class Plan(BaseModel):
    steps: list[str] = Field(min_length=2, description="按顺序执行的步骤，每步一句话")


planner = create_agent(
    build_model(),
    system_prompt="你是规划专家。把差旅任务分解成 3-6 个顺序步骤，每步只做一件事。只输出计划，不要执行。",
    response_format=Plan,
)

executor = create_agent(
    build_model(),
    tools=TOOLS,
    system_prompt="你是执行助手。调用工具完成当前步骤，两三句话汇报并保留关键数据（价格/时间/地点）。",
)

summarizer = create_agent(
    build_model(),
    system_prompt="根据执行记录输出最终差旅规划：往返航班、酒店、日程、总花费（不超过预算）。",
)


def main() -> None:
    print("=" * 60)
    print("范式2：Plan-and-Execute —— 先规划，后执行\n")
    print(f"任务: {TASK}\n")

    print("--- [Planner] 制定计划 ---")
    result = planner.invoke({"messages": [HumanMessage(content=TASK)]})
    plan: Plan = result["structured_response"]
    for i, step in enumerate(plan.steps, 1):
        print(f"  步骤{i}: {step}")

    print("\n--- [Executor] 逐步执行 ---")
    done = ""
    for i, step in enumerate(plan.steps, 1):
        print(f"\n  == 执行步骤{i}: {step}")
        r = executor.invoke({"messages": [HumanMessage(content=f"已完成：\n{done or '（无）'}\n\n当前步骤：{step}")]})
        answer = r["messages"][-1].content
        done += f"[步骤{i}] {answer}\n"
        print(f"  -> {answer[:80]}...")

    print("\n--- [Summarizer] 汇总 ---")
    final = summarizer.invoke({"messages": [HumanMessage(content=f"任务：{TASK}\n\n执行记录：\n{done}")]})
    print("\n--- 最终规划 ---")
    print(final["messages"][-1].content)


if __name__ == "__main__":
    main()
