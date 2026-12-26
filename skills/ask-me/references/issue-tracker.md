# 工单管理

## 读取与查找

按项目、状态、分类或负责人查找工单。使用指定的规格或工单时，核实对象，读完正文与讨论，按最新有效决定核对范围和依赖。

## 工单登记

工单标题采用 Conventional Commits 格式 `type(作用域): 摘要`。`type` 用小写英文，作用域和摘要沿用仓库语言，默认简体中文。例如 `fix(工作台): 修复切换模块时丢失草稿的问题`。

主线程在授权范围内按以下顺序登记，优先复用已有工单。

1. 核对目标项目，遵守[本地 Markdown](#本地-markdown)或[GitHub Issues](#github-issues)的登记要求。
2. 按[模板选用规则](specification-and-tickets.md#规格与工单)确定格式，核对[分类与状态](#分类与状态)。
3. 大型改造在远程登记实施子票前，先复用或发布[主规格工单](specification-and-tickets.md#规格与工单)。
4. 按依赖顺序登记，父工单先于子工单，前置工单先于下游工单。保留实际编号和链接。
5. 建立[父子与阻塞关系](#父子关系与阻塞关系)，用实际编号补齐交叉引用。
6. 逐票回读，核对父子关系、阻塞项和共同验收工单间的双向引用。
7. 整批核对完成后，向用户简报进度。有主规格或决策地图时附上链接。

## 分类与状态

普通工单按项目映射各选一个分类和分诊状态，以分诊状态判断谁可执行。冲突时先核实，更新时只替换变更项。

采用 `wayfinder:*` 标签时，地图只用 `wayfinder:map`，子工单按[决策类型](requirements-and-decisions.md#决策工单)只用 `wayfinder:<类型>`。

## 父子关系与阻塞关系

决策子票归属地图，大型改造的实施子票归属主规格，其他子票归属拆出它们的工单。逐票判断前置依赖，只有开工前必须完成的事项才构成阻塞。

优先使用平台原生关系，仅将平台不支持的关系写入正文。正文列出的阻塞项须逐项核实状态。

## 选取与认领

- **选取**　优先处理用户指定或已分配给自己的工单。另选普通工单时按项目分诊状态筛选。另选决策工单时按地图顺序取首个开放、无人认领且未被阻塞的子工单。
- **认领**　开工前核实执行资格、负责人和前置条件，需认领时登记负责人或认领状态。

## 工单实施

- **就绪**　[选取与认领](#选取与认领)时，依据[工单及讨论](#读取与查找)核实负责人和前置条件。下游基线须包含前置改动，开工所需的定向验证须已通过。共同验收项按整合结果核验。
- **调度**　已就绪且写区互不冲突的工单可并行推进。每次整合前置改动或解除阻塞后，重新核对下游工单的就绪条件。
- **整合**　合并同批改动前对齐基线，逐票核对实际差异和验收证据。分阶段迁移按[接口迁移约定](specification-and-tickets.md#大范围接口迁移的工单拆分)核对批次。
- **验收**　逐项核对验收条件，只勾选已通过项，回写证据并核对结果。完成后按约定[结案](#结案)。

## 结案

将实施工单或[主规格](specification-and-tickets.md#规格与工单)标为已完成前，确认各自的[验收条件](#工单实施)均已满足且结果已回写。项目要求合入后关闭时，先核实目标分支已包含改动。

关闭时点遵循项目约定。关闭前记录结论和证据，远程工单先发[角色评论](#角色回复)，关闭后回读确认。已关闭的工单需要补充结论时，直接追加评论。

**决策工单**　本地在 `## Answer` 下追加答案，远程以结案评论答复。结案后更新[地图索引](requirements-and-decisions.md#跨会话决策地图)，链接原答复。

## 角色回复

在远程工单中报告决策、实施、审查或结案结果时，首行只写项目约定的实际发言角色名并加粗，空一行写结论和依据。

- **架构师**　说明设计取舍、契约与依赖变化。
- **工程师**　记录实施结果、验证证据及解除阻塞的依据。
- **评审者**　说明审查发现、判断依据与复验结论。

### 决策变更的角色回复

远程工单、规格或决策地图中的决定有变时，在原决定所在的工单逐次追加评论，写清原决定、新决定和变更理由，保留原文和历次回复。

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

创建时已知父工单或阻塞项，可直接传 `--parent <父编号>` 或 `--blocked-by <前置编号>`。用 `gh issue view <编号> -R "<仓库>" --json parent,blockedBy,blocking,subIssues` 核对关系。

### 分页与阻塞项

用 `gh api --paginate "repos/<仓库>/issues/<编号>/sub_issues"` 读取全部子工单，读取完整讨论时将 `sub_issues` 换为 `comments`。

用 `gh api "repos/<仓库>/issues/<编号>" --jq .issue_dependencies_summary.blocked_by` 查未关闭的阻塞数。`total_blocked_by` 包含已关闭项。请求失败、分页不全或计数缺失时，先核实再认领。

### 关联方式

仓库支持原生关系但 `gh issue` 缺少参数时，改用 `gh api`。路径用工单编号，请求体用 `gh api "repos/<仓库>/issues/<编号>" --jq .id` 取得的数据库 ID。

- **父子**　`gh api --method POST "repos/<仓库>/issues/<父编号>/sub_issues" -F sub_issue_id=<子工单数据库ID>`
- **阻塞**　`gh api --method POST "repos/<仓库>/issues/<编号>/dependencies/blocked_by" -F issue_id=<前置工单数据库ID>`

仓库不支持子工单时，在父工单中按顺序列出子工单，子工单注明 `Part of #<父编号>`。不支持阻塞关系时，用 `Blocked by: #<前置编号>` 记录。

## 本地 Markdown

在约定目录按主题保存规格、地图和工单，每张工单单独建文件，在主题内依次编号。目录被检索规则忽略时按明确路径读取。讨论追加到 `## Comments`。

采用内嵌模板时，工单用 `Blocked by:` 列出前置编号。

- **实施工单**　有父工单时用 `Parent:` 指向所属规格或父工单。`Category:` 记录分类，`Status:` 记录分诊状态，完成后改为 `resolved`。
- **决策子工单**　`Type:` 记录类型，`Parent:` 指向地图。未认领时省略 `Status:`，认领后填 `claimed`，解决后填 `resolved`。
- **规格与地图**　优先读取可见的 `Status:`，按实际进度填 `open`、`ready-for-agent` 或 `closed`。宿主另有状态字段时按约定同步。

采用内嵌格式的看板只识别英文字段 `Status`。`resolved`、`completed`、`closed`、`done` 和 `wontfix` 视为关闭，其余值或缺少状态行视为打开。更新后回读确认。

[Matt Pocock 许可](LICENSE-Matt-Pocock.txt)
