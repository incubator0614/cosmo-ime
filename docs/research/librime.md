# librime 调研

- 仓库：https://github.com/rime/librime
- 查看的版本：commit `940d92c2ae9311928c9fcce9ea0e110f00ba2557`（2026-12-12），最新发布 1.18.0（2026-11-25，见 CHANGELOG.md）
- 调研日期：2026-12-14
- 调研者：Claude Opus 5.5（Claude Code）
- 证据等级：源码已查看（浅克隆，未构建）。标 [待核实] 的条目未查到一手证据。

## 结论

- **中文转换引擎的首选复用对象。** 引擎本身许可证是宽松的 BSD-3-Clause，有稳定的 C API，处理流程模块化（processor → segmentor → translator → filter），可以用插件扩展。
- 它只是单语言的「拼音类」引擎，没有中日英统一网格。混合解码需要 Cosmo 自己做：要么写成 librime 插件（自定义 segmentor/translator），要么在 librime 外面另做一层。这个选择留给 T-013。
- 需要处理的风险：
  1. 调试构建会把按键和组字内容写进日志。
  2. 用户词库（LevelDB）以明文存放。
  3. 词库数据的许可证要和引擎代码分开查。

## 基本信息

- 语言：C++（`src/` 约 3.7 万行 `.cc/.h`）。
- 构建：CMake（`CMakeLists.txt`），另附 Windows 用的 `build.bat`、`env.vs2022.bat`。
- 维护：活跃。2026 年发布了 1.17.0（6 月）和 1.18.0（11 月），最近一次提交是 2026-12-12。

## 许可证

- 引擎：BSD-3-Clause（`LICENSE`，「Copyright (c) 2014, RIME Developers」）。可以闭源使用，也可以商用，只需保留版权声明。
- 依赖（`.gitmodules`、`CMakeLists.txt`）：leveldb、yaml-cpp、marisa-trie、OpenCC、googletest、Boost ≥1.83。各依赖的许可证没有逐个打开 LICENSE 文件核对 [待核实]。另有内嵌的 darts-clone（`include/COPYING.darts-clone`）。
- 数据：`data/minimal/luna_pinyin.dict.yaml` 的文件头只写了「感谢 CC-CEDICT」等来源，**没有写许可证**。Rime 官方词库（rime-luna-pinyin、rime-essay 等）是单独的仓库，许可证要单独查 [待核实，归入 T-008]。CC-CEDICT 是 CC BY-SA [待核实]。**不能因为引擎是 BSD 就当成词库也是 BSD。**

## 架构

- 公开接口：C API（`src/rime_api.h`），以函数指针表的形式提供，主要函数有：
  - 会话：`create_session`
  - 按键与输出：`process_key`、`get_commit`、`get_context`
  - 候选：`select_candidate`、`highlight_candidate`、`candidate_list_*`
  - 设置：`set_option`

  调用方式是同步的：「按键 → 取上下文和候选」。由前端（如 Weasel）来调用。
- 内部流程由 schema（YAML）配置，见 `data/minimal/luna_pinyin.schema.yaml` 的 `processors / segmentors / translators / filters`。组件实现在 `src/rime/gear/`：
  - 拼音类：`script_translator`
  - 码表类：`table_translator`
  - 英文直通：`ascii_composer`、`ascii_segmentor`
  - 拼写纠错：`dict/corrector.cc`
  - 整句：`poet.cc`
  - 繁简转换：`opencc.cc`
  - 其他：标点、反查等
- **语言模型插口：** `src/rime/gear/grammar.h` 定义了抽象类 `Grammar::Query(context, word, is_rear)`，`poet.cc:76` 通过 `Grammar::Require("grammar")` 取得具体实现。所以可以注入自定义的语言模型来给整句打分，这是 L2 接入的现成位置。官方实现在外部插件 librime-octagram 里 [待核实]。
- 词典（`src/rime/dict/`）：
  - 编译后的词典通过内存映射文件（`mapped_file`）和 marisa-trie 加载，适合低延迟。
  - 用户词典（`user_db`、`user_dictionary`）用 LevelDB 存储。
- 扩展方式：`plugins/` 目录、`BUILD_MERGED_PLUGINS` / `ENABLE_EXTERNAL_PLUGINS` 编译选项。社区插件（lua、octagram 等）都是另外的仓库 [待核实]。

## 中日文支持

- 中文：成熟，支持全拼、简拼、双拼等（由 schema 和词库决定）。
- 日文：引擎里**没有**日文假名漢字转换的专门组件（`gear/` 下看不到相关实现）。社区有日文 schema，但质量和 Mozc 不在一个等级 [待核实]。**日文应当另找引擎。**
- 英文：`ascii_composer` / `ascii_segmentor` 只负责直通，不做英文词典补全。可以借助 schema 里的 `abc_segmentor` 加自定义词典实现 [待核实]。

## Windows TSF

librime 本身不涉及 TSF，由 Weasel 实现（见 `weasel.md`）。

## AI / 扩展能力

- `Grammar` 接口可以接入 L2 统计或神经语言模型来给整句打分。
- 候选生成本身是同步的，C API 里没有异步追加候选的机制，L3 候选需要在前端或另一层合并。

## 安全与隐私

| 项 | 发现 | 对 Cosmo 的要求 |
|---|---|---|
| 日志 | `src/rime/engine.cc:169,246` 用 `DLOG(INFO)` 记录按键和组字内容（只在调试构建生效）；`gear/memory.cc:149` 在 **INFO 级别**记录被删除的词条文本 | 发布构建只能用 release 配置；把 `memory.cc` 的 INFO 日志去掉或改成不含文本；可考虑关闭 `ENABLE_LOGGING` |
| 用户词库 | LevelDB 明文存储（`dict/level_db.cc`，没有加密） | 违反我们的「个人词库加密存储」。要么换存储后端，要么加文件级加密，要么不用 librime 的用户词典 |
| 学习 | 用户词典会自动记录选择 | 必须能按「敏感输入框」关闭学习（API 有 `set_option`，具体开关 [待核实]） |

## 构建

没有构建（当前机器不装工具链，见 STATUS D-1）。从文件看需要 MSVC + CMake + Boost，加上 5 个子模块依赖，Windows 下有现成的批处理脚本。估计难度中等。

## 二次开发成本

- 直接把 librime 当中文引擎用（通过 C API 或嵌入）：成本低。
- 写成插件、在内部实现中日英混合：成本中到高，需要深入理解 segmentation/translation 模型，同时受它的 schema 体系约束。
- 只借鉴它的词典格式和算法（例如 `algo/syllabifier`、`dict/corrector`）：成本低，但要重写。
