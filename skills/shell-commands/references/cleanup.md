# 收尾与删除

## 核验与执行

**安全删除语法**

- **路径**　禁止通过通用环境变量传递或拼接删除目标。除 [PowerShell 散件批删](#散件批量清理)外，直接填写单个已核实的真实绝对路径，末尾不加分隔符。
- **执行**　在同一 Shell 内核验并直接执行规定命令。禁止跨 Shell 传递删除目标或在命令正文中嵌套调用 Shell 执行删除。
- **管道**　禁止用多层管道包装删除命令。批删时只将已核验的普通文件集合直接交给删除命令。

**文件系统防护**

- **链接与挂载点**　从根逐级核实真实绝对路径，父路径不得含符号链接或重解析点。禁止沿链接或跨挂载点递归清理。链接入口按平台规定处理。
- **硬链接**　删除前确认每个待删文件的全部入口均在本批范围内。已确认只有一个入口的文件无需列举。存在批外入口或无法核实时整批停止。
- **属性分组**　按平台识别受保护项，与普通项统一核验。PowerShell 散件先批删普通组，成功后再按绝对路径逐项处理受保护组。

**执行前提**

- 主线程在目标外清理。临时材料与保留项、工作树分开存放。优先清理全部内容均可删除的最外层目录。工作树和分支只用 Git 原生命令清理。
- 先确认归属、授权、保留项和停写状态。约定的任务临时根外须用户本次明确授权。禁止整删临时根及其上级目录。
- 散件只枚举一次目录，复用匹配结果分组，自选能核实全部硬链接入口的方法。
- 每批先统一核验，每次调用只执行一条规定的删除命令。核验不全、目标有变、执行失败、被拒或结果不明即停，禁止绕过或重试。成功后只做对应方法要求的复查。

## 删除命令

### Windows

先核对 [PowerShell 实际版本](pwsh.md#删除前核对)。仅限 7 及以上版本，不可用时才选 CMD 或 Git Bash。目标不得为重解析点，仅 CMD 可按下文移除目录链接入口。

#### PowerShell

以文件为删除目标时，隐藏、系统或只读文件归入受保护组，按已核实的绝对路径逐项强制删除。

- 普通文件或空目录　`Remove-Item -LiteralPath '<路径>' -ErrorAction Stop`
- 非空实体目录　`Remove-Item -LiteralPath '<路径>' -Recurse -ErrorAction Stop`
- 受保护文件　`Remove-Item -LiteralPath '<文件绝对路径>' -Force -ErrorAction Stop`

##### 整目录核验

确认目录内容全部可清理且无保留项后直接整删。内部符号链接和指向盘符绝对路径的 Junction 只移除入口，其他重解析点即停。目录或其内容有受保护属性时才可追加 `-Force`，涉及硬链接先用 `fsutil hardlink list '<文件路径>'` 核实全部入口。

##### 散件批量清理

按文件名区分大小写匹配直属非重解析点文件。`$keep` 只填其中要保留的文件原名，多项用逗号分隔，无则填 `@()`。

在同一次 PowerShell 调用中先设 `$ErrorActionPreference = 'Stop'`，再分组并列出受保护文件的绝对路径。

```powershell
$keep = @('<保留文件名>')
$files = @(Get-ChildItem -LiteralPath '<目录>' -File -Force -Attributes !ReparsePoint -ErrorAction Stop)
if ($keep.Where({ -not @($files.Name).Contains($_) }).Count) { throw '保留项不全' }
$batch = $files.Where({ $_.Name -clike '<文件名模式>' -and -not $keep.Contains($_.Name) })
$special, $normal = $batch.Where({ $_.Attributes -band [IO.FileAttributes]'Hidden,System,ReadOnly' }, 'Split')
$special.FullName
```

在两段命令之间核验 `$batch` 的硬链接入口。整批通过后才可批删 `$normal`。

```powershell
$normal | Remove-Item -ErrorAction Stop
```

仅在上述调用成功后，按返回的绝对路径逐项独立执行受保护文件命令。

#### CMD

仅用原生 CMD 和无空白、无命令特殊字符的盘符绝对路径。用 `cd` 核实当前位置，`dir /a` 从父目录核实目标类型。逐级用 `fsutil reparsepoint query <路径>` 核实入口，只有错误码 `4390` 表示非重解析点。

- 单个普通文件　`del /a:-l-r-h-s <路径>`
- 空目录或目录链接入口　`rd <路径>`

真实目录用 `dir /a <路径>` 确认空目录，非空保留并报告。链接仅接受 `dir /a:dl <父目录>` 与重解析标记共同确认的目录符号链接或指向盘符绝对路径的 Junction。禁止 `/s`、强制删除和批量展开。

#### Git Bash

Git Bash / MSYS2 用 `pwd -P` 确认当前位置。逐级执行 `find -P '<路径>' -maxdepth 0 -type l -print -quit`，再用 `realpath -e -- '<路径>'` 核实范围。整删前执行 `find -P '<目录>' -type l -print -quit`。查链接的命令均须成功且无输出。另查 Windows 重解析点，发现即停。

- 普通文件　`command unlink '<路径>'`
- 空目录　`command rmdir -- '<路径>'`
- 非空实体目录　`rm -r -- '<路径>'`

### Linux 与 macOS

Bash / Zsh 用 `pwd -P` 确认当前位置，逐级核实路径。Linux 查 `/proc/self/mountinfo`，macOS 查 `mount`。目标本身或整树清理范围内有挂载点即停，不能仅凭设备号相同排除绑定挂载。

散件只枚举直属项，排除保留项。整树清理先排除挂载点，再用 `find -P` 枚举，不跟随符号链接。

常规文件按设备号和 inode 分组。每组不同待删目录项的数量须等于硬链接数。以下命令依次输出设备号、inode 和硬链接数。

- GNU　`stat -c '%d %i %h' '<路径>'`
- macOS　`stat -f '%d %i %l' '<路径>'`

按实际删除权限和不可变标志识别受保护项，不以点号开头或文件只读作为判据。需要更改权限、标志或提权才能删除时，整批停止。

核验通过后逐项执行，每项成功后再处理下一项。整树从深到浅清理，符号链接只移除入口。

- 文件或符号链接入口　`command unlink '<绝对路径>'`
- 空目录　`command rmdir '<绝对路径>'`
