# User guide

BC250 Control Center manages Linux systems built on the AMD BC-250 mining board (Zen 2 APU, RDNA 2 `gfx1013` / Cyan Skillfish GPU, 16 GiB shared GDDR6). This guide covers day-to-day configuration and the hardware constraints that matter on this platform.

For physical wiring, PSU sizing, cooling shrouds, and flashing tools, refer to [AMD BC-250 Documentation](https://elektricm.github.io/amd-bc250-docs/) and [bc250.info](https://bc250.info/).

## Prerequisites and BIOS

### Ciphay P3.00 with fTPM 2.0 and Secure Boot

In **Firmware (BIOS)**, select **P3.00 · fTPM 2.0 & Secure Boot · Ciphay**. Desktop and Terminal let you choose the parent directory. Web offers the host's private firmware directory or home folder. The backup stays on the BC-250. Use **Copy backup path** to locate it on the host.

Desktop requests administrator access through Polkit. Web and Terminal use sudo in the integrated console. The console blocks cancellation during installation and restoration. If a write fails, reopen **Firmware (BIOS)** during the same boot to review the recovery log and the verified original backup.

Under **System requirements**, select **Install missing tools** to review the package names and command. Confirm to open the package manager in the terminal. Control Center checks the tools again when it finishes. On rpm-ostree systems, restart to activate staged packages. **Check again** rereads the TPM, Secure Boot, kernel lockdown and GPU information. An unavailable UEFI variable is shown as unknown.

The kit uses Linux and flashrom. Have a 3.3 V SPI programmer ready. Disable Secure Boot and boot the regular kernel. Suspend BitLocker if applicable. Select **Check chip and back up** and approve the read in Polkit. The two reads must match. Desktop displays the chip, compatibility result and verified backup path. Use **Open folder** to copy the backup to another device. Proceed only if the BIOS is compatible. Open the information button for the guide and Ciphay’s repository. Select **Install firmware** and type `FLASH` to confirm. The installer compares the current chip with the backup, writes and verifies each of the four regions and checks the final read. Power off completely and power on again only after successful verification. The built-in console shows the current step and flashrom output. Hide it or use **View log** to reopen it. If writing or verification fails, keep the board powered on. If Desktop closes unexpectedly, reopen it during the same boot. It checks the saved backup and displays the pending recovery without starting a write. Select **Restore backup** and type `RESTORE`. Approve the read and write requests. Control Center saves a separate `bios-before-restore-*.rom` snapshot before restoring the four regions from the original backup. If recovery fails, keep the board powered on and consult the author’s recovery instructions. A board that cannot boot requires an external SPI programmer.

For IOMMU, check your running kernel version first (`uname -r`). On **Linux 7.4 or newer**, the kernel automatically places the BC-250 GPU (`1002:13fe`) in `identity` mode when IOMMU is enabled in BIOS, so `Install IOMMU fix` (`linux/iommu.sh`) is not required unless you also keep a Linux 7.3 or older (including LTS) boot entry. On **Linux 7.3 or older**, install the IOMMU fix before enabling IOMMU in BIOS; on Fedora and Bazzite, reboot once with IOMMU still disabled and confirm `Fix status: Active` before enabling it in BIOS. If the screen goes black, disable IOMMU and select the previous boot entry. On Linux 7.4 with IOMMU enabled, inspect `sudo dmesg | grep IO_PAGE_FAULT` after normal use; if an NVMe SSD logs page faults, update the kernel or add `nvme.quirks=<vid>:<did>:dmapool_align_512` (using the SSD's PCI ID from `lspci -nn | grep -i "non-volatile"`). If a governor fails after reboot, check `linux/iommu.sh status` and `systemctl status bc250-iommu-gpu-passthrough.service` before changing any kernel arguments.

Secure Boot requires keys and signed boot files. Never clear the TPM without securing recovery keys. If `Security › Secure Boot` in BIOS is stuck in `System Mode: Setup` with options greyed out, switch `Secure Boot Mode` from `[Standard]` to `[Custom]`, enable `Key Management › Provision Factory Defaults`, save and reboot to transition to `User Mode` (`Restore Factory Keys` alone may not leave Setup Mode). On Bazzite, use `ujust enroll-secure-boot-key` when UEFI variables are healthy; if `mokutil --sb-state` reports `"This system doesn't support Secure Boot"`, a subsequent reboot prompt from `ujust` does not confirm enrollment. Check `sudo journalctl -k -b | grep -Ei 'efivars|secure ?boot'` for duplicate NVRAM variable warnings (`efivars: duplicate variable: ConOut-...` or `ConIn-...`), which truncate `/sys/firmware/efi/efivars/` at ~20 entries and hide `SecureBoot` and `SetupMode` from userspace (`mokutil`, `efibootmgr`, `ujust check-anticheat` and Control Center) even when the kernel confirms Secure Boot is active. If Secure Boot or lockdown is unknown, Control Center blocks new chip checks and installations. **Do not delete `ConOut` or `ConIn` EFI variables** (removing `ConOut` exposes duplicate `ConIn`, and modifying `ConIn` risks losing keyboard input in BIOS/GRUB).

#### Bazzite and Easy Anti-Cheat Linux v2 notes

- **Bazzite 45 field report:** one user enrolled the distribution certificate directly in UEFI db after duplicate EFI variables blocked MOK enrollment. The system booted, but two mokutil checks still failed and Linux rejected sensor modules. This is a reported workaround, not a verified enrollment procedure.
- **Required EAC kernel arguments (`intel_iommu=on` included):** EAC Linux v2 launchers such as Fortnite check `/proc/cmdline` literally for all four flags—`lockdown=integrity`, `iommu.passthrough=0`, `intel_iommu=on` (ignored by AMD hardware, required for the literal string check) and `sysctl.kernel.kexec_load_disabled=1`—even when `ujust check-anticheat` already passes its sysfs IOMMU check. If `ujust check-anticheat --set-kargs` refuses to run (because `mokutil` cannot read `efivarfs`, unsigned sensor modules tainted the current boot, or `pkexec` is unavailable in Game Mode), enable all four options under **Additional settings → Boot parameters**.
- **EAC Linux v2 service installation (`easyanticheat_eos`) in Game Mode:** on immutable `/usr` systems such as Bazzite Deck, Epic's launcher installs the `easyanticheat_eos` `systemd-sysext` extension via `pkexec`. In Game Mode (Gamescope), missing Polkit UI authentication causes `"Easy Anti-Cheat service installation failed with 2"` (`pkexec auth failed`). Run the initial EAC service setup from Desktop Mode.
- **Stale Bazzite async-compute Vulkan ICD overrides (`systemd-sysext` interaction):** Epic's `easyanticheat_eos` service mounts a read-only `systemd-sysext` `overlay` on `/usr`, which shadows Bazzite's `/usr/local -> ../var/usrlocal` symlink and hides `/var/usrlocal/lib/bc250-radv/` from `/usr/local/lib/bc250-radv/`. If `/etc/environment.d/95-bc250-async-compute.conf` or `/etc/profile.d/95-bc250-async-compute.sh` remains enabled system-wide, 64-bit Vulkan and D3D12 games cannot open that ICD JSON and fall back to `llvmpipe` software rendering (~3 FPS). Control Center flags dangling `/etc` overrides as `Repair required` under **Additional settings → Compatibility** so you can remove them (checking both `/etc` overrides after removal) and log out and back in to restore stock RADV.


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

### Sensor drivers and kernel lockdown

The **Prepare dependencies** terminal checks the current boot when you select NCT/PWM or power and VRAM sensors. If the boot arguments contain `lockdown=integrity` and the kernel reports `[integrity]`, you see a warning. Compilation can still succeed. Linux may refuse to load a driver, even one signed by DKMS. The terminal reports `BC250-KERNEL-003` when a load returns `Operation not permitted` under those conditions.

On a regular CachyOS kernel, if you can safely run without this protection, open **Additional settings → Boot parameters → Kernel lockdown · integrity** and select **Disable lockdown**. Reboot and retry the selected sensors. Keep Secure Boot and IOMMU as configured. This change reduces kernel protection and can affect games that require EAC. On Limine, a default argument can affect multiple boot entries.

If you need lockdown, use a driver trusted by your kernel. For a rejected key, check the module signature and the kernel log. On the signed CachyOS EAC kernel, use the regular kernel for DKMS sensors. GDDR6 can be prepared for on-demand use, so its first load may happen later.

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
