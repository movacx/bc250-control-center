# BC250 Control Center

Set up, tune and monitor the AMD BC-250 on Linux from the desktop, a terminal or a web browser.

See [what changed in version 2.0.0](docs/releases/2.0.0.md).

It covers the GPU governor, CPU tuning, Compute Units, fans, memory, BIOS update media, upscaling and system preparation for the supported distributions. The interfaces share application services, hardware limits and privileged helpers. An optional Decky plugin brings the everyday controls to Steam's Game Mode.

<p align="center">
  <a href="https://movacx.github.io/bc250-control-center/gallery/#dashboard"><img src="assets/screenshots/demo.gif" alt="BC250 Control Center: desktop, mobile, TUI and Decky" width="100%"></a>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/English-238636?style=for-the-badge" alt="Read in English"></a>
  <a href="docs/readmes/README.es.md"><img src="https://img.shields.io/badge/Espa%C3%B1ol-1f6feb?style=for-the-badge" alt="Leer en español"></a>
  <a href="docs/readmes/README.pt-BR.md"><img src="https://img.shields.io/badge/Portugu%C3%AAs-8250df?style=for-the-badge" alt="Ler em português"></a>
  <a href="docs/readmes/README.ru.md"><img src="https://img.shields.io/badge/%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-bb2f7b?style=for-the-badge" alt="Читать на русском"></a>
  <a href="docs/readmes/README.uk.md"><img src="https://img.shields.io/badge/%D0%A3%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%B0-0969da?style=for-the-badge" alt="Читати українською"></a>
  <a href="docs/readmes/README.de.md"><img src="https://img.shields.io/badge/Deutsch-57606a?style=for-the-badge" alt="Auf Deutsch lesen"></a>
  <a href="docs/readmes/README.fr.md"><img src="https://img.shields.io/badge/Fran%C3%A7ais-c9510c?style=for-the-badge" alt="Lire en français"></a>
  <a href="docs/readmes/README.pl.md"><img src="https://img.shields.io/badge/Polski-0a7d6c?style=for-the-badge" alt="Czytaj po polsku"></a>
  <a href="docs/readmes/README.zh-CN.md"><img src="https://img.shields.io/badge/%E4%B8%AD%E6%96%87-9a6700?style=for-the-badge" alt="阅读中文说明"></a>
  <a href="docs/readmes/README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-0550ae?style=for-the-badge" alt="日本語で読む"></a>
</p>

<p align="center">
  <a href="https://ko-fi.com/movacx"><img src="https://img.shields.io/badge/Ko--fi-Donate-ff5e5b?style=for-the-badge&logo=kofi&logoColor=white" alt="Donate on Ko-fi"></a>
</p>

## Choose your interface

| Interface | Best suited for | Launch |
| --- | --- | --- |
| **Desktop · PyQt6** | Setup, tuning, diagnostics and local administration | `bc250-control-center` |
| **TUI · curses** | A terminal, Linux TTY or SSH session, with no graphical desktop required | `bc250-control-center-tui` |
| **Web · Kotlin Multiplatform** | A browser on your phone, tablet or computer on the same local network | `bc250-control-center web setup`, then open the displayed address or pairing QR |
| **Android** | The phone interface in an app that remembers your board and session | Open the APK and pair it with the board's web service |
| **Decky · Quick Access** | Steam Game Mode Quick Access panel for everyday controls and live monitoring | Install from **Dashboard › Decky**, then open the Quick Access menu (`...`) |

