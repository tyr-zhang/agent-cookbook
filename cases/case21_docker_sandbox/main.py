"""
案例21：Docker 容器级沙盒
目标：前几个沙盒案例都是"应用层防护"——路径校验、命令白名单，但 Agent 执行的
终究还是你本机的进程。真正的隔离是**系统级**的：把执行放进一次性 Docker 容器，
文件系统、网络、进程都与会话隔离，跑飞了也烧不到宿主机。

本案例封装一个 DockerSandbox 类：
  - 每个会话起一个容器（python:3.11-slim），命令在容器里执行
  - write_file/read_file 通过 docker cp 双向拷贝
  - 资源限制：--memory 256m --cpus 0.5，死循环最多烧掉配额
  --rm 退出即销毁，不留痕迹

对照 case17/langgraph case7/langchain case6：同一主题的"最强隔离"形态。
前提：本机装有 Docker 且守护进程在运行。
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

LOCAL_DIR = Path(__file__).parent / "container_workspace"
CONTAINER_DIR = "/workspace"
IMAGE = "python:3.11-slim"


class DockerSandbox:
    """一次性容器沙盒：起来 -> 用 -> 销毁，三个方法就是全部接口。"""

    def __init__(self) -> None:
        self.container_id: str | None = None

    def start(self) -> None:
        subprocess.run(["docker", "pull", IMAGE], check=True, capture_output=True)
        # 关键参数：--rm 用完即销毁；--memory/--cpus 资源限额；
        # --network none 禁网；-d 后台保持运行；sleep infinity 让容器常驻等命令。
        proc = subprocess.run(
            [
                "docker", "run", "-d", "--rm",
                "--memory", "256m", "--cpus", "0.5",
                "--network", "none",
                IMAGE, "sleep", "infinity",
            ],
            capture_output=True, text=True, check=True,
        )
        self.container_id = proc.stdout.strip()
        subprocess.run(
            ["docker", "exec", self.container_id, "mkdir", CONTAINER_DIR],
            capture_output=True, check=True,
        )

    def exec(self, command: str, timeout: int = 60) -> str:
        """在容器内执行命令。超时/失败都只影响容器，不影响宿主机。"""
        try:
            proc = subprocess.run(
                ["docker", "exec", self.container_id, "sh", "-c", f"cd {CONTAINER_DIR} && {command}"],
                capture_output=True, text=True, timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return "命令超时，被强制终止"
        out = proc.stdout + (f"\n[stderr]\n{proc.stderr}" if proc.stderr else "") + f"\n[退出码 {proc.returncode}]"
        return out or "(无输出)"

    def write_file(self, path: str, content: str) -> str:
        """先写到本地临时目录，再 docker cp 进容器。"""
        local = LOCAL_DIR / path
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_text(content, encoding="utf-8")
        subprocess.run(
            ["docker", "cp", str(local), f"{self.container_id}:{CONTAINER_DIR}/{path}"],
            capture_output=True, check=True,
        )
        return f"已写入 {path}"

    def read_file(self, path: str) -> str:
        proc = subprocess.run(
            ["docker", "exec", self.container_id, "cat", f"{CONTAINER_DIR}/{path}"],
            capture_output=True, text=True,
        )
        return proc.stdout if proc.returncode == 0 else f"读取失败: {path}"

    def stop(self) -> None:
        if self.container_id:
            subprocess.run(["docker", "stop", self.container_id], capture_output=True)
            self.container_id = None


def main() -> None:
    # 前置检查：Docker 不可用就友好退出（本案例依赖 Docker）
    try:
        subprocess.run(["docker", "info"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("本机 Docker 不可用。请先安装/启动 Docker 再运行本案例。")
        return

    sandbox = DockerSandbox()
    sandbox.start()
    print(f"容器已启动：{sandbox.container_id[:12]}（256MB 内存 / 0.5 CPU / 无网络）\n")
    try:
        # 1. 演示：写文件、执行、读取，全部发生在容器内
        print(sandbox.write_file("calc.py", "print(6 * 7)\n"))
        print("--- 容器内运行 calc.py ---")
        print(sandbox.exec("python calc.py"))

        # 2. 沙盒强度演示：容器里根本没有宿主机的文件
        print("\n--- 沙盒强度：读宿主机文件？ ---")
        print(sandbox.exec("ls /Users 2>&1 || echo '容器内没有宿主机路径'"))

        # 3. 资源限制演示：死循环烧的是配额，不是你的电脑
        print("\n--- 资源限制：死循环 3 秒后强杀 ---")
        print(sandbox.exec("timeout 3 sh -c 'i=0; while true; do i=$((i+1)); done' && echo 还在跑 || echo 被超时终止"))
    finally:
        sandbox.stop()
        print("\n容器已销毁（--rm，无残留）")


if __name__ == "__main__":
    main()
