"""
案例：MCP 工具接入（LangGraph 版）
目标：把 MCP 服务器的工具接进 create_agent——
用 mcp 客户端枚举工具、适配成 LangChain 工具，再传给 LangGraph Agent。

对照 cases/case11_mcp_tools：主线用 MCPServerStdio + Agent(mcp_servers=[...])；
这里手写适配层（与 LC case11 相同），体现 LangGraph 并不绑定 MCP，工具就是普通 Tool。
"""

import asyncio
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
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
        temperature=0,
    )


def adapt_mcp_tool(mcp_tool, loop, session_holder) -> StructuredTool:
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
        return "\n".join(p.text for p in fut.result(timeout=30).content if hasattr(p, "text"))

    return StructuredTool.from_function(
        func=call, name=mcp_tool.name, description=mcp_tool.description or "", args_schema=ArgsModel
    )


async def serve(loop, session_holder, ready: threading.Event, stop_event: asyncio.Event) -> None:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER_SCRIPT)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            session_holder.append(session)
            tools = (await session.list_tools()).tools
            session_holder.append([adapt_mcp_tool(t, loop, session_holder) for t in tools])
            ready.set()
            await stop_event.wait()


def main() -> None:
    loop = asyncio.new_event_loop()
    holder: list = []
    ready = threading.Event()
    stop_event = asyncio.Event()
    thread = threading.Thread(
        target=lambda: (asyncio.set_event_loop(loop), loop.run_until_complete(serve(loop, holder, ready, stop_event))),
        daemon=True,
    )
    thread.start()
    ready.wait(timeout=30)

    tools = holder[1]
    print("MCP 工具:", [t.name for t in tools], "\n")

    agent = create_agent(
        build_model(),
        tools=tools,
        system_prompt="你是客服助手。FAQ 用 search_faq；当前时间用 get_server_time。",
    )
    for q in ("你们的退货政策是什么？", "现在服务器时间是多少？"):
        result = agent.invoke({"messages": [HumanMessage(content=q)]})
        print(f"Q: {q}\nA: {result['messages'][-1].content}\n")

    loop.call_soon_threadsafe(stop_event.set)
    thread.join(timeout=10)


if __name__ == "__main__":
    main()
