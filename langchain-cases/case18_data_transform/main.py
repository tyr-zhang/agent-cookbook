"""
案例：批量数据转换管道（LangChain 版）
目标：把杂乱工单批量转成严格 schema——
  1. schema 用 Pydantic Enum / Field / field_validator 约束；
  2. `.batch()` 并发处理一批记录；
  3. 失败的记录进隔离区（failed.json），不拖垮整批；
  4. 最后输出汇总报告。

对照 cases/case18_data_transform：主线用 output_type + Runner.run_sync 逐条处理；
这里用 with_structured_output + batch，LCEL 原生支持并发批处理。
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from enum import Enum

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field, field_validator

from common.env import load_env

load_env()

RAW_TICKETS = [
    {"id": "T-001", "text": "系统崩了，完全打不开，非常紧急！"},
    {"id": "T-002", "text": "想问下怎么修改绑定手机号"},
    {"id": "T-003", "text": "今天天气真不错，哈哈"},  # 无效工单，应被隔离
]


class TicketCategory(str, Enum):
    BUG = "bug"
    HOWTO = "howto"
    OTHER = "other"


class TicketInfo(BaseModel):
    category: TicketCategory
    priority: int = Field(ge=1, le=5, description="优先级 1-5")
    summary: str

    @field_validator("summary")
    @classmethod
    def summary_not_empty(cls, v: str) -> str:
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


def build_chain():
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "从工单文本提取结构化信息。category 只能是 bug/howto/other；priority 1-5；summary 一句话概括。"),
            ("human", "工单内容：{text}"),
        ]
    )
    return prompt | build_model().with_structured_output(TicketInfo)


def main() -> None:
    chain = build_chain()
    # batch 并发处理，返回与输入等长的结果列表
    results = chain.batch([{"text": t["text"]} for t in RAW_TICKETS])

    ok, failed = [], []
    for ticket, info in zip(RAW_TICKETS, results):
        try:
            # 业务规则兜底：模型把无关内容归为 other 时，人工规则仍可判定为无效工单。
            # 真实项目里这层可以是任意校验逻辑——关键是"一条失败不影响整批"。
            if info.category == TicketCategory.OTHER:
                raise ValueError("非工单内容，归入隔离区")
            ok.append({"id": ticket["id"], **info.model_dump(mode="json")})
        except Exception as e:
            failed.append({"id": ticket["id"], "raw": ticket["text"], "error": str(e)})

    # 失败隔离区：不让一条坏数据拖垮整批
    if failed:
        Path("failed.json").write_text(json.dumps(failed, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== 成功记录 ===")
    for row in ok:
        print(row)
    print(f"\n=== 汇总 ===\n总数 {len(RAW_TICKETS)}，成功 {len(ok)}，失败 {len(failed)}（已写入 failed.json）")


if __name__ == "__main__":
    main()
