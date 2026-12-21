# global-agents

两版中文全局指令模板和三项可选技能，供 AI 编码代理使用。**无需部署知识库**。克隆仓库或下载压缩包不会修改宿主配置。

## 选择全局指令

同一宿主只部署一版。两个版本都能单独使用，也可以选装下列技能。

| 版本 | 适用场景 |
|---|---|
| [默认版](instructions/AGENTS.md) | 直接约定授权、执行、验收和交付方式，无需填写称呼。 |
| [扮演法版](instructions/AGENTS-扮演法.md) | 用自定义身份和偏好引导判断，按五套协议处理操作边界与交付。 |

## 选择部署范围

| 使用方式 | 部署内容 |
|---|---|
| 仅配置全局指令 | 复制所选版本的正文并按环境裁剪，沿用现有技能和项目约定。 |
| 仅安装技能 | 从下表选一项或多项，保留现有全局指令。 |
| 两者一起部署 | 先安装选定的技能，再按实际可用的技能配置全局指令。 |

| 技能 | 适用场景 |
|---|---|
| [ask-me](skills/ask-me/SKILL.md) | 调查研究、规划设计、代码开发与审查、交付、技术写作、翻译审校、代理指令与技能评测。 |
| [shell-commands](skills/shell-commands/SKILL.md) | 在 Windows、Git Bash 和 DSH UCRT64 中执行命令、跟踪作业、验证 PowerShell 交互脚本。 |
| [subagent-delegation](skills/subagent-delegation/SKILL.md) | 在 Codex、DSH 和 Antigravity 中分配子任务、划分写入范围、交接和验收。 |

## 交给 AI 部署

把 [DEPLOY-PROMPT.md](DEPLOY-PROMPT.md) 交给代理，说明目标宿主和使用方式。可以直接发送下面这段话，按需改动最后一句。

```text
请阅读 https://raw.githubusercontent.com/Czerror/global-agents/main/DEPLOY-PROMPT.md，按其中步骤为当前宿主部署并验证。只安装 ask-me，保留现有全局指令。
```

已给出的路径会直接沿用。其余必要路径每次只问一个，等你答复后再继续。

## 手动部署

下载本仓库的 ZIP 压缩包并解压，或在临时目录中运行以下命令。

```sh
git clone --depth 1 https://github.com/Czerror/global-agents.git
```

只核对所选内容的实际加载位置，执行对应步骤。更新已有配置前先备份，逐项合并差异，保留原有定制。

1. **技能**　把 `skills/` 下选定的完整目录复制到宿主技能根目录。以 `ask-me` 为例，入口应为 `<技能根目录>/ask-me/SKILL.md`。保留各技能随附的 `agents/`、`references/`、脚本和许可。单独使用 `ask-me` 时，执行 Shell 和委派所需的配套技能若未安装，按项目现有约定处理。
2. **全局指令**　同一宿主只维护一个全局入口。按[默认版说明](instructions/AGENTS.md#使用)或[扮演法版说明](instructions/AGENTS-扮演法.md#使用)填写适用参数，并按本机工具、平台和已安装技能裁剪。新建时只复制「可复制正文」代码块内的内容。已有指令时只合并需要的部分，避免重复章节。项目专属规则留在项目中。
3. **知识库接入**　仅在配置指令且需要接入已有 [ai-memory-template](https://github.com/Czerror/ai-memory-template) 知识库时填写库根，核对库规范和交接链接。未接入时按所选版本的「可选知识库」说明移除相关要求，保留交接和收尾。

从旧版 `dev-workflow` 迁移时，技能目录和指令中的调用名需同步改为 `ask-me`。本次仅安装技能时，保留原指令，另行安排调用名迁移。

## 验证部署

- **指令**　回读目标文件，检查称呼一致、部署参数已替换、本地链接可打开、原有定制仍在。保留执行任务时才填写的占位符。
- **技能**　逐项对照源目录核查文件和相对路径，确认入口的 `name` 与目录名一致。安装了 `ask-me` 时，在本仓库根目录运行以下命令。将引号中的路径替换为实际安装目录，指向含 `SKILL.md` 的那一级。

```sh
python -B -X utf8 skills/ask-me/scripts/selfcheck.py --root "<技能根目录>/ask-me"
```

看到 `[SELFCHECK] PASS` 且退出码为 `0`，表示元数据、编码和本地引用等检查通过。原样复制时可在命令末尾加 `--sync-check skills/ask-me` 与源目录逐文件比对。保留了本地定制时，单独核对预期差异。

**另开一个宿主会话**，按所选内容核对全局指令加载来源或技能清单。安装了技能时，按名称调用并读取一份参考页。若仍显示旧内容，先核对实际加载路径和同名副本。

[技能目录审计](skills/ask-me/references/skill-catalog-budget.md)的静态清单模式另需 Python 3.12+ 和 PyYAML。[PowerShell 菜单验证脚本](skills/shell-commands/references/test-harness.md)需要 PowerShell 7。这两项工具按需使用。

## 来源与许可

初版全局指令模板和三项技能迁自 [Czerror/ai-memory-template 的 6c410ee](https://github.com/Czerror/ai-memory-template/tree/6c410ee37f34b8092938cafb156efa9c26221c76)。[写作与翻译参考页](skills/ask-me/references/writing.md)等资料保留了上游来源。

`ask-me` 随附的许可分别适用于对应的上游内容，复制时请一并保留。[DeepSeek](skills/ask-me/references/LICENSE-DeepSeek.txt) · [Matt Pocock](skills/ask-me/references/LICENSE-Matt-Pocock.txt) · [pstack](skills/ask-me/references/LICENSE-pstack.txt) · [skill-cleaner](skills/ask-me/scripts/LICENSE)
