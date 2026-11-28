# BC250 Control Center

从桌面、终端或网络浏览器在 Linux 上设置、调整和监控 AMD BC-250。

它涵盖了受支持发行版的 GPU 调控器、CPU 调整、计算单元、风扇、内存、BIOS 更新介质、升级和系统准备。这些接口共享应用程序服务、硬件限制和特权助手。可选的 Decky 插件将日常控制带入 Steam 的游戏模式。

<p align="center">
  <a href="https://movacx.github.io/bc250-control-center/gallery/#dashboard"><img src="../../assets/screenshots/demo.gif" alt="BC250 Control Center: 桌面、手机、TUI 和 Decky" width="100%"></a>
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

更多屏幕截图位于[图库](https://movacx.github.io/bc250-control-center/gallery/)。

## 选择您的界面

| 界面 | 适用场景 | 启动方式 |
| --- | --- | --- |
| **桌面 · PyQt6** | 设置、调校、诊断和本地管理 | `bc250-control-center` |
| **TUI · curses** | 终端、Linux TTY 或 SSH，无需图形桌面 | `bc250-control-center-tui` |
| **网页 · Kotlin Multiplatform** | 同一局域网内的手机、平板或电脑浏览器 | 运行 `bc250-control-center web setup`，然后打开显示的地址或配对二维码 |
| **Android** | 可记住主板和会话的手机应用 | 打开 APK 安装的应用，与主板的网页服务配对 |

桌面软件包包含 TUI 和网页访问功能，但使用它们不需要保持桌面窗口打开。也可以[仅安装 TUI](#terminal-mode) 或[仅安装网页访问功能](#web-interface)，无需 PyQt6 或图形会话。Android 和手机浏览器连接到独立的网页服务；硬件操作由主板执行。

## 功能

- 仪表板显示 CPU、GPU、散热、各核心负载、各芯片 GDDR6 温度、已安装的 BIOS 和供电轨（通过 bc250_vrm 或可选的 I2C 硬件改装读取）
- CPU、GPU、VRAM、RAM、磁盘和网络的性能图表，附带传感器视图和 CSV 导出
- GPU 调速器管理（Cyan，备选 Oberon）、安全的频率范围和电压实验室
- 通过 SMU 调校 CPU、稳定性测试以及可选的核心解锁
- 计算单元：路由和寄存器诊断，分别报告实时和启动状态；可用单位取决于主板
- 风扇控制：手动 PWM、温度曲线、持久化配置，或交由 CoolerControl、fancontrol 或 fan2go 接管
- 内存：VRAM 大小、ZRAM、ZSWAP 和交换分区
- 制作 BIOS 更新 U 盘（P3.00 Chipset Menu、MeiMeiDXE v3、P5.00、P3.00、P2.00），每个文件都经过校验
- 按游戏升频：通过 OptiScaler Client 使用 FSR4 INT8，以及 HelixSR，并支持备份和还原游戏文件
- 按发行版进行系统准备，在内置终端中运行
- 针对 GFX1013、async compute、ACPI 和 Mesa 的兼容性修复；通过 HDMI 输出 Dolby Digital 5.1；通过 HDMI-CEC 控制电视
- 应用内问题报告，附带错误代码、来源代码以及原始错误信息
- 30 种语言，浅色和深色主题，界面缩放，温度可用 °C 或 °F 显示，以及手柄导航
- 带有键盘导航、鼠标支持、实时遥测和嵌入式操作控制台的终端界面
- 具有移动布局、配对 QR 和每设备硬件权限的本地网络 HTTPS Web 界面

## 支持的发行版

- Arch Linux、CachyOS、Manjaro
- Fedora、Nobara
- Bazzite 及其他 Fedora Atomic 变体
- SteamOS（测试版）
- Ubuntu、Linux Mint、Debian 13

需要 Python 3.11 或更高版本。其他发行版（包括使用 OpenRC 的系统）会尽量被识别和支持，但并非每个版本都经过测试。

## 安装

### AUR

适用于 Arch Linux、CachyOS 和 SteamOS：

```bash
yay -S bc250-control-center-git
```

### 发布包

从[最新版本](https://github.com/movacx/bc250-control-center/releases/latest)下载适合你发行版的包。

Arch Linux、CachyOS、Manjaro：

```bash
sudo pacman -U ./bc250-control-center-*-any.pkg.tar.zst
```

Fedora、Nobara：

```bash
sudo dnf install ./bc250-control-center-*.rpm
```

Bazzite 和 Fedora Atomic（需要重启）：

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

Ubuntu、Linux Mint、Debian：

```bash
sudo apt install ./bc250-control-center_*.deb
```

请使用 `apt install` 而不是 `dpkg -i`，以便自动安装依赖。如果 `dpkg -i` 留下了未完成的安装，请运行 `sudo apt --fix-broken install`。

### SteamOS

SteamOS 将系统分区保持为只读，因此只有在关闭该保护后才能安装此包。在桌面模式中打开 Konsole，然后运行：

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-any.pkg.tar.zst
sudo steamos-readonly enable
```

`pacman-key` 和 `pacman -Syy` 两行会刷新密钥环和软件包数据库，这些内容会在 SteamOS 更新时被重置。如果你还没有为 `deck` 用户设置密码，请先运行 `passwd`。SteamOS 更新后，桌面模式菜单中的 **Reinstall BC250 Control Center** 会替你完成这些步骤。

## 更新

应用会检查新版本、显示更新日志、验证软件包校验和，并通过系统的包管理器安装更新。

**SteamOS：** SteamOS 系统更新会删除安装到系统中的软件包，包括本应用。系统更新后，请在桌面模式菜单中运行 **Reinstall BC250 Control Center**，然后再次运行 Prepare BC250 system。SteamOS 会要求输入 `deck` 用户的密码；如果还没有设置，请用 `passwd` 设置。

**从 1.19 升级：** 1.19 的更新程序无法安装软件包。请手动安装一次当前版本；之后的版本会自动更新。

```bash
# Bazzite / Fedora Atomic: replace a layered 1.19 package
sudo rpm-ostree uninstall bc250-control-center --install ./bc250-control-center-*.noarch.rpm
systemctl reboot

# A copy installed with install-local.sh: remove it, then install the package
bash scripts/uninstall-local.sh
```

## 快速开始

1. 启动 BC250 Control Center。首次运行的界面会设置语言、温度单位（°C 或 °F）和外观，并提供安装所需组件的选项。
2. 可选：完成引导教程，了解每个模块会对主板做出哪些更改。
3. 在仪表盘中运行 **Prepare BC250 system**。它会显示你的发行版将安装哪些内容，并在内置终端中执行。
4. 应用更改前请阅读模块的状态行，它会说明哪些已就绪、哪些缺失。

### Arch 和 CachyOS 上的 MastaG 内核依赖

在**附加设置 › 兼容性**中，BC-250 图形栈条目会检查内核头文件是否需要 CachyOS 修改过的 `pahole`。如果缺失，**准备依赖项**会提供编译并安装已审查的 CachyOS 软件包的选项。确认窗口会说明系统软件包更新和源码编译的内容。完成后，请重试**更新 / 修复内核**或所选的内核安装操作。

内核流程会在安装前解析依赖项，并确认包含所有请求的软件包。必须先解决缺失的依赖，才能继续安装内核及其头文件。

<a id="terminal-mode"></a>

## 终端模式

![重新设计的终端仪表板](../../assets/screenshots/tui-dashboard.png)

TUI 在终端仿真器、Linux TTY 或 SSH 会话中运行。它共享桌面应用程序的硬件控制和监控服务。 Python 3.11 或更高版本，需要 `curses` 和 `psutil`； PyQt6 不是。

### 安装桌面应用程序后

常规套餐包含 TUI。开始：

```bash
bc250-control-center-tui
```

### 仅终端安装

克隆存储库并以普通用户身份运行安装程序：

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash scripts/install-tui.sh
```

安装程序将应用程序放置在 `~/.local` 中并检查其 Python 依赖项。它请求管理员授权安装缺失的软件包和受保护的硬件助手。它不安装 PyQt6 或桌面启动器。在 Bazzite/Fedora Atomic 上，此脚本会跳过系统帮助程序安装；必须通过 RPM 使用 `rpm-ostree` 安装帮助程序，然后重新启动。

启动界面：

```bash
~/.local/bin/bc250-control-center-tui
```

如果 `~/.local/bin` 已在 `PATH` 中，请使用 `bc250-control-center-tui`。更新从源码安装的版本时，请在同一仓库运行 `git pull --ff-only`，然后重新运行安装脚本。卸载命令：

```bash
bash scripts/install-tui.sh --uninstall
```

操作在集成控制台中显示其输出。根据要求输入管理员密码； `Ctrl+C` 中断正在运行的命令。控制台在完成后保留结果和日志位置。

要打开特定页面或使用单色输出：

```bash
bc250-control-center-tui --page gpu --theme mono
```

对于 SSH，主板必须启用并可访问 SSH 服务器：

```bash
ssh -t user@board-ip bc250-control-center-tui
```

将 `user` 和 `board-ip` 替换为董事会的 Linux 帐户和地址。

<a id="web-interface"></a>

## 网页界面

![电脑浏览器中的网页仪表板](../../assets/screenshots/web-dashboard.png)

### 安装与启动

如果只通过浏览器使用主板，请在仓库目录中运行以下命令安装：

```bash
bash scripts/install-web.sh
```

此操作无需图形桌面应用，即可准备网页访问，并显示本地地址、密钥和配对二维码。服务器独立于桌面窗口运行。使用 `bc250-control-center web setup` 启动服务，使用 `bc250-control-center web status` 再次查看连接信息。

### 从其他设备连接

在桌面应用程序或 TUI 中打开**远程访问**，启动网络访问并启用**可从本地网络访问**以从其他设备进行连接。选择那里显示的地址或扫描其可见的二维码。保持本地名称和数字 IP 可用：名称解析取决于客户端和网络。

### 配对与权限

扫描主板显示的二维码来配对手机，或在电脑浏览器中输入状态旁显示的**远程访问密钥**。两种方式都会授予设备硬件控制权并保持登录。二维码只能使用一次，并会自动更新；密钥一直有效，直到你将其替换。请妥善保密：局域网内知道密钥的人可以控制硬件。此权限与受保护操作所需的 Linux 管理员密码相互独立。**断开连接**会注销某个设备，但只有**新访问密钥**才能阻止使用旧密钥重新登录，并注销所有设备。

网络提供仪表板、CPU、计算单元、GPU、电压实验室、风扇、性能、黑匣子和设置。性能包括CPU、GPU、内存、磁盘、网络和单个传感器历史记录。主题和语言按浏览器保存。

### 局域网中的 HTTPS

LAN 访问使用 HTTPS。每次安装都会创建一个本地证书颁发机构；浏览器可能会发出警告，直到其公共证书在该设备上受到信任。在信任之前先比较显示的指纹。禁用 LAN 访问后，只有板本身可以通过环回进行连接。该应用程序不会打开路由器端口或配置公共隧道。

用户不需要 Node.js：包传送构建的 Web 资产。

## Android 应用

Android 应用与手机网页采用相同的布局：仪表板、CPU、计算单元、GPU、兼容性、内存与交换空间、驱动程序和性能。在 BC-250 上启动网页访问，将手机连接到同一网络，然后使用显示的二维码或地址配对。应用会记住会话并检查主板的证书。桌面窗口可以保持关闭。

从发布版本的附件中下载 APK，并在 Android 提示时允许安装。APK 只安装手机端；请按照上面的步骤，在 BC-250 上单独准备网页访问。两台设备应处于同一局域网。如果 Android 提示与开发版 APK 存在签名冲突，请先卸载该开发版，再安装正式发布的 APK。

![手机仪表板与硬件控制](../../assets/screenshots/mobile-interface.png)

## Decky 插件

![Decky Quick Access：GPU、电压、CPU 和计算单元](../../assets/screenshots/decky-quick-access.png)

BC250 Quick Access 是 Steam 游戏模式快速访问菜单中的可选面板。它提供 GPU、计算单元、CPU、风扇和 VRAM 控制，按游戏设置的 GPU 和风扇配置文件，以及实时的 async compute 读数。高级配置仍保留在桌面应用中。

请从仪表盘的 **Decky** 部分安装。如果缺少 Decky Loader，它也会一并安装；应用中没有其他部分会安装 Decky。详情请参阅[插件 README](../../integrations/decky/bc250-quick-access/README.md)。

## 报告问题

错误窗口会显示诊断代码（例如 `BC250-UPSCALE-001`）、标明出错函数的来源代码（例如 `GPU-0142`），以及带有回溯信息的原始错误。

在错误窗口中使用 **报告此问题**，或在 **设置 › 诊断 › 发送报告** 中操作。报告表单会在应用内打开，并已填好代码、原始错误、系统规格和最近的错误。发送前你可以检查全部内容；主目录路径会被替换为 `~`。如果无法提交表单，它会在浏览器中打开，并保留你已填写的答案。该表单也可[在网页上](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform)使用。

报告还会附带一份硬件诊断，无需 root 即可在所有发行版上收集：内核和头文件、已加载的传感器模块及其内核消息（NCT6687、amdgpu）、hwmon 和 `sensors` 读数、内核日志中的 GPU 和崩溃行、上一次启动的结束方式（正常关机或突然重置）、服务、软件包，以及上一个工作流日志的结尾。当你的用户无法读取内核日志时，桌面会通过 polkit 询问一次密码。过大而无法放入表单的报告会自动裁剪，先删除最次要的部分；**在浏览器中打开** 仍会复制完整文本。

要在发送前阅读报告附加的所有内容，请打开**设置 › 诊断 › 查看完整诊断**：每个部分（内核、上次启动、黑匣子、传感器、GPU、服务、配置、软件包、日志）均可展开、分类到选项卡中、可搜索，并且可以复制或另存为文件。终端使用 `bc250-control-center-cli diagnose --full` 打印相同的内容。

**设置 › 关于 › 支持 › 已知错误**会打开离线手册，提供可搜索的指南和模块选择器。每篇文章都会根据检测到的发行版显示内容。解决方案包含文字说明和可复制的命令，开发者说明位于单独的标签页。相应的错误窗口会链接到相关文章。手册绝不会自动执行命令。

也欢迎在 GitHub 上提交 issue。请附上你的发行版、内核版本和终端输出。

## 安全

超频、解锁计算单元、更改风扇控制或刷写 BIOS，都可能导致系统不稳定、数据丢失或损坏主板。每次只更改一项设置，并保留撤销的方法。应用的检查可以发现常见错误，但并不能保证万无一失。

## 致谢

本项目建立在 BC-250 社区的工作之上。下列项目归其作者所有；应用通过经过审查并固定版本的流程与它们集成。每个集成的许可证和范围列在[第三方声明](../THIRD_PARTY_NOTICES.md)中。

**GPU**
- [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu)：GPU 调速器
- [Oberon Governor](https://gitlab.com/mothenjoyer69/oberon-governor)：备选调速器
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) 和 [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos)：适用于 GFX1013 的内核和 Mesa/RADV
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250)：适用于 Arch 和 CachyOS 的内核和 Mesa/RADV
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite)：Bazzite 44 上的 async compute，其 RADV 补丁也为 Arch、CachyOS 以及内核 7.2 或更高版本的 Fedora 构建

**升频**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) 和 [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork)：OptiScaler Client，按游戏使用 FSR4
- [HelixSR](https://github.com/lonewolf0622/HelixSR)：在支持 FSR 3.1 的游戏中使用 DLSS Model E 重建

**CPU 与计算单元**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc)：通过 SMU 进行 CPU 检测与调校
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) 和 [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock)：核心解锁
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix)：通过 ACPI 实现 CPU 性能状态
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide): 社区提供的散热、固件和诊断指南
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager)、[bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) 和 [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock)：计算单元

