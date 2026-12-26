# PowerShell

## 命令与临时目录

- [仓库测试](../SKILL.md#命令与路径)用 `$env:TEMP = $env:TMP = $Task`。`$Task` 填已建任务目录的绝对路径。
- [原生程序退出码](../SKILL.md#输入与输出)取 `$LASTEXITCODE`，交互会话不退出宿主。cmdlet 用 `-ErrorAction Stop`。通过 .NET 启动的[子进程](test-harness.md)退出后读 `ExitCode`。
- 参数数组、splatting、嵌套引号见[通用调用规范](https://github.com/Misaka-Mikoto-Tech/agent-skills/blob/deebffbeb949b12676124249b78e136e0db3fec2/skills/powershell-safe-invocation/SKILL.md)。

## 只读核对端口

```powershell
$listeners = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction Stop
foreach ($listener in $listeners) {
    $ownerId = $listener.OwningProcess
    Get-CimInstance Win32_Process -Filter "ProcessId=$ownerId" -ErrorAction Stop |
        Select-Object ProcessId, ParentProcessId, Name, CreationDate -ErrorAction Stop
}
```

逐项核对启动记录以防 PID 复用。CIM `CreationDate` 已是 `DateTime` 时直接比较。

`Get-NetTCPConnection` 报 `CmdletizationQuery_NotFound` 时，表示没有匹配的监听项。权限不足或其他查询失败时，监听状态仍未确认。

## 删除前核对

在实际执行进程检查 `$PSVersionTable.PSVersion.Major`，低于 7 或无法确认时禁用 PowerShell 删除。

单项逐级用 `Get-Item -LiteralPath '<绝对路径>' -Force -ErrorAction Stop` 检查属性和链接类型，再用 `Resolve-Path -LiteralPath` 核实路径。

[核验与执行](cleanup.md#核验与执行) · [删除命令](cleanup.md#删除命令) · [散件批量清理](cleanup.md#散件批量清理)
