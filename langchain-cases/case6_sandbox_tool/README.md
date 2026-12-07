# LangChain 案例：沙盒工具与白名单执行

## 学什么
- **白名单 vs 黑名单**：黑名单挡已知危险，白名单挡一切未知。`run_command` 只放行
  `python/ls/cat/pytest` 前缀；其余命令 raise 给人工循环审批；`rm/sudo/curl` 等无论谁批都拒绝。
- **审批的两种设计**：LangChain 没有 interrupt 原语，审批在**自己的手动工具循环**里做
  （raise PermissionError -> 问人 -> 带结论重执行）。对照 langgraph case7 的框架级暂停，
  体会"谁负责暂停/恢复"这一设计差异——这也是两个框架分野的缩影：LangChain 给你积木自己搭，
  LangGraph 把常见模式做成了原语。
- 路径限制与超时控制与 case17/case7 相同：`_safe_path` + 60s timeout。

## 怎么运行
    uv run python langchain-cases/case6_sandbox_tool/main.py

## 预期输出
Agent 创建 hello.py 并运行验证；防护演示中 `../main.py` 被拒、`rm -rf /` 被直接拒绝。

## 延伸
系统级隔离（文件系统/网络/进程完全隔离）见 `cases/case21_docker_sandbox`。