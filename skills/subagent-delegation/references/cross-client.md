# 跨客户端委派

按[分工与简报](../SKILL.md#分工与简报)确定职责和[写入边界](../SKILL.md#写入边界)。只指定模型时，宿主原生工具能满足要求就沿用原生委派。

## 派发

用 Python 3.10+ 运行本技能的 [link.py](../scripts/link.py)。在项目根目录调用，或在子命令前传 `--workspace "<项目根绝对路径>"`。通过 UTF-8 标准输入提交脱敏简报。对方客户端会使用其模型服务和本地工具。

```powershell
$brief | python -B -X utf8 $link spawn agy --role review --temp-dir $worktree
python -B -X utf8 $link wait $taskId --seconds 90
```

`$link` 指向脚本绝对路径，`$worktree` 为获准访问的现有工作树绝对路径，`$taskId` 取自派发回执的 `task_id`。未指定目录时，任务从独立空目录启动。

- **目录**　执行根默认为项目根目录。传入 `--temp-dir "<目录绝对路径>"` 时，以该目录为执行根，记录仍归原项目。用 `--cwd "<工作目录绝对路径>"` 选择执行根或其子目录。保留续做所需的工作目录。
- **角色**　默认 `ask`。独立审查用 `--role review`。获准写入时用 `--role execute --cwd "<写区绝对路径>" --edit`。客户端权限和工作目录不保证系统级隔离。
- **选型**　按需传 `--model <ID>`、`--effort <档位>`。接续指定的已有会话并提交任务时，用 `spawn <客户端> --session <原生会话ID>`，明确工作目录。

## 操作

| 子命令 | 用途 |
|---|---|
| `spawn codex`、`spawn dsh`、`spawn agy` | 派发后台任务，取得任务 ID |
| `list`、`status <任务ID>` | 查看本项目最近的委派或指定任务的状态 |
| `wait <任务ID> --seconds 90` | 任务仍在运行时，持续等待原任务。 |
| `send <任务ID>` | 空闲时从标准输入追加一轮。Codex App Server 运行中追加用 `--steer --turn <轮次>` |
| `interrupt <任务ID> --turn <轮次>` | 请求中断指定轮次。用最终状态判断是否已停止 |
| `close <任务ID>` | 释放空闲客户端和写区占用，保留任务记录 |
| `resume <任务ID>` | 接回持久会话，不提交消息。单次 CLI 在下次 `send` 时加载历史 |

`turn` 是任务内的轮次序号，`session_id` 和 `turn_id` 是客户端提供的原生标识。`online` 表示本地管理进程仍在运行。`done` 表示收到本轮答复，按[跟进与验收](../SKILL.md#跟进与验收)判断交付结果。用原任务的 `task_id` 跟进和续做。

## 客户端差异

- **Codex**　默认使用 App Server 并沿用用户配置。`--ephemeral` 会话释放后无法恢复。显式传 `--ignore-user-config` 时使用 `codex exec`，仅支持串行交互。两项合用时只执行一轮。
- **DSH**　默认使用 ACP。显式指定外部会话或传 `--headless` 时使用 Headless，沿用该入口的认证方式和模型配置。接续时保持原工作目录。[进程补丁](../scripts/dsh.patch.yml)设定权限并关闭标题生成。
- **AGY**　使用 Antigravity CLI 的 ACP 接口，脚本依据 `--edit` 自动选择执行模式。仅接续 CLI 支持的会话。

按需启动客户端，空闲 300 秒后释放，可用 `--idle <秒数>` 调整。任务状态、工作目录和最近答复以明文保存在系统用户目录的 `.agent-link/delegation` 下。跨客户端查询时使用同一项目根和记录根。可用 `AGENT_LINK_HOME` 指定私有记录根，用 `AGENT_LINK_CODEX`、`AGENT_LINK_AGY`、`AGENT_LINK_DSH` 指定对应命令的绝对路径。

部分实现改编自 [XN-agent-link](https://github.com/xiangningzz/XN-agent-link/tree/90fa56b7be3571979e9ba8bf6fcfdbfc4258df69)。[MIT 许可](../scripts/LICENSE-XN-agent-link.txt)
