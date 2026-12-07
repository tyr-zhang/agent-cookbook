"""
案例：Agent Skills —— 领域知识按需加载（LangGraph 版）
system prompt 只放路由规则，模型按需用 list_skills/read_skill 加载完整 SOP。
技能文件复用主线 cases/case19_agent_skills/skills，不重复维护。

对照 cases/case19_agent_skills：主线 @function_tool + Agent；
这里 @tool + create_agent，Skills 机制与框架无关。
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()

SKILLS_DIR = Path(__file__).resolve().parents[2] / "cases" / "case19_agent_skills" / "skills"


def _parse_skill(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    if not m:
        return {"name": path.parent.name, "description": "", "body": text}
    meta, body = m.group(1), m.group(2)
    name = re.search(r"^name:\s*(.+)$", meta, re.MULTILINE)
    desc = re.search(r"^description:\s*(.+)$", meta, re.MULTILINE)
    return {
        "name": name.group(1).strip() if name else path.parent.name,
        "description": desc.group(1).strip() if desc else "",
        "body": body.strip(),
    }


def _load_skills() -> dict[str, dict]:
    return {
        s["name"]: s
        for s in (_parse_skill(p / "SKILL.md") for p in sorted(SKILLS_DIR.iterdir()) if p.is_dir())
    }


@tool
def list_skills() -> str:
    """列出可用技能清单（名字 + 一句话描述）。先看这个，再决定读哪个。"""
    print("  [工具] list_skills")
    return "\n".join(f"- {s['name']}: {s['description']}" for s in _load_skills().values())


@tool
def read_skill(name: str) -> str:
    """读取指定技能的完整内容（标准作业流程）。"""
    print(f"  [工具] read_skill({name})")
    skills = _load_skills()
    if name not in skills:
        return f"没有叫 {name} 的技能，可用: {', '.join(skills)}"
    return skills[name]["body"]


SYSTEM_PROMPT = (
    "你是电商客服。掌握若干内部技能（SOP 文档），但不要凭记忆回答政策/流程类问题：\n"
    "1. 遇到政策、退款、物流异常、VIP 权益问题，先调用 list_skills\n"
    "2. 用 read_skill 读取相关技能完整内容\n"
    "3. 严格按技能文档回答\n"
    "普通闲聊直接回答，不要乱加载技能。"
)


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


def main() -> None:
    agent = create_agent(build_model(), tools=[list_skills, read_skill], system_prompt=SYSTEM_PROMPT)
    for q in (
        "你们家卖手机吗？",
        "我买了个耳机想退款，8000 块的，多久能到账？",
        "我是 VIP 吧？我有什么专属权益？",
        "我的快递显示签收了但我没收到，怎么办？",
    ):
        result = agent.invoke({"messages": [HumanMessage(content=q)]})
        print(f"\n用户: {q}")
        for m in result["messages"]:
            if getattr(m, "tool_calls", None):
                print(f"  [工具调用] {[tc['name'] for tc in m.tool_calls]}")
        print(f"客服: {result['messages'][-1].content}")


if __name__ == "__main__":
    main()
