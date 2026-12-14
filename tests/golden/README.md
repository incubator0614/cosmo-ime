# Golden 测试集

按需求编号整理的「输入 → 期望候选」用例。**与实现语言无关**：任何语言写的引擎都应能读取这些文件并运行断言。

- 用例文件：`cases/*.jsonl`（每行一个 JSON 对象，UTF-8，无 BOM）
- 校验脚本：`validate.py`（只检查文件格式和需求编号，不运行引擎）

```powershell
python tests/golden/validate.py
```

## 原则

1. **不得为通过测试而硬编码**这些输入（AGENTS.md §3.4）。引擎应通过词库和算法得到结果。
2. 每条用例标明**实现层**：
   - **L1**：必须离线、确定性地通过；Phase 1 的退出条件是全部 `active` 的 L1 用例通过。
   - **L2**：轻量模型，允许以「排在前 k 名」的宽松断言通过。
   - **L3**：大模型输出不可逐字断言，只检查「必须保留」「不得出现」等约束；参考答案用于人工或自动质量评测。
3. 期望结果要写**真实用户合理期待的结果**，不确定时写成 `any_of`（多个可接受答案之一），不要写成单一答案。
4. 新增用例时，ID 不得复用；删除用例时把 `status` 改为 `retired` 并在 `note` 写原因，不要直接删行。

## 字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | ✅ | 唯一 ID，格式 `<文件前缀>-<三位数字>`，如 `ZH-001` |
| `req` | ✅ | 相关需求编号数组，必须存在于 REQUIREMENTS.md |
| `layer` | ✅ | `L1` / `L2` / `L3` |
| `status` | ✅ | `active`：应当通过；`pending`：依赖未决定的事项（在 `note` 写明）；`retired`：已废弃 |
| `mode` | | `AUTO`（默认）/ `ZH` / `JA` / `EN` |
| `context` | | 已经上屏的前文（字符串）。依赖前文的用例按 ADR 0003 属于 C5，需要应用在白名单中；测试时视为已允许 |
| `input` | ✅ | L1/L2：用户输入的按键串（见下方「空格」）。L3：要处理的文本（组字结果或选中文本） |
| `task` | L3 必填 | `translate` / `style` / `correct` / `complete` |
| `target` | L3 必填 | 目标，如 `ja`、`en`、`zh`、`ja-plain`（普通体）、`ja-teinei`、`ja-sonkei`、`ja-kenjou`、`ja-business` |
| `expect` | ✅ | 断言数组，全部满足才算通过 |
| `note` | | 说明 |

## 断言类型（`expect` 中的 `kind`）

| kind | 参数 | 含义 |
|---|---|---|
| `top1` | `text` | 第一候选等于 `text` |
| `in_top` | `k`, `any_of` | 前 k 个候选中至少有一个等于 `any_of` 中的某个值 |
| `not_in_top` | `k`, `text` | 前 k 个候选中不得出现 `text` |
| `ranked_above` | `higher`, `lower` | `higher` 必须出现，且排在 `lower` 之前（`lower` 不出现也算通过） |
| `langs_in_top` | `k`, `langs` | 前 k 个候选覆盖 `langs` 中的每一种语言（候选需带语言标记 `zh`/`ja`/`en`） |
| `raw_kept` | `k` | 原始输入串（去掉空格）原样出现在前 k 个候选中（FR-COR-06） |
| `reference` | `text` | L3 参考答案，只用于质量评测，不做逐字比较 |
| `must_preserve` | `terms` | L3 输出必须原样包含这些词（FR-TRN-05） |
| `must_not_contain` | `terms` | L3 输出不得包含这些词 |

## 空格

需求原文的示例里，输入串中带有空格（如 `wo jintian bu qu gongsi`）。但在多数输入法中，空格键是「选择第一候选」。

**本测试集中，`input` 里的空格表示「用户在这里输入了一个分隔」**。分隔实际用哪个键（空格、`'`，或者由引擎自动切分而不需要分隔），留待架构设计（T-014）决定。测试驱动程序负责把空格翻译成实际的分隔按键。不带空格的写法（如 `zailiucard`）表示用户连续输入，没有分隔。

## 文件

| 文件 | 内容 |
|---|---|
| `cases/zh.jsonl` | L1 中文（全拼、简拼、数字、标点） |
| `cases/ja.jsonl` | L1 日语（罗马字、假名、汉字） |
| `cases/en.jsonl` | L1 英语与术语 |
| `cases/mix.jsonl` | 中日英混合（需求原文示例都在这里） |
| `cases/lid.jsonl` | 语言识别、歧义、模式切换、上下文 |
| `cases/cor.jsonl` | 拼写纠错 |
| `cases/l3.jsonl` | 翻译、敬语与文体、语法纠错 |

隐私规则（ADR 0003）的测试属于引擎策略测试，不放在这里，Phase 3 另建。
