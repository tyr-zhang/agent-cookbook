"""
案例：MCP 工具接入（LangChain 版）
目标：不自己写 @tool，而是把 Agent 接到一个 MCP（Model Context Protocol）服务器，
直接复用服务器暴露的工具——服务器可以是别人写的、别的语言写的，客户端不关心内部实现。

LangChain 没有内置 MCP -> Tool 适配器（惯用法是 langchain-mcp-adapters，
但本案例刻意不加依赖）：用 mcp 客户端枚举工具，再用 StructuredTool.from_function
把每个 MCP 工具适配成 LangChain 工具。这个小桥接就是适配器做的事。

对照 cases/case11_mcp_tools：主线用 MCPServerStdio + Agent(mcp_servers=[...])，SDK 内部做了同样的事。
"""

import asyncio
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import create_model

from common.env import load_env

load_env()

SERVER_SCRIPT = Path(__file__).parent / "mcp_server.py"


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )


def adapt_mcp_tool(mcp_tool, loop: asyncio.AbstractEventLoop, session_holder: list) -> StructuredTool:
    """把一个 MCP 工具适配成 LangChain 工具。

    mcp 客户端是异步的，而 LangChain 的工具 invoke 是同步的：
    用 run_coroutine_threadsafe 把异步调用丢给后台事件循环，再阻塞等结果。
    这就是对照主线 MCPServerStdio 内部替你做的事。
    """
    schema = mcp_tool.input_schema or {"type": "object", "properties": {}}
    type_map = {"string": str, "integer": int, "number": float, "boolean": bool}
    fields = {
        name: (type_map.get(spec.get("type", "string"), str), ...)
        for name, spec in schema.get("properties", {}).items()
    }
    ArgsModel = create_model(f"{mcp_tool.name}Args", **fields)

    def call(**kwargs) -> str:
        fut = asyncio.run_coroutine_threadsafe(
            session_holder[0].call_tool(mcp_tool.name, kwargs), loop
        )
        result = fut.result(timeout=30)
        return "\n".join(part.text for part in result.content if hasattr(part, "text"))

    return StructuredTool.from_function(
        func=call,
        name=mcp_tool.name,
        description=mcp_tool.description or "",
        args_schema=ArgsModel,
    )


async def serve(loop: asyncio.AbstractEventLoop, session_holder: list, ready: threading.Event, stop_event: asyncio.Event) -> None:
    """在后台线程的事件循环里维持 MCP session，直到主线程结束。"""
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER_SCRIPT)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            session_holder.append(session)
            # 先枚举工具，适配后放进 holder，通知主线程可以继续
            tools = (await session.list_tools()).tools
            session_holder.append([adapt_mcp_tool(t, loop, session_holder) for t in tools])
            ready.set()
            # 保持 session 存活，直到主线程通知退出
            await stop_event.wait()


def main() -> None:
    loop = asyncio.new_event_loop()
    stop_event = asyncio.Event()
    session_holder: list = []
    ready = threading.Event()
    thread = threading.Thread(target=lambda: (asyncio.set_event_loop(loop), loop.run_until_complete(serve(loop, session_holder, ready, stop_event))), daemon=True)
    thread.start()
    ready.wait(timeout=30)

    tools = session_holder[1]
    print("MCP 服务器提供的工具:", [t.name for t in tools], "\n")

    model_with_tools = build_model().bind_tools(tools)
    tool_map = {t.name: t for t in tools}

    for question in ("你们的退货政策是什么？", "现在服务器时间是多少？"):
        messages = [
            SystemMessage(content="你是客服助手。涉及 FAQ 用 search_faq；需要当前时间用 get_server_time。"),
            HumanMessage(content=question),
        ]
        ai: AIMessage = model_with_tools.invoke(messages)
        messages.append(ai)
        for tc in ai.tool_calls:
            print(f"  [MCP 工具] {tc['name']} {tc['args']}")
            result = tool_map[tc["name"]].invoke(tc["args"])
            messages.append(ToolMessage(content=result, tool_call_id=tc["id"]))
        final = model_with_tools.invoke(messages)
        print(f"Q: {question}\nA: {final.content}\n")

    # 通知后台任务正常退出，让 MCP session 的 async with 走完清理流程
    loop.call_soon_threadsafe(stop_event.set)
    thread.join(timeout=10)


if __name__ == "__main__":
    main()
