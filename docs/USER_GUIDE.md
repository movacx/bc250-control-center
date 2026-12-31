# User guide

BC250 Control Center manages Linux systems built on the AMD BC-250 mining board (Zen 2 APU, RDNA 2 `gfx1013` / Cyan Skillfish GPU, 16 GiB shared GDDR6). This guide covers day-to-day configuration and the hardware constraints that matter on this platform.

For physical wiring, PSU sizing, cooling shrouds, and flashing tools, refer to [AMD BC-250 Documentation](https://elektricm.github.io/amd-bc250-docs/) and [bc250.info](https://bc250.info/).

## Prerequisites and BIOS

- **Operating system:** Linux only. Windows is not supported.
- **BIOS version:** P3.00 (stock, Chipset Menu, or MeiMeiDXE v3 for 8-core unlock) is the standard baseline. Several features—including native ACPI S3 sleep and SMU-based GDDR6 temperature reading—check for `P3.0` / `P3.00` before running.
- **IOMMU:** Keep IOMMU disabled in BIOS to avoid display initialization issues and instability.
- **UMA / VRAM split:** The 16 GiB GDDR6 pool is shared between system RAM and GPU VRAM.
  - `512 MiB` is standard for gaming when paired with dynamic GTT allocation (use the **Dynamic UMA (512 MiB)** 3-step workflow under **Additional settings › Compatibility** if Gamescope fails to scan out).
  - Fixed splits (`3–8 GiB`) remain available for workloads that require dedicated VRAM. Control Center updates the CMOS setting without reflashing the BIOS; a reboot is required.

## Distribution support

| Distribution | Package / init | Boot argument backend | Notes |
|---|---|---|---|
| Arch Linux / CachyOS | `pacman`, DKMS | GRUB, Limine, rEFInd, systemd-boot | Optional MastaG `linux-cachyos-bc250` kernel & Mesa repo (unsigned, opt-in) |
| Bazzite | `rpm-ostree` | `rpm-ostree kargs` | Compilers/headers activate after reboot; uses unified 4-column boot table |
| Fedora | `dnf`, DKMS | `grubby` / GRUB | Standard writable workflow |
| Debian / Ubuntu & derivatives | `apt`, DKMS | GRUB | Offers `kisak-mesa` PPA if Mesa is older than 26.1 |
| SteamOS | Read-only image / `pacman` | `steamos-grub` | See [SteamOS compatibility and recovery](STEAMOS_COMPATIBILITY.md) |
| Manjaro | `pacman`, DKMS | GRUB / Limine | MastaG repo is intentionally disabled |

## GPU governors

Out of the box, the BC-250 GPU stays pinned at a static clock (1500 MHz). Control Center supports two userspace governors:

- **`cyan-skillfish-governor-smu` (recommended):** Dynamic frequency and voltage scaling over the SMU. Only one governor may run at a time.
- **`oberon-governor`:** Alternative governor for compatible setups.

### 8-core unlocked BIOS telemetry notes

On 8-core unlocked firmware where `amdgpu`'s `SmuMetrics_t` layout shifts:

- `pp_dpm_sclk` can report temperature in centi-degrees (e.g., `5050–5500 MHz`) and un-overlaid `freq1_input` can report shifted struct values (`2230–2550 MHz`).
- Enable **`fix-freq`** and **`fix-metrics`** in Cyan compatibility settings so Cyan bind-mounts corrected `hwmon` values.
- When `pp_dpm_sclk` is out of range and `freq1_input` is not overlaid, Control Center rejects the bogus clock and falls back to `bc250_vrm` rails for CPU/GPU voltage and GPU power.

## Sensors and fan control

The board exposes sensors through separate kernel drivers:

- **`nct6687d` (recommended for fans):** Provides fan RPM and software PWM control for the Nuvoton NCT6686D SuperIO chip. Do not load `nct6683` at the same time—they conflict.
- **`bc250_vrm`:** Reads 12 V input, CPU/GPU rail voltage, current, power, and VRM temperatures via the NCT6687 SMBus master (no I2C wire mod required on 1.1.0+). DKMS installs enable autoload via `/etc/modules-load.d/`.
- **`bc250_memory`:** Reads the 8 GDDR6 chips through the SMU (BIOS `P3.0` / `P3.00` only). Because it shares the SMU mailbox with Cyan in SMU mode, Control Center can keep it blacklisted via `/etc/modprobe.d/bc250-control-center-memory.conf` and read on demand.

On Bazzite and compatible Fedora Atomic deployments, **Prepare → Power and VRAM sensors** and **Additional settings → Compatibility → Board sensors** use the same installer. Boot the new deployment after staging build tools. Each kernel needs its own modules under `/var/lib/bc250-control-center/kernel-modules/`. Run preparation again after changing kernels. A systemd service loads the VRM module for the running kernel. The GDDR6 driver respects the SMU guard and BIOS requirements.

After a kernel upgrade, use **Kernel headers → Repair** to install missing registered BC250 drivers for the running kernel. **Prepare dependencies** builds the drivers requested by your selection. For example, option 8 prepares VRM and, on a supported BIOS, GDDR6. Neither action requests a system-wide DKMS rebuild.

A warning about an external module such as `xone` does not block BC250 drivers. Run `dkms status` in a separate terminal to check it. The distribution may still run its own hooks when installing headers or updating packages. If the package transaction itself fails, resolve that error before retrying.

## Persistent CPU core unlock

On a BC-250 running systemd, open **CPU / SMU → Unlock cores → Persistence** in the desktop app, TUI or Web interface. With Control Center installed, you can install, repair or remove the boot service offline. You do not need a Git checkout or the dependency preparation step for this mode. Web access still requires a connection to the local Control Center server and permission to control the board.

Save your work before confirming. The installer requests a restart on a stock board and skips it when all 16 threads are already present. If the bundled service is missing or fails verification, reinstall the current Control Center package with its privileged helpers. The temporary unlock uses a separate upstream tool.

See the [boot service manual](core-unlock/README.md) for the reboot guard, mask options, removal and the `bc250.core_unlock=0` escape hatch.

## Alternative sleep provider

On SteamOS, Bazzite and CachyOS, open **Additional settings → Compatibility → System → Sleep** and choose **Install superkeka/bc250-sleep**. To switch providers, remove the active one and reboot first. The [upstream project](https://github.com/superkeka/bc250-sleep) reports testing only on SteamOS with the CPU unlocked in BIOS.

Save your work before installation. The first install selects S3 and gamepad power-on. Reboot, then use **Check sleep status** to see which modes are ready. S3 requires P3.00 and can close the session or leave extra cores offline until reboot. Hibernation requires disk swap. Use Steam's Sleep button for either mode. Decky Quick Access shows the available modes and power-off settings.

If installation fails before the services are created, use **Reinstall** to retry or **Remove** to clear the incomplete installation. Removing bc250-sleep leaves its configuration, logs and CPU DC BTC BIOS setting in place. The upstream uninstaller prints the manual restoration instructions.

## Native sleep (`bc250-native-sleep`)

Standard `s2idle` on the BC-250 freezes on resume. Control Center integrates [`movacx/bc250-native-sleep`](https://github.com/movacx/bc250-native-sleep) (pinned in `sdk/bc250cc/infrastructure/accessories/real_sleep.py`) to provide:

- **ACPI S3 (`deep`):** Early uncompressed `SSDT-S3` CPIO injection, `bc250_pm` module, and BIOS `P3.00` support.
- **S4 hibernation:** Requires swap space (not zram) and `resume=` / `HOOKS+=(resume)` where applicable.
- **Quick Pause:** Alternative low-power pause mode (also useful on 8-core unlocked systems).
- **S5 wake:** Optional power-off behavior that allows USB/gamepad wake.

Distribution handling:
- **Ubuntu / Debian:** `initramfs-tools` early-initramfs hook + `conf.d` resume config.
- **Arch / CachyOS:** `/etc/initcpio/post/bc250-native-sleep` hook + GRUB/Limine managed blocks.
- **Bazzite (`rpm-ostree`):** Per-kernel module build under `/var/lib/bc250-native-sleep/modules/<kver>/` with SELinux `modules_object_t` labeling and BLS `bc250-s3.cpio` entry. Uses rootless Podman with the official Rust image if `cargo` is not layered.
- **SteamOS:** Respects read-only mode, writes `/efi/EFI/steamos/grub.cfg`, and persists config via `/etc/atomic-update.conf.d/`.

Reboot once after installation so the ACPI table and boot parameters take effect.

## Boot parameters

Desktop, Web, and Decky share a unified set of safe, reversible kernel parameters. Parameters set outside Control Center are detected as **Set outside Control Center** and are never overwritten.

| Option | Kernel argument | Effect |
|---|---|---|
| CPU security mitigations | `mitigations=off` | Disables CPU mitigations (reduces security) |
| Simultaneous multithreading | `nosmt` | Disables SMT from next boot |
| Boot messages | `loglevel=0` | Hides boot console warnings (including RDSEED) |
| Non-HWS GPU scheduler | `amdgpu.sched_policy=2` | Uses non-HWS scheduler policy |
| NVMe polling queues | `nvme.poll_queues=1` | Stabilizes NVMe SSD resume from ACPI S3 |
| Dynamic UMA opt-out | `amdgpu.cyan_skillfish_dynamic_uma=0` | Temporarily bypasses the 512 MiB patch without uninstalling |
| SMT right now | *(runtime)* | Toggles SMT for the current session only |

On kernels that expose MastaG parameters, Control Center also manages `amdgpu.bc250_cc_write_mode=3`, `amdgpu.bc250_dynamic_uma=1`, `amdgpu.bc250_hdmi21=0`, `amdgpu.cs_relink_ms=0`, CH7218/DSC quirks, `amdgpu.bc250_cc_wgp_mask`, and `amdgpu.bc250_hdr10plus_vsif`.

## Async compute RADV safety

Per-game or session-wide patched RADV builds (`/opt/bc250cc-radv/<version>/`) are automatically bypassed by `/etc/profile.d/61-bc250cc-radv.sh` when:

- The running kernel is already a `*bc250*` (MastaG) kernel.
- `libvulkan_radeon.so` is missing or fails `ldd` checks.
- System Mesa's `MAJOR.MINOR` version (e.g. `26.3`) no longer matches the patched RADV build (e.g. `26.2`).

This prevents Gamescope and Wayland compositors from hanging after a distribution update. Individual games can still opt in via `bc250cc-async-compute run %command%`.

## Decky Quick Access and Web interface

- **Decky Quick Access:** Live monitoring, GPU/CPU/CU/fan controls, boot parameters (including live SMT, `nvme.poll_queues=1`, and Dynamic UMA opt-out), native sleep actions, per-game profiles, error reporting, and a manual **Language** selector under **Settings › Appearance** (in addition to automatic Steam language detection).
- **Web interface:** Served locally over HTTPS with QR pairing and a read-only/control split. Boot parameters on Bazzite and other distros use the same 4-column table layout as Desktop.

## Diagnostics and reporting

- Use **Report this problem** in an error dialog, **Settings › Diagnostics › Send a report**, or Decky's **Reports** tab.
- Reports automatically include a passive, unprivileged system snapshot: OS, kernel, kernel options (private fields like `root=`, `resume=`, `cryptdevice=` are stripped), BIOS, CPU, memory, GPU/VBIOS, Mesa, Vulkan driver, GPU governor, GPU resets, and **Native sleep** status.
- Home directory paths are replaced with `~`. You can inspect the full payload before submitting.
- Look up error codes offline in **Settings › About › Support › Known errors**.
