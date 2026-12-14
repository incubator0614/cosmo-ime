# 0001. 以仓库文件作为多 agent 协作的唯一记忆

- 状态：已接受
- 日期：2026-12-14
- 决策者：Claude Opus 5.5（应负责人「可能要多个模型开发」的要求）
- 相关需求：ENG-02, ENG-03, ENG-04, PR-4

## 背景
由于 token 限额，开发会由多个模型/工具（Claude Code、Codex、Gemini CLI 等）轮流进行，会话随时可能中断，各工具读取的入口文件也不同（CLAUDE.md、AGENTS.md、GEMINI.md）。

## 选项
1. 各工具各写一份说明 —— 内容会逐渐不一致。
2. 一份权威 AGENTS.md，其他入口文件只做指向；进度与交接集中在 docs/STATUS.md；决策写 ADR。

## 决策
选 2。
- AGENTS.md：规则（唯一权威）。CLAUDE.md 用 `@AGENTS.md` 导入；GEMINI.md 指向 AGENTS.md。
- docs/STATUS.md：阶段、任务认领、阻塞项、待负责人决定、交接记录。
- docs/adr/：架构决策。
- REQUIREMENTS.md：带编号的需求，代码和提交引用编号。

## 后果
- 每个会话的开头和结尾都有固定的读写成本（STATUS.md 需保持精简；交接记录过长时把旧记录移到 `docs/status-archive/`）。
- 并行工作的 agent 可能同时编辑 STATUS.md，产生合并冲突；规定每个 agent 只改自己任务的那一行和自己的交接记录，以减少冲突。
