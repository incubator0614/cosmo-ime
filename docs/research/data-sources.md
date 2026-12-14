# 词库数据源与许可证调研（T-008）

- 调研日期：2026-12-14
- 调研者：Claude Opus 5.5（Claude Code）
- 证据：
  - GitHub 上的数据源：浅克隆后直接阅读仓库里的 LICENSE / COPYING / LEGAL / README（克隆在 `../cosmo-research-src/data/`），各仓库的 commit 写在下表里。
  - 非 GitHub 的数据源：阅读官方页面（edrdg.org、cc-cedict.org、unicode.org、en-wl/wordlist 仓库的 Copyright 文件）。
- **本报告不是法律意见。** 正式发布前，许可证选择要由负责人确认（STATUS D-2）。

## 结论

1. **用宽松许可证的数据就能凑齐 L1 的核心数据。** 中文、日文、英文三种语言，加上「汉字 → 拼音」的映射，都能找到 MIT、Apache、BSD、Unicode License 或公有领域的数据源。所以**项目代码本身不会被数据逼着用 GPL**，可以选 MIT 或 Apache-2.0。
2. **「英语 → 片假名外来语」目前只有 JMdict 能提供可靠的英文原词。** JMdict 用 `<lsource>` 元素记录外来语的来源语言和原词。它的许可证是 **CC BY-SA 4.0**：软件不必开源，但由它派生的数据文件也必须用 CC BY-SA 发布，而且要在软件里（比如「关于」页面）注明出处。建议把这部分做成**单独的数据包**，代码仍然用宽松许可证。
3. **有几个数据源要避开，或者只能作为可选项：**
   - rime-ice：GPL-3.0-only
   - SKK 大部分辞书：GPL-2+
   - mecab-ipadic-NEologd：包含有使用条件的第三方数据，而且 2020 年以后没有再更新
   - phrase-pinyin-data 里抓取自汉典的部分：来源许可不明
4. **「用拼音输入日语词」（FR-MIX-06）的数据可以完全用宽松许可证的原料生成**，详见第 3 节。

## 1. 各数据源

### 1.1 中文

| 数据 | 版本 | 许可证 | 证据 | 适用性 |
|---|---|---|---|---|
| rime-luna-pinyin（明月拼音词库） | 0eeea1a (2026-12-13) | **LGPL-3.0** | `LICENSE` | 作为单独、可替换的数据文件分发时可以用；修改后要公开修改内容。可以用，但不是首选 |
| rime-essay（八股文：词频和语言模型） | aacf6d4 (2026-12-13) | **LGPL-3.0** | `LICENSE` | 同上 |
| rime-ice（雾凇拼音） | 31ab2d1 (2026-12-08) | **GPL-3.0-only** | `LICENSE`，README 第 463 行 | ❌ 除非整个项目用 GPL-3 |
| CC-CEDICT | 官网 | **CC BY-SA 4.0** | cc-cedict.org/wiki | 可以作为单独的数据包（署名 + 相同方式共享） |
| jieba 词典（`jieba/dict.txt`，带词频） | 67fa2e3 (2020-02-15) | MIT | `LICENSE` | ✅ 宽松，可作为中文词频来源；数据比较旧 |
| THUOCL（清华开放中文词库，按领域分） | a30ce79 (2018-11-21) | MIT；README 写明「可用于研究与商业」 | `LICENSE`，README 第 136 行 | ✅ 可以补充 IT 等领域的词 |

### 1.2 日文

| 数据 | 版本 | 许可证 | 证据 | 适用性 |
|---|---|---|---|---|
| Mozc OSS 词库（IPAdic + 沖縄辞書 + Google 增补） | mozc 2b9916d | 代码 BSD-3；IPAdic 用 NAIST 许可证（宽松，必须附上声明）；沖縄辞書是公有领域 | `src/data/dictionary_oss/README.txt` | ✅ **日文主词库的首选**（带读音、品词和连接代价） |
| SudachiDict | 830bf9e (2026-10-15) | Apache-2.0；其中一部分来自 UniDic（BSD-3） | `LEGAL` | ✅ 可补充现代词汇。完整词典是另外下载的，没有核实 [待核实] |
| mecab-ipadic-NEologd | abc61e3 (2020-09-14) | 本身是 Apache-2.0，但**包含 Hatena 关键词和日本邮政数据，这些有各自的使用条件** | `COPYING` | ⚠️ 不推荐：附加条件，而且停更了 |
| SKK 辞书 | 0a164e6 (2026-04-12) | **按文件各不相同**：大部分是 GPL-2+；`SKK-JISYO.edict*` 是 CC BY-SA 3.0；少数是公有领域或 Unicode License | `committers.md` 第 4–96 行 | ❌ 主要部分是 GPL，不用 |
| JMdict（EDRDG） | 官网 | **CC BY-SA 4.0**，外加 EDRDG 的额外要求：在文档和「关于」页面注明出处、随附许可证、定期更新数据 | edrdg.org/edrdg/licence.html | ⚠️ 只用于「外来语」数据包，见 1.4 |