**传感器、内存与风扇**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry)：VRM 遥测以及 I2C 指南中使用的照片
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature)：GDDR6 温度
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg)：通过 CMOS 设置 VRAM 大小
- [nct6687d](https://github.com/Fred78290/nct6687d)：NCT 传感器和风扇 PWM
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec)：cecd，Valve 的 HDMI-CEC 守护进程

**固件**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios)：原版 P3.00 BIOS 和 Chipset Menu
- [AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script)：UEFI Shell 和 MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250)：ASRock 更新工具包的镜像（P2.00 和 P5.00）
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo)：自定义启动徽标

**相关项目**（应用未使用；许可证以 GitHub 显示为准）
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms) 和 [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms)（GPL-2.0）：以内核模块形式提供的 VRM 和内存温度
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite)（GPL-3.0）：Bazzite 配置套件
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) 和 [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm)：VCN 视频编码研究和一个开源 Windows 驱动（未声明许可证；仅作链接）

## 项目结构

```text
bc250-control-center/
├── src/bc250cc/              核心部分，无图形界面
│   ├── domain/               每个模块的规则和限制（GPU、CPU、CU、风扇、固件…）
│   ├── application/          组合这些规则的用例
│   ├── infrastructure/       系统访问：传感器、服务、软件包、GitHub
│   ├── platform/             不同发行版和启动系统之间的差异
│   └── shared/               所有进程共享的版本、路径和契约
├── frontends/
│   ├── desktop/              Qt 桌面应用
│   │   ├── pages/            每个模块一个文件（仪表盘、GPU、CPU、风扇、固件…）
│   │   ├── components/       可复用的界面组件
│   │   ├── onboarding/       欢迎界面和引导教程
│   │   ├── console/          内置终端
│   │   ├── theme/            主题、样式、颜色和图标
│   │   └── i18n/             30 种语言的翻译
│   ├── tui/                  终端界面：curses屏幕、页面和操作控制台
│   ├── web/                  HTTPS 后端、经过验证的操作人员和浏览器界面
│   │   ├── app/              适用于浏览器和 Android 的 Kotlin Multiplatform 客户端
│   │   └── dist/             由 Python 提供服务并以包形式提供的编译资源
│   └── cli.py                命令行模式
├── integrations/
│   ├── decky/                用于游戏模式的 Decky Quick Access 插件
│   └── report-endpoint/      用于用户提交报告的 Cloudflare 端点
├── privileged/               以 root 运行的部分，隔离且经过审查
│   ├── helpers/              每个特权任务对应一个辅助程序
│   ├── lib/                  这些辅助程序共享的代码
│   └── policies/             Polkit 权限
├── packaging/                .pkg.tar.zst、.rpm 和 .deb 包，以及 AUR 的 PKGBUILD
├── scripts/
│   ├── entrypoints/          桌面、CLI、守护程序和 TUI 启动器
│   ├── development/          Web 构建和开发实用程序
│   ├── system/               分发和系统准备工作流程
│   └── qa/                   包装、集成和分发检查
├── assets/                   图标、截图和网页图库
├── docs/                     文档、第三方声明以及本 README 的翻译
└── tests/                    单位、服务、桌面、TUI、Web 和包装检查
```

有关层边界，请参阅 [Architecture](../ARQUITECTURA_MVC.md)，有关接口入口点和开发命令，请参阅 [Frontends](../../frontends/README.md)。
