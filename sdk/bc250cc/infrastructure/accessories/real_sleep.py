"""BC-250 sleep providers with independent installation and removal workflows.

Movacx is the default. Superkeka is available only on the three distributions
listed in its README. Neither workflow requests a sleep or reboot.
"""

from __future__ import annotations

import inspect
import json
import re
import shlex
from pathlib import Path

from ._shared import shell_header

UPSTREAM = "https://github.com/movacx/bc250-native-sleep"
BRANCH = "main"
REVIEWED_REVISION = "1d91378ebdcb4cf2fc7209cccf7314dcaebd84b7"
VERSION = "0.1.0"

ARCH_FAMILIES = frozenset({"arch", "cachyos", "manjaro", "endeavouros", "garuda"})
DEBIAN_FAMILIES = frozenset({"debian", "ubuntu"})
FEDORA_FAMILIES = frozenset({"fedora"})
IMAGE_FAMILIES = frozenset({"steamos", "bazzite"})
FAMILIES = ARCH_FAMILIES | DEBIAN_FAMILIES | FEDORA_FAMILIES | IMAGE_FAMILIES
OFFERED = FAMILIES

REASON_TOOLS = (
    "It needs the compiler and the headers of the running kernel. Install them first: the Kernel headers row "
    "above has Repair."
)
REASON_LETHE = "Lethe BC-250 Sleep takes over Steam Sleep. Remove the plugin before installing another provider."
REASON_MASKED = "Systemd sleep targets are masked. Check sleep.target and suspend.target before installing."
REASON_CONFLICT = "Another sleep plugin, legacy bc250-sleep, or the ACPI fix uses the same files. Remove it first to use this one."

BINARY = "/usr/local/bin/bc250-native-sleep"
DIRECTORY = "/etc/bc250-native-sleep"
STATE_DIR = "/var/lib/bc250-native-sleep"
BOOT_UNIT = "/etc/systemd/system/bc250-native-sleep-boot.service"
DROPIN = "/etc/systemd/system/systemd-suspend.service.d/bc250-native-sleep.conf"
HIBERNATE_DROPIN = "/etc/systemd/system/systemd-hibernate.service.d/bc250-native-sleep.conf"
POWEROFF_DROPIN = "/etc/systemd/system/systemd-poweroff.service.d/bc250-native-sleep.conf"
LEGACY_BOOT_UNIT = "/etc/systemd/system/bc250-sleep-boot.service"
SUPERKEKA_FAMILIES = frozenset({"steamos", "bazzite", "cachyos"})
SUPERKEKA_URL = "https://github.com/superkeka/bc250-sleep"
SUPERKEKA_REVISION = "06665a16ce15ead7d39b127910e61408855d9aa2"
SUPERKEKA_DROPIN = "/etc/systemd/system/systemd-suspend.service.d/bc250-sleep.conf"
SUPERKEKA_POWER = "/etc/systemd/system/systemd-poweroff.service.d/bc250-sleep.conf"
SUPERKEKA_UPDATE = "/etc/systemd/system/bc250-sleep-update.service"
# The upstream uninstaller retains /etc/bc250-sleep, including the executable.
# A separate marker distinguishes a failed build from those retained settings.
SUPERKEKA_PENDING = "/var/lib/bc250-control-center/bc250-sleep.installing"
LEGACY_BIN = "/etc/bc250-sleep/bc250-sleep"


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        return ""


def _homes(root: Path) -> set[Path]:
    # passwd covers homes outside /home, including Bazzite's /var/home.
    homes = {root / "root"}
    for line in _read(root / "etc/passwd").splitlines():
        fields = line.split(":")
        if len(fields) == 7 and fields[5].startswith("/"):
            homes.add(root / fields[5].lstrip("/"))
    for base in (root / "home", root / "var/home"):
        try:
            homes.update(base.iterdir())
        except OSError:
            pass
    return homes


