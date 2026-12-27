# PowerShell 交互式菜单与启动器

编写含 `Read-Host` 的菜单或后台服务启动器时参考本页。命令执行与权限边界见 [SKILL.md](../SKILL.md)。

## 输入与退出

无人值守菜单明确退出条件和 EOF 行为。需区分空行与 EOF 时，先判断 `Read-Host` 是否返回 `$null`，再转字符串。重定向时跳过 `Clear-Host`，保留状态输出。

## 后台服务

按[服务与进程](../SKILL.md#服务与进程)启动、验收和清理。用 `Start-Process -WindowStyle Hidden -PassThru` 启动，保留返回的进程对象。路径含空格时核对实际参数边界，必要时用 `ProcessStartInfo.ArgumentList` 逐项传入。

用本次实例的输出核对状态。可能含凭据时只提取必要的非敏感字段，不直接落盘或回显。

## 验证

按验收范围选用[预定输入验证](test-harness.md#1-重定向输入)和[真实交互与服务验证](test-harness.md#2-交互与收尾)。
