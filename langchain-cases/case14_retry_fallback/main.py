"""
案例：重试与降级策略（LangChain 版）
目标：应对不可靠的模型调用——
  1. 自动重试：`with_retry` 给 Runnable 加指数退避重试；
  2. 手动降级：主模型彻底失败后换备用模型再试，保证"宁可降级也不挂掉"。

LCEL 里重试是模型 Runnable 的一个装饰器，降级是一个 fallback Runnable——都是可组合的积木。
对照 cases/case14_retry_fallback：主线用 ModelSettings(retry=ModelRetrySettings(...))，
这里用 with_retry，思路一致但落在 Runnable 层。
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()

PROMPT = ChatPromptTemplate.from_messages([("human", "用一句话介绍你自己。")])


def build_model(model: str | None = None) -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=model or os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        timeout=20,
    )


def demo_auto_retry() -> None:
    print("=== 1. 自动重试 ===")
    # with_retry：单次调用失败（超时/5xx）后自动重试，指数退避避免立刻重打把网关打得更崩。
    chain = (
        PROMPT
        | build_model().with_retry(stop_after_attempt=3, wait_exponential_jitter=True)
        | StrOutputParser()
    )
    t0 = time.time()
    print(chain.invoke({}))
    print(f"(耗时 {time.time() - t0:.1f}s)")


def demo_manual_fallback() -> None:
    print("\n=== 2. 手动降级：主模型不行就换备用模型 ===")
    primary = PROMPT | build_model("hy4-does-not-exist") | StrOutputParser()
    fallback = PROMPT | build_model(os.getenv("DEFAULT_MODEL") or "gpt-4o-mini") | StrOutputParser()

    # RunnableLambda 里 try/except，失败就切到备用链——这就是"降级"的最小实现。
    resilient = RunnableLambda(lambda _: invoke_with_fallback(primary, fallback))
    print(resilient.invoke({}))


def invoke_with_fallback(primary, fallback) -> str:
    try:
        return f"[主模型成功] {primary.invoke({})}"
    except Exception as e:
        # 真实项目里可按需只捕获 APITimeoutError / APIError 等特定类型。
        print(f"[主模型失败 {type(e).__name__}] 降级到备用模型")
        return f"[备用模型成功] {fallback.invoke({})}"


def main() -> None:
    demo_auto_retry()
    demo_manual_fallback()


if __name__ == "__main__":
    main()