def build_ready(root: Path = Path("/")) -> bool:
    """Whether the bc250_pm kernel module can be built with what is installed."""
    release = _read(root / "proc/sys/kernel/osrelease")
    programs = ["make"]
    programs += ["clang", "ld.lld"] if "clang" in _read(root / "proc/version") else ["gcc"]
    has_headers = (
        (root / "usr/lib/modules" / release / "build/Makefile").is_file()
        or (root / "lib/modules" / release / "build/Makefile").is_file()
    )
    return bool(release) and has_headers and all(
        (root / "usr/bin" / program).exists() for program in programs
    )


def resume_ready(root: Path = Path("/")) -> bool:
    """Whether mkinitcpio's initramfs brings a hibernated session back on Arch-family."""
    hooks: list[str] = []
    try:
        extra = sorted((root / "etc/mkinitcpio.conf.d").glob("*.conf"))
    except OSError:
        extra = []
    for path in (root / "etc/mkinitcpio.conf", *extra):
        for added, words in re.findall(r"^\s*HOOKS(\+?)=\(([^)]*)\)", _read(path), re.M):
            hooks = hooks + words.split() if added else words.split()
    return "systemd" in hooks or (
        "resume" in hooks and bool(re.search(r"(^|\s)resume=\S", _read(root / "proc/cmdline")))
    )


def inventory(family: str, *, root: Path = Path("/"), core_mask: int | None = None,
              logical_cpus: int | None = None) -> dict:
    """Unprivileged file inspection; root redirects every path for fixtures."""
    del core_mask, logical_cpus  # bc250-native-sleep handles both 6-core and 8-core unlocked CPUs.
    family = str(family or "").strip().lower()
    root = Path(root)

    conflicts = []
    for home in _homes(root):
        try:
            plugin = json.loads(_read(home / "homebrew/plugins/bc250-sleep/plugin.json"))
        except ValueError:
            continue
        if (
            isinstance(plugin, dict)
            and plugin.get("name") == "BC-250 Sleep"
            and plugin.get("author") == "lethe-bc250 contributors"
        ):
            conflicts.append("lethe")
            break
    # Lethe can leave these systemd masks behind after the plugin is removed.
    for base in ("etc/systemd/system", "run/systemd/system"):
        for unit in ("sleep.target", "suspend.target"):
            link = root / base / unit
            if link.is_symlink() and str(link.readlink()) == "/dev/null":
                conflicts.append("masked")
                break
        if "masked" in conflicts:
            break
    if any((root / path.lstrip("/")).is_file() for path in (
        LEGACY_BOOT_UNIT, SUPERKEKA_UPDATE, SUPERKEKA_DROPIN, SUPERKEKA_POWER, SUPERKEKA_PENDING,
    )):
        conflicts.append("legacy-bc250-sleep")
    if family == "steamos" and any((root / path).exists() for path in (
        "boot/bc250-acpi.cpio", "etc/default/grub.d/92-bc250-acpi.cfg",
    )):
        conflicts.append("acpi")

    directory = root / DIRECTORY.lstrip("/")
    mode = _read(directory / "mode") or "s3"
    s3_supported = _read(root / "sys/class/dmi/id/bios_version").lower() in {"p3.0", "p3.00"}
    footprint = [(root / path.lstrip("/")).is_file() for path in (BINARY, BOOT_UNIT, DROPIN)]
    extra_dropin = any((root / path.lstrip("/")).is_file() for path in (HIBERNATE_DROPIN, POWEROFF_DROPIN))
    state, reason = "not-installed", ""

    if _read(root / "sys/class/dmi/id/board_name") != "AMD BC-250":
        state, reason = "unsupported", "bc250-native-sleep requires an AMD BC-250 board."
    elif family not in FAMILIES:
        state, reason = "unsupported", "This distribution is not supported by bc250-native-sleep."
    elif any(footprint) or extra_dropin:
        if all(footprint) and mode in {"s3", "hibernate", "pause"}:
            state = "installed"
        else:
            state, reason = "broken", "The bc250-native-sleep installation is incomplete or has an unexpected mode."
    elif conflicts:
        reason = REASON_CONFLICT
    elif family in ARCH_FAMILIES and not build_ready(root):
        reason = REASON_TOOLS

    if state != "unsupported" and ("lethe" in conflicts or "masked" in conflicts):
        reason = REASON_LETHE if "lethe" in conflicts else REASON_MASKED
    swaps = [line.split() for line in _read(root / "proc/swaps").splitlines()[1:]]
    return {
        "state": state,
        "reason": reason,
        "version": VERSION,
        "installable": family in OFFERED and not conflicts,
        "mode": mode if mode in {"s3", "hibernate", "pause"} else "s3",
        "power_off": "wake" if (root / POWEROFF_DROPIN.lstrip("/")).is_file() else "default",
        "s3_supported": s3_supported,
        "spare_cores_blocked": False,
        "conflicts": tuple(conflicts),
        "hibernate_ready": family not in ARCH_FAMILIES or resume_ready(root),
        "hibernate_supported": family not in FEDORA_FAMILIES,
        "needs_swap": not any(row and "zram" not in row[0] for row in swaps),
    }


