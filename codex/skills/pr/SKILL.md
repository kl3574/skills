---
name: pr
description: "从实际差异、验证结果和回退条件起草或更新 GitHub PR、GitLab MR 正文。适用于撰写变更说明，发布和切换就绪状态另按授权处理。"
metadata:
  credits:
    skill: show-me
    author: Dex Horthy
    organisation: Humanlayer
    url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

# 为评审者解释变更

先核对目标分支、提交、实际差异、关联工单与 CI。遵循项目模板、受众语言和已定术语。现有正文中的关闭引用、维护者说明和必填项都要保留。无指定模板时按以下结构。

## Summary

开头一句说明原问题与行为变化。需要图示时选最小形式。逻辑用伪代码，运行路径用调用树，布局用组件树，责任迁移用文件树，多方交互用时序图，局部变化可用差异。只展示理解这次改变所需的节点，图文紧邻。参见[来源说明](CREDITS.md)。

```diff
 checkout
-  calculateDiscount
-  roundPerItem
+  quoteOrder
   saveInvoice
```

## Evidence

用同一输入给修改前后的观察、命令和关键结果。界面改变优先给可对比截图。测试证据包含能复现旧问题的输入和修复后的结果。没有运行的内容写明原因或待验证条件，保留 CI 的真实状态。发布前移除隐私数据、凭据和读者无法访问的本地路径。

## Merge Danger

写清是否可以直接回退（Door）、影响到的调用者与数据（Blast Radius）、需要的部署顺序、观察信号和恢复方法。尤其说明不可逆迁移及外部副作用。没有证据时避免承诺可回滚。

只要求正文时直接返回可粘贴的内容。要求对外发布且已获授权时，确认目标仓库、PR/MR、最新正文和可见范围，提交后回读并交付链接。
