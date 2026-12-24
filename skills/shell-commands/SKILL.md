---
name: shell-commands
description: 在本机选择命令行工具、执行 Shell 命令、清理或删除前使用，也适用于编写 PowerShell 交互脚本。
metadata:
  short-description: "本机 Shell 命令与 PowerShell 交互脚本"
---

# 本机 Shell 规范

须配套[本仓公开全局指令](https://github.com/Czerror/global-agents/blob/main/instructions/AGENTS.md)使用。

结合退出码和输出判断是否生效，必要时查目标状态。清理或删除前读[收尾与删除](references/cleanup.md)，按其规定选用 Shell。其余操作优先用 Git Bash 或 DSH UCRT64，Windows 原生命令、.NET API 和交互脚本用 [PowerShell](references/pwsh.md)。

## 命令与路径

- 涉及 Git 工作区查 `git status`。
- 用任务专属变量名，避开 `$HOME`、`$TEMP`、`$PROFILE`、`$PWD`、`$PSHOME` 等。PowerShell 变量名不分大小写，通过 `$env:USERPROFILE` 只读访问家目录。
- 在任务临时目录下执行仓库命令时，用 `git -C "$Repo" <cmd>`、`pnpm --dir "$Repo" <script>`。`$Repo` 用绝对路径，脚本查仓库 `package.json`。
- 测试或运行会生成临时文件的仓库命令时，同次调用把 `TEMP`、`TMP` 指向已建任务专属目录 `$Task`。从 Git Bash 或 DSH UCRT64 启动 Windows 程序前，先用 `TaskWin=$(cd -- "${Task:?}" && pwd -W)` 取 Windows 绝对路径，成功才执行 `export TEMP="$TaskWin" TMP="$TaskWin"`。

## 输入与输出

- 原生程序返回即存退出码（Bash `$?`，PowerShell `$LASTEXITCODE`），独立调用解析后返回原退出码。
- 输出供程序解析时，优先用稳定的机器可读格式，区分空结果与执行失败。
- 预计输出量大时，先限定查询范围和返回字段。
- 测试和构建先看终端，不足再查日志。大文件用 `rg` 定位。保留完整非敏感输出或统计耗时排名时重定向到任务目录再解析。测试进程不接筛选管道。
- 重复测量先查目标指标、耗时和退出状态，缺指标、异常或失败再按需查诊断。
- 非交互程序逐行读入可用 `printf '%s\n' ... | "$exe"`，写端关闭后可读到 EOF。
- PowerShell 脚本编写见[菜单](references/interactive-script.md#输入与退出)和[启动器](references/interactive-script.md#后台服务)，验证见[短菜单预定输入](references/test-harness.md#1-重定向输入)和[真实交互与服务收尾](references/test-harness.md#2-交互与收尾)。

## 长命令与超时

按预计耗时等待，期间先做独立工作，避免短轮询。

- **Codex**　`Script running with cell ID` 用 `functions.wait` 传 `cell_id`。`exec_command` 返回 `session_id` 后用 `write_stdin` 传空 `chars` 和足够的 `yield_time_ms` 直到退出。
- **DSH**　`bash`、`pwsh` 支持后台时默认显式传 `run_in_background: true`。`timeoutMs` 只限前台，到期按配置转后台或终止。
- DSH 返回 `background` 或 `promoted` 就记 `jobId`。通知含所需输出和退出码即可验收，否则用 `job_output({ job_id: jobId })` 补取增量或状态。仅剩等待时加 `wait: true`，`timeout_ms` 只限本次等待。`running`、`stopping` 均未结束，`completed` 仍查退出码。

回执不明先查状态、产物，服务另查端口。中断或缺退出码时只汇总已完成阶段，注明未验证项。后台任务结束后复查需保留的子进程。

## 测试隔离

- 测试 DSH 隔离 `DSH_HOME`，如 `export DSH_HOME="$TaskWin/dsh-home"`。
- 查项目脚本的参数转发、并发和超时，争用产物或锁时串行。
- 查失败项、耗时和退出码。定向查命中用例名，全量查总数、通过、失败和跳过数。
- Node `--test-name-pattern` 未命中也可能只列文件名并计为通过。`--test-timeout` 只限测试，另查进程是否退出。

## 服务与进程

- 后台服务用独立配置和回环随机端口，确认支持端口 `0` 后隐藏启动，限时查实际监听、就绪响应、启动错误和提前退出。
- 记录句柄或 PID、创建时间和父子关系，核对[监听 PID](references/pwsh.md#只读核对端口)。名称、命令行关键词和新增 PID 也能匹配包装器或诊断命令，仅作线索。
- 只结束本次启动且无需保留的进程，优先正常退出。结束进程树前核实全部后代归属，不明则保留并报告。复查进程、后代和端口，确认应停进程已退出。

## Git Bash 与 Node

- 非删除命令的路径变量加双引号，按接收方格式传递。可用 `cygpath` 时，`-u` 转 Bash 路径，`-w` 转 Windows 路径。`/X` 被误转时用 `//X` 或仅对当前命令设 `MSYS_NO_PATHCONV=1`。
- `[[ ... ]]` 失败先核对解释器，`bad interpreter` 检查脚本首行和换行符。
- 一次性 ESM 探针用 `node --input-type=module -e '…'`。用目标仓库 `package.json` 创建 `createRequire` 解析依赖。动态导入 Windows 绝对路径先用 `pathToFileURL`。`node --check` 只验语法。
