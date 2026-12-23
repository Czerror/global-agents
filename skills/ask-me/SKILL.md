---
name: ask-me
description: 用于调查研究与配图、软件设计与开发、审查与交付、写作、翻译与审校、项目记录与交接，以及代理指令和技能的维护与评测。
metadata:
  short-description: "调查研究与配图、需求与设计、前端验收、代码开发与交付、写作、翻译与审校、代理指令和技能的优化与评测"
---

# Ask Me

须配套[本仓公开全局指令](https://github.com/Czerror/global-agents/blob/main/instructions/AGENTS.md)使用。目标、范围不明或须用户取舍时先[澄清](references/requirements-and-decisions.md#需求澄清)。受派成员按简报定范围，缺关键决定上报派发方。

## 任务判断

- 按交付物定职责和专业视角，不随材料主题改变。
- 沿用已确认且未变的范围、授权、技术决策和交付约定。单独审查、审计、调研或排查只读，限查直接相关依据。审查说明位置、证据和影响。
- 解释行为核对实现与调用点。续做按差异或输入指纹定位变化，复用[等效证据](#任务规模与验收)。
- **分工**　除简单任务和局部小改外，明确写区和验收条件后，优先委派可独立实施或受益于并行、独立审查、上下文隔离的任务。
- 验收须能检出偏差。仅润色已验收的回复时只复核成稿。
- 需要交接、记录或留存材料时，按[记录与交接](references/workspace.md#记录与交接)处理。

## 规划与设计

- 按需[领域建模](references/design.md#领域建模)、[设计模块与接口](references/design.md#模块与接口设计)或[验证原型](references/design.md#原型验证)，说明取舍和验证缺口。跨会话决策相互依赖时用[决策地图](references/requirements-and-decisions.md#跨会话决策地图)。
- [前端设计与验收](references/frontend-design.md)实测目标视口。
- 按用户要求、项目约定和[任务规模](#任务规模与验收)决定是否编写[规格](references/specification-and-tickets.md#编写规格)、[拆分可独立验收的工单](references/specification-and-tickets.md#拆分工单)。[跨模块迁移](references/specification-and-tickets.md#跨模块迁移)先定切换顺序。仅规划时交付方案或工单，获准创建才[登记](references/specification-and-tickets.md#工单登记)。

## 开发模式与交付

主线程依据需求和证据决定技术方案、测试范围、工单粒度和依赖，负责分工、整合与最终验收。实现者在写区内编码、定向验证和修复。

在宿主允许的范围内，仓库流程按用户要求、当前分支 `AGENTS.md` 及项目约定、宿主默认值、技能预设的顺序确定。

- 按项目要求[隔离工作区](references/planning-and-implementation.md#工作区隔离)，按[规模](#任务规模与验收)决定是否[逐单实施](references/planning-and-implementation.md#按工单逐项实施)。依[规范](#全局编码与测试规范)完成[实施与验证](references/planning-and-implementation.md#实施与验证)，按约定[提交](references/planning-and-implementation.md#提交改动)。
- 用户限定[本地交付](references/review-and-delivery.md#31-本地交付)或无需远端操作时不访问远端仓库。非 Git 目录跳过 Git 流程，仅在修改已有文件前备份原件到任务临时目录。
- [远程交付](references/review-and-delivery.md#32-远程交付)按约定止于推送、交审或合入，合入后[收尾](references/review-and-delivery.md#4-合入后收尾)。
- 仅[起草或审校 PR 文案](references/pr-writing.md)不启动代码交付。[发版与重试](references/release.md)独立于合入，仅核验不发布。

## 审查

查阅适用的项目约定，按[标准](references/review-standards.md)判定并报告问题。

- 交付按规模和终点确定[独立审查](references/review-and-delivery.md#1-交付前独立审查)与[封板](references/review-and-delivery.md#2-封板门禁)要求。
- [分析影响半径](references/blast-radius.md)时核实时序、异常状态和可达性，逐项报告关键安全前提的[证据等级](references/blast-radius.md#证据等级)与缺口。
- [编写与验证审查规则](references/review-standards.md#编写与验证审查规则)。

## 诊断与分析

- [缺陷诊断](references/testing-and-diagnosis.md#缺陷诊断)查根因，定位引入点时[溯源](references/testing-and-diagnosis.md#缺陷与回归溯源)。
- 性能诊断、涉及性能的比较与选型、热路径验收，按[性能核查清单](references/benchmark-checklist.md)选择测量范围。
- 反复改错文件或重复实现时[核查命名与模块归属](references/code-discoverability.md)，提出重构建议。

## 调查与研究

[调查事实与成因](references/investigation-and-research.md#事实调查)时查原始记录，[专题研究](references/investigation-and-research.md#专题研究)核对来源独立性和分歧，[研究配图](references/investigation-and-research.md#研究配图)核对成图。关键判断附出处，区分事实、推断和未知，说明缺证影响。

## 写作与翻译

受托写作或改稿时，按[用途和受众](references/writing.md)取舍，改稿后[复核成稿](references/writing.md#文案修改后复核)。

- 按读者任务[编审技术文档](references/writing.md#技术文档编审)。
- [翻译与审校](references/writing.md#翻译与审校)适用于各类文本，同权双语维护须授权。
- 按目标语言[校对中英文排版](references/writing.md#中英文排版)，保留机器可读字段格式。
- [审校提示词和可见文案](references/writing.md#文案与提示词审校)时核实来源与输出，获授权且能验证行为才改。
- [精简文档、注释或代理指令](references/writing.md#精简与语义核对)时保留原意、补齐必要契约。

## 代理指令与技能优化

- 优先用可验证机制[根治重复错误](references/recurring-errors.md)。[审计与精简](references/instruction-audit.md)区分已强制执行和仍需判断的规则。
- [复盘会话](references/skill-retrospective.md#会话复盘)筛选可长期改善技能的经验，按授权[提议或调优](references/skill-retrospective.md#提案与实施)。
- 修改或同步技能前按[修改与同步](references/skill-retrospective.md#修改与同步)核验。
- [诊断技能误触发或漏用](references/skill-retrospective.md#技能触发诊断)。
- [指令、提示词与技能消融盲测](references/blind-ablation.md)按预注册判据取舍。[估算清单开销](references/skill-catalog-budget.md)区分磁盘与实际展示。

- 保留执行者、动作、条件、时序、约束强度、否定、例外、责任、副作用、失败方式及后果。
- 规则只完整定义一次。引用保留必要条件和限制，其余链接原文。
- 自行提炼外部方法和关键反例。外部原文和长示例只在相应资料末尾附固定版本远程链接。

修改本技能后在技能根目录运行 `python -B -X utf8 scripts/selfcheck.py` 核对元数据、编码和链接。

## 任务规模与验收

按改动实质和项目硬性条件分级。达到项目规模复核阈值时先查风险与依赖。

按影响验证可观察行为，完成指定步骤和项目门禁。复用输入未变的等效证据（含组合命令和测试内构建），只补验受影响、缺证、冲突或须独立核查的部分。

| 规模 | 判断与实施 | 交付前验证 |
|---|---|---|
| 轻量 | 仅按用户指定改法调整局部参数、名单、模板或文案，逻辑、权限和公开契约不变 | 核对差异、取值和实际行为。本地交付（含合入）或仅推分支按此验收，提 PR 前补独立审查和封板 |
| 常规 | 普通功能、缺陷修复、局部重构或未达大型条件的迁移与批量替换。直接实施 | Git 项目最终候选统一执行独立审查和封板 |
| 大型 | 项目规定为大型，或变更跨模块契约、公开接口、权限、数据读写约定，或需跨模块设计。按规格拆分工单实施 | 整合后按常规验收 |

## 全局编码与测试规范

编写、修改或审查代码遵守[编码规范](references/planning-and-implementation.md#编码规范)。

涉及 [TypeScript 复杂类型、判别联合与断言](references/typescript-best-practices.md)时查对应方法。[审查或清理注释及类型、Lint 抑制指令](references/comment-and-suppression-audit.md)只留[有据的例外](references/comment-and-suppression-audit.md#1-仅允许保留的注释白名单)。

### 测试硬约束

实施和审查遵守[测试硬约束](references/testing-and-diagnosis.md#测试硬约束)。用户要求测试先行或修复代码缺陷时按[测试驱动开发](references/testing-and-diagnosis.md#测试驱动开发)。实施时[验证行为](references/testing-and-diagnosis.md#行为验证)。

## 协作与工作区

- 选目录、查库或续做见[目录与查库](references/workspace.md#目录与查库)。
- 委派与写区移交按 `subagent-delegation`，命令与清理按 `shell-commands`。缺少对应技能时，遵循全局指令和项目约定。
- 保留用户改动和有意删除的文件。仅当前分支缺指令文件、任务明确需要且项目备份相符时恢复。禁用 `reset --hard` 和 `clean`。发版按项目流程同步分支。不启停现役服务。
- 缺外部技能时首次说明名称和来源。能按同一标准验收就继续，交付时列未用规程和安装入口。
