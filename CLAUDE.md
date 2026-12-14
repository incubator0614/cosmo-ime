# CLAUDE.md

本项目所有 agent 共用的规则在 AGENTS.md，以下导入它：

@AGENTS.md

## Claude Code 专用补充

- 会话开始先读 `docs/STATUS.md`。
- 上下文接近上限、或用户提示 token 快用完时，先按 AGENTS.md §2.3 写交接记录并提交，再做别的。
- 使用子 agent 做调研时，让子 agent 把结论直接写进 `docs/research/`，主会话只读结论。
