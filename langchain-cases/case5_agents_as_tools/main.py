"""
案例：子 Agent 作为工具（Agents as Tools，LangChain 版）
目标：把一个完整的"专家链"包装成一个工具，让主 Agent 按需调用——
多专家协作的最简形式：主 Agent 只看到工具的名称和描述，看不到子链内部。

LangChain 里链本身就是 Runnable，用 StructuredTool.from_function 包一层就能当工具用。
对照 cases/case5_agents_as_tools：主线用 agent.as_tool(tool_name, tool_description)；
这里手动包装，能看清 as_tool 背后其实就是"Runnable -> 工具 schema"的适配。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )


# ---- 子专家链：技术文档专家 ----
doc_expert = (
    ChatPromptTemplate.from_messages(
        [
            ("system", "你是技术文档专家。用简洁准确的要点回答技术问题。"),
            ("human", "{question}"),
        ]
    )
    | build_model()
    | StrOutputParser()
)

# ---- 把子链包装成工具 ----
ask_doc_expert = StructuredTool.from_function(
    func=lambda question: doc_expert.invoke({"question": question}),
    name="ask_doc_expert",
    description="当你需要技术文档、API 用法、编程概念方面的专家意见时调用。输入是一个技术问题。",
)


def main() -> None:
    model_with_tools = build_model().bind_tools([ask_doc_expert])

    messages = [
        SystemMessage(content="你是技术支持助理。涉及技术细节时，必须调用 ask_doc_expert 工具获取专家意见，再组织语言回答。"),
        HumanMessage(content="能给我讲讲 REST API 里 GET 和 POST 的区别吗？请用专家的视角说明。"),
    ]

    # 手动工具循环（同 case1_tools_basic）
    for _ in range(10):
        ai: AIMessage = model_with_tools.invoke(messages)
        messages.append(ai)
        if not ai.tool_calls:
            break
        for tc in ai.tool_calls:
            print(f"  [工具] {tc['name']} {tc['args']}")
            result = ask_doc_expert.invoke(tc["args"])
            messages.append(ToolMessage(content=result, tool_call_id=tc["id"]))

    print("--- 最终回答 ---")
    print(messages[-1].content)


if __name__ == "__main__":
    main()
