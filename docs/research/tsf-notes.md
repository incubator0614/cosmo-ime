# Windows TSF 技术要点（T-009）

- 调研日期：2026-12-14
- 调研者：Claude Opus 5.5（Claude Code）
- 证据来源：
  - Microsoft Learn 官方文档（下文写明 URL）
  - Mozc（commit 2b9916d）和 Weasel（commit 78ca35b）的源码
  - Chromium 源码（`ui/base/ime/win/tsf_input_scope.cc`）
- 标「未找到」的项目：没有找到一手资料，**必须在 Phase 2 实际测试验证**。

## 结论

1. **TSF 是唯一可行的方式**：微软已经阻止 IMM32 输入法在新式应用中使用。
2. **安装需要按「整机」进行，也就是要管理员权限**：
   - 官方要求词典文件放在 Program Files 或 Windows 目录下（否则就要自己修改 ACL）；
   - Mozc 和 Weasel 实际都是整机注册（Mozc 用不模拟用户身份的 MSI 自定义操作注册，Weasel 写 HKCR）；
   - 是否能做到「只为当前用户安装」，官方文档没有说明。
   - **结论：安装器要按需要管理员权限来设计**。这和 ESC 规则一致：在本机安装或注册前要先征得负责人同意。
3. **只靠 `IS_PASSWORD` 识别密码框是不可靠的**：
   - 官方文档写明 IS_PASSWORD 不受支持，将来可能变更；
   - Chromium 把密码框映射成 **`IS_PRIVATE`**，不用 IS_PASSWORD。
   - 所以 Cosmo 要把**一组 InputScope** 都当作敏感输入（见第 3 节），读不到时按保守方式处理。
4. **输入法 DLL 会受到宿主应用沙箱的限制**：比如宿主应用没有声明联网权限，DLL 就不能联网。这从侧面证明了架构假设 H-1 是对的：联网、词库更新、AI 都要放在独立进程里做，DLL 只负责通信。
5. 需要同时提供 x86 和 x64 两个 DLL（Mozc 的安装包同时带 `MozcTIP32` 和 `MozcTIP64`）；ARM64 需要 ARM64X 转发 DLL（Mozc 有 `build_tip_forwarder_dll.py`）。ARM64 放到 P2。

## 1. 微软对第三方输入法的要求

来源：https://learn.microsoft.com/en-us/windows/apps/develop/input/input-method-editor-requirements

| 要求 | Cosmo 的对策 |
|---|---|
| 必须用 TSF 实现；IMM32 输入法会被阻止 | 只用 TSF |
| 输入法在应用容器里受宿主的限制（例如宿主没有声明联网，输入法也不能联网） | DLL 不联网；联网只在引擎或更新进程里做 |
| 词典文件放在 Program Files 或 Windows 目录下，否则要自己修改 ACL 让应用容器能读 | 安装到 Program Files；引擎进程通过命名管道服务，管道的 ACL 要允许应用容器连接（Weasel 的 `SecurityAttribute.cpp` 用了 SDDL「AC」加低完整性标签，可以参考这种做法） |
| 词典更新要放在单独的桌面进程里 | 更新功能做成独立进程，而且默认关闭（SEC-12） |
| 绕过应用容器的安全规则，会被当作恶意软件屏蔽 | 不做任何绕过 |
| 声明 `GUID_TFCAT_TIPCAP_IMMERSIVESUPPORT` 才能在 UWP 等新式应用中使用 | 注册时加上（Mozc `win32/base/tsf_registrar.cc:77-85` 的类别列表可以照搬） |
| 用 `ITfThreadMgrEx::GetActiveFlags` 的 `TF_TMF_IMMERSIVEMODE` 判断是否在新式应用里 | 在新式应用里也要能正常输入 |
| 图标放在 DLL 或 EXE 资源里，用黑白图标，UAC 界面的图标是 20×20 | 遵守 |
| 候选窗的父窗口用 `ITfContextView::GetWnd` 取得，取不到就用 `GetFocus` | 遵守 |
| 显示、隐藏、变更候选窗时发出 `EVENT_OBJECT_IME_SHOW/HIDE/CHANGE` 事件；无障碍 ID 用 `IME_Candidate_Window` 等 | 遵守（同时满足无障碍要求） |
| **输入法本身不要声明 DPI 感知级别**，但要支持按显示器适配 DPI | 对应 UX-CAND-05 |
| 安装时调用 `ITfInputProcessorProfileMgr::RegisterProfile`，**不要直接写注册表**；想让输入法立即可用，就用 `InstallLayoutOrTip` | 注册逻辑走官方 API（Weasel 直接写 HKCR 的做法不要学） |
| 要求支持 UILess 模式（游戏、全屏应用、搜索框等由宿主自己显示候选） | Phase 2 支持（`ITfCandidateListUIElement`） |

官方页面**没有提到**的内容：代码签名要求、「不得让宿主崩溃」这条规则、锁屏和 UAC 安全桌面下的具体行为。这些由 Cosmo 自己定规则：在安全桌面（`TF_TMF_SECUREMODE`）里只启用 L1，不学习、不使用 AI。

## 2. 注册

