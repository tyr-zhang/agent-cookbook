# LangGraph 案例：沙盒编程 Agent（安全执行环境）

## 学什么
让 Agent 拥有"执行代码"的能力时，安全就是一等公民。本例展示三层防线，
并演示 LangGraph 的 interrupt 比普通审批更优雅的地方——**暂停在工具执行中间**：

| 防线 | 实现 | 演示 |
| --- | --- | --- |
| 路径限制 | `_safe_path()` 把所有读写锁在 `workspace/` 内 | `../main.py` 逃逸被拒 |
| 危险命令审批 | `run_command` 内 `interrupt()`，`Command(resume)` 续跑 | rm/curl 等先过人工审批 |
| 执行限制 | 60 秒超时，防止死循环命令拖住进程 | — |

对照 `cases/case17_coding_agent`（同主题、OpenAI Agents SDK 版）：那边只能"要么给工具要么不给"，
这边危险命令可以是"给了但每次要批"——粒度细一档。

## 怎么运行
    uv run python langgraph-cases/case7_sandbox_coding_agent/main.py

## 预期输出
Agent 自动完成 fib.py + test_fib.py 并跑通测试；随后打印 workspace 文件列表；
最后路径逃逸防护演示显示"超出了 workspace 范围"。

## 延伸
生产级沙盒还需要：命令白名单而非黑名单、资源限额（CPU/内存，见 case21 Docker 版）、
diff 预览确认、网络完全禁用。容器级隔离见 `cases/case21_docker_sandbox`。