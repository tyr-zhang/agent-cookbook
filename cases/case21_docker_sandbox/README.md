# 案例21：Docker 容器级沙盒

## 学什么
应用层沙盒（case17 / langgraph case7 / langchain case6）防的是"Agent 使坏"；
容器级沙盒防的是"命令跑飞"——文件系统、网络、进程全部与会话隔离，rm -rf / 也只删得掉容器自己。

| 防护 | 实现 |
| --- | --- |
| 文件系统隔离 | 容器内只有自己的 /workspace，看不到宿主机 |
| 网络隔离 | `--network none`，容器彻底断网 |
| 资源限额 | `--memory 256m --cpus 0.5`，死循环只烧配额 |
| 生命周期 | `--rm` 容器停止即自动销毁，无残留 |

`DockerSandbox` 的三个方法（exec / write_file / read_file）就是 Agent 工具的接口形态——
把 langgraph case7 的 `run_command` 换成 `sandbox.exec`，其余代码几乎不变，
就完成了"应用层沙盒 -> 系统级沙盒"的升级。

## 怎么运行（需要本机装有 Docker）
    uv run python cases/case21_docker_sandbox/main.py

## 预期输出
calc.py 在容器内打印 42；`ls /Users` 显示容器内没有宿主机路径；死循环 3 秒被终止；最后容器销毁。

## 延伸
- 生产化：gVisor/Firecracker 提供更强的微虚拟机隔离；云厂商有托管代码执行服务。
- 演示脚本不需要模型；把它与 langgraph case7 组合（工具换成 sandbox.exec），
  就得到一个"在容器里自主编程"的完整智能体。