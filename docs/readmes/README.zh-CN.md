# BC250 Control Center

从桌面、终端或网络浏览器在 Linux 上设置、调整和监控 AMD BC-250。

<p align="center">
  <a href="https://movacx.github.io/bc250-control-center/gallery/#dashboard"><img src="../../assets/screenshots/demo.gif" alt="BC250 Control Center: desktop, mobile, TUI and Decky" width="100%"></a>
</p>

<p align="center">
  <a href="../../README.md"><img src="https://img.shields.io/badge/English-238636?style=for-the-badge" alt="Read in English"></a>
  <a href="README.es.md"><img src="https://img.shields.io/badge/Espa%C3%B1ol-1f6feb?style=for-the-badge" alt="Leer en español"></a>
  <a href="README.pt-BR.md"><img src="https://img.shields.io/badge/Portugu%C3%AAs-8250df?style=for-the-badge" alt="Ler em português"></a>
  <a href="README.ru.md"><img src="https://img.shields.io/badge/%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-bb2f7b?style=for-the-badge" alt="Читать на русском"></a>
  <a href="README.uk.md"><img src="https://img.shields.io/badge/%D0%A3%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%B0-0969da?style=for-the-badge" alt="Читати українською"></a>
  <a href="README.de.md"><img src="https://img.shields.io/badge/Deutsch-57606a?style=for-the-badge" alt="Auf Deutsch lesen"></a>
  <a href="README.fr.md"><img src="https://img.shields.io/badge/Fran%C3%A7ais-c9510c?style=for-the-badge" alt="Lire en français"></a>
  <a href="README.pl.md"><img src="https://img.shields.io/badge/Polski-0a7d6c?style=for-the-badge" alt="Czytaj po polsku"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E4%B8%AD%E6%96%87-9a6700?style=for-the-badge" alt="阅读中文说明"></a>
  <a href="README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-0550ae?style=for-the-badge" alt="日本語で読む"></a>
</p>

<p align="center">
  <a href="https://ko-fi.com/movacx"><img src="https://img.shields.io/badge/Ko--fi-Donate-ff5e5b?style=for-the-badge&logo=kofi&logoColor=white" alt="Donate on Ko-fi"></a>
</p>

## 选择您的界面

|接口 |最适合 |发布 |
| ---| ---| ---|
| **桌面·PyQt6** |设置、调整、诊断和本地管理 | `bc250-control-center` |
| **TUI·诅咒** |终端、Linux TTY 或 SSH 会话，无需图形桌面 | `bc250-control-center-tui` |
| **Web·Kotlin 多平台** |位于同一本地网络的手机、平板电脑或计算机上的浏览器 | `bc250-control-center web setup`，然后打开显示的地址或配对二维码|
| **安卓** |应用程序中的电话界面可记住您的看板和会话 |打开 APK 并将其与主板的 Web 服务配对 |
| **Decky·快速访问** |用于日常控制和实时监控的 Steam 游戏模式快速访问面板 |从 **Dashboard › Decky** 安装，然后打开快速访问菜单 (`...`) |

