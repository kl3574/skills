---
name: setup-matt-pocock-skills
description: "为当前项目初始化或更新 Matt Pocock 工程技能的工单系统、分类标签、术语表和决策记录入口。仅用于项目配置，安装或升级个人技能另行处理。"
---

# 配置当前项目

目标是让后续会话能查到项目的三项约定。仅在用户要求初始化或调整这些约定时执行。已有信息足够且用户已要求实施时，直接合并并核验。只要求建议时给草案。

## 1. 找到真正的规则文件

确认项目根目录和变更状态。在只读取证的命令环境中设置 `GIT_OPTIONAL_LOCKS=0`，或给每条 Git 查询加 `git --no-optional-locks` 前缀，避免状态查询顺带刷新索引。检查根部 `AGENTS.md`、`CLAUDE.md`、`CONTEXT*.md`、`GLOSSARY*.md`、`docs/agents/`、相关 ADR 和 `.scratch/`。令 `skill_dir` 指向本技能的绝对目录，`project_root` 指向项目根目录，运行[只读路径检查](scripts/probe_layout.py)。

```bash
python3 -B "$skill_dir/scripts/probe_layout.py" "$project_root"
```

- 沿用已有 `## Agent skills` 所在的有效入口。两个入口相同则只改一次。独立存在时按项目约定选择，Codex 默认读 `AGENTS.md`。只有一个入口就沿用。没有入口且用户明确为 Codex 初始化时创建 `AGENTS.md`。确有歧义才问。
- 写前核对所有目标及父目录。遇软链接编辑仓库内的真实普通文件，保留链接本身及链接文字。悬空、循环、越界、父目录异常、指向 Git 元数据、特殊文件、硬链接或写入路径互相冲突时，暂停受影响的写入并报告。脚本的 `same_target` 只说明别名，需读正文判定用途。
- 被规则入口指向的 `CONTEXT.md` 保持原名。仅对确实记录术语的旧 `CONTEXT.md` 或 `CONTEXT-MAP.md` 提议迁移。获准后检查重名、更新引用并核验链接。按文件内容处理混合用途的文档。

## 2. 只补缺失决定

先读已有选择。缺少关键选择时按[本机约定](../.mattpocock/codex.md)逐项确认。用从创建到读回一张示例工单的流程解释差异。无需为演示创建真实远端工单。

1. **工单位置**。从项目说明、现有工单和脱敏后的远端信息确定实际仓库，注意 fork。按选择读取 [GitHub](issue-tracker-github.md)、[GitLab](issue-tracker-gitlab.md) 或[本地 Markdown](issue-tracker-local.md) 模板。其他系统照项目真实工作流写。保留接收外部 PR/MR 的现有选择，新配置默认关闭。GitLab 入口明确用 `pr` 写 MR 描述。远端不可达时说明未核实项。初始化 Git、改 remote 和远端写入均需相应授权。
2. **分类词汇**。仅当 `triage` 可用且项目启用分类时，按[五个角色](triage-labels.md)复用实际标签，补齐映射。缺少偏好时推荐默认值。远端标签仅在获准且确实缺失时创建，读回确认。
3. **领域边界**。依据同一词在不同业务范围中的含义、规则和归属判断[限界上下文](https://martinfowler.com/bliki/BoundedContext.html)。多数项目只需根部术语表。多个独立模型才考虑地图，用[领域文档模板](domain.md)记录确认的真实布局。无需预建空术语表和 ADR。

## 3. 合并并回读

在 `docs/agents/` 下合并 `issue-tracker.md`、`domain.md` 和适用时的 `triage-labels.md`。模板只供起草，使用项目语言，保留手写例外和已有流程。规则入口仅需以下短索引。只更新相应小节，保留同级、下级自定义内容和后续章节。目标在子目录时校验相对路径。

```md
## Agent skills

### Issue tracker
工单存放位置及操作见 `docs/agents/issue-tracker.md`。

### Triage labels
五种状态对应的项目标签见 `docs/agents/triage-labels.md`。

### Domain docs
术语表和决策记录的位置见 `docs/agents/domain.md`。
```

将泛称换成实际位置、布局和例外。未启用分类时省略对应新小节。读回物理文件及入口，核对链接文字、唯一索引、原有内容和实际差异。按同样输入再次检查，应无待合并变化。交付变更文件及仍需处理的项目。仓库配置可直接编辑。
