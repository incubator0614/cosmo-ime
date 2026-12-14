# 项目状态与交接

> 每个 agent 会话开始时读、结束时更新（规则见 [AGENTS.md](../AGENTS.md) §2）。
> 只写事实。未验证的内容写「未验证」。

**当前阶段：** Phase 0（技术调查）— 进行中
**最后更新：** 2026-12-14（Claude Opus 5.5）

## 待负责人决定

| # | 事项 | 提出日期 | 状态 |
|---|---|---|---|
| D-1 | 安装开发工具链：VS 2022 的「使用 C++ 的桌面开发」工作负载 + Windows 11 SDK（需管理员权限）；Rust、CMake 可用户级安装 | 2026-12-14 | **延后**：当前机器是公司域管理的电脑（C 盘剩余约 30GB），负责人决定暂不安装；需要编译的任务等换机器或另行决定 |
| D-5 | 敏感输入判定规则 | 2026-12-14 | ✅ 已决定（2026-12-14，同日修订）：按功能风险分级 → [ADR 0003](adr/0003-risk-tiered-input-policy.md)（取代 ADR 0002） |
| D-4 | 开发机：本地 LLM（Ollama）不在当前机器上部署；T-012 需要另一台机器或改用其他方案 | 2026-12-14 | 等负责人安排 |
| D-2 | 项目许可证。调研给出三个方案，推荐「代码 MIT 或 Apache-2.0 + CC BY-SA 数据包单独分发」，见 docs/research/data-sources.md §2 | 2026-12-14 | 等待答复（可等 T-013 后再定） |
| D-3 | 代码签名证书（付费，可延后到 Phase 2 以后） | 2026-12-14 | 延后 |

## 进行中

（无）

## 下一步任务（Phase 0）

每个任务应能在一个会话内完成。认领时移到「进行中」并写上工具/模型与日期。
产出写到 `docs/research/`，格式见 [docs/research/README.md](research/README.md)。

| ID | 任务 | 依赖 | 建议模型档位 | 产出 |
|---|---|---|---|---|
| T-001 | ✅ 完成（2026-12-14，Claude Opus 5.5）调研 librime：源码结构、引擎架构、C API、词库/schema 机制、构建方式、LICENSE、维护状态 | — | 中 | `docs/research/librime.md` |
| T-002 | ✅ 完成（2026-12-14，Claude Opus 5.5）调研 Weasel：TSF 实现、DLL 与服务进程的 IPC、候选窗、安装器、LICENSE（含各子组件） | — | 强 | `docs/research/weasel.md` |
| T-003 | ✅ 完成（2026-12-14，Claude Opus 5.5）调研 Mozc：转换引擎、Windows TSF 实现、进程结构、构建（Bazel）、代码与**数据**的许可证 | — | 强 | `docs/research/mozc.md` |
| T-004 | 调研 Metasequoia IME（先确认仓库地址、是否开源、语言、TSF） | — | 中 | `docs/research/metasequoia.md` |
| T-005 | 调研墨奇输入法（先确认开源范围与许可证） | — | 中 | `docs/research/moqi.md` |
| T-006 | 调研 Cassotis IME | — | 中 | `docs/research/cassotis.md` |
| T-007 | 搜索其他候选：支持 TSF / 混合输入 / AI 的开源输入法，列清单并初筛 | — | 便宜 | `docs/research/others.md` |
| T-008 | ✅ 完成（2026-12-14，Claude Opus 5.5）词库数据源调查：中文词库、日语词库、英语词表、英→片假名外来语、汉字→拼音映射；逐个查许可证与体积 | — | 中 | `docs/research/data-sources.md` |
| T-009 | ✅ 完成（2026-12-14，Claude Opus 5.5）Windows TSF 技术要点：注册与安装权限、x86/x64/ARM64、AppContainer/低完整性进程的 IPC、密码框识别（InputScope）、目标应用的已知问题 | — | 强 | `docs/research/tsf-notes.md` |
| T-010 | 混合解码可行性原型（Python，`prototypes/mixed-decode/`）：用小词表验证「拼音索引日语词库 + 英语外来语」的统一网格解码思路，不追求性能 | T-008 部分 | 强 | 原型 + `docs/research/mixed-decode-spike.md` |
| T-011 | ✅ 完成（2026-12-14，Claude Opus 5.5）Golden 测试用例集：按 FR-MIX/FR-LID/FR-COR 编写输入→期望候选，标明期望层（L1/L2/L3），格式要可被任何语言的测试读取（如 TSV/JSON） | — | 中 | `tests/golden/` |
| T-012 | L3 基线：在**非当前机器**上安装 Ollama，评测 2–3 个小模型的翻译/敬语质量与延迟（P50/P95/P99）。**阻塞于 D-4** | D-4 | 中 | `docs/research/local-llm-baseline.md` |
| T-013 | 选型汇总：比较表 + 推荐路线 + 许可证影响 → ADR | T-001～T-009 | 强 | `docs/research/comparison.md` + `docs/adr/0002-*.md` |
| T-014 | ARCHITECTURE.md 定稿（模块、进程、IPC、数据格式、线程模型） | T-013 | 强 | `ARCHITECTURE.md` + ADR |

**当前机器上不要安装编译工具链和本地模型**（见 D-1、D-4）。只读源码的调研不受影响：源码浅克隆到仓库外的 `../cosmo-research-src/`，只阅读，不构建、不执行。

T-001～T-009、T-011 互相独立，可由不同模型并行进行（各自只改自己的产出文件 + 本文件中自己那一行）。

## 发现的问题 / 待办（不属于当前任务的）

