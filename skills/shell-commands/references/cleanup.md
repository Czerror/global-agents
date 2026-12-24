# 收尾与删除

## 清理范围

- 同批临时材料集中存放，与保留项和工作树分目录隔离。主线程在目录外执行整删。
- 删除任务分支前逐项核实所属仓库、分支名和提交。

## 逐项核对与复查

- **环境**　先查 `pwsh` 版本。7.0 及以上使用 [PowerShell](pwsh.md#删除前核对)，版本过低或不可用时使用 Git Bash。核对、删除和复查使用同一 Shell。
- **路径**　从根逐级核实原路径，目标（含工作树）及其上级目录不得为符号链接或其他重解析点。授权不明先问。
- **整删**　逐项核实内容及归属。硬链接按文件处理。目录内的重解析点只允许符号链接和指向盘符绝对路径的目录联接（Junction），仅移除入口。
- **核验**　脚本仅用于合并同一目标的只读检查，汇总结果和异常。删除后核对退出码和实际状态。

## 删除命令

文件和普通目录只准使用下表写法。单引号内原样写入一个已核实的绝对路径，末尾不加分隔符。

| 对象 | PowerShell | Git Bash |
|---|---|---|
| 文件 | `Remove-Item -LiteralPath '<绝对路径>'` | `command unlink '<绝对路径>'` |
| 空目录 | `Remove-Item -LiteralPath '<绝对路径>'` | `command rmdir -- '<绝对路径>'` |
| 非空目录 | `Remove-Item -LiteralPath '<绝对路径>' -Recurse` | `rm -r -- '<绝对路径>'` |

PowerShell 仅可为只读项在命令末尾追加 `-Force`，且须确认不会改变授权范围外的文件属性。

## Bash 删除

路径以 `/` 开头，用 `pwd -P` 核实当前目录。Windows 下须核实原路径及待删内容中的重解析点类型，可用 `fsutil.exe reparsepoint query` 读取入口信息。

沿原路径逐级用 `find -P '<待查绝对路径>' -maxdepth 0 -type l -print` 查链接。确认各级无重定向且每次 `find` 均成功、无输出后，单独用 `realpath -e -- '<目标绝对路径>'` 核实真实路径和范围。

## Windows 临时工作树

`$Repo` 指向待移除目录外的主工作树。仅用 `git -C "$Repo" -c core.longpaths=true worktree remove "<绝对路径>"` 移除。禁止 `--force` 和批量 `prune`。复查原目录和 `git -C "$Repo" worktree list --porcelain`，核实目录与登记均已移除。
