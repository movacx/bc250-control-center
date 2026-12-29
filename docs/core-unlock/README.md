# BC250 Core Unlock Boot Service

Persistent CPU core unlock (6c/12t → 8c/16t) for the AMD BC-250 on Linux, without flashing the BIOS or modifying UEFI boot entries.

Out of the box the BC-250 ships with 6 active CPU cores (`0x77` in SMN register `0x5A870`). Writing `0xFF` through SMU message `0x98` makes AGESA enumerate all 8 cores on the next warm reboot, but the change is volatile and resets to 6 cores on every cold power-off. `bc250-core-unlock` installs a lightweight boot service with an anti-reboot-loop guard that re-applies the unlock early on boot, before GPU frequency governors start, and keeps the OS completely decoupled from firmware changes.

<p align="center">
  <a href="https://ko-fi.com/movacx"><img src="https://img.shields.io/badge/Ko--fi-Donate-ff5e5b?style=for-the-badge&logo=kofi&logoColor=white" alt="Donate on Ko-fi"></a>
</p>

## Why boot-time re-apply?

| Method | Persists across cold boots | Risk | Used here |
| --- | --- | --- | --- |
| **BIOS flash** (RescueMei DXE mod) | Yes, immediate | High (brick risk) | No |
| **EFI boot shim** (Hexxeh) | Yes, pre-OS | Modifies UEFI boot order / ESP | No |
| **Boot service** (this project) | Yes, automatic | Very low (OS-only, reversible, no firmware writes) | **Yes** |

## What it does

- **OS-only persistence:** Installs a `systemd` oneshot unit or `OpenRC` service under `/etc` and `/var` (compatible with immutable distributions such as SteamOS and Bazzite). It never touches UEFI firmware, the ESP, Secure Boot or the boot order.
- **Anti-reboot-loop guard:** In unattended boot mode (`apply --boot`), allows at most **2** automatic write-and-reboot cycles. If the board still does not keep the unlocked mask, the service disables itself and boots normally with 6 cores. Each attempt is persisted and `fsync`ed before writing to the SMU.
- **Escape hatch:** Add `bc250.core_unlock=0` to your kernel command line to skip the unlock on any boot, or remove it cleanly with `uninstall`.
- **Governor-safe ordering:** Runs `Before=` `cyan-skillfish-governor*` and `oberon-governor`, and refuses manual writes while a governor unit is active.
- **Shared SMU locking:** Uses the same `/run/bc250-smu-run.lock` and PCI config `flock` (`0000:00:00.0`) as the cyan governor and BC250 Control Center, restoring the SMN index register (`0xB8`) on release.
- **Alternative 6-core masks (`--accept-mask`):** Accepts one explicitly specified 3+3 harvest mask (such as `0xB7` or `0x7E`) in addition to `0x77` after verifying it against the hardware at install time.
- **No `nosmt` false positives:** Counts `present` CPUs (`/sys/devices/system/cpu/present`) instead of `online` CPUs, and refuses to install if `nr_cpus=` or `maxcpus=` is present in `/proc/cmdline`.

## Supported init systems and distributions

Requires **Python 3** and either **systemd** or **OpenRC**. Because state and service files live under `/etc` and `/var`, it works on both standard and immutable Linux distributions (Arch Linux, CachyOS, Manjaro, Artix / OpenRC, Fedora, Nobara, Bazzite, SteamOS, Ubuntu, Linux Mint and Debian).

## Usage

Control Center ships this service with its privileged helpers. Open **CPU / SMU** and select the persistent mode on a systemd host. The helper verifies the bundled script before installing it. The temporary unlock uses its own upstream checkout. OpenRC is supported by the standalone script, outside the Control Center workflow.

The commands below use the packaged path. In a source checkout the script is in `platform/provisioners/core-unlock/`.

```bash
# Show install state and CPU topology (read-only; does not touch hardware)
sudo /usr/libexec/bc250-control-center/bc250-core-unlock status

# Also read the live SMN core presence mask (safe while a governor is running)
sudo /usr/libexec/bc250-control-center/bc250-core-unlock status --read-mask

# Dry run: show what apply would decide without saving, writing or rebooting
sudo /usr/libexec/bc250-control-center/bc250-core-unlock apply --dry-run

# Install the boot service (does not write to the SMU yet)
sudo /usr/libexec/bc250-control-center/bc250-core-unlock install

# Install and unlock immediately (requires GPU governor stopped; reboots once)
sudo systemctl stop cyan-skillfish-governor-smu
sudo /usr/libexec/bc250-control-center/bc250-core-unlock install --apply-now

# Remove the boot service (next cold boot returns to 6 cores)
sudo /usr/libexec/bc250-control-center/bc250-core-unlock uninstall
```

