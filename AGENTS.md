# AGENTS.md — 所有 AI 开发 agent 的共同规则

> 本项目由**多个 AI 模型/工具轮流开发**（Claude Code、Codex、Gemini CLI 等），任何一个会话都可能在任务中途因 token 限额中断。
> 因此：**一切重要信息必须写进仓库文件，不能只存在于对话里。**
> `CLAUDE.md`、`GEMINI.md` 都只是指向本文件的入口。本文件是唯一权威版本。

## 0. 项目一句话

Cosmo IME（コスモ入力法 / 科斯莫输入法）：中日英混合输入的智能输入法。传统引擎（离线）为底，轻量模型和大模型为增强。先做 Windows 11（TSF），核心引擎与 OS 解耦，将来支持 Android / macOS / iOS。

## 1. 开工前必读（按顺序，每次新会话都要做）

1. [docs/STATUS.md](docs/STATUS.md) —— 当前阶段、正在进行的任务、下一步、阻塞项、交接记录。**最重要。**
2. 本文件的 §3「硬规则」。
3. 与你要做的任务相关的部分：
   - 需求：[REQUIREMENTS.md](REQUIREMENTS.md)（带编号，如 `FR-MIX-06`）
   - 架构：[ARCHITECTURE.md](ARCHITECTURE.md) 与 [docs/adr/](docs/adr/)
   - 路线：[ROADMAP.md](ROADMAP.md)
   - 安全：[SECURITY.md](SECURITY.md)
   - 分析与风险：[docs/requirements-analysis.md](docs/requirements-analysis.md)
4. 不要通读原始需求 [docs/original-brief.md](docs/original-brief.md)，除非 REQUIREMENTS.md 有歧义。

只读和任务相关的文件，节约 token。

## 2. 工作流程

### 2.1 认领任务

- 从 STATUS.md 的「下一步任务」里选**一个**任务，把它移到「进行中」，写上你的工具/模型名和日期，**先提交这一改动**（这样别的 agent 知道它被认领了）。
- 任务太大（预计一个会话做不完）时，先把它拆成小任务写回 STATUS.md，再认领第一个。
- 一个任务 = 一个可验证的结果（能跑的测试、能复现的调研结论、能构建的代码）。

### 2.2 做任务

- 小步提交：每完成一个能独立成立的步骤就提交，不要攒到最后。中途被切断时，已提交的进度不会丢。
- 改动范围只限于本任务；看到别的问题写进 STATUS.md 的「发现的问题」，不要顺手改。
- 做出普通、可逆的技术决策可以自己决定，但要记录（见 §4）。

### 2.3 结束会话 / 交接（感觉 token 快用完时立刻做）

在 STATUS.md 更新：

- 任务状态（完成 / 部分完成 / 阻塞）
- 「交接记录」追加一条：日期、工具/模型、做了什么、**没做完的具体下一步**、遇到的坑、验证命令和结果
- 然后提交并推送

交接记录要让一个**完全没看过对话**的模型能直接接手。写具体文件路径和命令，不写「按上面讨论的」。

## 3. 硬规则（违反任何一条都视为任务失败）

### 3.1 诚实

- **绝不伪造**测试结果、Benchmark 数字、功能完成状态、调研结论。没跑过的就写「未验证」。
- Benchmark 必须附：命令、机器、样本量、P50/P95/P99、日期。
- 开源调研必须基于实际查看的源代码、LICENSE 文件、构建说明，注明查看的版本/commit。只看 README 得出的结论要标「仅基于 README」。
- 不确定的事实标 **[待核实]**。

### 3.2 必须先问负责人的事（写入 STATUS.md「待负责人决定」后停下，不要自行执行）

- 重大安全风险
- 许可证冲突；选定或变更本项目的许可证；引入 GPL/AGPL/CC BY-SA 等有传染性或特殊义务的代码/数据
- 不可逆操作：force push、改写已推送历史、删除分支、发布 release/tag、删除用户数据
- 任何付费服务（代码签名证书、云 API、付费 CI 等）
- 需要管理员权限的系统修改：安装 VS 组件/SDK、注册或卸载系统输入法、写 HKLM、修改系统设置

### 3.3 安全与隐私（详见 SECURITY.md）

- 代码中**禁止**：把用户输入写进日志；默认联网；全局键盘钩子；未经用户触发读取剪贴板或其他应用内容；遥测。
- 测试数据只能用人工编写的样例或有许可的公开语料，**不要**用负责人的真实输入。
- 不要把密钥、Token 提交进仓库。

