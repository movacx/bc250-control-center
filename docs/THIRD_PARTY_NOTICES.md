# Third-party notices

BC250 Control Center is released under the [MIT License](../LICENSE). It builds on software, research, and documentation published by other authors. This document lists every third-party component the application distributes, downloads, builds, installs, or references, along with its license and integration scope.

BC250 Control Center does not claim ownership of any project listed here, and a link does not imply endorsement. The list matches the **Official repositories** panel in the application. Last updated on **29 December 2026**.

AMD, Radeon, NVIDIA, DLSS, Steam, SteamOS, and other names mentioned here are trademarks of their respective owners. BC250 Control Center is not affiliated with any of them.

## Contents

1. [Distributed with BC250 Control Center](#1-distributed-with-bc250-control-center)
2. [Downloaded or built on the user's computer](#2-downloaded-or-built-on-the-users-computer)
3. [External installs](#3-external-installs)
4. [References](#4-references)
5. [License notes](#5-license-notes)

### Integration levels

- **Distributed**: included in the BC250 Control Center source tree and packages, with its license notice.
- **Downloaded at runtime**: fetched from its upstream source only after the user starts the workflow, pinned to a reviewed version and verified by SHA-256 where upstream publishes a fixed artifact. Not redistributed.
- **External install**: an upstream package, repository, kernel, or module that the user opts into. It stays outside the BC250 Control Center package and is managed by its own project.
- **Reference**: listed for provenance, compatibility research, or read-only detection. Never downloaded, built, or executed by the application.

## 1. Distributed with BC250 Control Center

The native `bc250d` and `bc250ctl` daemon components are licensed under **GPL-2.0-only**. Source and license live in `daemon/`; binary packages include the license as `bc250d-LICENSE`.

| Component | Version / Pin | License | Location in this repository |
| --- | --- | --- | --- |
| [BC250 Core Unlock Boot Service](core-unlock/README.md) ([upstream](https://github.com/movacx/core_unlock_bc250_boot_service)) | Bundled (`bc250-core-unlock` 0.3.0) | MIT | `platform/provisioners/core-unlock/` (docs and license in [`docs/core-unlock/`](core-unlock/README.md)) |
| [BC-250 dynamic UMA scanout patch](https://github.com/alexcid123/bc250-512mb-dynamic-vram-patch) | Commit `c742d260f0f916ed3be31879f93371f78a52c13a` | GPL-2.0-only kernel patch; MIT build/DKMS scripts | `platform/kernel-patches/dynamic-uma/` |
| [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc) | Commit `17294cb` + 2 audited local patches | MIT | `platform/provisioners/cpu-oc/bc250_smu_oc_vendor.zip` (`LICENSE`, `UPSTREAM_COMMIT`, `BC250CC_PATCHES`) |
| [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix) | Release `v1.1.1` early CPIO (SHA-256 checked) | MIT | `platform/provisioners/system/acpi_payload.py` |
| [bc250-steamos-real-toolkit](https://github.com/rpf16rj/bc250-steamos-real-toolkit) | Bundled runtime archive | See upstream repository | `platform/provisioners/steamos/bc250_steamos_toolkit_runtime.zip` |
| [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry) photos | Four photos from `hardware.md` (resized, EXIF stripped) | MIT | `assets/telemetry-i2c/` (`LICENSE`) |
| [@decky/api](https://github.com/SteamDeckHomebrew/loader-api) | `1.1.3` | LGPL-2.1 | Bundled in `apps/decky/dist/index.js` |
| [react-icons](https://github.com/react-icons/react-icons) | `5.7.0` | MIT; Font Awesome Free (CC BY 4.0), Lucide (ISC) | Bundled in `apps/decky/dist/index.js` |
| [Nayuki QR Code generator](https://github.com/nayuki/QR-Code-generator) | Commit `bcfe1b018cec5f1f91b5705eca5bb4cdd34e9f8d` | MIT | `sdk/bc250cc/_vendor/qrcodegen.py` (original license retained; used locally for Remote access pairing QR) |

**bc250_smu_oc local patches.** The mailbox polls at 1 ms intervals for up to 5 seconds and reports a timeout if the firmware has not answered, following the [keyboardspecialist mailbox timeout patch](https://github.com/keyboardspecialist/bc250-steamos/blob/0d567d3264faae02006b7324caf4b76fbc2b15c6/smu-oc-patches/0004-time-based-mailbox-timeout.patch) (Unlicense). The frequency patch lowers the minimum to 3100 MHz and starts detection at the requested target when going below stock. Upstream provides the PCI configuration lock across the full `0xB8`/`0xBC` transaction, and the root helper verifies both the payload SHA-256 and upstream commit.

**Reimplemented, not copied.** CMOS offsets used for VRAM sizing come from the layout documented by [bc250_memcfg](https://github.com/fanoush/bc250_memcfg) (MIT) and are reimplemented in Python; memory timing straps are read back unmodified and never exposed. SteamOS ACPI/boot-option routes, HDMI AC-3 profile selection, and HDMI-CEC automations (wake TV at session start, standby on power-off) follow or are ported from [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos) (Unlicense).

## 2. Downloaded or built on the user's computer

None of these components is redistributed with BC250 Control Center. Each is fetched from its upstream source only when the user launches the corresponding workflow.

### GPU

On Arch derivatives, the optional [CachyOS pahole recipe](https://github.com/CachyOS/CachyOS-PKGBUILDS/tree/7b95b9cda0408763223cda54ebb18ba963724a42/pahole) provides the build tool for kernel headers that require its patches.

| Project | Version / Pin | License | Notes |
| --- | --- | --- | --- |
| [cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu) | `v0.4.15` (commit `34cea69`, SHA-256 checked) | MIT | Default GPU governor. Official release binary on glibc ≥ 2.39; built unmodified from source on older glibc. Includes official udev rule when the unit binds to the GPU device. |
| [Oberon Governor](https://gitlab.com/mothenjoyer69/oberon-governor) | Commit `7e13da6` with [yaml-cpp](https://github.com/jbeder/yaml-cpp) `f732014` | MIT | Alternative GPU governor, installed only when selected. |
| [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos) | `v0.41.6` (`0969dd8`, Proton workflow follows `master`) | Unlicense | SteamOS AMDGPU/RADV compatibility and BC-250 GE-Proton setup (from MastaG, SHA-256 verified). No Proton payload is bundled. |
| [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite) | `v0.3.1` (Bazzite); commit `56bf06b` patches | MIT | Separate GFX1013 async-compute RADV installed alongside system Mesa. Enforces Bazzite/BC-250/OGC checks; builds its two patches against Mesa 26.2.3 on Arch, CachyOS, and Fedora (kernel ≥ 7.2). |

### Upscaling

| Project | Version / Pin | License | Notes |
| --- | --- | --- | --- |
| [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork) | `opticlient-v1.0.7-bc250.6` (SHA-256 + `SHA256SUMS`) | GPL-3.0-or-later (OptiScaler Client); MIT (BC250 additions) | Per-game FSR4 INT8 through OptiScaler Client, installed in the user's data folder. Downloads OptiScaler, OptiPatcher, NVIDIA DLSS DLL, and license from pinned URLs on first setup. |
| [HelixSR](https://github.com/lonewolf0622/HelixSR) | `v3.4.1` default (`7dfc90f`, SHA-256 checked), other releases selectable | Freeware License (DLL & scripts ≥ 1.9); Apache-2.0 (scripts ≤ 1.8.1) | Per-game DLSS Model E reconstruction behind FSR 3.1. Networks are derived locally from NVIDIA's DLSS DLL after user confirmation and never leave the machine. HelixSR Scaler (GPL-3.0) installs without overwriting existing OptiScaler files; original DLLs and `OptiScaler.ini` are backed up and restored byte for byte. |
| [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) | Reviewed `v3` revision | No license in reviewed commit (MIT added later in `fd4e9dc`) | Superseded by OptiScaler Client; only the uninstaller remains offered. |

### CPU and Compute Units

| Project | Version / Pin | License | Notes |
| --- | --- | --- | --- |
| [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) | Reviewed script, SHA-256 checked | MIT | Experimental temporary CPU core unlock run through an explicit workflow. Persistent boot-time unlock uses the bundled [BC250 Core Unlock Boot Service](core-unlock/README.md) in section 1. |
| [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager) | Upstream | No license grant recorded | Compute Unit topology workflow for standard distributions. |
| [bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS) | Upstream | No license grant recorded | Compute Unit topology workflow for SteamOS. |

### Sensors and telemetry

| Project | Version / Pin | License | Notes |
| --- | --- | --- | --- |
| [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry) | `v0.4.4-beta` (`36580709e4102c775e985d0b01e57b8efc1b40ed`) | MIT | CPU/GPU VRM daemon (`apu-telemetry.service`, reads `/run/apu_telemetry.json`). Built natively on mutable distros or in a pinned `gcc:14-bookworm` Podman container on SteamOS/Bazzite. Only the daemon is installed; upstream installs are never overwritten. |
| [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature) | Commit `4a2221d` | MIT | GDDR6 per-chip temperatures via SMU/UMC. Installed only after an inspection window and explicit confirmation. Skipped if BC250-Telemetry's own collector is installed. |
| [nct6687d](https://github.com/Fred78290/nct6687d) | Commit `3e4861052c5d7931e66b6cb6a6484e733ff8a419` | GPL-2.0 | NCT sensor and PWM kernel module, built and loaded via an explicit workflow. |
| [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms) | Commit `67aea0d9416eec93ec058af3ff519e81af283950` | GPL-2.0-or-later | DKMS module reading VRM telemetry over the NCT6687 SMBus master without the physical I2C wire mod. Autoload uses `/etc/modules-load.d/` on DKMS systems and a per-kernel systemd loader on Bazzite. |
| [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms) | Commit `de4740c9b60b93c36f3ff6c85789e4aea3cefe31` | GPL-2.0-or-later (MIT SMU payload) | DKMS module exposing the eight GDDR6 chip temperatures as `hwmon` sensors (BIOS `P3.0` / `P3.00` only). |

### Power management

| Project | Version / Pin | License | Notes |
| --- | --- | --- | --- |
| [bc250-native-sleep](https://github.com/movacx/bc250-native-sleep) | `main` (`1d91378ebdcb4cf2fc7209cccf7314dcaebd84b7`) | GPL-2.0-only | Native ACPI S3 sleep, S4 hibernation, Quick Pause, and S5 USB wake across SteamOS, Bazzite, Arch/CachyOS (GRUB/Limine), Fedora, Debian, and Ubuntu. Built from source (or via rootless Podman Rust container on immutable images without `cargo`). |
| [bc250-sleep](https://github.com/superkeka/bc250-sleep) | `v1.2.5` (`06665a16ce15ead7d39b127910e61408855d9aa2`) | GPL-2.0-only | Optional S3, hibernation, and USB power-on provider for SteamOS, Bazzite, and CachyOS. |

### Video and HDMI

| Project | Version / Pin | License | Notes |
| --- | --- | --- | --- |
| [bc250-encoding-decoding-fix](https://github.com/simpmix/bc250-encoding-decoding-fix) | `v0.5.9` (`96bed3f`, SHA-256 checked) | GPL-3.0-only | Hardware VA-API driver (H.264/HEVC). Built in a Fedora container without `libx264`, installed under `/var/lib/bc250-control-center/vaapi`, with optional 32-bit companion and per-user Flatpak override. |
| [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec) | `cecd 0.3.0` (`2b7a801`) | LGPL-2.1-or-later (`linux-cec-sys`: BSD-3-Clause) | Valve's HDMI-CEC daemon. Uses the built-in `cecd` on SteamOS; elsewhere built natively (Rust ≥ 1.87) or in `rust:1.90-slim-bookworm` and run as a user service with upstream udev rules. |

### Firmware

All BIOS files are downloaded from one pinned commit per source, verified by SHA-256, and saved to the confirmed USB drive or a new folder for the Linux kit. Control Center never flashes the board directly.

| Project | Contents used |
| --- | --- |
| [MastaG bc250-bios](https://github.com/MastaG/bc250-bios) | Modified P3.00 ROM combining Ciphay's fTPM 2.0 & Secure Boot with MeiMeiDXE v3 (SMU/ACPI patches, 8 cores and BIOS CU pair selection), flash tools and guide. AMI and AMD code belongs to its owners. Downloaded on request. |
| [Ciphay](https://github.com/Ciphay/bc250-bios-ftpm-secureboot/tree/87e2e88a5ae73e41fa933c9384cc4e6a43b61549) | Modified P3.00 ROM, flash tools, IOMMU script and guide. AMI and AMD code belongs to its owners. Downloaded on request. |
| [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios) | Stock P3.00 and P3.00 Chipset Menu BIOS (community default). |
| [AMD BC-250 UEFI Firmware Menu Script](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script) | UEFI Shell 2.2, MeiMeiDXE v3 images (P3.00, 8 cores unlocked, 16 boot logos), and AFU build/flags. |
| [BC-250](https://github.com/kenavru/BC-250) | Mirror of ASRock's 4U12G BIOS update kit (AFU flasher, P5.00 image) and P2.00 image. |

## 3. External installs

| Component | License | Notes |
| --- | --- | --- |
| [Cheroot](https://github.com/cherrypy/cheroot) (`≥ 11.1.2, < 12`) + [jaraco.functools](https://github.com/jaraco/jaraco.functools) + [more-itertools](https://github.com/more-itertools/more-itertools) | BSD-3-Clause / MIT | Web server WSGI HTTP/TLS runtime installed from [`apps/web/requirements-web.txt`](../apps/web/requirements-web.txt) when web access is first enabled (or reused from the system). Not vendored. |
| [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) | See upstream | GFX1013 compute queue, kernel, and Mesa/RADV stack. Updates official `main`, applies only the reviewed Fedora 44 RPM 6 source-path repair when matched, and runs upstream's lifecycle after safety checks. |
| [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250) | GPL-2.0 | Opt-in unsigned Arch/CachyOS repo providing matched kernel, Mesa/RADV async-compute fixes, and Proton BC-250 builds (`proton-cachyos-native-bc250`, `protonge-latest-bc250`, `proton-cachyos-slr-bc250`). Proton package layout referenced from [redbeard1083/bc250-toolkit](https://github.com/redbeard1083/bc250-toolkit). Not enabled on Manjaro. |
| [kisak-mesa PPA](https://launchpad.net/~kisak/+archive/ubuntu/kisak-mesa) | See upstream | Mesa ≥ 26.1 for Ubuntu derivatives with older Mesa. Added under `/etc/apt` after confirmation; signing key fingerprint must match `EB8B81E14DA65431D7504EA8F63F0F2B90935439`. |

## 4. References

Listed for provenance, compatibility research, or read-only detection. None of these is downloaded, built, or executed by the application.

**BC-250 projects**
- [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): 40 CU research (archived upstream)
- [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): EFI core unlock; detected read-only to report whether a core unlock persists across power-off
- [bc250-acpi-fix-updated-8c](https://github.com/mendesrr/bc250-acpi-fix-updated-8c): 8-core ACPI research
- [bc250-toolkit](https://github.com/redbeard1083/bc250-toolkit): community toolkit; installed files are detected read-only to report overlapping service/config ownership and are never modified
- [Latest Bazzite AMD BC-250 Patched Images](https://github.com/62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images): Bazzite image reference
- [bc250-batocera-tools](https://github.com/tmghd272/bc250-batocera-tools): Batocera compatibility research
- [BC250-Native-Mesh-Shaders-](https://github.com/lonewolf0622/BC250-Native-Mesh-Shaders-): native mesh shader research
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): boot logo research (672 × 378 recommendation matches MeiMeiDXE logos; ROM and `ChangeLogo.exe` are never downloaded or redistributed)

**Drivers and system components**
- [USB-WiFi](https://github.com/morrownr/USB-WiFi): USB Wi-Fi compatibility
- [BlueZ](https://github.com/bluez/bluez): Bluetooth
- [CUPS](https://github.com/OpenPrinting/cups), [ipp-usb](https://github.com/OpenPrinting/ipp-usb), [system-config-printer](https://github.com/OpenPrinting/system-config-printer), [foomatic-db](https://github.com/OpenPrinting/foomatic-db), [PAPPL](https://github.com/michaelrsweet/pappl), and [pappl-retrofit](https://github.com/OpenPrinting/pappl-retrofit): printing

## 5. License notes

- **MIT and public-domain components distributed with the application** retain their original notices in the locations listed in [section 1](#1-distributed-with-bc250-control-center).
- **@decky/api (LGPL-2.1)** is bundled unmodified in the Decky plugin. Its upstream source is linked above and the plugin's own source lives in `apps/decky/src`, allowing rebuilds against a modified library.
- **GPL and LGPL software other than @decky/api** (OptiScaler Client, HelixSR Scaler, `bc250-encoding-decoding-fix`, `linux-cec`, `nct6687d`, `bc250-vrm-dkms`, `bc250-memory-dkms`, `bc250-native-sleep`, `bc250-sleep`, `linux-cachyos-bc250`) is never redistributed; it is fetched from upstream and, where needed, built locally.
- **Projects without a recorded license grant** (`bc250-cu-live-manager`, `bc250-cu-live-manager-SteamOS`, and the reviewed `bc250-fsr4` commit) are fetched only on user request and never redistributed.
- **HelixSR** is used under the HelixSR Freeware License, which allows running the release unmodified. Files derived from NVIDIA's DLSS DLL are created on and stay on the user's computer.
- **BIOS images and flashing tools** remain the property of their authors, ASRock, and AMI. Control Center only downloads them from the pinned sources above and writes them to a user-selected USB drive.
