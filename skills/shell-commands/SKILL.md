---
name: shell-commands
description: 在本机选择命令行工具、执行 Shell 命令、清理或删除前使用，也适用于编写 PowerShell 交互脚本。
metadata:
  short-description: "本机 Shell 命令与 PowerShell 交互脚本"
---

# 本机 Shell 规范

须配套[本仓公开全局指令](https://github.com/Czerror/global-agents/blob/main/instructions/AGENTS.md)使用。

## 命令与路径

- 宿主支持选择解释器时直接指定，不在命令正文中重复启动 Shell。
- Windows 下除创建目录和删除外，优先用 Git Bash 或 DSH UCRT64。Windows 原生命令、.NET API 和交互脚本用 [PowerShell](references/pwsh.md#命令与临时目录)。
- **转义**　路径、正则表达式和多行脚本用参数或原始字符串传递。禁止将动态值拼入待二次解析的源码。
  - PowerShell 经包装器传入 Node.js 源码时，按[源码传递](references/pwsh.md#源码传递)选择输入方式。
- **写入**　在执行端核对宿主传入或动态生成的 Windows 路径。确认原值为完整绝对路径、规范化后位于约定写区，再用该路径写入。
- 用任务专属变量名，避免与 Shell 自动变量或通用环境变量重名。在 Windows 上使用 PowerShell 时，只读访问家目录用 `$env:USERPROFILE`。
- Git Bash 可用 `cygpath` 时，用 `-u` 转 Bash 路径，`-w` 转 Windows 路径。`/X` 被误转时用 `//X` 或仅对当前命令设 `MSYS_NO_PATHCONV=1`。
- Node 探针用目标仓库的 `package.json` 创建 `createRequire` 解析依赖。

## 输入与输出

- 原生程序退出后立即保存退出码，独立调用解析后原样返回。DSH 在 Shell 内保存后再提取摘要交给 PTC。
- 结合退出码和输出核实结果，区分空结果与执行失败。必要时复查目标状态。
- 输出量大时优先提取摘要或限制返回范围，截断后只补缺失信息。
- 需保留完整非敏感输出时，重定向到任务目录再解析。
- **测试与构建**　优先使用终端已有输出。退出码、统计和必要报错足以验收时停止读取，证据不足时只补缺失的统计、首错和必要上下文。
  - 测试进程不接筛选管道。禁止为提取摘要全量读取日志。

## 按操作选读

涉及多项操作时合并适用要求。选读小节时遵守页首和上级章节的共同约束。

### 创建目录

Windows 下通过 Shell 创建目录时，先读 [PowerShell 7+ 固定模板](references/pwsh.md#创建目录)，只按该模板执行。

### 清理与删除

先按[共同要求](references/cleanup.md#核验与执行)核验，再按平台、Shell 和目标选择并执行规定命令。

├─ [Windows](references/cleanup.md#windows) → 首选 [PowerShell 7+](references/cleanup.md#powershell)\
│　├─ [整目录](references/cleanup.md#整目录核验) · [散件](references/cleanup.md#散件批量清理)\
│　└─ PowerShell 7+ 不可用 → [CMD](references/cleanup.md#cmd) · [Git Bash / MSYS2](references/cleanup.md#git-bash)\
└─ Linux / macOS → [Bash / Zsh](references/cleanup.md#linux-与-macos)

### 仓库命令与测试隔离

- 从任务目录运行项目脚本用 `pnpm --dir "$Repo" <script>`，`$Repo` 填仓库绝对路径。
- 临时工作树需避免与 pnpm 存储目录共享硬链接时，首次安装用 `pnpm --dir "$Repo" install --config.package-import-method=copy`。
- 测试仓库或执行会生成临时文件的仓库命令时，在同次调用中将临时目录指向已建任务目录 `$Task`。
  - Linux / macOS 设 `TMPDIR`，Windows 设 `TEMP`、`TMP`。
  - Git Bash 或 DSH UCRT64 启动 Windows 程序前，先用 `TaskWin=$(cd -- "${Task:?}" && pwd -W)` 取绝对路径，成功后再执行 `export TEMP="$TaskWin" TMP="$TaskWin"`。
- 测试涉及用户配置或持久数据时，使用工具支持的独立配置目录或数据目录。测试 DSH 时将 `DSH_HOME` 指向任务目录下的独立子目录。
- 产物或锁有争用时串行执行。定向测试核对命中的用例名。
- Node `--test-name-pattern` 仅列文件名不算命中。使用 `--test-timeout` 后另查进程是否退出。

### 长命令与超时

宿主支持时，耗时命令优先在后台运行，期间推进独立任务。实时交互保留输入通道。

- **Codex**　收到 `Script running with cell ID` 时用 `functions.wait` 传 `cell_id`。`exec_command` 返回 `session_id` 后用 `write_stdin` 交互。仅等待退出时传空 `chars`，用 `yield_time_ms` 设等待时长。
- **DSH**　后台运行 `bash`、`pwsh` 时显式传 `run_in_background: true`。`timeoutMs` 只限前台，到期按配置转后台或终止。
  - 返回 `background` 或 `promoted` 时记录 `jobId`。
  - 通知已含所需输出和退出码时直接复用，否则用 `job_output({ job_id: jobId })` 补取增量或状态。
  - 仅剩等待时加 `wait: true`，`timeout_ms` 只限本次等待。
  - `running`、`stopping` 均未结束，`completed` 仍查退出码。

- 回执不明时先查状态和产物，涉及服务时另查端口。
- 中断或缺退出码时只汇总已完成阶段，注明未验证项。
- 后台任务结束后复查需保留的子进程。

### 服务与进程

- **启动**　后台服务用独立配置和回环随机端口隐藏启动。使用端口 `0` 时确认未回退到配置值。限时核对实际监听、就绪响应、启动错误和提前退出。
- **归属**　记录句柄或 PID、创建时间和父子关系。核对实际监听进程，Windows 见[监听 PID](references/pwsh.md#只读核对端口)。进程名称、命令行关键词和新增 PID 仅作线索。
- **收尾**　只结束本次启动且无需保留的进程，优先正常退出。
  - 结束进程树前核实全部后代归属，不明则保留并报告。
  - 复查进程、后代和端口，确认应停进程已退出。

### PowerShell 交互脚本

├─ 编写 → [菜单](references/interactive-script.md#输入与退出) · [启动器](references/interactive-script.md#后台服务)\
└─ 验证 → [预定输入](references/test-harness.md#1-重定向输入) · [真实交互与收尾](references/test-harness.md#2-交互与收尾)
