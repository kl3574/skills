---
name: ask-matt
description: "在 Matt Pocock 技能间选择合适入口和下一步。用于询问该用哪个技能、怎样衔接从想法到交付的工作，或区分相近流程。"
---

# 按当前缺口选入口

先看用户要得到什么、手里已有哪份可靠材料。推荐一个能消除当前缺口的入口，给出输入、产物和何时转入下一步。已有的结论直接复用。只要求导航时到此为止。遵守[本机约定](../.mattpocock/codex.md)。

## 从想法到交付

1. **需要澄清设计**。纯访谈选 [grill-me](../grill-me/SKILL.md)，需要维护术语或决策记录选 [grill-with-docs](../grill-with-docs/SKILL.md)。二者共用 [grilling](../grilling/SKILL.md)。领域词义本身有问题时用 [domain-modeling](../domain-modeling/SKILL.md)。
2. **有一个争议靠讨论说不清**。证据在原始资料中用 [research](../research/SKILL.md)，在他人手里用 [to-questionnaire](../to-questionnaire/SKILL.md)，需要操作后判断用 [prototype](../prototype/SKILL.md)。把结果和局限带回原决定。
3. **准备实现**。小而明确的工作直接 [implement](../implement/SKILL.md)。跨会话或团队工作先用 [to-spec](../to-spec/SKILL.md) 固定行为与验收，再用 [to-tickets](../to-tickets/SKILL.md) 切成可演示的薄片。整组工单联动时由 [implement-spec](../implement-spec/SKILL.md) 按依赖调度。行为驱动的开发循环见 [tdd](../tdd/SKILL.md)。
4. **验证与交付**。用 [code-review](../code-review/SKILL.md) 分审规范和需求。复测修复并核对成品。要写 PR 或 MR 说明时用 [pr](../pr/SKILL.md)。需要提炼环境改进时用 [retro](../retro/SKILL.md)。

## 三种其他起点

| 现状 | 从哪里开始 | 何时回到主流程 |
|---|---|---|
| 收到外部问题或请求 | [triage](../triage/SKILL.md) | 有可执行说明后交给实现。已经拆好的票无需重新分诊 |
| 故障难以定位或偶发 | [diagnosing-bugs](../diagnosing-bugs/SKILL.md) | 找到最小复现、定位原因、用回归测试锁定修复 |
| 跨会话探索，关键决定及依赖还不清楚 | [wayfinder](../wayfinder/SKILL.md) | 地图能解释关键选择后汇成规格，保留原始证据链接 |

## 其他任务

- 想找边界、耦合与测试困难的改进点，用 [improve-codebase-architecture](../improve-codebase-architecture/SKILL.md)。已选定模块，需要比较接口设计，用 [codebase-design](../codebase-design/SKILL.md)。
- 配置某个项目的工单、标签和领域入口，用 [setup-matt-pocock-skills](../setup-matt-pocock-skills/SKILL.md)。编写技能与代理规则用 [writing-for-agents](../writing-for-agents/SKILL.md)。确需人在场的配置步骤可做成 [wizard](../wizard/SKILL.md)。
- 需要重新解释上句话用 [wait-what](../wait-what/SKILL.md)。长期掌握概念用 [teach](../teach/SKILL.md)。换人、换目录或换执行环境用 [handoff](../handoff/SKILL.md)。同一任务恢复时看[阶段衔接](PHASE-BOUNDARIES.md)。