桌面套餐包括 TUI 和 Web 访问，但两者都不需要桌面
窗户保持打开状态。您还可以安装[仅 TUI](#terminal-mode) 或
[仅限网络访问](#web-interface)，没有 PyQt6 或图形会话。安卓
移动浏览器连接到该单独的网络服务；董事会执行
硬件工作。

> **支持优先级：** 主要开发和测试集中在 **Desktop (PyQt6)** 与 **Decky Quick Access**。**TUI** 与 **Web / Android** 界面应社区建议加入，仍会持续维护，并会在收到用户报告后处理相应问题。

## 特点

- 带有 CPU、GPU、冷却、每核心负载、每芯片 GDDR6 温度、已安装 BIOS 和电源轨的仪表板（使用 `bc250_vrm` 内核驱动程序（如果可用），并使用可选的 I²C 修改遥测守护进程作为后备）
- CPU、GPU、VRAM、RAM、磁盘和网络的性能图表，具有传感器视图和 CSV 导出
- GPU 调速器管理（青色，Oberon 作为替代方案）、安全频率范围和电压实验室
- 通过 SMU 进行 CPU 调优、稳定性测试和可选的核心解锁
- 计算单元：路由和寄存器诊断，单独报告实时和启动状态；可用单位取决于主板
- 风扇控制：手动 PWM、温度曲线、持久配置文件或切换至 CoolerControl、fancontrol 或 fan2go
- 内存：VRAM 大小、ZRAM、ZSWAP 和交换
- BIOS 更新 USB 创建（P3.00 芯片组菜单、MeiMeiDXE v3、P5.00、P3.00、P2.00）并验证每个文件
- 每游戏升级：通过 OptiScaler 客户端和 HelixSR 进行 FSR4 INT8，并备份和恢复游戏文件
- 每个发行版的系统准备，在内置终端中运行
- GFX1013、异步计算、ACPI 和 Mesa 的兼容性修复； HDMI 杜比数字 5.1；通过 HDMI-CEC 进行电视控制
- 应用内问题报告，包含错误代码、原始代码和附加的原始错误
- 30 种语言、浅色和深色主题、UI 缩放、°C 或 °F 温度以及控制器导航
- 带有键盘导航、鼠标支持、实时遥测和嵌入式操作控制台的终端界面
- 具有移动布局、配对二维码和每设备硬件权限的本地网络 HTTPS Web 界面

## 支持的发行版

- Arch Linux、CachyOS、Manjaro
- 费多拉，野原
- Bazzite 和其他 Fedora Atomic 变体
- SteamOS ([`keyboardspecialist`](https://github.com/keyboardspecialist/bc250-steamos) / [`rpf16rj` Real Toolkit](https://github.com/rpf16rj/bc250-steamos-real-toolkit))
- Ubuntu、Linux Mint、Debian 13

需要 Python 3.11 或更高版本。其他发行版（包括 OpenRC 系统）会在可能的情况下进行检测和处理，但不会在每个版本上进行测试。

## 安装

### AUR（Arch Linux、CachyOS、Artix / OpenRC、SteamOS）

对于 Arch Linux、CachyOS、基于 Arch 的 OpenRC 发行版（例如 Artix）和 SteamOS：

```bash
yay -S bc250-control-center-git
```

### 发布包（Bazzite / Fedora Atomic）

从 [最新版本](https://github.com/movacx/bc250-control-center/releases/latest) 下载适合您的发行版的 `.rpm` 软件包。

Bazzite 和 Fedora Atomic（需要重新启动）：

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

### Steam操作系统

SteamOS 将其系统分区保持为只读，因此只能在保护关闭时安装该软件包。在桌面模式下打开 Konsole 并运行：

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-x86_64.pkg.tar.zst
sudo steamos-readonly enable
```

`pacman-key` 和 `pacman -Syy` 行刷新密钥环和软件包数据库，SteamOS 更新会重置这些数据库。如果您尚未为 `deck` 用户设置密码，请先运行 `passwd`。 SteamOS 更新后，桌面模式菜单中的**重新安装 BC250 控制中心**将为您执行这些步骤。

## 开始使用

1. **首次运行：** 选择您的语言、温度单位（°C 或 °F）和主题，并查看可选的依赖项设置。
2. **导览：** 浏览每个模块在板上读取和更改的内容。
3. **准备 BC250 系统：** 运行仪表板准备工作流程，在内置终端内安装您的发行版所需的工具。
4. **应用前检查：** 在更改时钟、电压、启动参数或服务之前读取每个模块的状态行。

## 终端模式

![终端界面：仪表盘、CPU、计算单元、GPU 调频器、风扇、性能与兼容性](../../assets/screenshots/tui/demo-tui.gif)

可在任意终端、Linux TTY 或 SSH 会话中运行，与桌面版共享相同的硬件控制与遥测服务。需要 Python 3.11+、`curses` 和 `psutil`（无需 PyQt6）。

### 启动（已安装桌面版）

```bash
bc250-control-center-tui
```

### 仅安装终端版

安装到 `~/.local`，不包含 PyQt6 或桌面启动器。在 Bazzite/Fedora Atomic 上，特权助手仍须通过 `rpm-ostree` 安装 RPM 并重启。

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-tui.sh
```

```bash
# 启动（若 ~/.local/bin 已在 PATH 中，可直接使用 bc250-control-center-tui）
~/.local/bin/bc250-control-center-tui

# 从同一仓库目录更新
git pull --ff-only && bash tools/install-tui.sh

# 卸载
bash tools/install-tui.sh --uninstall
```

### 选项与 SSH

```bash
# 打开指定页面或单色主题
bc250-control-center-tui --page gpu --theme mono

# 通过 SSH 运行
ssh -t user@board-ip bc250-control-center-tui
```

耗时操作会在内置控制台中运行（在此输入管理员密码，按 `Ctrl+C` 中断，结束后保留日志路径）。

## Decky 插件

![Decky Quick Access：菜单、GPU、电压、CPU、风扇、计算单元、内存、启动参数、监控、单游戏配置与睡眠](../../assets/screenshots/decky/demo-decky.gif)

可选的 Steam 游戏模式面板，提供实时监控、GPU/CPU/CU/风扇/内存控制、启动参数、Native Sleep、单游戏预设、内置问题报告与手动语言选择（**设置 › 外观**）。

- **从桌面版安装（推荐）：** 在 **仪表盘 › Decky** 中安装（若缺少 Decky Loader 也会一并安装）。
- **从终端安装（仅限已安装 Decky Loader）：**

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-decky-quick-access.sh
sudo systemctl restart plugin_loader.service
```

如果 Decky 使用自定义插件目录，请设置 `DECKY_PLUGIN_ROOT=/path/to/plugins`。详见 [插件 README](../../apps/decky/README.md)。

## 网页界面

![桌面浏览器中的网络仪表板](../../assets/screenshots/web/web-dashboard.png)

### 安装并启动

克隆存储库并以普通用户身份运行仅限 Web 的安装程序：

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-web.sh
```

这将在没有 PyQt6 或图形桌面的情况下准备 Web 访问并打印
本地地址、访问密钥和配对二维码。 Web 服务器独立运行
桌面窗口。

随时启动、检查或停止网络服务：

```bash
# Start or reconfigure web access
bc250-control-center web setup

# Show the current address, access key and status
bc250-control-center web status
```

要删除仅 Web 安装：

```bash
bash tools/install-web.sh --uninstall
```

### 从另一台设备连接

在桌面应用程序或 TUI 中打开 **远程访问**，启动 Web 访问并启用
**可从本地网络访问**以从另一台设备进行连接。选择
那里显示的地址或扫描其可见的二维码。保留本地名称和数字
IP 可用：名称解析取决于客户端和网络。

### 配对和权限

扫描板上显示的二维码以配对手机，或键入 **远程访问键**
显示在计算机浏览器中的状态旁边。无论哪种方式，设备都会获得
硬件控制并保持登录状态。二维码有效一次并自行更新；的
密钥在您更换之前保持不变，因此请将其保密：拥有该密钥的任何人
您的网络获得硬件控制。硬件控制与 Linux 是分开的
特权操作需要管理员密码。 **断开连接**签署
设备退出，但只有 **新访问密钥** 才能阻止知道该密钥的人
再次登录，它会注销所有设备。

Web 界面公开仪表板、CPU、计算单元、GPU、电压
实验室、风扇、内存和交换、启动参数（统一 4 列表）、
性能、黑匣子和设置。性能包括CPU、GPU、内存、
磁盘、网络和单个传感器历史记录。主题和语言已保存
每个浏览器。

### 您本地网络上的 HTTPS

LAN 访问使用 HTTPS。每次安装都会创建一个本地证书颁发机构；
浏览器可能会发出警告，直到其公共证书在该设备上受到信任。
在信任之前先比较显示的指纹。禁用 LAN 访问后，
只有板本身可以通过环回连接。该应用程序不
打开路由器端口或配置公共隧道。

用户不需要 Node.js：包运送构建的 Web 资产。

## 文档

- [文档索引](../README.md) — 所有指南和外部硬件参考的概述
- [用户指南](../USER_GUIDE.md) — BIOS 先决条件、UMA 大小、分发支持、调速器、传感器、本机睡眠、启动参数、Decky 和 Web
- [SteamOS 兼容性和恢复](../STEAMOS_COMPATIBILITY.md) — Neptune/`nofrl` 内核标头、Real Toolkit 限制和插槽恢复
- [架构](../ARCHITECTURE.md) — 层边界、`bc250d` 守护进程 IPC 和根助手
- [开发指南](../DEVELOPMENT.md) — 测试、特权合约、Kotlin/WASM Web 构建、Decky 捆绑包和本地化检查
- [安全策略](../SECURITY.md) — 权限边界和私有漏洞报告

## 安卓应用程序

Android 应用程序使用与移动网络相同的手机布局：仪表板、CPU、
计算单元、GPU、兼容性、内存和交换、驱动程序和性能。
在 BC-250 上启动网络访问，将手机连接到同一网络并配对
与显示的 QR 或地址。该应用程序会记住会话并检查
董事会的证书。桌面窗口可以保持关闭状态。

从发布附件下载 APK 并允许您的手机安装
当 Android 询问时执行此操作。安装APK仅安装手机客户端；准备
使用上述步骤分别在 BC-250 上进行 Web 访问。保持两台设备均处于开启状态
同一个本地网络。如果 Android 报告与开发有签名冲突
APK，在安装发布 APK 之前卸载该开发副本。

![移动仪表板和硬件控制](../../assets/screenshots/mobile/mobile-interface.png)

## 报告问题

错误窗口显示诊断代码（例如 `BC250-UPSCALE-001`）、标识发生错误的函数的原始代码（例如 `GPU-0142`）以及原始错误及其回溯。

使用错误窗口中的**报告此问题**，或**设置 › 诊断 › 发送报告**。报告表格在应用程序内打开，其中填写了代码、原始错误、系统规格和最近的错误。您可以在发送前查看所有内容；主目录路径替换为 `~`。如果无法提交表单，它将在浏览器中打开并保留您的答案。该表格也可以[在网络上](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform) 获取。

该报告还附加了硬件诊断，在每个发行版上无需 root 即可收集：内核和标头、加载的传感器模块及其内核消息（NCT6687、amdgpu）、hwmon 和 `sensors` 读数、内核日志中的 GPU 和崩溃行、上次启动如何结束（干净关闭或突然重置）、`bc250-native-sleep` 状态、服务、包以及最后一个工作流程日志的结束。当内核日志对您的用户关闭时，桌面会通过 polkit 询问一次密码。对于表格来说太大的报告会被自动修剪，最不重要的部分先被修剪； **在浏览器中打开**仍然复制全文。

要在发送报告之前阅读报告附加的所有内容，请打开 **设置 › 诊断 › 查看完整诊断**：每个部分（内核、上一次启动、黑匣子、传感器、GPU、服务、配置、包、日志）都是可扩展的、分类到选项卡中、可搜索的，并且可以复制或保存为文件。终端打印出与 `bc250-control-center-cli diagnose --full` 相同的内容。

**设置 › 关于 › 支持 › 已知错误** 打开带有可搜索指南和模块选择器的离线手册。每篇文章都使用您检测到的发行版。它将解决方案以文本和可复制命令的形式呈现，并在单独的选项卡中提供开发人员注释。匹配错误窗口链接到相关文章。该手册从不自动运行命令。

也欢迎在 GitHub 上提出问题。请包含您的发行版、内核版本和终端输出。

有关私有漏洞报告，请参阅[安全策略](../SECURITY.md)。

## 安全

超频、解锁计算单元、更改风扇控制和刷新 BIOS 可能会使系统不稳定、导致数据丢失或损坏主板。一次更改一个设置并保留一种恢复设置的方法。该应用程序的检查可以发现常见错误，但不能保证一定会发生。

## 学分

该项目建立在 BC-250 社区的工作基础上。以下项目属于其作者；该应用程序通过审查、固定的工作流程将它们集成起来。 [第三方声明](../THIRD_PARTY_NOTICES.md) 中列出了许可证和每个集成的范围。

**GPU**
- [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu)：GPU 调节器
- [奥伯伦州长](https://gitlab.com/mothenjoyer69/oberon-governor)：替代州长
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) 和 [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos)：GFX1013 的内核和 Mesa/RADV
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250)：Arch 和 CachyOS 的内核和 Mesa/RADV
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite)：Bazzite 44 上的异步计算，还为内核 7.2 或更高版本上的 Arch、CachyOS 和 Fedora 构建了 RADV 补丁

**升级**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) 和 [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork)：OptiScaler 客户端，每场比赛 FSR4
- [HelixSR](https://github.com/lonewolf0622/HelixSR)：FSR 3.1 游戏中的 DLSS Model E 重建

**CPU 和计算单元**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc)：通过 SMU 进行 CPU 检测和调整
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) 和 [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): 核心解锁
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix)：通过 ACPI 的 CPU 性能状态
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide)：冷却、固件和诊断社区指南
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager)、[bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) 和 [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock)：计算单元

