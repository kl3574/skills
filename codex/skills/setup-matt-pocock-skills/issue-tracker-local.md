# 本地 Markdown 工单

一个功能对应 `.scratch/<feature>/`。先读同目录现有编号和项目规则。读写只限所选功能，保留手写内容及历史记录。

- 规格保存在 `spec.md`，每张工单单独写入 `issues/NN-<slug>.md`。编号从 `01` 起，新增前检查占用。引用其他条目使用相对链接。
- 头部 `Status:` 记录项目约定的当前状态。启用分类时使用 `docs/agents/triage-labels.md` 的映射。评论按时间追加至 `## Comments`。
- 依赖写成 `Blocked by: 01, 02`。逐一读文件核实已解决，缺失、编号歧义或循环均需报告。已分配、可执行和已验收是不同状态。

## 探索地图

`wayfinder` 使用 `.scratch/<effort>/map.md`。仅扫描该地图对应的 `issues/`，每张卡写一个问题。`Type:` 取 `research`、`prototype`、`grilling` 或 `task`。探索卡按 `Status: open` → `claimed` → `resolved` 流转。

按编号取首张开放、未认领且所有前置均已解决的卡。写入前重读，认领后记录负责人。把答案放入 `## Answer`，再改为 `resolved`。将简短结论和该卡相对链接放进地图的 `## Decisions so far`，位于下一个同级标题之前。重跑复用已有链接。
