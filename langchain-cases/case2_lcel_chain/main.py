"""
案例：LCEL（LangChain Expression Language）
目标：用 "|" 把 prompt、model、输出解析器组装成一条流水线——LangChain 最核心的组合语法。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )


def main() -> None:
    # 1) Prompt 模板：带变量的消息模板，比手拼 f-string 更规范（自动管理 System/Human 角色）。
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "你是起名大师，只输出名字本身，不要任何解释。"),
            ("human", "给一个做{product}的公司起个中文名，风格{style}。"),
        ]
    )
    model = build_model()
    parser = StrOutputParser()  # 从 AIMessage 里剥出纯文本

    # 2) LCEL：用 | 把三个 Runnable 串成一条链。invoke 时数据从左流到右。
    chain = prompt | model | parser

    # 3) 链也是 Runnable：支持 batch（并发）、stream、异步等所有标准接口。
    print(chain.invoke({"product": "智能音箱", "style": "科技感"}))
    print("--- batch 并发 3 个 ---")
    for name in chain.batch(
        [
            {"product": "奶茶店", "style": "可爱"},
            {"product": "网络安全", "style": "严肃"},
            {"product": "宠物医院", "style": "温暖"},
        ]
    ):
        print(name)


if __name__ == "__main__":
    main()