### 3.4 架构

- L1（传统引擎）必须离线、确定性、不依赖 L2/L3 就能工作。
- TSF DLL 必须保持极薄；重活放在独立引擎进程里。
- 禁止为演示效果硬编码 REQUIREMENTS.md 里的示例输入输出。
- 禁止「先凑合以后再改」的临时架构进入主分支。原型代码放 `prototypes/`，并在其 README 写明「原型，不可直接用于产品」。

## 4. 决策记录（ADR）

- 影响模块边界、技术栈、数据格式、许可证、安全模型的决策 → 在 `docs/adr/` 新建 `NNNN-短标题.md`（用 [docs/adr/0000-template.md](docs/adr/0000-template.md)）。
- 编号取当前最大编号 +1。已接受的 ADR 不修改，要推翻就新建一个 ADR 并在旧的里标注「被 NNNN 取代」。
- 小决策（变量命名、某个函数怎么写）不需要 ADR。

## 5. Git 约定

- 仓库：https://github.com/incubator0614/cosmo-ime（公开）
- 本仓库提交身份已在 `.git/config` 设置为 `incubator0614 <incubator0614@users.noreply.github.com>`，**不要改**，也不要使用全局 git 身份（全局身份是负责人的公司账号）。
- 主分支 `main`。小改动（文档、STATUS 更新）可直接提交到 main；代码改动用分支 `<类型>/<简述>`，验证通过后合并。
- 提交信息：`<类型>(<范围>): <摘要>`，类型用 feat / fix / docs / test / bench / refactor / chore / research。正文里引用需求编号和任务编号。
- 提交信息末尾按你所用工具的要求加 Co-Authored-By 行（例如 Claude 使用 `Co-Authored-By: Claude ... <noreply@anthropic.com>`）。
- 禁止 force push 到 main。

## 6. 仓库结构（规划，以实际为准）

```
cosmo-ime/
├── AGENTS.md / CLAUDE.md / GEMINI.md   # agent 入口
├── README.md REQUIREMENTS.md ARCHITECTURE.md ROADMAP.md SECURITY.md
├── LICENSE（待定） THIRD_PARTY_NOTICES.md
├── docs/
│   ├── STATUS.md            # 进度与交接（每个会话必更新）
│   ├── adr/                 # 架构决策记录
│   ├── research/            # Phase 0 调研报告（每个项目一个文件）
│   ├── requirements-analysis.md
│   └── original-brief.md    # 需求原文（只读）
├── core/                    # 跨平台核心引擎（Phase 1 起）
├── platform/windows/        # TSF 外壳、候选窗、安装器（Phase 2 起）
├── data/                    # 词库源数据与构建脚本（注意许可证）
├── tests/                   # 单元/集成/golden 测试
├── bench/                   # 性能基准
├── prototypes/              # 一次性原型（不进产品）
└── third_party/             # 外部代码（如需 vendoring），每个附 LICENSE
```

## 7. 开发环境（2026-12-14）

Windows 11 Pro x64，Ryzen 5 7430U，16GB，集成显卡。
已有：git、gh（已登录）、Python 3.13、Node 26、VS 2022 Community（**无 C++ 工作负载**）。
缺：MSVC、Windows SDK、CMake/Ninja、Rust、Bazel、Ollama。安装 VS 组件需管理员权限 → 先问负责人。
最新状况以 STATUS.md 为准。

Shell 提示：负责人的终端是 PowerShell 5.1；仓库路径含中文（`C:\work\工作外用\软件\cosmo-ime`），构建脚本要能处理非 ASCII 路径（部分工具链不能，遇到时记录到 STATUS 并考虑用 `subst` 或软链接）。

## 8. 给不同能力模型的分工建议

| 任务类型 | 适合 |
|---|---|
| 架构设计、ADR、安全设计、混合解码算法、TSF 核心、代码评审 | 最强的模型 |
| 按明确规格实现模块、写测试、修 bug | 中等模型 |
| 调研资料整理、词库数据清洗脚本、文档格式整理、STATUS 维护 | 便宜/快速模型 |

接手别的模型的工作时，**先验证再继续**：跑一遍它声称通过的测试，读一遍它的代码改动。

## 9. 沟通语言

文档用中文（技术名词保留英文原文）；代码、标识符、代码注释用英文；面向用户的 UI 文案三语（中/日/英）。
