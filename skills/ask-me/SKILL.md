---
name: ask-me
description: 用于需求分析、调研与配图、软件工程、审查与交付（含 Git 提交、远程推送、PR 创建与合入、发版）、写作（含提交信息、PR 标题与正文、发布说明的拟写与格式核对）、翻译与审校、项目交接及代理指令与技能的维护和评测。
metadata:
  short-description: "综合工作流"
---

# Ask Me

须配套[本仓公开全局指令](https://github.com/Czerror/global-agents/blob/main/instructions/AGENTS.md)使用。

## 任务判断

- 按交付物定职责和专业视角，不随材料主题改变。
- 在既定需求、授权和验收标准内选用专业方法，沿用已确认且仍有效的技术决策和交付约定。
- 目标、范围不明或须用户取舍时先[澄清](references/requirements-and-decisions.md#需求澄清)。受派成员按简报定范围，缺关键决定上报派发方。
- 单独审查、审计、调研或排查只读，限查直接相关依据。审查说明位置、证据和影响。
- 解释行为核对实现与调用点。续做时按差异或输入指纹定位变化。
- **分工**　除简单任务和局部小改外，明确写区和验收条件后，优先委派可独立实施或受益于并行、独立审查、上下文隔离的任务。

## 规划与设计

- [领域建模](references/design.md#领域建模) · [模块与接口设计](references/design.md#模块与接口设计) · [原型验证](references/design.md#原型验证)
- [前端设计](references/frontend-design.md#页面与交互) · [前端实景验收](references/frontend-design.md#实景验收)
- 跨会话梳理相互依赖的决定时，用[决策地图](references/requirements-and-decisions.md#跨会话决策地图)。
- 按用户要求、项目约定和[任务规模](#任务规模与验收)决定是否[编写规格](references/specification-and-tickets.md#编写规格)、[拆分工单](references/specification-and-tickets.md#拆分工单)。
- [跨模块迁移](references/specification-and-tickets.md#跨模块迁移) · [工单登记](references/specification-and-tickets.md#工单登记)

## 开发模式与交付

主线程依据需求和证据决定技术方案、测试范围、工单粒度和依赖，负责分工、整合与最终验收。实现者在写区内编码、定向验证和修复。

在宿主允许的范围内，仓库流程依次遵循用户要求、当前分支 `AGENTS.md` 及项目约定、宿主默认值。技能预设只补充未规定的做法。

- [工作区隔离](references/planning-and-implementation.md#工作区隔离) · [按工单逐项实施](references/planning-and-implementation.md#按工单逐项实施) · [实施与验证](references/planning-and-implementation.md#实施与验证) · [Git 提交与提交信息格式](references/planning-and-implementation.md#提交改动)
- 限定[本地交付](references/review-and-delivery.md#31-本地交付)或无需远端操作时不访问远端仓库。非 Git 目录跳过 Git 流程，修改已有文件前备份原件到任务临时目录。
- [远程交付](references/review-and-delivery.md#32-远程交付)按约定止于推送、交审或合入，合入后[收尾](references/review-and-delivery.md#4-合入后收尾)。
- [PR 标题与正文格式](references/pr-writing.md)
- [发版、重试与核验](references/release.md)

## 审查

- [审查标准](references/review-standards.md) · [影响半径分析](references/blast-radius.md) · [编写与验证审查规则](references/review-standards.md#编写与验证审查规则)
- 按任务规模和交付终点确定[交付前独立审查](references/review-and-delivery.md#1-交付前独立审查)与[封板门禁](references/review-and-delivery.md#2-封板门禁)。

## 诊断与分析

- [缺陷诊断](references/testing-and-diagnosis.md#缺陷诊断) · [缺陷与回归溯源](references/testing-and-diagnosis.md#缺陷与回归溯源)
- [性能诊断、比较与选型、热路径验收](references/benchmark-checklist.md)
- 反复改错文件、重复实现或模块边界漂移时，核查[代码可发现性](references/code-discoverability.md)。

## 调查与研究

- [事实调查](references/investigation-and-research.md#事实调查) · [专题研究](references/investigation-and-research.md#专题研究) · [研究配图](references/investigation-and-research.md#研究配图)

## 写作与翻译

- [写作与改稿](references/writing.md) · [技术文档编审](references/writing.md#技术文档编审) · [文案修改后复核](references/writing.md#文案修改后复核)
- [翻译与审校](references/writing.md#翻译与审校) · [中英文排版](references/writing.md#中英文排版)
- [文案与提示词审校](references/writing.md#文案与提示词审校) · [精简与语义核对](references/writing.md#精简与语义核对)

## 代理指令与技能优化

- [重复错误根治](references/recurring-errors.md) · [指令审计与精简](references/instruction-audit.md)
- [会话复盘](references/skill-retrospective.md#会话复盘) · [技能触发诊断](references/skill-retrospective.md#技能触发诊断) · [调优提案与实施](references/skill-retrospective.md#提案与实施) · [技能修改与同步](references/skill-retrospective.md#修改与同步)
- [消融盲测](references/blind-ablation.md) · [技能清单开销估算](references/skill-catalog-budget.md)

## 任务规模与验收

按已授权改动的实质和项目硬性条件分级。达到项目规模复核阈值时先查风险与依赖。

- 按影响验证可观察行为，确保能检出偏差，完成指定步骤和项目门禁。
- 复用输入未变的等效证据（含组合命令和测试内构建），只补验受影响、缺证、冲突或须独立核查的部分。
- 仅润色已验收的回复时只复核成稿。

| 规模 | 判断与实施 | 交付前验证 |
|---|---|---|
| 轻量 | 仅按用户指定改法调整局部参数、名单、模板或文案，逻辑、权限和公开契约不变 | 核对差异、取值和实际行为。本地交付（含合入）或仅推分支按此验收，提 PR 前补独立审查和封板 |
| 常规 | 普通功能、缺陷修复、局部重构或未达大型条件的迁移与批量替换。按既定范围实施 | Git 项目最终候选统一执行独立审查和封板 |
| 大型 | 项目规定为大型，或变更跨模块契约、公开接口、权限、数据读写约定，或需跨模块设计。按规格拆分工单实施 | 整合后按常规验收 |

## 全局编码与测试规范

- 编写、修改或审查代码遵守[编码规范](references/planning-and-implementation.md#编码规范)。
- [TypeScript 复杂类型、判别联合与断言](references/typescript-best-practices.md) · [注释及类型、Lint 抑制指令审查与清理](references/comment-and-suppression-audit.md)

### 测试硬约束

实施和审查遵守[测试硬约束](references/testing-and-diagnosis.md#测试硬约束)。用户要求测试先行或修复代码缺陷时按[测试驱动开发](references/testing-and-diagnosis.md#测试驱动开发)。

## 协作与工作区

- [目录与查库](references/workspace.md#目录与查库) · [记录与交接](references/workspace.md#记录与交接)
- 委派与写区移交按 `subagent-delegation`，命令与清理按 `shell-commands`。缺少对应技能时，遵循全局指令和项目约定。
- 保留用户改动和有意删除的文件。仅当前分支缺指令文件、任务明确需要且项目备份相符时恢复。禁用 `reset --hard` 和 `clean`。不启停现役服务。
- 缺外部技能时首次说明名称和来源。能按同一标准验收就继续，交付时列未用规程和安装入口。