### 1.3 英文

| 数据 | 许可证 | 证据 | 适用性 |
|---|---|---|---|
| SCOWL / ESDB（en-wl/wordlist） | MIT 风格。**size 80 以内的词表只需要附主声明**；超过 80、或含澳洲拼写、或用 affix 文件，就要附上更多来源的声明（UKACD、WordNet 等） | 仓库的 `Copyright` 文件 | ✅ 用 size ≤ 80 |
| wordfreq | 代码 Apache-2.0，**数据 CC BY-SA 4.0**；作者已宣布数据冻结（`SUNSET.md`） | README 第 460 行起 | ⚠️ 只在需要英文词频时作为可选数据包 |
| IT 术语表 | 自己编写 | — | ✅ 必须自建（大小写规范：Oracle、PostgreSQL、SQL Server…） |

### 1.4 跨语言映射（混合输入的关键）

| 数据 | 许可证 | 证据 | 用途 |
|---|---|---|---|
| Unihan（kMandarin 等） | Unicode License V3（宽松，附声明即可） | unicode.org/license.txt | 汉字 → 普通话拼音 |
| pinyin-data（Unihan 整理版） | MIT | `LICENSE`、README | 同上，已整理好。**只用其中来自 Unihan 的文件**（`kMandarin*.txt`、`pinyin.txt` 等）。`cc_cedict.txt` 是从 CC-CEDICT 派生的，可能继承 BY-SA，不用 |
| phrase-pinyin-data | MIT | `LICENSE`、README | 词语的拼音。但它的 `zdic_*.txt` 来自汉典网，**来源许可不明**，不用 |
| OpenCC（含日本新字体对照 `JPShinjitaiCharacters.txt`、`JPShinjitaiPhrases.txt`） | Apache-2.0 | `LICENSE`、`data/dictionary/` | 日本新字体 ↔ 繁体 ↔ 简体的转换 |
| JMdict 的 `<lsource>` | CC BY-SA 4.0 | JMdict DTD：`<!ELEMENT lsource (#PCDATA)>`，带 `xml:lang`（默认 eng）、`ls_type`、`ls_wasei`（和制英语） | **英语原词 → 片假名外来语**（card → カード、tour → ツアー） |

## 2. 许可证组合方案（供 D-2 决策）

| 方案 | 代码许可证 | 数据 | 优点 | 代价 |
|---|---|---|---|---|
| **A（推荐）** | MIT 或 Apache-2.0 | 核心数据只用宽松来源；JMdict、CC-CEDICT、wordfreq 做成可选的 CC BY-SA 数据包 | 将来商用、移植到手机平台都最自由 | 外来语数据包要遵守 BY-SA 和署名要求；中文词频的质量要自己调 |
| B | GPL-3.0 | 可以直接用 rime-ice、Weasel 的代码 | 短期内中文质量高、Windows 外壳现成 | 整个项目永久 GPL；iOS App Store 和 GPL 的兼容性有争议 |
| C | Apache-2.0 | 中文用 rime-luna-pinyin / essay（LGPL，作为单独文件） | 中文数据质量有保障 | LGPL 数据要能被替换，修改要公开 |

Apache-2.0 和 MIT 的区别：Apache-2.0 多了专利授权条款，对输入法这类可能涉及专利的软件更稳妥。

## 3. FR-MIX-06「拼音 → 日语词」数据的生成思路（待 T-010 验证）

```
Mozc OSS 词库（表记, 读音, 词性, 代价）
   │ 只保留表记里含汉字的词
   ▼
OpenCC JPShinjitai：日本新字体 → 繁体 → 简体（例：聖地巡礼 → 圣地巡礼）
   ▼
Unihan / pinyin-data：逐字转拼音（多音字保留多个读音）
   ▼
生成索引：sheng di xun li → 聖地巡礼（日语）
```

- 多音字：逐字展开以后会有组合爆炸，要按 Unihan 常用读音排优先级，并限制组合数。
- 日本独有的汉字（国字，如「働」「込」）没有普通话读音，这类词跳过，或由用户自定义。
- 频率：用 Mozc 的代价来近似，再和中文词频归一化（属于混合打分，T-010 研究）。
- 外来语部分：从 JMdict 抽出所有 `lsource xml:lang="eng"` 的词条，生成「英语原词 → 片假名」索引，作为单独的 BY-SA 数据包。

## 4. 待核实

- SudachiDict 的完整词典（core/full）的分发方式与许可证。
- JMdict 的「定期更新」要求是否适用于离线软件、具体频率（许可证页面第 4 节）。
- IPAdic NAIST 许可证全文中关于「声明」的具体要求（附在 THIRD_PARTY_NOTICES 时需要全文）。
- 各数据的体积，以及在本机生成索引需要的时间（T-010 一起测）。
