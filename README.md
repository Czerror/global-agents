# global-agents

本仓库提供中文[全局指令](instructions/AGENTS.md)和三项配套技能，供 AI 编码代理使用。全局指令可单独部署，**安装任一技能须配套本仓全局指令**。知识库可选。

无头浏览器推荐 [moli](https://github.com/lexmount/moli)。可沿用已有工具，部署时不会自动安装 `moli`。

## 选择部署范围

| 使用方式 | 部署内容 |
|---|---|
| 仅配置全局指令 | 按环境裁剪模板正文，沿用现有技能和项目约定。 |
| 全局指令与所选技能 | 先部署或核实本仓全局指令，再安装一项或多项技能，按实际安装结果核对调用要求。 |

| 技能 | 适用场景 |
|---|---|
| [ask-me](skills/ask-me/SKILL.md) | 按[方法选择树](skills/ask-me/SKILL.md#方法选择树)选用规划、工单、调研、设计、开发、审查、[Git 清理](skills/ask-me/references/workspace.md#工作树与分支清理)、写作与技能维护等方法。可独立选用[大型改造](skills/ask-me/references/engineering-planning.md#大型改造流程)和[工单交付](skills/ask-me/references/engineering-planning.md#工单交付流程)流程。 |
| [shell-commands](skills/shell-commands/SKILL.md) | 执行 Shell 命令、隔离测试环境、跟踪后台作业、控制输出、[跨平台清理文件与目录](skills/shell-commands/SKILL.md#清理与删除)及验证 PowerShell 交互脚本。 |
| [subagent-delegation](skills/subagent-delegation/SKILL.md) | 使用 Codex、DSH 或 Antigravity 的原生子代理分工、交接和验收，按需[跨客户端委派](skills/subagent-delegation/references/cross-client.md)。 |

## 交给 AI 部署

把 [DEPLOY-PROMPT.md](DEPLOY-PROMPT.md) 交给代理，说明目标宿主和部署范围。按需调整下例中的技能名称。

```text
请阅读 https://raw.githubusercontent.com/Czerror/global-agents/main/DEPLOY-PROMPT.md，为当前宿主配置本仓全局指令并安装 ask-me，完成后验证。已有本仓全局指令时复用原入口，保留本地定制。
```

代理沿用已知路径，其余必要路径逐项询问。选择 `shell-commands` 时，按目标系统[检查清理环境](DEPLOY-PROMPT.md#选择清理环境)。

## 手动部署

下载本仓库的 ZIP 压缩包并解压，或在临时目录中运行以下命令。

```sh
git clone --depth 1 https://github.com/Czerror/global-agents.git
```

使用 `shell-commands` 时，Windows 用 `pwsh --version` 确认已安装 PowerShell 7+，Linux 和 macOS 使用 Bash 或 Zsh。

按所选范围核对实际加载位置。更新已有配置前先备份，逐项合并差异，保留原有定制。

1. **全局指令**　同一宿主只维护一个全局入口。按[模板说明](instructions/AGENTS.md#使用)填写参数并按环境裁剪。新建时只复制「可复制正文」，已有入口时在原处合并，已部署本仓模板则核对后复用。项目专属规则留在项目中。
2. **所选技能**　确认宿主已配置本仓全局指令后，将 `skills/` 下选定的完整目录复制到技能根目录。以 `ask-me` 为例，入口应为 `<技能根目录>/ask-me/SKILL.md`。保留参考页、脚本、元数据和许可。按实际安装结果补齐调用要求，未安装的技能沿用项目约定。
3. **知识库接入**　保留交接和收尾要求，交接默认引用公开的[任务交接模板](https://github.com/Czerror/ai-memory-template/blob/main/05_Templates/任务交接模板.md)。未接入知识库时，按模板的「可选知识库」说明裁剪。接入已有 [ai-memory-template](https://github.com/Czerror/ai-memory-template) 知识库时填写库根，核对并遵循该库 `SCHEMA.md` 的明确约定。建库时可参考[公开库规范](https://github.com/Czerror/ai-memory-template/blob/main/SCHEMA.md)。

任务临时根只在全局指令中配置。保留用户已有的清理限制。

从旧版 `dev-workflow` 迁移时，技能目录和全局指令中的调用名同步改为 `ask-me`。

## 验证部署

- **指令**　回读目标入口，核对本仓模板的适用规则、授权边界和硬护栏，确认调用要求与已安装技能一致。部署参数均已替换，交接模板和适用的本地链接可打开，原有定制仍在。保留执行任务时填写的占位符。
- **所选技能**　对照源目录核实文件清单，逐文件比对相对路径和内容，单独核实本地定制。确认 `SKILL.md` 的 `name` 与目录名一致，本地引用可打开。

本次选择 `ask-me` 时，使用 Python 3.9+ 运行以下命令。将 `<仓库根目录>` 和 `<技能根目录>` 分别替换为本仓库和目标宿主技能根目录的完整绝对路径。缺少适用解释器时，报告逐文件核对结果并注明未自检。

```sh
python -B -X utf8 "<仓库根目录>/skills/ask-me/scripts/selfcheck.py" --root "<技能根目录>/ask-me"
```

看到 `[SELFCHECK] PASS` 且退出码为 `0`，表示元数据、编码和本地引用等检查通过。原样复制时可在命令末尾加 `--sync-check "<仓库根目录>/skills/ask-me"`，一并完成文件清单和内容比对。

**另开一个宿主会话**，核实全局指令的加载来源。若选择了技能，核对清单，按名称调用所选技能并读取一份参考页。若仍显示旧内容，先检查实际加载路径和同名副本。

[技能目录审计](skills/ask-me/references/skill-catalog-budget.md)的静态清单模式另需 Python 3.12+ 和 PyYAML。[菜单验证](skills/shell-commands/references/test-harness.md)需要 PowerShell 7+。[跨客户端委派](skills/subagent-delegation/references/cross-client.md)需要 Python 3.10+ 和目标客户端的 CLI。以上工具按需使用。

## 来源与许可

本仓库的原创内容采用 [MIT 许可证](LICENSE)，第三方内容沿用原许可和版权声明。

初版全局指令模板和三项技能迁自 [Czerror/ai-memory-template 的 6c410ee](https://github.com/Czerror/ai-memory-template/tree/6c410ee37f34b8092938cafb156efa9c26221c76)。`ask-me` 旧版各专项的上游链接与版本见[重构前的来源记录](https://github.com/Czerror/global-agents/tree/46c782327cb205cd52e60ada3c4156d75226a40e/skills/ask-me/references)。

`ask-me` 随附的许可分别适用于对应的上游内容，复制时请一并保留。[DeepSeek](skills/ask-me/references/LICENSE-DeepSeek.txt) · [Matt Pocock](skills/ask-me/references/LICENSE-Matt-Pocock.txt) · [pstack](skills/ask-me/references/LICENSE-pstack.txt) · [skill-cleaner](skills/ask-me/scripts/LICENSE)

`subagent-delegation` 的跨客户端脚本部分改编自 [XN-agent-link](https://github.com/xiangningzz/XN-agent-link/tree/90fa56b7be3571979e9ba8bf6fcfdbfc4258df69)，随附 [MIT 许可](skills/subagent-delegation/scripts/LICENSE-XN-agent-link.txt)。
