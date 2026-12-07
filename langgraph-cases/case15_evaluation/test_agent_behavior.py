"""第二层测试：真调模型，断言行为/结构，不断言文字。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pytest
from langchain_core.messages import HumanMessage

from core import OrderSummary, ask_shipping, guarded_ask, summary_agent

pytestmark = pytest.mark.llm


def test_shipping_agent_calls_tool_not_guesses():
    assert "8" in ask_shipping("我买了50元的东西，运费多少？")


def test_shipping_agent_recognizes_free_shipping():
    answer = ask_shipping("我买了120元的东西，需要付运费吗？")
    assert "免运费" in answer or "0" in answer


def test_summary_agent_output_schema():
    result = summary_agent.invoke({"messages": [HumanMessage(content="订单金额120元，运费0元")]})
    summary = result["structured_response"]
    assert isinstance(summary, OrderSummary)
    assert summary.order_amount == 120
    assert summary.free_shipping is True


def test_guardrail_blocks_off_topic_question():
    answer = guarded_ask("帮我写一首关于秋天的诗")
    assert "不在服务范围内" in answer


def test_guardrail_allows_on_topic_question():
    assert "8" in guarded_ask("我买了50元的东西，运费多少？")
