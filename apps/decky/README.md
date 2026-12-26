# BC250 Quick Access (Decky)

Optional Game Mode panel for BC250 Control Center (`v2.0.0`). Built for controller navigation and quick hardware adjustments without leaving Steam Big Picture. It complements the desktop app rather than replacing it.

<p align="center">
  <img src="../../assets/screenshots/decky/demo-decky.gif" alt="BC250 Quick Access demo" width="520">
</p>

## What is inside

The sidebar groups every page into three blocks:

| Section | What it does |
|---|---|
| **Monitoring** | Live telemetry filtered by `CPU`, `GPU`, or `All`. Groups board sensors, per-core frequencies/loads, memory/swap, and GDDR6 readings. Default polling interval is `2 s` (configurable between `0.5`, `1`, `2`, and `3 s`). |
| **Per-game profiles** | Local GPU/fan overrides plus community Steam presets (launch options, Proton notes) per title. |
| **Sleep** | Controls for `bc250-native-sleep` with confirmation dialogs before applying changes. |
| **GPU** | Cyan Skillfish frequency profiles, safe-points, high-frequency toggle, voltage lab, compatibility options, and governor service restart. Also shows a read-only GPU hang counter from `journalctl -k` when a ring timeout or reset occurred since boot. |
| **CPU** | Bounded detector, temporary frequency/VID profile, validated scale test, and boot service install/remove. |
| **Fans** | Manual PWM 1–5 control and return to automatic mode. |
| **Compute Units** | Live 4×5 WGP grid selection, saved boot table, and service install/remove. |
| **Memory & video** | VRAM size (CMOS) and GPU memory limit (TTM `pages_limit`). Changes take effect on the next reboot and stay in sync with Desktop Mode. |
| **Boot parameters** | Toggle supported kernel boot arguments through the shared desktop helper. |
| **Reports** | Lists stored diagnostic errors captured by the plugin and lets you send or clear them directly (uses the same Cloudflare report schema as Desktop Mode). |
| **Settings** | Language, accent color, default entry view, monitoring section, polling interval, and GDDR6 memory monitoring mode (auto/manual). |

### GPU memory limit (TTM)

`amdgpu` sizes its GTT domain once at driver load, so the limit is stored as a kernel boot argument. The plugin never edits boot files directly; it delegates to the desktop `bc250-system-setup-helper` (`ttm-status` / `ttm-apply`), keeping Game Mode and Desktop Mode on the same state.

| System | How the limit is stored |
|---|---|
| CachyOS (Limine) | Marked block in `/etc/default/limine`, then `limine-mkinitcpio` |
| Arch, CachyOS, Manjaro (GRUB) | Marked block in `/etc/default/grub` |
| Debian, Ubuntu (GRUB) | Drop-in under `/etc/default/grub.d`, then `update-grub` |
| Fedora, Nobara | `grubby --update-kernel=ALL` (only the added argument) |
| Bazzite / rpm-ostree images | `rpm-ostree kargs` (previous args saved in `/etc/bc250-control-center/ttm-kargs.original`) |
| SteamOS, systemd-boot, rEFInd | Read-only; explains why and shows the exact `ttm.pages_limit=` value to add manually |

If another tool already set `ttm.pages_limit` or `amdgpu.gttsize`, the plugin reports it and leaves it untouched. Sizes larger than the memory available on the next boot are not offered.

### Languages

Available in 8 locales: `de`, `en`, `es`, `es-419`, `pl`, `pt`, `ru`, and `uk`.

## Install

BC250 Quick Access is deployed from **BC250 Control Center** rather than as a standalone zip.

1. Open BC250 Control Center in Desktop Mode.
2. Scroll to the **Decky** section on the **Dashboard**.
3. Click **Install Decky + Quick Access (Beta)** if Decky Loader is not installed, or **Install / repair BC250 Quick Access** if it already is.
4. Reload Decky or restart Game Mode (`sudo systemctl restart plugin_loader.service` if updating manually).

SteamOS is the primary target; Bazzite and CachyOS Game Mode are compatibility targets.

## What stays on Desktop Mode

Full fan curve editing, swap/zram/zswap policies, firmware (BIOS) updates, package/driver setup, and arbitrary terminal commands remain in the desktop application.

## Safety

Every write action is re-validated by the root-owned helper and read back when supported by the hardware.
