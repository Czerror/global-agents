# PowerShell

## 创建目录

用 PowerShell 7+ 执行。仅替换父目录 `$parent` 和单级目录名 `$leaf`。父目录填已核实的完整绝对路径，分隔符用 `/`。

```powershell
$ErrorActionPreference = 'Stop'
$parent = '<父目录绝对路径>'
$leaf = 'example-task'
if (-not [IO.Path]::IsPathFullyQualified($parent)) { throw '父目录须为完整绝对路径' }
if ($leaf -in '', '.', '..' -or $leaf.IndexOfAny([IO.Path]::GetInvalidFileNameChars()) -ge 0) { throw '只填一级目录名' }
New-Item -ItemType Directory -Path ([IO.Path]::GetFullPath($leaf, $parent))
```

## 命令与临时目录

- [写入前核验](../SKILL.md#命令与路径)时，PowerShell 7+ 可用 `[IO.Path]::IsPathFullyQualified($path)` 排除 `D:foo` 这类盘符相对路径。
- [仓库测试](../SKILL.md#仓库命令与测试隔离)用 `$env:TEMP = $env:TMP = $Task`。`$Task` 填已建任务目录的绝对路径。
- [原生程序退出码](../SKILL.md#输入与输出)取 `$LASTEXITCODE`，交互会话不退出宿主。cmdlet 用 `-ErrorAction Stop`。通过 .NET 启动的[子进程](test-harness.md)退出后读 `ExitCode`。
- 参数数组、splatting、嵌套引号见[通用调用规范](https://github.com/Misaka-Mikoto-Tech/agent-skills/blob/deebffbeb949b12676124249b78e136e0db3fec2/skills/powershell-safe-invocation/SKILL.md)。

## 源码传递

经 `pnpm exec` 等包装器传递含引号或多行的 Node.js 源码时，优先用单引号 here-string 保留原文，通过标准输入传入。脚本本身需要读取标准输入时，改用脚本文件。

```powershell
$source = @'
console.log("ok")
'@
$source | pnpm exec node --input-type=module
```

## 只读核对端口

```powershell
$listeners = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction Stop
foreach ($listener in $listeners) {
    $ownerId = $listener.OwningProcess
    Get-CimInstance Win32_Process -Filter "ProcessId=$ownerId" -ErrorAction Stop |
        Select-Object ProcessId, ParentProcessId, Name, CreationDate -ErrorAction Stop
}
```

逐项对照启动记录。CIM `CreationDate` 为 `DateTime` 时直接比较。

`Get-NetTCPConnection` 报 `CmdletizationQuery_NotFound` 时，表示没有匹配的监听项。权限不足或其他查询失败时，监听状态仍未确认。
