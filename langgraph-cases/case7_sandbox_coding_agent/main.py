"""
案例：沙盒编程 Agent（安全执行环境）
目标：给 Agent 配上"读写文件 + 执行命令"的工具，让它在一个受限沙盒目录里自主完成
编程任务（写码 -> 运行 -> 看报错 -> 修复），并且：
  1. 文件操作被限制在 workspace/ 内（../ 逃逸直接拒绝）
  2. 危险命令（rm/网络类）执行前 interrupt() 暂停，人工审批后继续

对照 cases/case17_coding_agent（OpenAI Agents SDK 版）：核心循环一样，
这里的增量是"危险命令审批"用 LangGraph 的 interrupt 原语实现——审批发生在
工具执行中间，批了就继续跑，驳回就把"不许执行"作为工具结果还给模型。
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

# 沙盒目录：Agent 的一切文件操作都被限制在这里
WORKSPACE = Path(__file__).parent / "workspace"
WORKSPACE.mkdir(exist_ok=True)

# 危险命令关键词：命中任意一个就要人工审批
DANGEROUS = ("rm ", "rmdir", "mv ", "curl", "wget", "pip install", "ssh", "sudo")


def _safe_path(rel_path: str) -> Path:
    """把相对路径限制在 workspace 内，防止 ../ 逃逸到沙盒外面。"""
    p = (WORKSPACE / rel_path).resolve()
    if not p.is_relative_to(WORKSPACE):
        raise ValueError(f"路径 {rel_path} 超出了 workspace 范围")
    return p


@tool
def list_files() -> str:
    """列出 workspace 目录下的所有文件（含子目录）。"""
    entries = [str(p.relative_to(WORKSPACE)) for p in sorted(WORKSPACE.rglob("*")) if not p.name.startswith(".")]
    return "\n".join(entries) if entries else "（空目录）"


@tool
def read_file(path: str) -> str:
    """读取 workspace 内指定路径文件的内容。"""
    try:
        p = _safe_path(path)
    except ValueError as e:
        return str(e)
    if not p.exists():
        return f"文件不存在: {path}"
    return p.read_text(encoding="utf-8")


@tool
def write_file(path: str, content: str) -> str:
    """把内容写入 workspace 内指定路径的文件（覆盖写，目录不存在会自动创建）。"""
    try:
        p = _safe_path(path)
    except ValueError as e:
        return str(e)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"已写入 {path}"


@tool
def run_command(command: str) -> str:
    """在沙盒目录内执行一条 shell 命令（60秒超时），返回 stdout/stderr/退出码。

    注意：删除/移动文件、访问网络、安装依赖等危险命令会先经过人工审批。
    """
    import subprocess

    # 安全检查：白名单之外先看是否命中危险关键词
    if any(k in command for k in DANGEROUS):
        # interrupt 冻结在工具内部；审批结论作为函数返回值继续
        approved = interrupt(
            {"action": "危险命令审批", "command": command, "提示": "True 批准 / False 驳回"}
        )
        if not approved:
            return f"命令被人工驳回，未执行：{command}"

    try:
        proc = subprocess.run(
            command, shell=True, cwd=WORKSPACE, capture_output=True, text=True, timeout=60
        )
    except subprocess.TimeoutExpired:
        return "命令超时（60秒），被强制终止"
    output = proc.stdout
    if proc.stderr:
        output += f"\n[stderr]\n{proc.stderr}"
    output += f"\n[退出码 {proc.returncode}]"
    return output or "(无输出)"


def main() -> None:
    model = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )
    agent = create_agent(
        model,
        tools=[list_files, read_file, write_file, run_command],
        system_prompt=(
            "你是编程助手，在沙盒目录里完成任务。工作方式：\n"
            "1. 先 list_files 了解现状，需要时 read_file；\n"
            "2. write_file 写代码；\n"
            "3. run_command 运行/测试（python xxx.py），根据输出判断对错；\n"
            "4. 报错就改代码再跑，直到通过——不要把验证留给用户。\n"
            "完成后简要总结做了什么、验证结果如何。"
        ),
        # 沙盒里每个项目文件只写一次；checkpointer 供 interrupt 暂停续跑
        checkpointer=MemorySaver(),
    )
    config = {"configurable": {"thread_id": "sandbox-001"}}

    # 演示任务：让 Agent 写一个 fibonacci 函数并自己跑测试
    task = "创建 fib.py：实现 fibonacci(n)，n<0 抛 ValueError。写一个 test_fib.py 用 assert 验证，运行测试并确保全部通过。"
    print(f"任务：{task}\n")

    r = agent.invoke({"messages": [HumanMessage(content=task)]}, config)
    while r.get("__interrupt__"):
        # 演示逻辑：本轮自动批准（真实产品里接审批前端）
        info = r["__interrupt__"][0].value
        print(f"\n[审批] 危险命令：{info['command']}")
        print("[审批员] 批准\n")
        r = agent.invoke(Command(resume=True), config)

    print("--- Agent 总结 ---")
    print(r["messages"][-1].content)
    print("\n--- workspace 目录内容 ---")
    for p in sorted(WORKSPACE.rglob("*")):
        if not p.name.startswith(".") and p.is_file():
            print(" ", p.relative_to(WORKSPACE))

    # 演示路径逃逸防护：直接调工具验证（不经过模型）
    print("\n--- 沙盒防护演示 ---")
    print("读取 ../main.py：", read_file.invoke({"path": "../main.py"})[:50])


if __name__ == "__main__":
    main()