- T-014 需决定：组字时「分隔」用哪个键（空格通常是选词键），golden 用例中的空格只表示分隔，见 tests/golden/README.md「空格」。
- 需求原文示例「kyou kaisha ni ikanai → 今日は…」「mingtian kaigi → 明日の会議」需要补助词，属于 L2，不是 L1（已拆成 L1/L2 两条用例）。

- Phase 2 实测（ADR 0003）：Win32 `ES_PASSWORD`、WPF `PasswordBox`、终端密码提示在 TSF 下输入法实际能看到什么。

- Weasel 是 GPL-3.0：复用其代码会使整个项目 GPL 化。建议只参考结构，独立实现（交 T-013 / D-2）。
- librime 的用户词库是 LevelDB 明文存储，且 `gear/memory.cc:149` 在 INFO 日志中写入词条文本 → 若采用 librime 需处理（SEC-09、个人词库加密）。
- Weasel 的 IPC 客户端无总超时、同步阻塞；Mozc 客户端默认超时 30 秒 → Cosmo 的 DLL 端 IPC 必须有毫秒级超时并降级为直通（写入 ARCHITECTURE 时落实）。
- IS_PASSWORD 官方标为不受支持，Chromium 密码框用 IS_PRIVATE → 敏感判定必须用一组 InputScope（tsf-notes §3）。
- 输入法需整机安装（管理员）：在本机注册/测试 Cosmo 时必须先征得负责人同意。
- Mozc OSS 词库（IPAdic + 沖縄辞書）许可证友好，可作为「拼音索引日语词库」的原料（T-008/T-010）。

## 交接记录

新记录追加在最上面。

### 2026-12-14（6）— Claude Opus 5.5（Claude Code）

- 完成 T-011：`tests/golden/`（README 定义格式与断言类型；7 个 JSONL 文件共 108 条：L1 active 87、L1 pending 1、L2 6、L3 14）；`validate.py` 只做格式与需求编号校验，已运行通过，并用故意写错的用例确认能报错。
- 用例中的期望结果由 Claude 编写，**尚未经负责人或母语者复核**；尤其是 L3 参考答案和 LID 的上下文用例，建议负责人抽查。
- 下一步：T-010（混合解码 Python 原型，可直接用 golden 的 MIX/LID 用例做验证）。

### 2026-12-14（5）— Claude Opus 5.5（Claude Code）

- 负责人与 Claude 讨论后修订 D-5：从「未知输入框一律白名单」改为按功能风险分级（C0～C5）。新建 ADR 0003，ADR 0002 标为被取代；SECURITY.md、ARCHITECTURE.md 已同步。

### 2026-12-14（4）— Claude Opus 5.5（Claude Code）

- 负责人决定 D-5：未知输入框默认关闭学习与 AI，白名单开启。记录为 ADR 0002，并同步到 SECURITY.md、ARCHITECTURE.md §3。
- 下一步不变：T-011 → T-010 → T-013；T-004～T-007 可交便宜模型。

### 2026-12-14（3）— Claude Opus 5.5（Claude Code）

- 完成 T-008 `docs/research/data-sources.md`：宽松许可证数据可覆盖 L1 核心；英→片假名外来语只有 JMdict（`<lsource>`，CC BY-SA 4.0）可靠，建议做独立数据包；避开 rime-ice（GPL-3-only）、SKK（GPL-2+）、NEologd（附加条件）。数据仓库 blobless 克隆在 `../cosmo-research-src/data/`。
- 完成 T-009 `docs/research/tsf-notes.md`：官方 IME 要求、注册、密码框判定（IS_PASSWORD 不可靠，Chromium 用 IS_PRIVATE）、x86/x64 双 DLL、整机安装。各目标应用（Terminal、IntelliJ、Office、Electron）的 TSF 行为**未找到一手资料**，需 Phase 2 实测。
- 新增 D-5（敏感输入判定规则）；D-2 已有调研选项。
- 建议下一步：T-011（golden 测试集，不依赖其他任务）；T-004～T-007 交便宜模型；然后 T-010（混合解码 Python 原型，只需 Python，当前机器可做）→ T-013。

### 2026-12-14（2）— Claude Opus 5.5（Claude Code）

- 负责人决定：当前机器（公司域电脑）暂不装编译工具链与本地 LLM → D-1 延后，新增 D-4，T-012 标为阻塞。
- 完成 T-001 / T-002 / T-003：`docs/research/librime.md`、`weasel.md`、`mozc.md`。源码浅克隆在仓库外 `../cosmo-research-src/`（librime 940d92c、weasel 78ca35b、mozc 2b9916d），只读未构建。
- 三份报告中标 [待核实] 的点未验证（依赖库许可证逐个核对、Mozc TIP 按键路径实际超时、Mozc 是否提供 32 位 TIP、Weasel 是否可用户级安装）。
- 建议下一步：T-008（词库数据源与许可证）和 T-009（TSF 技术要点）对选型影响最大；T-004～T-007 可交给便宜模型。

### 2026-12-14 — Claude Opus 5.5（Claude Code）

- 建立仓库与 agent 协作文档：AGENTS.md、CLAUDE.md、GEMINI.md、REQUIREMENTS.md（编号化）、docs/requirements-analysis.md、ROADMAP.md、ARCHITECTURE.md（草案）、SECURITY.md、docs/adr/、docs/research/README.md。
- 检查了开发环境，结果写在 docs/requirements-analysis.md §8。
- 尚未开始任何 Phase 0 调研任务；尚未写任何代码。
- 下一步：负责人答复 D-1 后可开始需要编译的工作；不需要编译的调研任务（T-001～T-009、T-011）现在就可以开始。
