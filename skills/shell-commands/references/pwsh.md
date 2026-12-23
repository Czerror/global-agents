# PowerShell

## 命令与临时目录

独立调用示例要求项目已声明 `test`，`$Repo` 和已创建的 `$Task` 均为绝对路径。

```powershell
$ErrorActionPreference = 'Stop'
$env:TEMP = $env:TMP = $Task
pnpm --dir "$Repo" test
$testExit = $LASTEXITCODE
exit $testExit
```

- 按[输入与输出](../SKILL.md#输入与输出)保留原生退出码，交互会话不退出宿主。
- cmdlet 用 `-ErrorAction Stop`，固定删除命令除外。勿误读上次的 `$LASTEXITCODE`。用 .NET 启动的[子进程](test-harness.md)退出后读 `ExitCode`。
- 大文件用 `Get-Content -TotalCount` 或 `-Tail` 限行。参数数组、splatting、嵌套引号见[通用调用规范](https://github.com/Misaka-Mikoto-Tech/agent-skills/blob/deebffbeb949b12676124249b78e136e0db3fec2/skills/powershell-safe-invocation/SKILL.md)。

## 只读核对端口

```powershell
$listeners = Get-NetTCPConnection -LocalPort $Port -State Listen
foreach ($listener in $listeners) {
    $ownerId = $listener.OwningProcess
    Get-CimInstance Win32_Process -Filter "ProcessId=$ownerId" |
        Select-Object ProcessId, ParentProcessId, Name, CreationDate
}
```

逐项核对启动记录以防 PID 复用。CIM `CreationDate` 已是 `DateTime` 时直接比较。区分无监听、权限不足和查询失败。

## 删除前核对

`Resolve-Path -LiteralPath` 核实真实路径和范围，不能只比前缀。沿原路径从根到目标逐级用 `Get-Item -LiteralPath '<待查绝对路径>' -Force -ErrorAction Stop` 检查 `Attributes` 和 `LinkType`。

整删前用 `Get-ChildItem -LiteralPath` 加 `-Force -ErrorAction Stop` 逐层核查全部子项的同一组属性。遇链接或重解析点即停，不跟随。

Windows 下，无 Git 管理项的普通临时目录可用只读脚本 [Test-TaskCleanup.ps1](../scripts/Test-TaskCleanup.ps1) 合并核验。`-TemporaryRoot` 取全局指令已配置的 `<任务临时根>`，`-TaskDirectory` 指定其下的本次任务目录，`-LiteralPath` 指定核验目标（默认任务目录），`-Keep` 列出保留项。用 Windows 盘符绝对路径，分隔符用反斜杠，末尾不加分隔符。另核归属、授权和停写，结果不符即停。

普通文件或目录只准直接、独立执行 `Remove-Item -LiteralPath '<已核实的完整绝对路径>'`，单引号内原样写一个路径，仅整删已核实边界且无链接的非空目录可加 `-Recurse`，只读项按需加 `-Force`，禁止其他任何写法。

## 常见解析问题

| 现象 | 处理 |
|---|---|
| 中文输出乱码 | 确认是 UTF-8 后用 `rg -n -m 40 "^" -- "$file"` 或 Node 按 UTF-8 读取并核对原文。先查终端编码，保留源文件。 |
| `An empty pipe element is not allowed` | 变量接收 `foreach` 结果再格式化，或改用 `ForEach-Object` |
| `Read-Host` 后调用 `Trim()` 报空值，或 `switch` 的 `break` 未退出外层循环 | 见[菜单输入与退出](interactive-script.md#输入与退出) |
| 嵌套引号拆散参数 | 用参数数组或逐项填 `ProcessStartInfo.ArgumentList`，长文本用 here-string |
| `\t`、`\n` 未转义 | PowerShell 用反引号转义，路径中的反斜杠按字面保留 |
