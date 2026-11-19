"""
案例：结构化输出
目标：让模型直接输出 Pydantic 对象（with_structured_output），不靠正则/文本解析。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from common.env import load_env

load_env()


class OrderInfo(BaseModel):
    """从用户消息里抽取的订单关键信息。"""
    product: str = Field(description="商品名")
    quantity: int = Field(description="购买数量")
    city: str = Field(description="收货城市")
    urgent: bool = Field(description="是否加急")


def main() -> None:
    model = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )

    # with_structured_output：把 Pydantic 类转成 JSON Schema 约束模型输出，
    # 返回值直接是 OrderInfo 实例（走的是模型的 tool_calls / json mode 能力）。
    extractor = model.with_structured_output(OrderInfo)

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "你是订单信息抽取器，从用户的话里抽取字段。"),
            ("human", "{text}"),
        ]
    )
    chain = prompt | extractor

    msg = "帮我下单：上海发 3 台空气净化器，今天就要，急用！"
    info = chain.invoke({"text": msg})
    print("类型：", type(info))
    print("商品：", info.product)
    print("数量：", info.quantity)
    print("城市：", info.city)
    print("加急：", info.urgent)


if __name__ == "__main__":
    main()