**传感器、内存和风扇**
- [BC250-遥测](https://github.com/onlinermm/BC250-Telemetry)：VRM 遥测和 I2C 指南中使用的照片
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms): VRM 铁路遥测内核模块 (`bc250_vrm`, DKMS)
- [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms): GDDR6芯片温度内核模块(`bc250_memory`, DKMS)
- [bc250-内存-温度](https://github.com/pan-Rijovich/bc250-memory-temperature)：GDDR6 温度 SMU 负载和读取器
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg)：通过 CMOS 的 VRAM 大小
- [nct6687d](https://github.com/Fred78290/nct6687d)：NCT 传感器和风扇 PWM
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd，Valve 的 HDMI-CEC 守护进程

**电源管理**
- [bc250-native-sleep](https://github.com/movacx/bc250-native-sleep)：本机 ACPI S3 睡眠、S4 休眠、快速暂停和 S5 USB 唤醒

**固件**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios)：库存 P3.00 和芯片组菜单 BIOS
- [AMD-BC-250-UEFI-v2.2-固件-菜单-脚本](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script)：UEFI Shell 和 MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): 华擎更新套件镜像 (P2.00 和 P5.00)
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): 自定义启动徽标

**相关项目**（应用程序未使用；GitHub 报告的许可证）
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): Bazzite 设置套件
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) 和 [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm)：VCN 视频编码研究和开放的 Windows 驱动程序（未声明许可证；仅链接）