def sleep_inventory(family: str, *, distro_id: str = "", root: Path = Path("/")) -> dict:
    """Present one active provider, with a second install option on supported systems."""
    identity = "cachyos" if distro_id == "cachy" else distro_id or family
    family = identity if identity in FAMILIES else family
    info = inventory(family, root=root)
    if identity not in SUPERKEKA_FAMILIES or info["state"] == "unsupported":
        return info
    conflicts = set(info["conflicts"])
    if "legacy-bc250-sleep" not in conflicts:
        info["superkeka_available"] = info["state"] == "not-installed" and not conflicts
        info["superkeka_switch"] = info["state"] in {"installed", "broken"} and not conflicts
        return info
    if not any((root / path.lstrip("/")).is_file() for path in (
        LEGACY_BIN, SUPERKEKA_UPDATE, SUPERKEKA_DROPIN, SUPERKEKA_POWER, SUPERKEKA_PENDING,
    )):
        return info
    if info["state"] != "not-installed":
        info.update(state="broken", reason=REASON_CONFLICT, installable=False)
        return info
    directory = root / "etc/bc250-sleep"
    mode = _read(directory / "mode") or "s3"
    pending = (root / SUPERKEKA_PENDING.lstrip("/")).is_file()
    complete = not pending and mode in {"s3", "hibernate"} and all((root / path.lstrip("/")).is_file() for path in (
        LEGACY_BIN, LEGACY_BOOT_UNIT, SUPERKEKA_UPDATE, SUPERKEKA_DROPIN,
    ))
    info.update(
        provider="superkeka", state="installed" if complete else "broken",
        reason=info["reason"] if conflicts - {"legacy-bc250-sleep"} else (
            "" if complete else "The bc250-sleep installation is incomplete."
        ),
        installable=not (conflicts - {"legacy-bc250-sleep"}),
        version=_read(directory / "VERSION"),
        mode="hibernate" if mode == "hibernate" else "s3",
        power_off="wake" if (root / SUPERKEKA_POWER.lstrip("/")).is_file() else "default",
        hibernate_ready=(root / "run/bc250-sleep/hib").is_file(),
        s3_ready=(root / "run/bc250-sleep/ready").is_file(),
    )
    return info


def _header(title: str) -> list[str]:
    return shell_header(title) + [
        "trap 'echo \"ERROR: bc250-native-sleep command failed at line $LINENO.\" >&2' ERR",
    ]


def _board_check() -> str:
    return '[ "$(cat /sys/class/dmi/id/board_name)" = "AMD BC-250" ] || { echo "ERROR: this is not an AMD BC-250."; exit 64; }'


