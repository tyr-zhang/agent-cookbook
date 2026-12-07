"""
案例16（CLI 界面，LangChain 版）：终端聊天。
核心逻辑在 agent.py 的 reply()，这里只负责读输入、打印回复。
ChatOpenAI.invoke 是同步的，不需要像主线那样管理长期 event loop。
"""

from agent import reply


def main() -> None:
    session_id = input("请输入用户名（回车默认 guest）: ").strip() or "guest"
    print(f"\n已进入对话（session_id={session_id}），输入 exit 退出。\n")

    while True:
        try:
            user_input = input("你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！")
            break
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            print("再见！")
            break
        print(f"助手: {reply(session_id, user_input)}\n")


if __name__ == "__main__":
    main()
