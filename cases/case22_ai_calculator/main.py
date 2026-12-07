"""
案例22：AI 计算器
目标：给 Agent 四个基础运算工具（add/subtract/multiply/divide），
强制所有算术都必须通过工具调用完成，严禁模型自己口算，
用来演示"工具是外部确定性能力，模型只负责调度"这个核心心智模型。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agents import Agent, Runner, function_tool
from common.env import default_model, load_env

load_env()


@function_tool
def add(a: float, b: float) -> float:
    """计算 a + b。

    Args:
        a: 第一个加数。
        b: 第二个加数。
    """
    return a + b


@function_tool
def subtract(a: float, b: float) -> float:
    """计算 a - b。

    Args:
        a: 被减数。
        b: 减数。
    """
    return a - b


@function_tool
def multiply(a: float, b: float) -> float:
    """计算 a * b。

    Args:
        a: 第一个乘数。
        b: 第二个乘数。
    """
    return a * b


@function_tool
def divide(a: float, b: float) -> float:
    """计算 a / b。

    Args:
        a: 被除数。
        b: 除数，不能为 0。
    """
    if b == 0:
        raise ValueError("除数不能为 0")
    return a / b


agent = Agent(
    name="CalculatorBot",
    instructions=(
        "你是一个计算器助手。用户会给你一个算术表达式。\n"
        "严禁自己心算或直接给出结果，任何加减乘除都必须通过调用 add/subtract/multiply/divide "
        "工具完成，哪怕是看起来很简单的运算。\n"
        "如果表达式包含多步运算，按运算优先级（先乘除后加减，括号优先）拆解成多次工具调用，"
        "每一步都用上一步工具返回的结果作为下一步的输入。\n"
        "所有工具都调用完成后，再把最终结果和计算过程简要解释给用户。"
    ),
    tools=[add, subtract, multiply, divide],
    model=default_model(),
)


def main() -> None:
    expression = "12 * (7 + 3) - 45 / 9"
    result = Runner.run_sync(agent, f"请帮我计算：{expression}")
    print(result.final_output)


if __name__ == "__main__":
    main()
