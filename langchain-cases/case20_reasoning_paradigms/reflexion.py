"""
范式3：Reflexion —— 生成 -> 评审 -> 按反馈改进（LangChain 版）
Generator 先出草稿，Critic 结构化评审并指出问题，Generator 按反馈重写，
循环直到评审通过或达到最大轮次。

运行: uv run python langchain-cases/case20_reasoning_paradigms/reflexion.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel

from shared import TASK, build_model, run_with_tools


class Review(BaseModel):
    passed: bool
    feedback: str


critic = (
    ChatPromptTemplate.from_messages(
        [
            ("system", "你是严格评审。检查差旅规划是否满足：往返航班、酒店、每日日程、总花费<=3000。不合格给出具体改进意见。"),
            ("human", "任务：{task}\n\n待评审方案：\n{draft}"),
        ]
    )
    | build_model().with_structured_output(Review)
)


def main() -> None:
    print("=" * 60)
    print("范式3：Reflexion —— 生成 -> 评审 -> 改进\n")
    print(f"任务: {TASK}\n")

    draft = ""
    for round_no in range(1, 4):
        print(f"\n--- 第 {round_no} 轮生成 ---")
        feedback_section = f"\n评审意见：{review.feedback}\n请按意见改进。" if round_no > 1 else ""
        draft = run_with_tools(
            "你是差旅规划助手。查询所需信息后给出完整规划。",
            f"任务：{TASK}{feedback_section}",
        )
        print(draft[:300], "...")

        review: Review = critic.invoke({"task": TASK, "draft": draft})
        print(f"[评审] passed={review.passed}, feedback={review.feedback}")
        if review.passed:
            break

    print("\n--- 最终方案 ---")
    print(draft)


if __name__ == "__main__":
    main()