def _mode_check(mode: str) -> list[str]:
    if mode not in {"s3", "hibernate"}:
        raise ValueError("Sleep mode must be s3 or hibernate.")
    if mode == "s3":
        return [
            'bc250_bios="$(cat /sys/class/dmi/id/bios_version 2>/dev/null || true)"',
            'case "${bc250_bios,,}" in p3.0|p3.00) ;; *) echo "ERROR: S3 requires BIOS P3.00."; exit 65 ;; esac',
        ]
    probe = "import re\nfrom pathlib import Path\n" + "\n".join(
        inspect.getsource(function) for function in (_read, resume_ready)
    )
    probe += (
        '\ndistro = re.search(r"^ID=[\\"\']?([\\w.-]+)", _read(Path("/etc/os-release")), re.M)\n'
        'if distro and distro[1] in {"arch", "cachyos", "manjaro", "endeavouros", "garuda"} and not resume_ready():\n'
        '    raise SystemExit("ERROR: this system\'s initramfs does not bring a hibernated session back. "\n'
        '                     "Nothing was changed.")\n'
    )
    return [f"python3 - <<'BC250_RESUME'\n{probe}BC250_RESUME"]


def _checkout(family: str) -> list[str]:
    if str(family or "").strip().lower() not in FAMILIES:
        raise RuntimeError("bc250-native-sleep supports SteamOS, Bazzite, Arch-family, Fedora, Debian and Ubuntu.")
    return [
        'bc250_stage="$(umask 077; mktemp -d "${HOME}/.bc250-native-sleep.XXXXXX")"',
        'chmod 700 "$bc250_stage"',
        "trap 'rm -rf -- \"$bc250_stage\"' EXIT",
        f'git -c core.hooksPath=/dev/null clone --branch {shlex.quote(BRANCH)} {shlex.quote(UPSTREAM)} "$bc250_stage/source"',
        'cd "$bc250_stage/source"',
        f'git -c core.hooksPath=/dev/null checkout --detach {shlex.quote(REVIEWED_REVISION)}',
        'printf "BC250_UPSTREAM movacx/bc250-native-sleep %s\\n" "$(git rev-parse HEAD)"',
        '[ -f Cargo.toml ] || { echo "ERROR: Cargo.toml not found in bc250-native-sleep."; exit 29; }',
    ]


def _build_binary_commands(family: str) -> list[str]:
    fam = str(family or "").strip().lower()
    if fam in IMAGE_FAMILIES:
        lock_compat = (
            '    if grep -qx "version = 4" Cargo.lock 2>/dev/null && ! cargo metadata --offline --format-version 1 >/dev/null 2>&1; then\n'
            '        sed -i "s/^version = 4$/version = 3/" Cargo.lock\n'
            '    fi'
        )
        return [
            'if command -v cargo >/dev/null 2>&1; then',
            lock_compat,
            '    cargo build --release',
            'elif command -v podman >/dev/null 2>&1; then',
            '    echo "Building bc250-native-sleep inside a temporary Rust container (podman)..."',
            '    podman run --rm --userns=keep-id -v "$PWD:/work:Z" -w /work docker.io/library/rust:1.90-slim-bookworm cargo build --release',
            'elif [ "' + fam + '" = "steamos" ] && command -v pacman >/dev/null 2>&1; then',
            '    bc250_ro="$(steamos-readonly status 2>/dev/null || true)"',
            '    [ "$bc250_ro" = "enabled" ] && sudo steamos-readonly disable',
            '    sudo pacman -S --needed --noconfirm rust',
            '    [ "$bc250_ro" = "enabled" ] && sudo steamos-readonly enable',
            lock_compat,
            '    cargo build --release',
            'else',
            '    echo "ERROR: cargo (Rust) or podman is required to build bc250-native-sleep on this immutable image." >&2',
            '    exit 1',
            'fi',
        ]
    if fam in ARCH_FAMILIES:
        install_cmd = "sudo pacman -S --needed --noconfirm rust"
    elif fam in FEDORA_FAMILIES:
        install_cmd = "sudo dnf install -y cargo rust"
    else:
        install_cmd = "sudo apt-get update && sudo apt-get install -y cargo rustc"
    return [
        f'if ! command -v cargo >/dev/null 2>&1; then\n    {install_cmd}\nfi',
        'if grep -qx "version = 4" Cargo.lock 2>/dev/null && ! cargo metadata --offline --format-version 1 >/dev/null 2>&1; then\n'
        '    sed -i "s/^version = 4$/version = 3/" Cargo.lock\n'
        'fi',
        "cargo build --release",
    ]


