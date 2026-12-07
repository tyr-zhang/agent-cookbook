"""
案例：AI 计算器（LangGraph 版）
目标：四个基础运算工具 + 严禁模型心算——模型只负责调度，计算由确定性工具完成。

对照 cases/case22_ai_calculator：主线 @function_tool + Agent + Runner；
这里 @tool + create_agent，图的 tools 节点执行工具并回填，消息轨迹可查。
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
def add(a: float, b: float) -> float:
    """计算 a + b。"""
    return a + b


@tool
def subtract(a: float, b: float) -> float:
    """计算 a - b。"""
    return a - b


@tool
def multiply(a: float, b: float) -> float:
    """计算 a * b。"""
    return a * b


@tool
def divide(a: float, b: float) -> float:
    """计算 a / b。b 不能为 0。"""
    if b == 0:
        raise ValueError("除数不能为 0")
    return a / b


SYSTEM_PROMPT = (
    "你是一个计算器助手。用户会给你一个算术表达式。\n"
    "严禁自己心算或直接给出结果，任何加减乘除都必须通过调用 add/subtract/multiply/divide 工具完成，"
    "哪怕看起来很简单。\n"
    "多步运算按优先级（括号优先，先乘除后加减）拆解成多次工具调用，"
    "每一步用上一步结果作为下一步输入。\n"
    "全部算完后再简要说明结果和过程。"
)


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


def main() -> None:
    agent = create_agent(build_model(), tools=[add, subtract, multiply, divide], system_prompt=SYSTEM_PROMPT)
    expression = "12 * (7 + 3) - 45 / 9"
    result = agent.invoke({"messages": [HumanMessage(content=f"请帮我计算：{expression}")]})

    print(f"表达式：{expression}\n")
    step = 0
    for m in result["messages"]:
        for tc in getattr(m, "tool_calls", []):
            step += 1
            print(f"  步骤{step}: {tc['name']}({', '.join(str(v) for v in tc['args'].values())})")
    print("\n--- 消息轨迹 ---")
    for m in result["messages"]:
        print(f"[{m.type}] {str(getattr(m, 'content', ''))[:120]}")
    print("\n--- 最终回答 ---")
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
