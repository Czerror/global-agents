#requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $TaskDirectory,
    [string] $LiteralPath = $TaskDirectory,
    [string[]] $Keep = @()
)

$ErrorActionPreference = 'Stop'
$temporaryRoot = '<任务临时根>'

function Assert-CleanupPath([string] $Value) {
    if ($Value -cmatch '^[A-Za-z]:\\$') { return }
    if ($Value -notmatch '^[A-Za-z]:\\' -or $Value.Substring(3) -match "[/:'*?""<>|\x00-\x1f\u2018-\u201b]|[. ](\\|$)|~[0-9]+(\.|\\|$)" -or
        $Value.EndsWith('\') -or [IO.Path]::GetFullPath($Value) -cne $Value) {
        throw '路径须为可直接核对的完整绝对路径。'
    }
}

function Test-CleanupOverlap([string] $Ancestor, [string] $Path) {
    $Ancestor.Equals($Path, [StringComparison]::OrdinalIgnoreCase) -or
        $Path.StartsWith($Ancestor.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase)
}

function Get-CleanupEntryKind($Entry) {
    if ($Entry.Name -ieq '.git') { throw '发现 Git 管理项，不适用普通临时目录核验。' }
    if ($null -eq $Entry.Attributes -or $null -eq $Entry.PSIsContainer -or !$Entry.PSObject.Properties['LinkType']) {
        throw '无法核实文件属性或链接类型。'
    }
    $linkType = $Entry.LinkType
    if ($Entry.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        switch ($linkType) {
            'SymbolicLink' {
                if ($Entry.PSIsContainer) { return 'DirectorySymbolicLink' }
                return 'FileSymbolicLink'
            }
            'Junction' {
                # Junction 与卷挂载点共用标签。只读入口记录的路径，不解析目标。
                if ($Entry.PSIsContainer -and [string]$Entry.Target -match '^[A-Za-z]:\\') { return 'Junction' }
            }
        }
        throw "重解析点类型未知或无法核实。$($Entry.FullName)"
    }
    if ($linkType -eq 'HardLink' -and !$Entry.PSIsContainer) { return 'HardLink' }
    if ($linkType) { throw "无法核实链接类型。$($Entry.FullName)" }
    if ($Entry.PSIsContainer) { return 'Directory' }
    return 'File'
}

function Get-CheckedEntry([string] $Value) {
    $parts = [Collections.Generic.Stack[string]]::new()
    for ($node = [IO.DirectoryInfo]::new($Value); $node; $node = $node.Parent) {
        $parts.Push($node.FullName)
    }
    while ($parts.Count) {
        $item = Get-Item -LiteralPath $parts.Pop() -Force -ErrorAction Stop
        if ((Get-CleanupEntryKind $item) -notin 'Directory', 'File', 'HardLink') { throw '目标路径含符号链接或目录联接。' }
    }
    if ((Resolve-Path -LiteralPath $Value -ErrorAction Stop).ProviderPath -cne $Value) {
        throw '实际路径与指定路径不符。'
    }
    return $item
}

if ($temporaryRoot.StartsWith('<')) { throw '请先在部署副本中配置任务临时根。' }
Assert-CleanupPath $temporaryRoot
if ([IO.Path]::GetPathRoot($temporaryRoot) -eq $temporaryRoot) { throw '任务临时根须为专用目录。' }
Assert-CleanupPath $TaskDirectory
Assert-CleanupPath $LiteralPath
if ([IO.Path]::GetDirectoryName($TaskDirectory) -cne $temporaryRoot -or
    ($LiteralPath -cne $TaskDirectory -and !$LiteralPath.StartsWith($TaskDirectory + '\', [StringComparison]::Ordinal))) {
    throw '目标超出本次任务目录。'
}
if ((Get-Location).Provider.Name -ne 'FileSystem') { throw '无法核实文件系统当前位置。' }
foreach ($location in (@((Get-Location).ProviderPath, [Environment]::CurrentDirectory) | Select-Object -Unique)) {
    if (!$location -or (Test-CleanupOverlap $LiteralPath $location)) { throw '目标是当前或上级目录，或无法核实当前位置。' }
    Assert-CleanupPath $location
    $null = Get-CheckedEntry $location
}
foreach ($retained in $Keep) {
    Assert-CleanupPath $retained
    if ((Test-CleanupOverlap $LiteralPath $retained) -or (Test-CleanupOverlap $retained $LiteralPath)) {
        throw '目标与保留项重叠。'
    }
    $null = Get-CheckedEntry $retained
}

$entry = Get-CheckedEntry $LiteralPath
if (!$entry.PSIsContainer) { throw '只核验目录。' }
$files = $folders = 0
$hardLinks = $fileSymbolicLinks = $directorySymbolicLinks = $junctions = 0
$readOnly = [int][bool]($entry.Attributes -band [IO.FileAttributes]::ReadOnly)
$pending = [Collections.Generic.Stack[string]]::new()
$pending.Push($LiteralPath)
while ($pending.Count) {
    $folder = $pending.Pop()
    foreach ($child in (Get-ChildItem -LiteralPath $folder -Force -ErrorAction Stop)) {
        switch (Get-CleanupEntryKind $child) {
            'Directory' { $folders++; $pending.Push($child.FullName) }
            'File' { $files++ }
            'HardLink' { $files++; $hardLinks++ }
            'FileSymbolicLink' { $fileSymbolicLinks++ }
            'DirectorySymbolicLink' { $directorySymbolicLinks++ }
            'Junction' { $junctions++ }
        }
        if ($child.Attributes -band [IO.FileAttributes]::ReadOnly) { $readOnly++ }
    }
}
[pscustomobject]@{
    Path = $LiteralPath
    Files = $files
    Subdirectories = $folders
    ReadOnly = $readOnly
    # 仅统计 LinkType 识别出的硬链接。零值不能证明文件属性未共享。
    HardLinks = $hardLinks
    FileSymbolicLinks = $fileSymbolicLinks
    DirectorySymbolicLinks = $directorySymbolicLinks
    Junctions = $junctions
}