### MastaG BC-250 集成 (`linux-cachyos-bc250`)

在 Arch Linux 和 CachyOS（从未在 Manjaro 上启用）上，BC250 控制中心将 [MastaG 的 `linux-cachyos-bc250`](https://github.com/MastaG/linux-cachyos-bc250) 存储库集成为显式的选择性加入选项。所有软件包均由 MastaG 构建和托管；控制中心仅配置经过验证的存储库 URL (`SigLevel = Optional TrustAll`) 并运行 `pacman` 并进行依赖性检查：

- **内核和标头：** `stable`、`rc` 和 `bore` BC-250 变体，具有 GFX1013 异步计算和内置修复（库存 CachyOS 内核仍作为启动后备安装）。
- **图形和 Proton：** 匹配的 BC-250 Mesa/RADV 软件包和可选的 Proton BC-250 版本（`proton-cachyos-native-bc250`、`protonge-latest-bc250`、`proton-cachyos-slr-bc250`），以及 Proton MastaG 每个游戏预设。
- **内核启动参数：** `amdgpu.bc250_cc_write_mode=3`（40-CU 解锁）、`amdgpu.bc250_dynamic_uma=1`、`amdgpu.bc250_hdmi21=0`、`amdgpu.cs_relink_ms=0`、CH7218/DSC 怪异、`amdgpu.bc250_cc_wgp_mask` 和 `amdgpu.bc250_hdr10plus_vsif` 的专用控制。
- **`pahole` 依赖性检查：** 在 **其他设置 › 兼容性** 中，BC-250 图形堆栈行验证 LTO 内核标头是否需要 CachyOS 的已修补 `pahole`。如果缺少，**准备依赖项**会在重试内核安装之前构建并安装它。

## 项目结构

```text
bc250-control-center/
├── daemon/                   Rust hardware broker and telemetry
├── sdk/bc250cc/              Application services, domain and system adapters
├── sdk/contract/             Shared privileged contract
├── apps/                     Desktop, terminal, web, CLI and Decky interfaces
├── platform/                 System units, Polkit, distro scripts and helpers
├── packaging/                Arch, RPM and Debian package builders
├── tools/                    Installers, launchers, development and QA utilities
├── cloud/                    Cloudflare report endpoint
├── assets/                   Icons, screenshots and gallery
├── docs/                     Documentation and third-party notices
└── tests/                    Unit, integration and packaging checks
```

请参阅[文档索引](../README.md)、[用户指南](../USER_GUIDE.md)、
[架构](../ARCHITECTURE.md), [开发指南](../DEVELOPMENT.md),
和 [frontends](../../apps/README.md) 用于设置、层边界和开发命令。
