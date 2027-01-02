# BC250 Quick Access (Decky)

Optional Game Mode panel for BC250 Control Center (`v2.0.3`). Built for controller navigation and quick hardware adjustments without leaving Steam Big Picture. It complements the desktop application rather than replacing it.

<p align="center">
  <img src="../../assets/screenshots/decky/demo-decky.gif" alt="BC250 Quick Access demo" width="520">
</p>

## What is inside

The menu groups every section into three blocks:

| Section | What it does |
|---|---|
| **Monitoring** | Live telemetry filtered by `CPU`, `GPU`, or `All`. Displays board sensors, per-core frequencies/loads, memory/swap, VRM rails, and GDDR6 chip readings (default polling: `1 s`, configurable `0.5 s`, `1 s`, or `2 s`). |
| **Per-game profiles** | Local GPU/fan overrides applied automatically when a game starts and restored when it exits, plus Proton MastaG & community Steam presets (launch options, `CompatToolMapping`, RADV `~/.drirc` overrides, variant picker, and backup/restore). Includes an optional **Launch Coach** prompt for compatible games. |
| **Sleep (superkeka)** | The Sleep tab shows the active provider and refreshes every five seconds while open. On SteamOS, Bazzite and CachyOS, shows S3 and hibernation readiness, the available sleep modes and gamepad power-on when `bc250-sleep` is active. Use Steam’s Sleep button to suspend. |
| **Sleep** | Controls for `bc250-native-sleep`: mode selector (`s3`, `hibernate`, `pause`), quick actions (Suspend, Quick Pause/Resume, Hibernate), S5 power-off behavior (`default`/`wake`), hibernate disk mode (`platform`/`shutdown`), and live boot readiness status (`ACPI S3`, `S4`, `bc250_pm`, CPU threads, detected problems). |
| **GPU** | Cyan Skillfish frequency profiles, safe-points, high-frequency (>2000 MHz) toggle, voltage lab, Cyan compatibility settings (`set-method`, `usage-method`, `fix-metrics`, `fix-freq`, `temp_read`), governor service controls, and a read-only GPU hang counter from `journalctl -k`. |
| **CPU** | Live core grid (shows 6-core locked positions or 8-core unlocked layouts), bounded `bc250-detect` tuning, manual scale test, and boot service install/remove. |
| **Fans** | Overview and manual control for physical headers `PWM 1–5`, shared presets, and return to automatic/service mode. |
| **Compute Units** | Live 4×5 WGP routing matrix (`SE0.SH0`–`SE1.SH1`), saved boot table, and service install/remove. |
| **Memory & video** | VRAM size (CMOS), GPU memory limit (TTM `pages_limit`), and Couch 250 memory profiles (on supported CachyOS/GRUB systems). Changes take effect on next reboot and stay in sync with Desktop Mode. |
| **Boot parameters** | Shared kernel boot arguments (via `bc250-system-setup-helper`): `mitigations=off`, `nosmt`, `loglevel=0`, `amdgpu.sched_policy=2`, `nvme.poll_queues=1`, `modules-load=bc250_memory`, `modprobe.blacklist=bc250_memory`, `amdgpu.cyan_skillfish_dynamic_uma=0`, **live `SMT right now`** (`boot-smt-live`, current session only), plus MastaG switches (`bc250_cc_write_mode=3`, `bc250_dynamic_uma=1`, `bc250_hdmi21=0`, `cs_relink_ms=0`, CH7218/DSC quirks, `cs_relink_at_boot=1`) and valued options (`amdgpu.bc250_cc_wgp_mask`, `amdgpu.bc250_hdr10plus_vsif`). |
| **Reports** | Lists stored diagnostic errors with `Action / target` and `Recorded at` details, **Send report**, **Send all**, and **Clear**. Submits to the same Cloudflare report endpoint as Desktop Mode with host CA certificate lookup and `curl` fallback (attaching `system`, `os_release`, `firmware`, and passive `Native sleep` status). |
| **Settings** | **Language** (`Automatic` or manual override), **Accent color** (`blue`, `orange`, `cyan`, `white`, `purple`, `green`), **Entry view** (`home`, `last`, `monitor`), **Launch Coach** toggle, **Sensor layout** (`list`/`grid`), **Default monitor section** (`cpu`/`gpu`/`all`), **Refresh interval** (`0.5 s`, `1 s`, `2 s`), and **GDDR6 session timeout** (`2`, `5`, `10 min`). |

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

Available in **8 locales**: `de`, `en`, `es`, `es-419`, `pl`, `pt`, `ru`, and `uk`.

- In **Automatic** mode, the plugin checks `LocalizationManager.m_rgLocalesToUse`, awaits `SteamClient.Settings.GetCurrentLanguage()` (which returns a `Promise` in Game Mode), and falls back to `navigator.language`.
- Selecting a language manually in **Settings › Appearance › Language** persists the choice in `localStorage` (`bc250-quick-access:language`) and updates the entire panel immediately.

## Architecture and safety

- **No hardware writes in JavaScript:** all UI actions call Python RPCs in `main.py`, which delegate to the root-owned `bc250-quick-access-helper`, `bc250-system-setup-helper`, or `bc250d` daemon.
- **Shared contract:** error codes (`apps/decky/src/generated/error_catalog.json`) and limits come from `sdk/bc250cc/shared/contract.py` so Game Mode and Desktop Mode always agree.
- **Boot option protection:** parameters set outside Control Center are marked read-only and never overwritten.
- **No Node required on install:** the built bundle (`dist/index.js`) and source map (`dist/index.js.map`) are committed and validated by `tests/quick_access/` using `quickjs`.

## Install

BC250 Quick Access is deployed from **BC250 Control Center** rather than as a standalone zip.

1. Open BC250 Control Center in Desktop Mode.
2. Scroll to the **Decky** section on the **Dashboard**.
3. Click **Install Decky + Quick Access (Beta)** if Decky Loader is not installed, or **Install / repair BC250 Quick Access** if it already is.
4. Reload Decky or restart Game Mode (`sudo systemctl restart plugin_loader.service` if updating manually).

### Terminal install (existing Decky Loader only)

If Decky Loader is already installed, you can deploy or update the plugin from a checkout:

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-decky-quick-access.sh
sudo systemctl restart plugin_loader.service
```

Set `DECKY_PLUGIN_ROOT=/path/to/plugins` if Decky uses a non-default plugins directory.

SteamOS is the primary target; Bazzite and CachyOS Game Mode are compatibility targets.

## Troubleshooting

- **Reports fail to send:** Decky ships its own PyInstaller Python runtime. `main.py` automatically searches the host's CA bundle and falls back to `curl` if Python TLS verification fails. If a submission still fails, the **Reports** tab shows the exact backend reason instead of a generic error.
- **Boot parameters take longer on Bazzite:** `rpm-ostree kargs` is slow on atomic images; the backend uses a `55 s` RPC timeout (`45 s` helper timeout) and caches a single query per status check.
- **Settings/language out of date after an update:** restart `plugin_loader.service` so Decky reloads both `dist/index.js` and `main.py`.

## What stays on Desktop Mode

Full fan curve editing, swap/zram/zswap policy management, BIOS update USB creation, package/driver setup, Dynamic UMA compilation/installation, and arbitrary terminal commands remain in the desktop application.
