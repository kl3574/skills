# Matt Pocock Skills 中文版 · Codex

这套独立适配包含 27 个可显式调用或自动选用的技能。为 Codex 持续执行场景保留决定、证据和未完成的任务。适用于 GPT-6.3 Astra Persistent，不固定主模型或推理设置。委派遵守宿主权限，DeepSeek Harness 是可选集成。

## 先试一个任务

| 你想做什么 | 在 Codex 中输入 |
|---|---|
| 不确定从哪里开始 | `$ask-matt 我有复现步骤，想先弄清偶发失败的原因。推荐一个入口。` |
| 先讨论再决定 | `$grill-me 质询这个缓存方案。每次只问一个决定。` |
| 讨论时维护术语与决策记录 | `$grill-with-docs 对照现有文档，澄清“完成”和“验收”的差别。` |
| 只审查当前改动 | `$code-review 分开核对暂存区、工作区和未跟踪文件。只报告可复现的问题。` |

完整路径见[任务导航](skills/ask-matt/SKILL.md)。需要跨会话继续时读[阶段衔接](skills/ask-matt/PHASE-BOUNDARIES.md)，按原任务的权限和证据恢复工作。

## 安装

下载 [codex-v1.0.0](https://github.com/kl3574/skills/releases/tag/codex-v1.0.0) 中的 `mattpocock-skills-codex-1.0.0.tar.gz` 和 `SHA256SUMS`。Linux 上使用 Python 3.10 或更高版本，无需额外 Python 包。

```bash
sha256sum -c SHA256SUMS
tar -xzf mattpocock-skills-codex-1.0.0.tar.gz
cd mattpocock-skills-codex-1.0.0
python3 -B install.py --check
python3 -B install.py
```

从源码安装时直接在 `codex/` 下执行最后两行。默认目标为 `${CODEX_HOME:-$HOME/.codex}/skills`，用 `--dest 目录` 指定其他技能目录。`--check` 只校验包和目标，不写文件。

- 保留无关技能。安装器检查文件清单及内容，跳过完全相同的目录。遇到同名差异或符号链接会停止，并列出需要核对的目录。可先用 `--dest` 安装到空目录，比较差异，再把确认要替换的旧目录移到技能搜索路径之外备份。
- 重新启动 Codex，确认 `$ask-matt` 能选择上述入口。若已启用上游插件、共享副本或其他同名技能，核对实际来源，只启用一份。安装器不会改写 `AGENTS.md`、`config.toml`、Kimi 配置或路由。
- 要撤回本次安装，请按安装输出的 `added` 列表核对并移出新增目录，恢复自行保留的旧版。保留隐藏的 `.mattpocock/` 目录直到相关技能都已移出。

## 维护

版本号 `codex-v*` 只用于此适配。上游基线、许可和执行边界见[使用约定](skills/.mattpocock/codex.md)。修改后按 `skills/` 下的相对路径排序，重新生成 `MANIFEST.sha256`，在源码的 `codex/` 下运行 `python3 -B -m unittest test_install` 并用新进程复核加载路径。
