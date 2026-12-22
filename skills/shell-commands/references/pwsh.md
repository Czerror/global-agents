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

- 按[输入与输出](../SKILL.md#输入与输出)保留原生退出码，交互会话直接报告，不退出宿主。
- cmdlet 用 `-ErrorAction Stop`，勿误读上次的 `$LASTEXITCODE`。用 .NET 启动的[子进程](test-harness.md)退出后读 `ExitCode`。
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

用 `Resolve-Path -LiteralPath` 核实路径和授权范围，不能只比字符串前缀。沿原路径从根到目标逐级用 `Get-Item -LiteralPath '<待查绝对路径>' -Force -ErrorAction Stop` 核对 `Attributes` 和 `LinkType`。

整删非空目录前用 `Get-ChildItem -LiteralPath '<已核实的目录绝对路径>' -Recurse -Force -Attributes ReparsePoint -ErrorAction Stop` 查全部子项的重解析点，不跟随链接。无法判定的重解析点也保留并报告。

普通文件或目录只准直接、独立执行 `Remove-Item -LiteralPath '<已核实的完整绝对路径>'`，单引号内原样写一个路径，仅整删已核实边界且无链接的非空目录可加 `-Recurse`，只读项按需加 `-Force`，禁止其他任何写法。

## 常见解析问题

| 现象 | 处理 |
|---|---|
| 中文输出乱码 | 确认是 UTF-8 后用 `rg -n -m 40 "^" -- "$file"` 或 Node 按 UTF-8 读取并核对原文。先查终端编码，保留源文件。 |
| `An empty pipe element is not allowed` | 变量接收 `foreach` 结果再格式化，或改用 `ForEach-Object` |
| `Read-Host` 后调用 `Trim()` 报空值 | 按[菜单约定](interactive-script.md)区分 EOF 与空输入 |
| `switch` 的 `break` 没有退出外层循环 | 用退出标志或带标签的 `break` |
| 嵌套引号拆散参数 | 用参数数组或逐项填 `ProcessStartInfo.ArgumentList`，长文本用 here-string |
| `\t`、`\n` 未转义 | PowerShell 用反引号转义，路径中的反斜杠按字面保留 |