# Bazzite bootc mounts /boot read-only. Keep the writable window inside the
# privileged operation, independent of the checkout's EXIT cleanup trap.
_BAZZITE_BOOT_OPERATION = """
import fcntl
import os
import signal
import subprocess
import sys

def readonly():
    return bool(os.statvfs("/boot").f_flag & os.ST_RDONLY)

def remount(mode):
    subprocess.run(["mount", "-o", "remount," + mode, "/boot"], check=True)
    if readonly() != (mode == "ro"):
        raise OSError("Unexpected /boot mount state after remount")

def interrupted(signum, frame):
    if child is not None:
        child.send_signal(signum)
        return
    raise SystemExit(128 + signum)

child = None
signals = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
for sig in signals:
    signal.signal(sig, interrupted)

with open("/run/bc250-native-sleep.lock", "a") as lock:
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit("ERROR: Another native sleep operation is running.")
    was_readonly = readonly()
    if was_readonly and subprocess.call(["findmnt", "-n", "--mountpoint", "/boot"], stdout=subprocess.DEVNULL):
        sys.exit("ERROR: /boot/bc250-s3.cpio: Read-only file system. /boot is not a separate mount.")
    try:
        if was_readonly:
            print("Temporarily enabling writes to /boot for native sleep.", flush=True)
            try:
                remount("rw")
            except (OSError, subprocess.CalledProcessError):
                sys.exit("ERROR: /boot/bc250-s3.cpio: Read-only file system. Could not remount /boot writable.")
        child = subprocess.Popen(sys.argv[1:])
        result = child.wait()
    finally:
        for sig in signals:
            signal.signal(sig, signal.SIG_IGN)
        if was_readonly and not readonly():
            try:
                remount("ro")
                print("Restored /boot to read-only.", flush=True)
            except (OSError, subprocess.CalledProcessError):
                sys.exit("ERROR: Could not restore /boot to read-only. Check the mount before rebooting.")
    sys.exit(result if result >= 0 else 128 - result)
"""


def _native_operation(family: str, command: str) -> str:
    if family != "bazzite":
        return f"sudo {command}"
    return f"sudo /usr/bin/python3 -I -c {shlex.quote(_BAZZITE_BOOT_OPERATION)} {command}"


def install_command(family: str, *, mode: str = "s3", core_mask: int | None = None) -> str:
    """Build an explicit install workflow for bc250-native-sleep."""
    del core_mask
    norm_family = str(family or "").strip().lower()
    if norm_family not in OFFERED:
        raise RuntimeError("This distribution is not supported by bc250-native-sleep.")
    mode_file = shlex.quote(f"{DIRECTORY}/mode")
    commands = _header(f"bc250-native-sleep {VERSION}") + [_board_check()]
    commands += [f"if ! grep -Exq 's3|hibernate|pause' {mode_file} 2>/dev/null; then",
                 *_mode_check(mode), "fi"]

    commands += [_preflight(norm_family)]
    commands += _checkout(norm_family)
    commands += _build_binary_commands(norm_family)
    commands += [_preflight(norm_family)]
    commands += [
        _native_operation(norm_family, "./target/release/bc250-native-sleep install ."),
        f"if ! grep -Exq 's3|hibernate|pause' {mode_file} 2>/dev/null; then sudo {BINARY} mode {mode}; fi",
        "echo 'OK: bc250-native-sleep installed. Reboot once so the ACPI table and boot parameters take effect before using Sleep.'",
    ]
    return "\n".join(commands)


