# GitLab Issues

项目工单与规格使用 issue。先确认主机、命名空间、项目和授权范围，区分 fork。以下示例使用 `glab`，具体参数用本机帮助核实。使用 `pr` 技能起草 merge request（MR）描述。

- 读取 `glab issue view N --comments`，按需选择 JSON。`glab issue list -O json` 检索时检查筛选条件与分页。`#N` 表示 issue，`!N` 表示 MR。API 路径中的工单编号使用项目内 IID。
- 获准后用 `glab issue create` 创建，`glab issue note N --message ...` 评论，`glab issue update N --label ... --unlabel ...` 调整标签。先发表并核实理由，再 `glab issue close N`。重试前检查原操作结果。
- 父子关系以当前项目实际支持的形式记录。子单头部写 `Part of #N`，可同时建立 `relates_to` 关联。原生阻塞关系可用时，通过项目支持的 `/blocked_by #N` 动作建立并读回。否则在子单顶部用 `Blocked by: #M, #K`，逐一核实前置项已解决。

## 外部请求

**MRs as a request surface: no.**

设为 `yes` 时，分页读取 `glab mr list -O json` 并核实作者成员身份。读 `glab mr view N --comments`、`glab mr diff N` 与相关讨论。按授权用 `glab mr note`、`glab mr update`、`glab mr close` 处理。

## 探索地图

地图为带 `wayfinder:map` 的 issue，项目采用 epic 时按约定使用。子单携带 `wayfinder:research`、`wayfinder:prototype`、`wayfinder:grilling` 或 `wayfinder:task`。用 `glab api --paginate "projects/:id/issues/$map/links"` 查询，核对每项确属本地图，排除普通相关项。依赖查子单的 `links` 及文本回退字段。

按地图顺序取首个开放、无人认领且无开放前置的子单。获准后刷新，用 `glab issue update N --assignee @me` 认领并回读。先发答案再关单，将结论和链接写到地图的 `## Decisions so far` 节内。避免覆盖并发编辑。