After `install`, the next boot that detects the stock 6-core mask writes `0xFF` and reboots once automatically so the system comes up with 8c/16t. When all 8 cores are already present, the service does nothing and resets its attempt counter.

### Boards with a different 6-core mask (`--accept-mask`)

Some boards ship with another 6-core combination that still enables 3 cores per CCX (for example `0xB7` disables cores 3 and 6; `0x7E` disables cores 0 and 7). One owner of a `0xB7` board reported a stable 8-core unlock with the same `0x98` SMU write; this is a single user report and not verified across other boards.

```bash
sudo /usr/libexec/bc250-control-center/bc250-core-unlock install --accept-mask 0xB7
```

- Only accepts 6-core masks with 3 cores per CCX other than `0x77` (rejects masks such as `0x3F` or `0xFF`).
- Reads the live mask during `install` and refuses if the board does not report the accepted mask, `0x77` or `0xFF`.
- On every boot, writes `0xFF` only when the live mask matches the accepted mask (or `0x77`); otherwise it refuses and disables itself.
- `--force-mask` remains available for compatibility, but cannot be combined with `--accept-mask`.

## Guard behavior

| Mask | Present threads | Action |
| --- | --- | --- |
| `0xFF` | ≥ 16 | Already unlocked — do nothing and reset the attempt counter |
| `0x77` | < 16 | Write `0xFF` and reboot (counts as 1 attempt in `--boot` mode) |
| `0xFF` | < 16 | Reboot pending — reboot once |
| any | — | After 2 failed `--boot` attempts — disable the service |
| `--accept-mask` (e.g. `0xB7`) | < 16 | Write `0xFF` and reboot, same as `0x77` |
| any other | — | Refuse (possible factory harvest of defective cores) |

The attempt counter cap only applies to unattended `apply --boot` runs; manual `apply` runs do not consume it.

## Hardware notes

- **Extra cores are unvalidated:** The 2 hidden cores may have been disabled for a reason. Stress-test them (`stress-ng`, `mprime`) and check `dmesg` for MCE errors before relying on them.
- **Extra warm reboot on cold boot:** Because the mask is volatile, every cold power-on adds one warm reboot (~10–20 s). With LUKS, you will need to enter the passphrase twice.
- **GPU clock reporting after unlock:** `pp_dpm_sclk` and `freq1_input` can report bogus values (~18–60 MHz) after unlocking. With `set-method = "smu"` (cyan's default), the governor controls and reads frequency directly through the SMU and ignores those files. With `set-method = "kernel"`, verify behavior before relying on it permanently. `gpu-usage.fix-freq` in cyan masks the bad `freq1_input` reading for other tools.
- **Suspend and hibernation:** Untested. The behavior of the extra 2 cores across S3/S4 resume is not guaranteed.

## Tests

Hardware-free unit tests cover both the pure guard decision logic and the full apply/lock flow against a simulated SMU:

```bash
python3 -I tests/test_guard_logic.py
python3 -I tests/test_apply_flow.py
```

## Credits and license

The discovery and low-level SMU primitive belong to **[rw-r-r-0644/bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock)** (MIT). The bundled service reimplements that primitive as an automated boot service with a safety guard; see [PROVENANCE.md](PROVENANCE.md) for the exact register map and reviewed revision.

Licensed under the **MIT License**. See [LICENSE](LICENSE).

## BC250 Control Center integration

This tool is integrated into **BC250 Control Center → CPU / SMU**, providing a safe `boot-service` persistence option alongside temporary unlock and detection of the Hexxeh EFI shim.

<p>
  <a href="https://github.com/movacx/bc250-control-center"><img src="https://img.shields.io/badge/BC250%20Control%20Center-GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="BC250 Control Center on GitHub"></a>
</p>

## Project structure

```text
platform/provisioners/core-unlock/
├── bc250-core-unlock     # Main Python CLI, SMU lock/mailbox helper and boot guard
├── bc250-core-unlock-helper  # Privileged Control Center entry point
├── LICENSE               # MIT license
├── tests/
│   ├── test_apply_flow.py    # End-to-end apply/lock tests against a simulated SMU
│   └── test_guard_logic.py   # Pure anti-reboot-loop decision tests
└── units/
    ├── bc250-core-unlock.service  # systemd oneshot unit (before GPU governors)
    └── bc250-core-unlock.openrc   # OpenRC service definition
```