def _preflight(norm_family: str, *, alternative: bool = False) -> str:
    probe = "import json, re\nfrom pathlib import Path\n"
    probe += (
        f"REASON_LETHE={REASON_LETHE!r}\nREASON_MASKED={REASON_MASKED!r}\n"
        f"REASON_CONFLICT={REASON_CONFLICT!r}\nREASON_TOOLS={REASON_TOOLS!r}\n"
        f"VERSION={VERSION!r}\nARCH_FAMILIES={set(ARCH_FAMILIES)!r}\n"
        f"DEBIAN_FAMILIES={set(DEBIAN_FAMILIES)!r}\nFEDORA_FAMILIES={set(FEDORA_FAMILIES)!r}\n"
        f"IMAGE_FAMILIES={set(IMAGE_FAMILIES)!r}\nFAMILIES={set(FAMILIES)!r}\nOFFERED={set(OFFERED)!r}\n"
        f"BINARY={BINARY!r}\nDIRECTORY={DIRECTORY!r}\nSTATE_DIR={STATE_DIR!r}\n"
        f"BOOT_UNIT={BOOT_UNIT!r}\nDROPIN={DROPIN!r}\nHIBERNATE_DROPIN={HIBERNATE_DROPIN!r}\n"
        f"POWEROFF_DROPIN={POWEROFF_DROPIN!r}\nLEGACY_BOOT_UNIT={LEGACY_BOOT_UNIT!r}\nLEGACY_BIN={LEGACY_BIN!r}\n"
    )
    probe += "\n".join(inspect.getsource(fn) for fn in (_read, _homes, build_ready, resume_ready, inventory))
    probe += f"SUPERKEKA_DROPIN={SUPERKEKA_DROPIN!r}\nSUPERKEKA_POWER={SUPERKEKA_POWER!r}\nSUPERKEKA_UPDATE={SUPERKEKA_UPDATE!r}\n"
    probe += f"SUPERKEKA_PENDING={SUPERKEKA_PENDING!r}\n"
    if not alternative:
        probe += f"\ninfo = inventory({norm_family!r})\n"
        probe += 'if info["conflicts"] or info["state"] == "unsupported" or info["reason"] == REASON_TOOLS:\n'
        probe += '    raise SystemExit("ERROR: " + (info["reason"] or "Resolve sleep conflicts before installing."))\n'
    else:
        probe += f"SUPERKEKA_FAMILIES={set(SUPERKEKA_FAMILIES)!r}\n"
        probe += inspect.getsource(sleep_inventory)
        probe += f"info = sleep_inventory({norm_family!r})\n"
        probe += 'if not (info.get("superkeka_available") or (info.get("provider") == "superkeka" and info["installable"])):\n'
        probe += '    raise SystemExit("ERROR: Resolve sleep conflicts before installing bc250-sleep.")\n'
    return f"python3 - <<'BC250_PREFLIGHT'\n{probe}\nBC250_PREFLIGHT"


