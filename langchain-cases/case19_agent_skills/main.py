"""
案例：Agent Skills —— 领域知识按需加载（LangChain 版）
目标：不把全部 SOP 塞进 system prompt，而是只放一个"技能索引"，
模型按需用 list_skills / read_skill 工具加载完整知识（Claude Code Skill 机制复刻）。

技能文件直接复用主线 cases/case19_agent_skills/skills（相对路径），不重复维护。

对照 cases/case19_agent_skills：主线用 @function_tool + Agent instructions；
这里用 @tool + bind_tools 手动工具循环，机制相同。
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()

# 复用主线的技能文件，避免重复维护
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
    """列出当前可用的技能清单（只有名字和一句话描述）。先看这个，再决定读哪个。"""
    print("  [工具] list_skills")
    return "\n".join(f"- {s['name']}: {s['description']}" for s in _load_skills().values())


@tool
def read_skill(name: str) -> str:
    """读取指定技能的完整内容（标准作业流程）。name 必须是 list_skills 里的名字。"""
    print(f"  [工具] read_skill({name})")
    skills = _load_skills()
    if name not in skills:
        return f"没有叫 {name} 的技能，可用: {', '.join(skills)}"
    return skills[name]["body"]


def build_model() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
        temperature=0,
    )


SYSTEM_PROMPT = (
    "你是电商客服。你掌握若干内部技能（SOP 文档），但不要凭记忆回答政策/流程类问题：\n"
    "1. 遇到政策、退款、物流异常、VIP 权益等问题，先调用 list_skills 查看有什么技能\n"
    "2. 用 read_skill 读取相关技能的完整内容\n"
    "3. 严格按照技能文档里的流程和话术回答\n"
    "普通闲聊或与政策无关的问题直接回答，不要乱加载技能。"
)


def chat(user_input: str) -> None:
    print(f"\n用户: {user_input}")
    tools = [list_skills, read_skill]
    model = build_model().bind_tools(tools)
    tool_map = {t.name: t for t in tools}
    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=user_input)]
    for _ in range(10):
        ai: AIMessage = model.invoke(messages)
        messages.append(ai)
        if not ai.tool_calls:
            break
        for tc in ai.tool_calls:
            result = tool_map[tc["name"]].invoke(tc["args"])
            messages.append(ToolMessage(content=result, tool_call_id=tc["id"]))
    print(f"客服: {messages[-1].content}")


def main() -> None:
    chat("你们家卖手机吗？")  # 普通问题，不加载技能
    chat("我买了个耳机想退款，8000 块的，多久能到账？")  # 应触发 refund_policy
    chat("我是 VIP 吧？我有什么专属权益？")  # 应触发 vip_service
    chat("我的快递显示签收了但我没收到，怎么办？")  # 应触发 logistics_escalation


if __name__ == "__main__":
    main()
