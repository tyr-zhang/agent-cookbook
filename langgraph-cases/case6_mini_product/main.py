"""
案例：综合实战——订单客服智能体
目标：把前面学的核心能力串成一个完整产品形态：
  记忆(checkpointer) + 工具(create_agent 内置循环) + 人机审批(interrupt) + 结构化输出。

场景：电商订单客服。用户可以查订单、申请退款；退款是高风险操作，需要人工审批。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command, interrupt

from common.env import load_env

load_env()

# 模拟订单库（真实项目在数据库/上游服务里）
ORDERS = {
    "1001": {"item": "蓝牙耳机", "amount": 299, "status": "已签收 3 天"},
    "1002": {"item": "机械键盘", "amount": 599, "status": "配送中"},
}


@tool
def query_order(order_id: str) -> str:
    """查询订单状态。

    Args:
        order_id: 订单编号，例如"1001"。
    """
    order = ORDERS.get(order_id)
    return str(order) if order else f"没有找到订单 {order_id}"


@tool
def request_refund(order_id: str, reason: str) -> str:
    """申请退款（高风险操作，需要人工审批）。

    Args:
        order_id: 订单编号。
        reason: 退款原因。
    """
    order = ORDERS.get(order_id)
    if not order:
        return f"没有找到订单 {order_id}"

    # 高风险分支：interrupt 冻结执行，抛给人工。恢复时拿到审批结论。
    decision = interrupt(
        {
            "action": "退款审批",
            "order": order,
            "reason": reason,
            "提示": "人工审批：传 True 批准 / False 驳回",
        }
    )
    if decision:
        return f"退款已批准：{order['item']} {order['amount']} 元将在 3 个工作日内原路退回。"
    return "退款申请已被人工驳回。"


def main() -> None:
    model = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )
    agent = create_agent(
        model,
        tools=[query_order, request_refund],
        system_prompt="你是电商订单客服。查订单用 query_order，申请退款用 request_refund，用中文简洁回答。",
        checkpointer=MemorySaver(),  # 记忆：多轮对话共享状态
    )
    config = {"configurable": {"thread_id": "order-session-001"}}

    # ---- 第1轮：普通查单，直接走完 ----
    r = agent.invoke({"messages": [HumanMessage(content="我的订单 1001 到哪了？")]}, config)
    print("第1轮：", r["messages"][-1].content)

    # ---- 第2轮：申请退款 -> 工具内部 interrupt，执行暂停 ----
    r = agent.invoke(
        {"messages": [HumanMessage(content="耳机有杂音，帮我把订单 1001 退了吧。")]}, config
    )
    # 有 __interrupt__ 说明图停在了人工审批点
    if r.get("__interrupt__"):
        info = r["__interrupt__"][0].value
        print("\n[图已暂停] 人工审批项：", info)

        # 模拟审批员在后台看到申请，批准。Command(resume) 从断点继续，
        # 之前的对话、工具调用上下文都还在（checkpointer 的功劳）。
        print("[审批员] 批准\n")
        r = agent.invoke(Command(resume=True), config)
        print("第2轮：", r["messages"][-1].content)

    # ---- 第3轮：验证记忆还在（新一句"刚才那个订单"能被理解） ----
    r = agent.invoke({"messages": [HumanMessage(content="刚才那个订单的退款多久到账？")]}, config)
    print("第3轮：", r["messages"][-1].content)


if __name__ == "__main__":
    main()
