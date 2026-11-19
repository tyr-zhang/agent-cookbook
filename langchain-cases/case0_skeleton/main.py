"""
案例：LangChain 骨架
目标：用 LangChain 最少的代码跑通一个 Agent 的最小闭环——创建模型，执行一次对话。
"""

import sys
from pathlib import Path

# 把仓库根目录加入 sys.path，这样才能 import common（各案例共用的小工具）。
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()


def main() -> None:
    import os

    # 走内部网关时 base_url / model 从 .env 读取；ChatOpenAI 是 LangChain 调用聊天模型的统一入口。
    model = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )
    # LangChain 里一切对话都是 Message 列表：HumanMessage 是用户输入。
    response = model.invoke([HumanMessage(content="用一句话介绍一下你自己。")])
    print(response.content)


if __name__ == "__main__":
    main()
