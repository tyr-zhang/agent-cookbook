"""
案例：AI 计算器（LangChain 版）
目标：给链四个基础运算工具（add/subtract/multiply/divide），
强制所有算术必须通过工具调用完成，严禁模型自己口算——
展示"工具是外部确定性能力，模型只负责调度"。

对照 cases/case22_ai_calculator：主线用 @function_tool + Agent(tools=...) + Runner；
这里用 @tool + bind_tools + 手动工具循环（复用 case1_tools_basic 的模式），轨迹更透明。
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
    "每一步用上一步的结果作为下一步输入。\n"
    "全部算完后再把结果和过程简要说明。"
)


def main() -> None:
    model = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )
    tools = [add, subtract, multiply, divide]
    tool_map = {t.name: t for t in tools}
    model_with_tools = model.bind_tools(tools)

    expression = "12 * (7 + 3) - 45 / 9"
    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=f"请帮我计算：{expression}")]

    print(f"表达式：{expression}\n")
    step = 0
    for _ in range(20):
        ai: AIMessage = model_with_tools.invoke(messages)
        messages.append(ai)
        if not ai.tool_calls:
            break
        for tc in ai.tool_calls:
            step += 1
            result = tool_map[tc["name"]].invoke(tc["args"])
            print(f"  步骤{step}: {tc['name']}({', '.join(str(v) for v in tc['args'].values())}) = {result}")
            messages.append(ToolMessage(content=str(result), tool_call_id=tc["id"]))

    print("\n--- 最终回答 ---")
    print(messages[-1].content)


if __name__ == "__main__":
    main()
