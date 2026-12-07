"""
第二层测试：真的调用模型，验证"行为"而不是"文字"。
慢、吃 token，用 pytest -m llm 单独挑出来跑。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pytest

from core import (
    GuardrailTripwire,
    OrderSummary,
    ask_shipping,
    guarded_ask,
    summary_chain,
)

pytestmark = pytest.mark.llm


def test_shipping_agent_calls_tool_not_guesses():
    """断言行为：回答里必须出现工具算出的真实数字（8元），不断言措辞。"""
    answer = ask_shipping("我买了50元的东西，运费多少？")
    assert "8" in answer


def test_shipping_agent_recognizes_free_shipping():
    answer = ask_shipping("我买了120元的东西，需要付运费吗？")
    assert "免运费" in answer or "0" in answer


def test_summary_agent_output_schema():
    """断言结构：output_type 的字段类型与取值，不断言文案。"""
    summary: OrderSummary = summary_chain.invoke({"input": "订单金额120元，运费0元"})
    assert isinstance(summary, OrderSummary)
    assert summary.order_amount == 120
    assert summary.free_shipping is True


def test_guardrail_blocks_off_topic_question():
    with pytest.raises(GuardrailTripwire):
        guarded_ask("帮我写一首关于秋天的诗")


def test_guardrail_allows_on_topic_question():
    """正常问题不能被误拦——避免护栏太敏感把正常用户挡在门外。"""
    assert "8" in guarded_ask("我买了50元的东西，运费多少？")
