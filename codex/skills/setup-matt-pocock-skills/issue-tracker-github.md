# GitHub Issues

工单与规格均用 issue。优先使用项目已有的 GitHub 连接，命令行示例使用 `gh`。首笔写入前检查 `gh repo view --json nameWithOwner`，核对项目归属、fork 上游和实际目标。写入时显式指定获准仓库，例如 `-R "$repo"`，变量 `repo` 为 `owner/name`。先查重，超时后读回确认。

## 工单

- `gh issue view N --json number,title,body,labels,comments,state,assignees` 读取详情。完整队列使用分页查询。GitHub Issues API 会混入 PR，按 `pull_request` 字段区分。
- 获准后用 `gh issue create --title ... --body-file 文件` 创建，`gh issue comment N --body-file 文件` 评论，`gh issue edit N --add-label ... --remove-label ...` 更新分类。关闭时先单独发出并核实理由，再 `gh issue close N`。已关闭的工单也要检查评论是否存在。
- 先查 `gh issue create --help`、`gh issue edit --help`。支持时用 `--parent` 或 `--add-sub-issue` 建立父子关系，用 `--blocked-by` 或 `--add-blocked-by` 建立依赖。两类关系分别验证。
- 旧版 CLI 可调用下表的 API。先用 `gh api "repos/$repo/issues/$n" --jq .id` 取得被关联对象的数字数据库 ID。勿混用展示编号或 `node_id`。用 `gh api --method POST` 加目标路径及对应参数。

| 动作 | 目标路径 | 参数 |
|---|---|---|
| 给父单添加子单 | `repos/$repo/issues/$parent/sub_issues` | `-F sub_issue_id="$child_id"` |
| 给当前单添加前置项 | `repos/$repo/issues/$child/dependencies/blocked_by` | `-F issue_id="$blocker_id"` |

缺少原生关联能力时，在父单任务列表列出子单，在子单顶部写 `Part of #N` 和适用的 `Blocked by: #M, #K`。逐条核对依赖状态。权限或网络错误需明确报告，不能据此假定依赖为空。

## 外部请求

**PRs as a request surface: no.**

设为 `yes` 时，分页读取开放 PR，核对作者是否外部贡献者。GitHub 的 issue 与 PR 共用编号。读取 `gh pr view N`、`gh pr view N --comments` 和 `gh pr diff N`，另查行内评审。按授权使用 `gh pr comment`、`gh pr edit` 和 `gh pr close`，避免在同一操作中丢失说明。

## 探索地图

地图为带 `wayfinder:map` 的 issue。子单按类型带 `wayfinder:research`、`wayfinder:prototype`、`wayfinder:grilling` 或 `wayfinder:task`。查询当前地图的全部子单，保留地图顺序。

```bash
gh api --paginate "repos/$repo/issues/$map/sub_issues" \
  --jq '.[] | {number,title,state,assignees,blocked:.issue_dependencies_summary.blocked_by}'
```

从开放、无人认领且开放前置项为零的子单中取第一张。计数缺失时查依赖明细。使用文本关联时从地图任务列表出发，逐一核对链接和前置状态。获准后刷新并认领 `gh issue edit N --add-assignee @me`，回读确认。先发答案再关闭，将结论与工单链接合并至地图 `## Decisions so far`，保留后续同级段落。