def superkeka_command(family: str, action: str) -> str:
    if family not in SUPERKEKA_FAMILIES:
        raise RuntimeError("bc250-sleep supports SteamOS, Bazzite and CachyOS.")
    ids = "cachyos|cachy" if family == "cachyos" else family
    commands = shell_header("Sleep · superkeka/bc250-sleep") + [
        _board_check(),
        f'( . /etc/os-release; case "$ID" in {ids}) ;; *) echo "Unsupported distribution"; exit 1 ;; esac )',
    ]
    if action in {"install", "remove"}:
        if action == "remove":
            commands += [f'test -f {SUPERKEKA_PENDING} || test -f {SUPERKEKA_DROPIN} || test -f {SUPERKEKA_UPDATE} || test -f {SUPERKEKA_POWER} || '
                         f'{{ test -f {LEGACY_BOOT_UNIT} && test -f {LEGACY_BIN}; }}']
        if action == "install":
            commands += [_preflight(family, alternative=True)]
        commands += [
            'stage="$(umask 077; mktemp -d "$HOME/.bc250-sleep.XXXXXX")"',
            "trap 'rm -rf -- \"$stage\"' EXIT",
            f'git -c core.hooksPath=/dev/null clone --no-checkout {SUPERKEKA_URL} "$stage/source"',
            'cd "$stage/source"',
            f'git -c core.hooksPath=/dev/null checkout --detach {SUPERKEKA_REVISION}',
        ]
        if action == "remove":
            commands += ["sudo ./install.sh --uninstall",
                         f'[ ! -e {SUPERKEKA_DROPIN} ] && [ ! -e {LEGACY_BOOT_UNIT} ] && [ ! -e {SUPERKEKA_UPDATE} ] && [ ! -e {SUPERKEKA_POWER} ] || exit 1']
        else:
            commands += [_preflight(family, alternative=True),
                         f"sudo install -D -m 0644 /dev/null {SUPERKEKA_PENDING}",
                         "sudo ./install.sh",
                         f'test -x {LEGACY_BIN}', f'test -f {SUPERKEKA_DROPIN}',
                         f'test -f {LEGACY_BOOT_UNIT}', f'test -f {SUPERKEKA_UPDATE}',
                         f'{LEGACY_BIN} status']
        commands += [f"sudo rm -f -- {SUPERKEKA_PENDING}",
                     "echo 'Reboot before using Sleep or changing providers.'"]
    elif action in {"mode-s3", "mode-hibernate", "poweroff-wake", "poweroff-default", "status"}:
        commands += [f'test -f {SUPERKEKA_DROPIN}', f'test -x {LEGACY_BIN}',
                     f'test ! -e {DROPIN} || {{ echo "Conflicting suspend services."; exit 1; }}']
        if action == "mode-s3":
            commands += _mode_check("s3")
            commands += ['test -e /run/bc250-sleep/ready || { echo "S3 is not ready."; exit 1; }']
        if action == "mode-hibernate":
            commands += ['test -e /run/bc250-sleep/hib || { echo "Hibernation is not ready."; exit 1; }']
        if action == "status":
            commands.append(f"{LEGACY_BIN} status")
        else:
            verb, value = action.split("-")
            commands.append(f"sudo {LEGACY_BIN} {'shutdown' if verb == 'poweroff' else verb} {value}")
    else:
        raise ValueError("Unsupported bc250-sleep action.")
    return "\n".join(commands)


def remove_command(family: str) -> str:
    norm_family = str(family or "").strip().lower()
    if norm_family not in FAMILIES:
        raise RuntimeError("This distribution is not supported by bc250-native-sleep.")
    uninstall = _native_operation(norm_family, f"{BINARY} uninstall")
    return "\n".join(_header("Remove bc250-native-sleep") + [
        _board_check(),
        f'if [ -x {BINARY} ]; then\n    {uninstall}\nelse\n    echo "bc250-native-sleep binary not found; nothing to uninstall."\nfi',
        "echo 'OK: bc250-native-sleep removed and BIOS option restored.'",
    ])


def set_mode_command(mode: str) -> str:
    return "\n".join(_header("bc250-native-sleep mode") + [_board_check()] + _mode_check(mode) + [
        f"sudo {BINARY} mode {mode}",
    ])


def set_power_off_command(mode: str) -> str:
    """Switch power-off behaviour: 'wake' lets a USB/gamepad turn the board on again."""
    if mode not in {"default", "wake"}:
        raise ValueError("The power-off mode must be default or wake.")
    return "\n".join(_header("bc250-native-sleep power-off") + [
        _board_check(),
        f"sudo {BINARY} shutdown {mode}",
        f'[ "$({BINARY} shutdown)" = {mode} ] || {{ echo "ERROR: the power-off mode did not change."; exit 1; }}',
        "echo 'OK: the power-off mode changed.'",
    ])


def status_command() -> str:
    return "\n".join(_header("bc250-native-sleep status") + [f"{BINARY} status"])
