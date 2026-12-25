---
name: ask-me
description: 用于需求分析与澄清、决策地图、规格编写、工单拆分与管理（含 GitHub Issues 和本地 Markdown）、事实调查、专题调研、研究配图、科研（选题与研究设计、文献检索与综述、引文核验、论文精读、理论推导、实验与统计推断、定性与混合研究、复现与模型验证、项目申报）、领域建模、模块与接口设计、原型验证、本地编程、测试与诊断、性能测量、代码审查与交付、Git 操作（分支、提交、同步、推送）、GitHub 远程协作（PR 创建与合入）、发版、文档与文案写作、翻译审校（含提交信息、PR 标题与正文、发布说明的拟写与格式核对）、项目交接及代理指令与技能的维护和评测。
metadata:
  short-description: "综合工作流"
---

# Ask Me

须配套[本仓公开全局指令](https://github.com/Czerror/global-agents/blob/main/instructions/AGENTS.md)使用。

## 任务判断

按交付物分别选择专业方法和验收条件，材料主题和辅助工具不改变任务性质。

- **判断**　在授权和验收范围内自主选择实现方式，沿用有效的技术决策。
- **核实**　解释行为时核对实现与调用点，续做时按差异或输入指纹定位变化。
- **范围**　仅要求审查、审计、调查、调研或排查结论时只读，限查直接相关依据。审查说明位置、证据和影响。
- **分工**　除简单任务和局部小改外，明确写区和验收条件后，优先委派可独立实施或受益于并行、独立审查、上下文隔离的任务。
- 委派与写区移交按 `subagent-delegation`，Shell 执行和文件清理按 `shell-commands`。缺少对应技能时，遵循全局指令和项目约定。

## 方法选择树

按需选择分支，方法可独立使用或组合。选读小节时，页首和上级章节的共同约束仍适用。

### 需求与规划

├─ 目标、范围不明或须用户取舍 → 先[澄清需求](references/requirements-and-decisions.md#需求澄清)\
│　└─ 目标尚未明确，且需跨会话理清相互依赖的决策 → [跨会话决策地图](references/requirements-and-decisions.md#跨会话决策地图)\
│　　 └─ 可单独表述的待决问题 → [决策工单](references/requirements-and-decisions.md#决策工单)\
├─ 需写明预期行为和验收条件 → [编写规格](references/specification-and-tickets.md#编写规格)\
└─ 需分解实施任务 → [拆分工单](references/specification-and-tickets.md#拆分工单)\
　 └─ 接口变更会同时破坏大量调用方且无法按行为独立交付 → [大范围接口迁移的工单拆分](references/specification-and-tickets.md#大范围接口迁移的工单拆分)

### 工单管理

├─ [读取与查找](references/issue-tracker.md#读取与查找) · [工单登记](references/issue-tracker.md#工单登记) · [模板选用](references/specification-and-tickets.md#规格与工单)\
├─ [分类与状态](references/issue-tracker.md#分类与状态) · [父子关系与阻塞关系](references/issue-tracker.md#父子关系与阻塞关系)\
├─ [选取与认领](references/issue-tracker.md#选取与认领) · [工单实施](references/issue-tracker.md#工单实施) · [结案](references/issue-tracker.md#结案)\
├─ [决策变更的角色回复](references/issue-tracker.md#决策变更的角色回复)\
└─ [本地 Markdown](references/issue-tracker.md#本地-markdown) · [GitHub Issues](references/issue-tracker.md#github-issues)

### 调查与研究

- 仅要求研究方案时，交付设计、依据和预期结果，不启动实验。
- 实验或数据分析时保持原始数据不变，记录数据来源、处理方法、关键参数及适用的对照条件，报告结果的不确定性与局限。

├─ [事实调查](references/investigation-and-research.md#事实调查) · [专题调研](references/investigation-and-research.md#专题调研) · [研究配图](references/investigation-and-research.md#研究配图)\
└─ 科学研究　区分已有证据、待检验的假设和本次结果。\
　 ├─ [选题与假设](references/scientific-research.md#选题与假设) · [研究设计](references/scientific-research.md#研究设计) · [理论推导](references/scientific-research.md#理论推导)\
　 ├─ [文献检索](references/academic-literature.md#文献检索) · [引文核验](references/academic-literature.md#引文核验) · [论文精读](references/academic-literature.md#论文精读) · [文献综述与证据综合](references/academic-literature.md#文献综述与证据综合)\
　 ├─ [实验与抽样设计](references/quantitative-research.md#实验与抽样设计) · [样本量与统计功效](references/quantitative-research.md#样本量与统计功效) · [统计推断](references/quantitative-research.md#统计推断) · [因果推断](references/quantitative-research.md#因果推断) · [敏感性分析](references/quantitative-research.md#敏感性分析)\
　 ├─ [定性研究](references/qualitative-research.md#定性研究) · [混合研究](references/qualitative-research.md#混合研究) · [史料辨析](references/qualitative-research.md#史料辨析) · [文化语境分析](references/qualitative-research.md#文化语境分析)\
　 ├─ [计算复现](references/reproduction-and-validation.md#计算复现) · [独立重复研究](references/reproduction-and-validation.md#独立重复研究) · [模型验证](references/reproduction-and-validation.md#模型验证) · [泛化验证](references/reproduction-and-validation.md#泛化验证)\
　 └─ [成果交付](references/scientific-research.md#成果交付) · [科研项目申报](references/scientific-research.md#科研项目申报)

### 设计

├─ [领域建模](references/design.md#领域建模) · [模块与接口设计](references/design.md#模块与接口设计) · [架构决策记录](references/design.md#架构决策记录) · [原型验证](references/design.md#原型验证)\
└─ [前端设计](references/frontend-design.md#页面与交互) · [分层视差](references/frontend-design.md#分层视差) · [界面验收](references/frontend-design.md#界面验收)

### 开发、测试与审查

编写或修改代码时遵守[编码规范](references/coding-standards.md)和[测试硬约束](references/testing-and-diagnosis.md#测试硬约束)，审查代码时据此核对改动与验证证据。

├─ [TypeScript 类型建模、断言与边界解析](references/typescript-best-practices.md)\
├─ [代码可发现性](references/code-discoverability.md)\
├─ [注释及类型、Lint 抑制指令审查与清理](references/comment-and-suppression-audit.md)\
├─ [缺陷诊断](references/testing-and-diagnosis.md#缺陷诊断) · [缺陷与回归溯源](references/testing-and-diagnosis.md#缺陷与回归溯源)\
├─ [性能诊断、比较与选型、热路径验收](references/benchmark-checklist.md)\
├─ [测试驱动开发](references/testing-and-diagnosis.md#测试驱动开发) · [行为验证](references/testing-and-diagnosis.md#行为验证) · [验证失败](references/testing-and-diagnosis.md#验证失败) · [封板验收](references/testing-and-diagnosis.md#封板验收)\
└─ [审查标准](references/review-standards.md) · [问题判定](references/review-standards.md#问题判定) · [影响半径分析](references/blast-radius.md) · [编写与验证审查规则](references/review-standards.md#编写与验证审查规则)

### 文档、写作与翻译

├─ [写作与改稿](references/writing.md#写作与改稿) · [技术文档编审](references/writing.md#技术文档编审) · [文案修改后复核](references/writing.md#文案修改后复核)\
├─ [提交信息](references/git.md#提交信息) · [PR 标题与正文](references/pr-writing.md)\
├─ [翻译与审校](references/writing.md#翻译与审校) · [中英文排版](references/writing.md#中英文排版)\
└─ [文案与提示词审校](references/writing.md#文案与提示词审校) · [精简与语义核对](references/writing.md#精简与语义核对)

### 工作区与版本管理

- 保留用户改动，包括有意删除。不启停现役服务。
- 限定本地交付或无需远端操作时，不访问远端仓库。
- 非 Git 目录修改已有文件前，将原件备份到任务临时目录。
- Git 禁用 `reset --hard` 和 `clean`。

├─ [目录与查库](references/workspace.md#目录与查库)\
├─ 非 Git 项目 → 以改动前的文件为基线，按约定核对源码、构建产物或部署结果，确认交付版本与已验证版本一致。\
├─ Git\
│　├─ [工作区隔离](references/git.md#工作区隔离) · [分支与同步](references/git.md#分支与同步) · [撤销改动](references/git.md#撤销改动)\
│　├─ [差异核对](references/git.md#差异核对) · [Git 提交](references/git.md#提交改动) · [本地交付](references/git.md#本地交付)\
│　└─ [推送分支](references/git.md#推送) · [分支合入](references/git.md#合入) · [主目录同步](references/git.md#主目录同步) · [工作树与分支清理](references/workspace.md#工作树与分支清理)\
├─ GitHub PR → [创建或更新 PR](references/github.md#创建或更新-pr) · [PR 审查意见](references/github.md#pr-审查意见) · [合入 PR](references/github.md#合入-pr)\
└─ 发版 → [版本与变更日志](references/release.md#版本与变更日志) · [发布准备](references/release.md#发布准备) · [发布标签](references/release.md#发布标签) · [发布核验](references/release.md#发布核验) · [发布重试](references/release.md#发布重试)

### 代理指令与技能

├─ [指令静态审计](references/instruction-audit.md#静态审计) · [指令精简](references/instruction-audit.md#指令精简) · [重复错误根治](references/recurring-errors.md)\
├─ [会话复盘](references/skill-retrospective.md#会话复盘) · [技能触发诊断](references/skill-retrospective.md#技能触发诊断) · [技能清单开销估算](references/skill-catalog-budget.md)\
└─ [调优提案](references/skill-retrospective.md#调优提案) · [调优实施](references/skill-retrospective.md#调优实施) · [修改与同步](references/skill-retrospective.md#修改与同步) · [消融盲测](references/blind-ablation.md)

## 验收与交付

主线程依据需求和证据决定技术方案、测试范围、工单粒度和依赖，负责整合与最终验收。

### 工程改动规模

按工程改动的实质和项目要求分级。达到项目规模复核阈值时先查风险与依赖。仅对证据不足的验收项补充验证。

| 规模 | 适用条件 | 验收重点 |
|---|---|---|
| 轻量 | 仅按用户指定改法调整局部参数、名单、模板或文案，逻辑、权限和公开契约不变 | 核对差异、取值和实际行为 |
| 常规 | 普通功能、缺陷修复、局部重构或未达大型条件的迁移与批量替换 | 核对受影响的行为和接口 |
| 大型 | 项目规定为大型，或涉及跨模块设计、跨模块契约、公开接口、权限或数据读写约定的变更 | 依据规格核对各项改动及整合后的行为 |

### 交付前审查

用户或项目有明确审查要求时按约定执行。复用仍有效的等效审查结果。未指定审查方式时，按交付物和[工程改动规模](#工程改动规模)审查本次改动。

├─ 轻量代码改动 → 主线程核对差异、取值和实际行为。\
├─ 常规及大型代码改动 → 两名未参与实现的审查员按[两轴分工](references/review-standards.md#两轴分工)各审一轴，完成一次[双轴独立审查](references/review-standards.md#双轴独立审查)。\
└─ 文档 → 只做[成稿校对](references/writing.md#成稿校对)。

### 收尾

[交付收尾](references/workspace.md#交付收尾) · [记录与交接](references/workspace.md#记录与交接)
