# 工单管理

## 读取与查找

按项目、状态、分类或负责人查找工单。使用指定的规格或工单时，核实对象，读完正文与讨论，按最新有效决定核对范围和依赖。

## 工单登记

优先复用已有工单。获准新建时，主线程核对目标项目，按[依赖顺序](#父子关系与阻塞关系)登记，保留实际编号和链接。

[模板选用](specification-and-tickets.md#规格与工单) · [分类与状态](#分类与状态) · [本地 Markdown](#本地-markdown) · [GitHub Issues](#github-issues)

## 分类与状态

普通工单按项目映射各选一个分类和分诊状态，以分诊状态判断谁可执行。冲突时先核实，更新时只替换变更项。

采用 `wayfinder:*` 标签时，地图只用 `wayfinder:map`，子工单按[决策类型](requirements-and-decisions.md#决策工单)只用 `wayfinder:<类型>`。

## 父子关系与阻塞关系

从已有工单拆出的子工单归属原工单。只有开工前必须完成的事项才构成阻塞。

优先使用平台原生关系，仅将平台不支持的关系写入正文。正文列出的阻塞项须逐项核实状态。

## 选取与认领

- **选取**　优先处理用户指定或已分配给自己的工单。另选普通工单时按项目分诊状态筛选。另选决策工单时按地图顺序取首个开放、无人认领且未被阻塞的子工单。
- **认领**　开工前核实执行资格、负责人和前置条件，需认领时登记负责人或认领状态。

## 工单实施

- **就绪**　依据[工单及讨论](#读取与查找)核实前置条件。下游基线须包含通过定向验证的前置改动，仅能整体验证的[接口迁移](specification-and-tickets.md#大范围接口迁移的工单拆分)按整合结果验收。
- **整合**　合并同批改动前对齐基线，逐单核对实际差异和验收证据。

[选取与认领](#选取与认领) · [结案](#结案)

## 结案

关闭前记录结论和证据。要求合入后关闭时，核实目标分支已包含改动。已关闭的工单需要补充结论时，直接追加评论。

**决策工单**　有结论后，本地在 `## Answer` 下追加答案，远程以评论答复，变更既有决定时用[角色回复](#决策变更的角色回复)。结案后更新[地图索引](requirements-and-decisions.md#跨会话决策地图)，链接原答复。

## 决策变更的角色回复

远程工单、规格或决策地图中的决定有变时，在对应工单逐次追加评论，保留原文和历次回复。

首行只写项目约定的实际发言角色名并加粗，空一行写清原决定、新决定和变更理由。

**架构师**侧重设计取舍，**评审者**侧重判断依据，**工程师**侧重实现约束或验证结果。

## GitHub Issues

`<仓库>` 用 `所有者/仓库名`。首次创建前用 `gh repo view "<仓库>" --json nameWithOwner` 核实目标。只有编号且类型不明时，用 `gh api "repos/<仓库>/issues/<编号>" --jq 'has("pull_request")'` 辨别，返回 `true` 表示 PR。

| 操作 | 命令 |
|---|---|
| 查找 | `gh issue list -R "<仓库>" --state open --label "<标签>" --json number,title,labels,assignees` |
| 读取 | `gh issue view <编号> -R "<仓库>" --json number,title,body,state,labels,assignees,comments` |
| [创建](#工单登记) | `gh issue create -R "<仓库>" --title "<标题>" --body-file "<正文文件>"` |
| [替换状态](#分类与状态) | `gh issue edit <编号> -R "<仓库>" --remove-label "<旧状态>" --add-label "<新状态>"` |
| 关联子工单 | `gh issue edit <父编号> -R "<仓库>" --add-sub-issue <子编号>` |
| 添加阻塞项 | `gh issue edit <编号> -R "<仓库>" --add-blocked-by <前置编号>` |
| [认领](#选取与认领) | `gh issue edit <编号> -R "<仓库>" --add-assignee "@me"` |
| 追加答复 | `gh issue comment <编号> -R "<仓库>" --body-file "<回复文件>"` |
| [关闭](#结案) | `gh issue close <编号> -R "<仓库>"` |

创建时已知父工单或阻塞项，可直接传 `--parent <父编号>` 或 `--blocked-by <前置编号>`。

### 分页与阻塞项

用 `gh api --paginate "repos/<仓库>/issues/<编号>/sub_issues"` 读取全部子工单，读取完整讨论时将 `sub_issues` 换为 `comments`。

用 `gh api "repos/<仓库>/issues/<编号>" --jq .issue_dependencies_summary.blocked_by` 查未关闭的阻塞数。`total_blocked_by` 包含已关闭项。请求失败、分页不全或计数缺失时，先核实再认领。

### 关联方式

仓库支持原生关系但 `gh issue` 缺少参数时，改用 `gh api`。路径用工单编号，请求体用 `gh api "repos/<仓库>/issues/<编号>" --jq .id` 取得的数据库 ID。

- **父子**　`gh api --method POST "repos/<仓库>/issues/<父编号>/sub_issues" -F sub_issue_id=<子工单数据库ID>`
- **阻塞**　`gh api --method POST "repos/<仓库>/issues/<编号>/dependencies/blocked_by" -F issue_id=<前置工单数据库ID>`

仓库不支持子工单时，在地图中按顺序列出子工单，子工单注明 `Part of #<父编号>`。不支持阻塞关系时，用 `Blocked by: #<前置编号>` 记录。

## 本地 Markdown

在约定目录按主题保存规格、地图和工单，每张工单单独建文件，在主题内依次编号。目录被检索规则忽略时按明确路径读取。讨论追加到 `## Comments`。

采用内嵌模板时，工单用 `Blocked by:` 列出前置编号。

- **实施工单**　`Category:` 记录分类，`Status:` 记录分诊状态，完成后改为 `resolved`。
- **决策子工单**　`Type:` 记录类型，`Parent:` 指向地图。未认领时省略 `Status:`，认领后填 `claimed`，解决后填 `resolved`。
- **规格与地图**　优先读取可见的 `Status:`，按实际进度填 `open`、`ready-for-agent` 或 `closed`。宿主另有状态字段时按约定同步。

采用内嵌格式的看板只识别英文字段 `Status`。`resolved`、`completed`、`closed`、`done` 和 `wontfix` 视为关闭，其余值或缺少状态行视为打开。更新后回读确认。

[Matt Pocock 许可](LICENSE-Matt-Pocock.txt)
