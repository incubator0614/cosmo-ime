# Mozc 调研

- 仓库：https://github.com/google/mozc
- 查看的版本：commit `2b9916deb8204f121a91e6ddad7bf88f0567d706`（2026-12-07）
- 调研日期：2026-12-14
- 调研者：Claude Opus 5.5（Claude Code）
- 证据等级：源码已查看（浅克隆，未构建）

## 结论

- **日文转换引擎的首选。** 代码许可证是 BSD-3-Clause。OSS 版词库主要由两部分组成：IPAdic（NAIST 许可证，允许使用和再分发，但必须保留版权声明）和沖縄辞書（公有领域），商业使用的限制都比较小。
- **它的 Windows TSF 实现（`src/win32/tip`）是质量最高、许可证最友好的参考，也可以考虑直接复用。** 它已经根据 InputScope 识别了密码框（`IS_PASSWORD` → 直接输入模式）。
- 代价：
  - 代码量很大：win32 约 2.8 万行，转换、预测、改写等加起来超过 15 万行。
  - 构建依赖 Bazel，配置工具 GUI 还依赖 Qt。
  - 整体高度一体化，只想把「日文转换」单独抽出来用，工作量不小。
- 建议：先在 T-013 里比较两条路线。路线 A 是把 Mozc 整体当作日文引擎进程使用，通过它的 protobuf IPC 调用。路线 B 是只抽取转换器加词库数据，嵌入到 Cosmo 引擎里。

## 基本信息

- 语言：C++。用 Bazel 构建（`src/MODULE.bazel`、`src/BUILD.bazel`），带 Python 辅助脚本。
- 平台：Windows、macOS、Linux、Android 都有代码目录（`src/win32`、`src/mac`、`src/unix`、`src/android`，另有 `src/ios`）。**核心引擎和平台层已经分开，这对 Cosmo 跨平台很有参考价值。**
- 各模块代码量（.cc + .h，大致）：

  | 模块 | 行数 |
  |---|---|
  | win32 | 28k |
  | rewriter | 37k |
  | converter | 25k |
  | prediction | 28k |
  | session | 24k |
  | composer | 16k |
  | dictionary | 14k |
  | engine | 14k |
  | renderer | 13k |
  | ipc | 5k |

- 维护：Google 维护，一直有提交（最近一次 2026-12-07）。`VOCABULARY_POLICY.md` 写明不在 GitHub 上讨论词汇相关的问题。

## 许可证

| 对象 | 许可证 | 证据 |
|---|---|---|
| 代码 | BSD-3-Clause（Copyright Google） | `LICENSE` |
| OSS 词库主体 | IPAdic（mecab-ipadic-2.7.0-20070801），NAIST 许可证：允许使用、复制、分发，**必须附上版权声明和许可条款** | `src/data/dictionary_oss/README.txt` |
| 专有名词扩充 | 沖縄辞書，公有领域（Public Domain） | 同上，约第 104 行 |
| 其他 | Google 手工补充的词条和复合词、从 Web 收集的片假名词 | 同上（许可证跟随仓库） |
| 构建 GUI 用的 Qt 6 | LGPL/商业双许可 [待核实] | `docs/build_mozc_in_windows.md` |

对 Cosmo 的影响：代码和数据都可以在宽松许可证下复用，只需在 THIRD_PARTY_NOTICES 里附上 IPAdic 的声明。配置工具如果不用 Qt，就能避开 LGPL 的问题。

## 架构（Windows）

- `src/win32/tip`：TSF 输入法 DLL。
- `src/server` / `mozc_server`：转换引擎进程。
- `src/renderer/win32`：候选窗，作为独立的 renderer 进程运行 [进程划分以 BUILD 目标为准，待核实]。
- `src/win32/broker`、`src/win32/cache_service`：辅助进程。
- `src/ipc`：IPC 层。`src/protocol`：protobuf 消息定义。
- 安装包：WiX（`src/win32/installer/*.wxs`），有 64 位和 ARM64 的构建配置（`installer/BUILD.bazel` 第 74 行起）。32 位应用怎么支持 [待核实]。

## 安全相关发现

| 项 | 发现 | 证据 |
|---|---|---|
| 密码框 | `IS_PASSWORD` 等 InputScope 会切到 DIRECT（直接输入）模式 | `src/win32/tip/tip_input_mode_manager.cc:74` |
| IPC 超时 | `ipc.h` 支持设置超时；客户端默认超时在 release 版是 **30 秒**（DEBUG 版 100 秒） | `src/client/client_impl.cc:83-86` |

关于 IPC 超时：30 秒对按键处理来说太长。TIP 实际按键路径用的超时是多少，还没有追到 [待核实]。Cosmo 的 DLL 端超时必须在几十毫秒的量级。

## 中日文支持

- 日文：完整，包括罗马字和假名输入、组字（composer）、带连接代价的转换（converter）、预测（prediction）和大量改写规则（rewriter：日期、数字、符号、敬语等）。
- 中文：不支持。

## AI / 扩展能力

没有 LLM 集成。不过 converter、prediction、rewriter 的分层比较清楚，可以在 rewriter 这一层插入 L2 重排序 [推测]。

## 构建（按 `docs/build_mozc_in_windows.md`）

需要 VS 2022 + Windows 11 SDK、Python 3.12+、Bazelisk，GUI 部分需要自行编译 Qt 6.9.1。主要步骤：

1. `python build_tools/update_deps.py`
2. `python build_tools/build_qt.py`
3. `bazelisk build package --config release_build`

**没有实际构建**（当前机器不装工具链）。

## 二次开发成本

- 只取日文转换（converter + dictionary + data）嵌入 Cosmo：成本中到高，需要处理 Bazel 和 protobuf 等依赖，并把引擎和 session 层拆开。
- 整体当作外部日文引擎：成本低到中，但进程会变多，也难以把它放进统一的混合解码网格（Mozc 只接受假名或罗马字作为输入，不认识拼音）。
- 参考它的 TIP 实现自己写 Windows 外壳：成本中等，而且许可证上可以直接复用代码片段（附上 BSD 声明即可）。
- **对混合解码的价值：** Mozc 的 IPAdic 词库是 Cosmo 构建「拼音索引的日语词库」的现成原料（表记加读音），许可证友好。具体做法：把日语词的汉字表记逐字映射成中文拼音，就能建出拼音索引，见 STATUS 里的 T-008 和 T-010。
