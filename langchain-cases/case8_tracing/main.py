"""
案例：可观测性（Tracing，LangChain 版）
目标：用自定义 BaseCallbackHandler 观察链的运行——chain / LLM / tool 的开始与结束事件
都会回调到我们自己的处理器，把事件打到日志里，而不依赖 LangSmith 云端。

对照 cases/case8_tracing：主线用 TracingProcessor + set_trace_processors 替换上报后端；
LangChain 的做法是把 callbacks 通过 config 传进去——同样是"可插拔的观察器"，接口形态不同。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
import time

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()


class LoggingHandler(BaseCallbackHandler):
    """最小回调处理器：打印 chain/LLM 的生命周期事件。

    真实项目里可以把这些事件写到文件、发 Kafka、推 Prometheus——
    这就是自建可观测性的入口，不需要把数据交给第三方。
    on_tool_start/on_tool_end 也会在链里有工具调用时触发。
    """

    def on_chain_start(self, serialized, inputs, **kwargs):
        print(f"[chain start] {kwargs.get('name', 'unnamed')}")

    def on_chain_end(self, outputs, **kwargs):
        print(f"[chain end]   {kwargs.get('name', 'unnamed')}")

    def on_llm_start(self, serialized, prompts, **kwargs):
        print(f"  [llm start] {kwargs.get('name', 'ChatOpenAI')}")

    def on_llm_end(self, response, **kwargs):
        print(f"  [llm end]   {kwargs.get('name', 'ChatOpenAI')}")


def main() -> None:
    model = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )
    chain = (
        ChatPromptTemplate.from_messages([("human", "用一句话解释什么是 API 网关。")])
        | model
        | StrOutputParser()
    )

    handler = LoggingHandler()
    t0 = time.time()
    result = chain.invoke({}, config={"callbacks": [handler]})
    print(f"\n最终回答: {result}")
    print(f"(耗时 {time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
