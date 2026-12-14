# Weasel（小狼毫）调研

- 仓库：https://github.com/rime/weasel
- 查看的版本：commit `78ca35b4d2bacd8066ac4379b8ba5b2182b5ada7`（2026-11-28）。CHANGELOG 里最新的发布是 0.17.4（2025-06-04）
- 调研日期：2026-12-14
- 调研者：Claude Opus 5.5（Claude Code）
- 证据等级：源码已查看（浅克隆，未构建，子模块没有拉取）

## 结论

- **它是 Windows TSF 外壳的重要参考，但不建议直接 fork。** 原因有两个：
  1. **许可证是 GPL-3.0**（`LICENSE.txt`）。fork 或复制它的代码，会让整个 Cosmo 项目都必须使用 GPL-3。
  2. 有几处设计不符合我们的要求：
     - IPC 用的是同步阻塞调用，宿主应用有卡死的风险；
     - **没有识别密码框（InputScope）**；
     - 整体和 librime 绑得很紧。
- 它的**结构**本身是对的，和我们的假设 H-1 一致：一个很薄的 TSF DLL（`WeaselTSF`），通过命名管道连到独立的服务进程（`WeaselServer`）；librime 和候选窗都放在服务进程里。可以参考它的结构，然后自己写（clean-room）。是否接受 GPL 由负责人决定（STATUS D-2）。

## 基本信息

- 语言：C++，用 ATL/WTL；候选窗用 Direct2D / DirectWrite 绘制（`WeaselUI/d2d.cpp`）。
- 各模块的大致行数（.cpp + .h）：

  | 模块 | 行数 | 作用 |
  |---|---|---|
  | WeaselTSF | 约 7.3k | 加载进宿主应用的 TSF DLL |
  | WeaselUI | 约 4.9k | 候选窗 |
  | WeaselDeployer | 约 3.7k | 词库部署 |
  | WeaselServer | 约 2.1k | 服务进程 |
  | RimeWithWeasel | 约 1.6k | 把 librime 接进服务端 |
  | WeaselSetup | 约 1.3k | 安装 |
  | WeaselIPC / WeaselIPCServer | 约 1.0k / 0.7k | 进程间通信 |

  `include/` 里还附带了 WTL 等第三方头文件。
- 构建：Visual Studio 解决方案（`weasel.sln`、各模块的 `.vcxproj`）+ `build.bat`，也支持 xmake（`xmake.lua`）。依赖 librime 子模块、Boost，安装包用 NSIS（`install_nsis.bat`）。另有 `arm64x_wrapper/`，说明支持 ARM64。
- 维护：一直有提交（到 2026-11），但发布间隔比较长 [按 CHANGELOG]。

## 许可证

- 主体：GPL-3.0（`LICENSE.txt`）。
- 附带的第三方代码（WTL 等）各有自己的许可证，没有逐一核对 [待核实]。
- 对 Cosmo 的影响：**如果复用它的代码，整个项目必须以 GPL-3 发布**（意味着不能闭源，衍生作品也必须开源）。如果只阅读、学习它的结构，然后独立实现，就不受这个约束。

## 架构

```
宿主进程: WeaselTSF.dll ──(WeaselIPC: 命名管道, 消息模式)──► WeaselServer.exe
                                                       ├─ WeaselIPCServer (分发消息)
                                                       ├─ RimeWithWeasel (调用 librime)
                                                       └─ WeaselUI (D2D 候选窗)
```

- IPC 消息类型（`WeaselIPCServer/WeaselServerImpl.cpp:397-406`）：ECHO、START/END_SESSION、PROCESS_KEY_EVENT、FOCUS_IN/OUT、UPDATE_INPUT_POS、SHUTDOWN_SERVER、START_MAINTENANCE 等。
- 管道权限（`WeaselIPCServer/SecurityAttribute.cpp`）：用 SDDL 给 `ALL APPLICATION PACKAGES`（AC）授权，同时设了低完整性级别的标签（`LOW_INTEGRITY_SDDL_SACL`）。这样 UWP 和沙箱进程里的 DLL 也能连上服务进程。**这是我们必须照做的要点**，可以独立实现。
- TSF 侧（`WeaselTSF/`）实现了以下内容：
  - 按键接收：`KeyEventSink`
  - 组字：`Composition`、`EditSession`
  - 组字下划线：`DisplayAttribute*`
  - 不自绘候选窗时把候选交给宿主显示：`CandidateList`（ITfCandidateListUIElement）
  - 其他：`LanguageBar`、`Compartment`、`ThreadMgrEventSink`、`TextEditSink`
- 注册（`WeaselTSF/Register.cpp`）：
  - 向 `HKEY_CLASSES_ROOT` 写入 COM 的 InprocServer32；
  - 通过 `ITfInputProcessorProfileMgr::RegisterProfile` 登记输入法；
  - 声明的 TSF 类别里包括 `GUID_TFCAT_TIPCAP_SECUREMODE`、`IMMERSIVESUPPORT`、`UIELEMENTENABLED` 等。

  写 HKCR 实际上就是写 HKLM\Software\Classes，所以**安装需要管理员权限**（是否可以只装在当前用户下 [待核实，归入 T-009]）。

## 发现的问题（Cosmo 要避免的）

| 问题 | 证据 | Cosmo 的做法 |
|---|---|---|
| 客户端连接会无限等待 | `WeaselIPC/PipeChannel.cpp:43-44`：`while (_Invalid(pipe = _TryConnect())) ::WaitNamedPipe(name, 500);`，没有总的超时 | DLL 端所有 IPC 都要有严格的总超时（几十毫秒级），超时就降级成「直接透传按键」，绝不能卡住宿主 |
| 管道读写是同步阻塞的 | 同一文件里 `CreateFile` 没有用 OVERLAPPED，`WriteFile` 加 `FlushFileBuffers` | 用 overlapped I/O 或带超时的等待 |
| 没有识别密码框 | 在仓库里（排除 boost、wtl）搜 `InputScope`、`password`，搜不到 TSF 相关代码 | 必须读取 InputScope（IS_PASSWORD 等），见 SEC-03/04 |

上面三条是在源码里没找到相应处理的结论，**没有实际运行验证**。

## 中日文支持

完全依赖 librime，见 `librime.md`。不支持日文假名漢字转换。

## AI / 扩展能力

没有。

## 构建

没有构建（当前机器不装工具链）。需要 VS 2022 C++、Boost、librime，安装包要 NSIS。

## 二次开发成本

- fork：短期最快就能得到一个可用的 Windows 外壳，但要接受 GPL-3，并且要改掉上面三个问题，还得把它和 librime 的绑定解开。
- 参考后自己写：TSF 外壳加 IPC 大约 1～1.5 万行 C++ 的量级（以 Weasel 的 TSF + IPC + UI 合计约 1.4 万行为参照）。同时可以参考 Mozc 的 Windows 实现（BSD，见 `mozc.md`），后者在许可证上更友好。