The desktop package includes TUI and web access, but neither needs the desktop
window to stay open. You can also install [only the TUI](#terminal-mode) or
[only web access](#web-interface), without PyQt6 or a graphical session. Android
and mobile browsers connect to that separate web service; the board does the
hardware work.

## Features

- Dashboard with CPU, GPU, cooling, per-core load, GDDR6 temperature per chip, installed BIOS and power rails (using the `bc250_vrm` kernel driver when available, with the optional I²C-modified telemetry daemon as a fallback)
- Performance charts for CPU, GPU, VRAM, RAM, disk and network, with a sensor view and CSV export
- GPU governor management (Cyan, with Oberon as an alternative), safe frequency ranges and a voltage laboratory
- CPU tuning through the SMU, stability test and optional core unlock
- Compute Units: routing and register diagnostics, with live and boot state reported separately; available units depend on the board
- Fan control: manual PWM, temperature curves, persistent profiles, or hand-off to CoolerControl, fancontrol or fan2go
- Memory: VRAM size, ZRAM, ZSWAP and swap
- BIOS update USB creation (P3.00 Chipset Menu, MeiMeiDXE v3, P5.00, P3.00, P2.00) with every file verified
- Per-game upscaling: FSR4 INT8 through OptiScaler Client and HelixSR, with backup and restore of game files
- System preparation per distribution, run in a built-in terminal
- Compatibility fixes for GFX1013, async compute, ACPI and Mesa; Dolby Digital 5.1 over HDMI; TV control over HDMI-CEC
- In-app problem reports with error codes, origin codes and the raw error attached
- 30 languages, light and dark themes, UI scaling, temperatures in °C or °F, and controller navigation
- Terminal interface with keyboard navigation, mouse support, live telemetry and an embedded operation console
- Local-network HTTPS web interface with mobile layouts, pairing QR and per-device hardware permissions

## Supported distributions

- Arch Linux, CachyOS, Manjaro
- Fedora, Nobara
- Bazzite and other Fedora Atomic variants
- SteamOS (beta)
- Ubuntu, Linux Mint, Debian 13

Python 3.11 or newer is required. Other distributions, including OpenRC systems, are detected and handled where possible but are not tested on every release.

## Installation

### AUR (Arch Linux, CachyOS, Artix / OpenRC, SteamOS)

For Arch Linux, CachyOS, Arch-based OpenRC distributions (such as Artix) and SteamOS:

```bash
yay -S bc250-control-center-git
```

### Release packages (Bazzite / Fedora Atomic)

Download the `.rpm` package for your distribution from the [latest release](https://github.com/movacx/bc250-control-center/releases/latest).

Bazzite and Fedora Atomic (a reboot is required):

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

### SteamOS

SteamOS keeps its system partition read-only, so the package can only be installed while that protection is off. Open Konsole in Desktop Mode and run:

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-x86_64.pkg.tar.zst
sudo steamos-readonly enable
```

The `pacman-key` and `pacman -Syy` lines refresh the keyring and the package databases, which a SteamOS update resets. If you have not set a password for the `deck` user yet, run `passwd` first. After a SteamOS update, **Reinstall BC250 Control Center** in the Desktop Mode menu does these steps for you.

## Getting started

1. **First run:** select your language, temperature unit (°C or °F) and theme, and review the optional dependency setup.
2. **Guided tour:** walk through what each module reads and changes on the board.
3. **Prepare BC250 system:** run the Dashboard preparation workflow to install the required tools for your distribution inside the built-in terminal.
4. **Check before applying:** read the status line of each module before changing clocks, voltages, boot arguments or services.

## Terminal mode

![Terminal interface: dashboard, CPU tuning, compute units, GPU governor, fan control, performance and compatibility](assets/screenshots/tui/demo-tui.gif)

The TUI runs in a terminal emulator, a Linux TTY or an SSH session. It shares
the desktop application's hardware controls and monitoring services. Python
3.11 or newer, `curses` and `psutil` are required; PyQt6 is not.

### With the desktop application installed

The regular package includes the TUI. Start it with:

```bash
bc250-control-center-tui
```

### Terminal-only installation

Clone the repository and run the installer as your normal user:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-tui.sh
```

The installer places the application in `~/.local` and checks its Python
dependencies. It requests administrator authorization to install missing
packages and protected hardware helpers. It does not install PyQt6 or a desktop
launcher. On Bazzite/Fedora Atomic, this script skips system helper installation;
the helpers must be installed through the RPM with `rpm-ostree`, followed by a reboot.

Start the interface:

```bash
~/.local/bin/bc250-control-center-tui
```

If `~/.local/bin` is already in your `PATH`, use `bc250-control-center-tui`.
To update a source installation, run `git pull --ff-only` in the same checkout
and rerun the installer. To remove it:

```bash
bash tools/install-tui.sh --uninstall
```

Operations display their output in the integrated console. Administrator
passwords are entered there when requested; `Ctrl+C` interrupts the running
command. The console retains the result and log location after completion.

To open a specific page or use monochrome output:

```bash
bc250-control-center-tui --page gpu --theme mono
```

For SSH, the board must have an SSH server enabled and reachable:

```bash
ssh -t user@board-ip bc250-control-center-tui
```

Replace `user` and `board-ip` with the board's Linux account and address.

## Decky plugin

![Decky Quick Access: menu, GPU, voltage, CPU, fans, compute units, memory, boot parameters, monitoring, per-game profiles and sleep](assets/screenshots/decky/demo-decky.gif)

BC250 Quick Access is an optional panel for the Quick Access menu in Steam's Game Mode. It provides live monitoring, GPU, Compute Unit, CPU, fan, memory, boot parameter (including `nvme.poll_queues=1`, Dynamic UMA opt-out and live SMT) and Native Sleep controls, per-game GPU/fan/community profiles, built-in error reports, and a manual language selector under **Settings › Appearance** (alongside automatic Steam language detection). Advanced configuration stays in the desktop application.

Install it from the **Decky** section of the Dashboard. Decky Loader is installed as well if it is missing; nothing else in the application installs Decky. See the [plugin README](apps/decky/README.md) for details.

## Web interface

![Web dashboard in a desktop browser](assets/screenshots/web/web-dashboard.png)

### Install and start

Clone the repository and run the web-only installer as your normal user:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-web.sh
```

This prepares web access without PyQt6 or a graphical desktop and prints the
local address, access key and pairing QR. The web server runs separately from
the desktop window.

Start, inspect or stop the web service at any time:

```bash
# Start or reconfigure web access
bc250-control-center web setup

# Show the current address, access key and status
bc250-control-center web status
```

To remove a web-only installation:

```bash
bash tools/install-web.sh --uninstall
```

### Connect from another device

Open **Remote access** in the desktop application or TUI, start web access and enable
**Reachable from the local network** to connect from another device. Choose the
address shown there or scan its visible QR. Keep both the local name and numeric
IP available: name resolution depends on the client and network.

### Pairing and permissions

Scan the QR shown on the board to pair a phone, or type the **Remote access key**
shown next to the status in a browser on a computer. Either way the device gets
hardware control and stays signed in. The QR works once and renews by itself; the
key stays the same until you replace it, so keep it private: anyone who has it on
your network gets hardware control. Hardware control is separate from the Linux
administrator password required by privileged operations. **Disconnect** signs a
device out, but only **New access key** stops someone who knows the key from
signing in again, and it signs out every device.

The web interface exposes Dashboard, CPU, Compute Units, GPU, Voltage
laboratory, Fans, Memory and swap, Boot parameters (unified 4-column table),
Performance, Black box and Settings. Performance includes CPU, GPU, memory,
disk, network and individual sensor histories. Themes and language are saved
per browser.

### HTTPS on your local network

LAN access uses HTTPS. Each installation creates a local certificate authority;
browsers may warn until its public certificate is trusted on that device.
Compare the displayed fingerprint before trusting it. With LAN access disabled,
only the board itself can connect through loopback. The application does not
open router ports or configure a public tunnel.

Users do not need Node.js: packages ship the built web assets.

## Documentation

- [Documentation index](docs/README.md) — overview of all guides and external hardware references
- [User guide](docs/USER_GUIDE.md) — BIOS prerequisites, UMA sizing, distribution support, governors, sensors, native sleep, boot parameters, Decky and Web
- [SteamOS compatibility and recovery](docs/STEAMOS_COMPATIBILITY.md) — Neptune/`nofrl` kernel headers, Real Toolkit limits and slot recovery
- [Known errors (Spanish)](docs/errors/README.md) — searchable error codes (`BC250-AREA-NNN`) and distro-specific fixes
- [Architecture](docs/ARCHITECTURE.md) — layer boundaries, `bc250d` daemon IPC and root helpers
- [Development guide](docs/DEVELOPMENT.md) — tests, privileged contract, Kotlin/WASM web builds, Decky bundle and localization checks
- [Security policy](docs/SECURITY.md) — privilege boundaries and private vulnerability reporting

## Android app

The Android app uses the same phone layout as mobile web: Dashboard, CPU,
compute units, GPU, compatibility, memory and swap, drivers and performance.
Start web access on the BC-250, connect the phone to the same network and pair
with the displayed QR or address. The app remembers the session and checks the
board's certificate. The desktop window can remain closed.

Download the APK from the release attachments and allow your phone to install
it when Android asks. Installing the APK only installs the phone client; prepare
web access on the BC-250 separately using the steps above. Keep both devices on
the same local network. If Android reports a signature conflict with a development
APK, uninstall that development copy before installing the release APK.

![Mobile dashboard and hardware controls](assets/screenshots/mobile/mobile-interface.png)

## Reporting problems

Error windows show a diagnostic code (for example `BC250-UPSCALE-001`), an origin code that identifies the function where the error occurred (for example `GPU-0142`), and the raw error with its traceback.

Use **Report this problem** in the error window, or **Settings › Diagnostics › Send a report**. The report form opens inside the application with the codes, the raw error, system specifications and recent errors filled in. You can review everything before sending; home directory paths are replaced with `~`. If the form cannot be submitted, it opens in the browser with your answers kept. The form is also available [on the web](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform).

The report also attaches a hardware diagnosis, collected without root on every distribution: kernel and headers, loaded sensor modules and their kernel messages (NCT6687, amdgpu), hwmon and `sensors` readings, GPU and crash lines from the kernel log, how the previous boot ended (clean shutdown or abrupt reset), `bc250-native-sleep` status, services, packages and the end of the last workflow log. When the kernel log is closed to your user, the desktop asks once for the password through polkit. Reports too large for the form are trimmed automatically, least important parts first; **Open in browser** still copies the full text.

To read everything a report attaches before sending it, open **Settings › Diagnostics › View full diagnosis**: every section (kernel, previous boot, black box, sensors, GPU, services, configuration, packages, logs) is expandable, sorted into tabs, searchable, and can be copied or saved as a file. The terminal prints the same with `bc250-control-center-cli diagnose --full`.

**Settings › About › Support › Known errors** opens an offline handbook with searchable guides and a module selector. Each article uses your detected distribution. It presents the solution as text and copyable commands, with developer notes in a separate tab. Matching error windows link to the relevant article. The handbook never runs commands automatically.

Issues on GitHub are welcome as well. Please include your distribution, kernel version and the terminal output.

See the [security policy](docs/SECURITY.md) for private vulnerability reports.

## Safety

Overclocking, unlocking Compute Units, changing fan control and flashing a BIOS can make the system unstable, cause data loss or damage the board. Change one setting at a time and keep a way to revert it. The application's checks catch common mistakes but are not a guarantee.

## Credits

This project builds on the work of the BC-250 community. The projects below belong to their authors; the application integrates them through reviewed, pinned workflows. Licenses and the scope of each integration are listed in the [third-party notices](docs/THIRD_PARTY_NOTICES.md).

**GPU**
- [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu): GPU governor
- [Oberon Governor](https://gitlab.com/mothenjoyer69/oberon-governor): alternative governor
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) and [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos): kernel and Mesa/RADV for GFX1013
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250): kernel and Mesa/RADV for Arch and CachyOS
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite): async compute on Bazzite 44, with RADV patches also built for Arch, CachyOS and Fedora on kernel 7.2 or newer

**Upscaling**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) and [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork): OptiScaler Client, FSR4 per game
- [HelixSR](https://github.com/lonewolf0622/HelixSR): DLSS Model E reconstruction in FSR 3.1 games

**CPU and Compute Units**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc): CPU detection and tuning through the SMU
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) and [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): core unlock
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): CPU performance states through ACPI
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide): community guide to cooling, firmware and diagnostics
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager), [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) and [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): Compute Units

**Sensors, memory and fans**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry): VRM telemetry and the photos used in the I2C guide
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms): VRM rail telemetry kernel module (`bc250_vrm`, DKMS)
- [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms): GDDR6 chip temperature kernel module (`bc250_memory`, DKMS)
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature): GDDR6 temperature SMU payload and reader
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg): VRAM size through CMOS
- [nct6687d](https://github.com/Fred78290/nct6687d): NCT sensors and fan PWM
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd, Valve's HDMI-CEC daemon

**Power management**
- [bc250-native-sleep](https://github.com/movacx/bc250-native-sleep): native ACPI S3 sleep, S4 hibernation, Quick Pause and S5 USB wake

**Firmware**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios): stock P3.00 and Chipset Menu BIOS
- [AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script): UEFI Shell and MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): mirror of ASRock's update kit (P2.00 and P5.00)
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): custom boot logo

**Related projects** (not used by the application; licenses as reported by GitHub)
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): Bazzite setup suite
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) and [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm): VCN video encoding research and an open Windows driver (no license declared; linked only)

### MastaG BC-250 integration (`linux-cachyos-bc250`)

On Arch Linux and CachyOS (never enabled on Manjaro), BC250 Control Center integrates [MastaG's `linux-cachyos-bc250`](https://github.com/MastaG/linux-cachyos-bc250) repository as an explicit, opt-in option. All packages are built and hosted by MastaG; Control Center only configures the verified repository URL (`SigLevel = Optional TrustAll`) and runs `pacman` with dependency checks:

- **Kernels & headers:** `stable`, `rc`, and `bore` BC-250 variants with GFX1013 async compute and built-in fixes (the stock CachyOS kernel remains installed as a boot fallback).
- **Graphics & Proton:** matched BC-250 Mesa/RADV packages and optional Proton BC-250 builds (`proton-cachyos-native-bc250`, `protonge-latest-bc250`, `proton-cachyos-slr-bc250`), plus Proton MastaG per-game presets.
- **Kernel boot parameters:** dedicated controls for `amdgpu.bc250_cc_write_mode=3` (40-CU unlock), `amdgpu.bc250_dynamic_uma=1`, `amdgpu.bc250_hdmi21=0`, `amdgpu.cs_relink_ms=0`, CH7218/DSC quirks, `amdgpu.bc250_cc_wgp_mask`, and `amdgpu.bc250_hdr10plus_vsif`.
- **`pahole` dependency check:** in **Additional settings › Compatibility**, the BC-250 graphics-stack row verifies whether the LTO kernel headers need CachyOS's patched `pahole`. If missing, **Prepare dependencies** builds and installs it before retrying kernel installation.

## Project structure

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

See the [documentation index](docs/README.md), [user guide](docs/USER_GUIDE.md),
[architecture](docs/ARCHITECTURE.md), [development guide](docs/DEVELOPMENT.md),
and [frontends](apps/README.md) for setup, layer boundaries, and development commands.
