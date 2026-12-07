"""
案例：沙盒工具与白名单执行（LangChain 版）
目标：在 LangChain 的"手动工具循环"里给执行加安全边界：
  1. 文件工具用 _safe_path 限制在 workspace/ 内
  2. run_command 用【白名单】只放行明确允许的命令前缀（比黑名单更安全：
     黑名单挡得住已知危险，白名单挡得住一切未知）
  3. 审批不走框架原语，而是在自己的循环里 input() 拦一道——
     对比 langgraph case7 的 interrupt，体会两种"谁负责暂停"的设计差异。

对照 cases/case17_coding_agent / langgraph-cases/case7：同一主题的 LangChain 表达。
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from common.env import load_env

load_env()

WORKSPACE = Path(__file__).parent / "workspace"
WORKSPACE.mkdir(exist_ok=True)

# 白名单：只有这些前缀的命令可以直接执行。白名单外的都要人工审批。
ALLOWED_PREFIXES = ("python ", "python3 ", "ls", "cat ", "pytest")
# 危险关键词：审批也救不回来，直接拒绝。
FORBIDDEN = ("rm ", "sudo", "curl", "wget", "ssh", "pip install")


def _safe_path(rel_path: str) -> Path:
    p = (WORKSPACE / rel_path).resolve()
    if not p.is_relative_to(WORKSPACE):
        raise ValueError(f"路径 {rel_path} 超出了 workspace 范围")
    return p


@tool
def list_files() -> str:
    """列出 workspace 目录下的所有文件。"""
    entries = [str(p.relative_to(WORKSPACE)) for p in sorted(WORKSPACE.rglob("*")) if not p.name.startswith(".")]
    return "\n".join(entries) if entries else "（空目录）"


@tool
def read_file(path: str) -> str:
    """读取 workspace 内指定路径文件的内容。"""
    try:
        p = _safe_path(path)
    except ValueError as e:
        return str(e)
    return p.read_text(encoding="utf-8") if p.exists() else f"文件不存在: {path}"


@tool
def write_file(path: str, content: str) -> str:
    """把内容写入 workspace 内指定路径的文件（覆盖写）。"""
    try:
        p = _safe_path(path)
    except ValueError as e:
        return str(e)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"已写入 {path}"


@tool
def run_command(command: str) -> str:
    """在沙盒目录内执行 shell 命令。白名单内直接执行；其余需人工确认。"""
    return execute_command(command, needs_approval=None)


def execute_command(command: str, needs_approval: bool | None) -> str:
    """真正的执行入口。needs_approval 由外部人工循环传入：
    None = 尚未判定（白名单内直接跑）；True/False = 人工已决策。"""
    if any(k in command for k in FORBIDDEN):
        return f"命令被拒绝（危险关键词）：{command}"
    if needs_approval is None and not command.startswith(ALLOWED_PREFIXES):
        raise PermissionError(command)  # 抛给外层人工循环决定
    if needs_approval is False:
        return f"命令被人工驳回，未执行：{command}"
    try:
        proc = subprocess.run(
            command, shell=True, cwd=WORKSPACE, capture_output=True, text=True, timeout=60
        )
    except subprocess.TimeoutExpired:
        return "命令超时（60秒）"
    out = proc.stdout + (f"\n[stderr]\n{proc.stderr}" if proc.stderr else "") + f"\n[退出码 {proc.returncode}]"
    return out or "(无输出)"


TOOLS = {t.name: t for t in (list_files, read_file, write_file, run_command)}


def main() -> None:
    model = ChatOpenAI(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("DEFAULT_MODEL") or "gpt-4o-mini",
    )
    model_with_tools = model.bind_tools(list(TOOLS.values()))

    task = "在 workspace 里创建 hello.py 打印 hello sandbox，并运行它验证输出正确。"
    messages = [
        SystemMessage(content="你是编程助手。用工具完成任务并自己验证，最后简要总结。"),
        HumanMessage(content=task),
    ]
    print(f"任务：{task}\n")

    # LangChain 的工具循环是手动的——审批也自然落在这个循环里。
    # 对比 langgraph case7：那边把暂停交给框架（interrupt），这边自己 raise 再自己接。
    for _ in range(20):
        ai: AIMessage = model_with_tools.invoke(messages)
        messages.append(ai)
        if not ai.tool_calls:
            break
        for tc in ai.tool_calls:
            name, args = tc["name"], dict(tc["args"])
            print(f"  [工具] {name} {args}")
            if name != "run_command":
                result = TOOLS[name].invoke(args)
            else:
                try:
                    result = execute_command(args["command"], None)
                except PermissionError:
                    # 白名单外：人工审批。脚本里自动批（真实产品接前端/IM）。
                    print(f"  [审批] 白名单外命令：{args['command']}")
                    print("  [审批员] 批准")
                    result = execute_command(args["command"], True)
            messages.append(ToolMessage(content=str(result), tool_call_id=tc["id"]))

    print("--- Agent 总结 ---")
    print(messages[-1].content)
    print("\n--- 沙盒防护演示 ---")
    print("读取 ../main.py：", read_file.invoke({"path": "../main.py"})[:50])
    print("执行 rm -rf /：", execute_command("rm -rf /", None))


if __name__ == "__main__":
    main()
