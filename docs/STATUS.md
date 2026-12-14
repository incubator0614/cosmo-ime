# 项目状态与交接

> 每个 agent 会话开始时读、结束时更新（规则见 [AGENTS.md](../AGENTS.md) §2）。
> 只写事实。未验证的内容写「未验证」。

**当前阶段：** Phase 0（技术调查）— 未开始
**最后更新：** 2026-12-14（Claude Opus 5.5）

## 待负责人决定

| # | 事项 | 提出日期 | 状态 |
|---|---|---|---|
| D-1 | 安装开发工具链：VS 2022 的「使用 C++ 的桌面开发」工作负载 + Windows 11 SDK（需管理员权限）；Rust、CMake 可用户级安装 | 2026-12-14 | 等待答复 |
| D-2 | 项目许可证（Phase 0 调研后给出选项） | 2026-12-14 | 等调研 |
| D-3 | 代码签名证书（付费，可延后到 Phase 2 以后） | 2026-12-14 | 延后 |

## 进行中

（无）

## 下一步任务（Phase 0）

每个任务应能在一个会话内完成。认领时移到「进行中」并写上工具/模型与日期。
产出写到 `docs/research/`，格式见 [docs/research/README.md](research/README.md)。

| ID | 任务 | 依赖 | 建议模型档位 | 产出 |
|---|---|---|---|---|
| T-001 | 调研 librime：源码结构、引擎架构、C API、词库/schema 机制、构建方式、LICENSE、维护状态 | — | 中 | `docs/research/librime.md` |
| T-002 | 调研 Weasel：TSF 实现、DLL 与服务进程的 IPC、候选窗、安装器、LICENSE（含各子组件） | — | 强 | `docs/research/weasel.md` |
| T-003 | 调研 Mozc：转换引擎、Windows TSF 实现、进程结构、构建（Bazel）、代码与**数据**的许可证 | — | 强 | `docs/research/mozc.md` |
| T-004 | 调研 Metasequoia IME（先确认仓库地址、是否开源、语言、TSF） | — | 中 | `docs/research/metasequoia.md` |
| T-005 | 调研墨奇输入法（先确认开源范围与许可证） | — | 中 | `docs/research/moqi.md` |
| T-006 | 调研 Cassotis IME | — | 中 | `docs/research/cassotis.md` |
| T-007 | 搜索其他候选：支持 TSF / 混合输入 / AI 的开源输入法，列清单并初筛 | — | 便宜 | `docs/research/others.md` |
| T-008 | 词库数据源调查：中文词库、日语词库、英语词表、英→片假名外来语、汉字→拼音映射；逐个查许可证与体积 | — | 中 | `docs/research/data-sources.md` |
| T-009 | Windows TSF 技术要点：注册与安装权限、x86/x64/ARM64、AppContainer/低完整性进程的 IPC、密码框识别（InputScope）、目标应用的已知问题 | — | 强 | `docs/research/tsf-notes.md` |
| T-010 | 混合解码可行性原型（Python，`prototypes/mixed-decode/`）：用小词表验证「拼音索引日语词库 + 英语外来语」的统一网格解码思路，不追求性能 | T-008 部分 | 强 | 原型 + `docs/research/mixed-decode-spike.md` |
| T-011 | Golden 测试用例集：按 FR-MIX/FR-LID/FR-COR 编写输入→期望候选，标明期望层（L1/L2/L3），格式要可被任何语言的测试读取（如 TSV/JSON） | — | 中 | `tests/golden/` |
| T-012 | 本机 L3 基线：安装 Ollama（用户级），评测 2–3 个小模型的翻译/敬语质量与延迟（P50/P95/P99） | — | 中 | `docs/research/local-llm-baseline.md` |
| T-013 | 选型汇总：比较表 + 推荐路线 + 许可证影响 → ADR | T-001～T-009 | 强 | `docs/research/comparison.md` + `docs/adr/0002-*.md` |
| T-014 | ARCHITECTURE.md 定稿（模块、进程、IPC、数据格式、线程模型） | T-013 | 强 | `ARCHITECTURE.md` + ADR |

T-001～T-009、T-011 互相独立，可由不同模型并行进行（各自只改自己的产出文件 + 本文件中自己那一行）。

## 发现的问题 / 待办（不属于当前任务的）

（无）

## 交接记录

新记录追加在最上面。

### 2026-12-14 — Claude Opus 5.5（Claude Code）

- 建立仓库与 agent 协作文档：AGENTS.md、CLAUDE.md、GEMINI.md、REQUIREMENTS.md（编号化）、docs/requirements-analysis.md、ROADMAP.md、ARCHITECTURE.md（草案）、SECURITY.md、docs/adr/、docs/research/README.md。
- 检查了开发环境，结果写在 docs/requirements-analysis.md §8。
- 尚未开始任何 Phase 0 调研任务；尚未写任何代码。
- 下一步：负责人答复 D-1 后可开始需要编译的工作；不需要编译的调研任务（T-001～T-009、T-011）现在就可以开始。
