"""
案例：批量数据转换管道（LangGraph 版）
目标：用图的节点做"提取 -> 校验 -> 分流"，坏数据进隔离区，不拖垮整批。

对照 cases/case18_data_transform：主线用 output_type + 逐条 Runner；
这里用 create_agent 的 response_format（结构化输出）+ StateGraph 的条件边做合格/失败分流。
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from enum import Enum
from typing import Annotated, TypedDict

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field, field_validator

from common.env import load_env

load_env()

RAW_TICKETS = [
    {"id": "T-001", "text": "系统崩了，完全打不开，非常紧急！"},
    {"id": "T-002", "text": "想问下怎么修改绑定手机号"},
    {"id": "T-003", "text": "今天天气真不错，哈哈"},  # 无效工单，应隔离
]


class TicketCategory(str, Enum):
    BUG = "bug"
    HOWTO = "howto"
    OTHER = "other"


class TicketInfo(BaseModel):
    category: TicketCategory
    priority: int = Field(ge=1, le=5)
    summary: str

    @field_validator("summary")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("summary 不能为空")
        return v


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


extractor = create_agent(
    build_model(),
    system_prompt="从工单文本提取结构化信息：category 只能是 bug/howto/other，priority 1-5，summary 一句话概括。",
    response_format=TicketInfo,
)


class State(TypedDict):
    ticket_id: str
    raw: str
    messages: Annotated[list, add_messages]
    result: dict
    status: str


def extract(state: State) -> dict:
    result = extractor.invoke({"messages": [HumanMessage(content=f"工单内容：{state['raw']}")]})
    info: TicketInfo = result["structured_response"]
    return {"result": {**info.model_dump(mode="json"), "id": state["ticket_id"]}}


def validate(state: State) -> dict:
    # 业务规则兜底：模型归为 other 的视为无效工单，进隔离区
    status = "failed" if state["result"]["category"] == TicketCategory.OTHER.value else "ok"
    return {"status": status}


def route(state: State) -> str:
    return state["status"]


def main() -> None:
    g = StateGraph(State)
    g.add_node("extract", extract)
    g.add_node("validate", validate)
    g.add_edge(START, "extract")
    g.add_edge("extract", "validate")
    g.add_conditional_edges("validate", route, {"ok": END, "failed": END})
    graph = g.compile()

    ok, failed = [], []
    for ticket in RAW_TICKETS:
        result = graph.invoke({"ticket_id": ticket["id"], "raw": ticket["text"], "messages": [], "result": {}, "status": ""})
        if result["status"] == "ok":
            ok.append(result["result"])
        else:
            failed.append({"id": ticket["id"], "raw": ticket["text"], "error": "非工单内容，归入隔离区"})

    if failed:
        Path("failed.json").write_text(json.dumps(failed, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== 成功记录 ===")
    for row in ok:
        print(row)
    print(f"\n=== 汇总 ===\n总数 {len(RAW_TICKETS)}，成功 {len(ok)}，失败 {len(failed)}（已写入 failed.json）")


if __name__ == "__main__":
    main()