来源：
- https://learn.microsoft.com/en-us/windows/win32/api/msctf/nf-msctf-itfinputprocessorprofilemgr-registerprofile
- https://learn.microsoft.com/en-us/windows/win32/tsf/installlayoutortip

- `RegisterProfile` 的参数：`bEnabledByDefault`；`dwFlags` 可以取 `TF_RP_HIDDENINSETTINGUI`、`TF_RP_LOCALPROCESS`、`TF_RP_LOCALTHREAD`；`pchIconFile` 要求是完整路径。
- `InstallLayoutOrTip` 的输入格式是 `"<LangID>:{CLSID}{Profile GUID}"`，标志有 `ILOT_DEFPROFILE`、`ILOT_DISABLED` 等。
- 一个输入法可以为多个语言注册 profile（中文 0x0804、日语 0x0411、英语 0x0409）。**Cosmo 以哪种语言身份注册**，会影响 Windows 的语言栏和每个应用的默认输入法。这是一个需要实际验证的设计问题，候选方案有两种：只注册一个语言，或者三个语言各注册一个 profile、共用同一个引擎。归入 T-014。
- 不需要管理员权限的注册：官方文档没有说明（未找到）。Mozc 和 Weasel 都按整机安装。

## 3. 识别密码框和敏感输入框

来源：
- https://learn.microsoft.com/en-us/windows/win32/api/inputscope/ne-inputscope-inputscope
- https://learn.microsoft.com/en-us/windows/desktop/api/inputscope/nn-inputscope-itfinputscope
- Chromium `ui/base/ime/win/tsf_input_scope.cc`

读取方式：`ITfContext::GetAppProperty(GUID_PROP_INPUTSCOPE)` → `GetValue` → 用 `QueryInterface` 取得 `ITfInputScope` → 调 `GetInputScopes`。

官方文档要点：IS_PASSWORD 不受支持，将来可能变更；文档还说所有密码框都应该禁用文字服务。

**Cosmo 的规则（提案，写入 ARCHITECTURE 和 SECURITY 后生效）：**

| 情况 | L1 输入 | 学习 / 个人词库 | L2 / L3 |
|---|---|---|---|
| InputScope 是 `IS_PASSWORD`(31)、`IS_NUMERIC_PASSWORD`(63)、`IS_NUMERIC_PIN`(64)、`IS_ALPHANUMERIC_PIN_SET`(66)、`IS_PRIVATE` | 切换成直接输入（和 Mozc 的做法一样：`tip_input_mode_manager.cc:74` 遇到 IS_PASSWORD 就进 DIRECT 模式） | 禁止 | 禁止 |
| `TF_TMF_SECUREMODE`（安全桌面，如 UAC） | 照常 | 禁止 | 禁止 |
| 读不到 InputScope，或应用在 AI 黑名单里 | 照常 | 禁止（按保守方式处理） | 禁止；用户把应用加入白名单后才允许 |
| 已知的普通输入框 | 照常 | 允许（可以关闭） | 用户启用后才允许 |

**第三行是一个取舍**：很多应用不提供 InputScope，严格执行的话，学习和 AI 在这些应用里会经常不可用，所以需要「应用白名单」来平衡。这一行需要负责人确认，已记为 STATUS D-5。

## 4. 目标应用的支持情况

| 应用 | 已知信息 | 状态 |
|---|---|---|
| Chrome / Edge（Chromium） | 源码中有 TSF 实现（`ui/base/ime/win/`）；密码框 → `IS_PRIVATE`；无痕和访客窗口也会返回 `IS_PRIVATE` | 源码已确认；实际行为未测 |
| VS Code、Teams（Electron = Chromium） | 推测和 Chromium 相同 | 未找到资料，待测 |
| Windows Terminal | 未找到资料 | 待测 |
| IntelliJ IDEA（JetBrains Runtime） | JBR 在 Windows 上用 IMM32 还是 TSF，未找到资料（IMM32 应用会通过 Windows 的兼容层使用 TSF 输入法） | 待测，**高风险**：候选窗定位、组字显示 |
| Word / Excel / Outlook | 未找到资料。Office 是原生支持 TSF 的典型应用 | 待测；Excel 单元格编辑状态的切换是常见的坑 |
| 记事本 | — | 待测（作为基准应用） |

Phase 2 的兼容性测试清单（UX-SYS-03）以这张表为起点。

## 5. 架构与安装

| 项 | 依据 | 结论 |
|---|---|---|
| x86 和 x64 两个 DLL | Mozc 的安装包同时安装 `MozcTIP32` 和 `MozcTIP64`（`win32/installer/installer_oss_64bit.wxs:143-144`）；32 位进程只能加载 32 位 DLL | P0：两种都构建 |
| ARM64 | 官方 ARM64X 文档说明，注入 x64 或 Arm64 进程的插件适合用 Arm64X；Mozc 提供了 ARM64X 转发 DLL | P2 |
| 安装器 | Mozc 用 WiX MSI，注册在不模拟用户身份的 deferred 自定义操作里完成（`.wxs:177-180`） | 推荐使用 MSI（WiX），整机安装 |
| 代码签名 | 官方要求里没有提到。未签名的程序会触发 SmartScreen 警告 | D-3（付费，延后） |
