# 工作区与记录

## 目录与查库

选址先核对用户指定路径和目录用途，续做时从原任务目录定位已有交接或计划。

已接入知识库时遵循库规范。使用 `ai-memory-template` 时，从 `04_Projects/<项目>/index.md` 查项目资料，查历史记录须指定 `01_Daily/<项目>/`。

## 工作树与分支清理

按全局删除护栏核实归属和清理范围，仅用下列完整命令。仅本地交付时不处理远端分支。`$Repo` 指向主工作树。

### 临时工作树

仅移除本次创建且无未提交或未跟踪文件的临时工作树。在待移除工作树外执行，填写已核实的绝对路径。禁止 `--force` 和批量 `prune`。

- Windows　`git -C "$Repo" -c core.longpaths=true worktree remove "<绝对路径>"`
- Linux / macOS　`git -C "$Repo" worktree remove "<绝对路径>"`

复查原目录和 `git -C "$Repo" worktree list --porcelain`，核实目录与登记均已移除。

### 任务分支

仅清理本次创建、已合入且无新增提交的任务分支。保留长期、备份及状态不明的分支。核实仓库和目标分支的合入记录，确认待删分支仍指向已合入的任务提交。`branch -d` 的上游检查不能替代合入证据。

- **本地**　`git -C "$Repo" branch -d -- '<分支名>'`，禁止强删。
- **远端**　核对推送目标和远端分支当前提交，仅用 `git -C "$Repo" push '--force-with-lease=refs/heads/<分支名>:<已核实的任务提交号>' --delete -- '<远端>' 'refs/heads/<分支名>'`。

## 交付收尾

按约定终点核对交付物和验收证据。清理前确认交付物及其必要依赖仍可取用，按授权保留复核材料。

## 记录与交接

- 已接入知识库且应记日记时，按库规范追加，保留旧条目，已有正文只附链接。使用 `ai-memory-template` 时，按[记忆条目模板](https://github.com/Czerror/ai-memory-template/blob/main/05_Templates/记忆条目.md)追加到 `01_Daily/<项目>/<YYYYMMDD>/daily.md`。
- 需要交接时，按全局指令和[任务交接模板](https://github.com/Czerror/ai-memory-template/blob/main/05_Templates/任务交接模板.md)维护同一份交接文档。
