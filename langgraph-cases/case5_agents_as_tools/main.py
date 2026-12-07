"""
案例：子 Agent 作为工具（Agents as Tools，LangGraph 版）
目标：把编译好的 subgraph 包装成工具，让主 Agent 按需调用——
LangGraph 的 CompiledStateGraph 本身就是 Runnable，天然可以当工具用。

对照 cases/case5_agents_as_tools：主线用 agent.as_tool()；
这里用 StructuredTool.from_function 包 subgraph.invoke，看清 as_tool 背后的适配。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from common.env import load_env

load_env()


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


# ---- 子专家：一个编译好的 ReAct Agent（它本身有工具循环） ----
class DocQuestion(BaseModel):
    question: str = Field(description="要咨询的技术问题")


doc_expert = create_agent(
    build_model(),
    tools=[],
    system_prompt="你是技术文档专家。用简洁准确的要点回答技术问题。",
)


def ask_doc_expert(question: str) -> str:
    result = doc_expert.invoke({"messages": [HumanMessage(content=question)]})
    return result["messages"][-1].content


ask_doc_expert_tool = StructuredTool.from_function(
    func=ask_doc_expert,
    name="ask_doc_expert",
    description="需要技术文档、API 用法、编程概念的专家意见时调用。输入一个技术问题。",
    args_schema=DocQuestion,
)


def main() -> None:
    agent = create_agent(
        build_model(),
        tools=[ask_doc_expert_tool],
        system_prompt="你是技术支持助理。涉及技术细节必须调用 ask_doc_expert 工具获取专家意见，再组织语言回答。",
    )

    result = agent.invoke(
        {"messages": [HumanMessage(content="能给我讲讲 REST API 里 GET 和 POST 的区别吗？请用专家的视角说明。")]}
    )
    print("--- 消息轨迹 ---")
    for m in result["messages"]:
        tool_calls = getattr(m, "tool_calls", None)
        print(f"[{m.type}] {str(getattr(m, 'content', ''))[:120]}" + (f" tool_calls={[tc['name'] for tc in tool_calls]}" if tool_calls else ""))
    print("\n--- 最终回答 ---")
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
