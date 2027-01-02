"""Linux firmware workflows are separate from the AFU USB catalog.

The fixed chip operations run with administrative privileges. The user process
verifies the kit, saves the backup and checks compatibility.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from bc250cc.domain.firmware.catalog import ArchivedFile, RemoteFile, Source
from bc250cc.infrastructure.firmware.board import BoardFirmware, read_board_firmware
from bc250cc.infrastructure.firmware.store import FirmwareStore, sha256_of
from bc250cc.infrastructure.security.polkit_session import (
    authorization_command,
    pkexec_argv,
)
from bc250cc.infrastructure.terminal.terminal_repository import (
    TerminalLaunchResult,
    TerminalRepository,
)
from bc250cc.platform.packages.strategies.detector import detect_os_info

REVISION = "87e2e88a5ae73e41fa933c9384cc4e6a43b61549"
RAW = f"https://raw.githubusercontent.com/Ciphay/bc250-bios-ftpm-secureboot/{REVISION}"
TITLE = "P3.00 · Ciphay · fTPM 2.0 & Secure Boot"
FILES = (
    ("bios/bc250-ftpm-secureboot.rom", 16777216, "a0638a1dba8423d837aefb30cd5fa1d7d33834217ed29460d14e7a3ed9b52326"),
    ("tools/flash.sh", 3948, "b7cf0051695c41a090d46d32bb8b0777f2a416f471f044245c623981d0d0b353"),
    ("tools/image.py", 2281, "16b5a2d06eb970a36836f03e2ffed5ff5b7152f516003b5469d80f4b13fceda8"),
    ("tools/regions.txt", 107, "4661d2f4d1de5c513295f1fa8078e35123667b98df75748f084c8cfce4376cf5"),
    ("linux/iommu.sh", 9219, "030ede72d5c98a67ab1a1b939ca50847c0fb67c563f69e23747818f603be4cc4"),
    ("README.md", 15239, "3a4c578b54aec203521e2d15452c00d040845b272d4c32fd82d6813488c9278c"),
)


MASTAG = "20261231-v2.1"
MASTAG_TITLE = "P3.00 · MastaG · fTPM 2.0 & Secure Boot · Pre-release"
MASTAG_URL = f"https://github.com/MastaG/bc250-bios/releases/tag/{MASTAG}"
_MASTAG_FOLDER = f"bc250-p3.00-ftpm-meimeiv3-cu-{MASTAG}"
MASTAG_ARCHIVE = RemoteFile(
    f"https://github.com/MastaG/bc250-bios/releases/download/{MASTAG}/{_MASTAG_FOLDER}.zip",
    "8536c85593266e6f2e70bb88d747190ea56e5dcc7a0afdfb105cd026b4426dbe",
    2468305, f"{_MASTAG_FOLDER}.zip",
)
MASTAG_FILES = (
    ("bios/bc250-p3.00-ftpm-meimeiv3-cu-20261231-v2.rom", 16777216,
     "d4443f138bcadba13a4ef3731fd6643aca01343def396456e49abc0d8acc478b"),
    ("tools/flash.sh", 3967, "45df1ce7ff40b430d2bffa39fc7caf8887d3f141e3ac59a9771409c207217841"),
    FILES[2], FILES[3],
    ("README.md", 9497, "33ea1707a4629263aaf79ad1c557441fe91b6c6969979eaa7bd64664d2b3a402"),
)


def kit_files(revision: str) -> tuple[tuple[str, int, str], ...]:
    if revision == REVISION:
        return FILES
    if revision == MASTAG:
        return MASTAG_FILES
    raise ValueError("Unknown Linux firmware revision.")


def sources(revision: str = REVISION) -> tuple[Source, ...]:
    if revision == MASTAG:
        return tuple(ArchivedFile(MASTAG_ARCHIVE, f"{_MASTAG_FOLDER}/{path}", digest, size, Path(path).name)
                     for path, size, digest in MASTAG_FILES)
    kit_files(revision)
    return tuple(RemoteFile(f"{RAW}/{path}", digest, size, Path(path).name) for path, size, digest in FILES)


def prepare(folder: Path, store: FirmwareStore, revision: str = REVISION) -> Path:
    """Create a fresh private kit, preserving every earlier backup."""
    files = kit_files(revision)
    prefix = "BC250-MastaG-" if revision == MASTAG else "BC250-fTPM-"
    kit = Path(tempfile.mkdtemp(prefix=prefix, dir=folder.resolve()))
    try:
        for (relative, size, digest), source in zip(files, sources(revision)):
            target = kit / relative
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(store.ensure(source), target)
            if target.stat().st_size != size or sha256_of(target) != digest:
                raise ValueError(f"SHA-256 mismatch: {relative}")
            if target.suffix == ".sh":
                target.chmod(0o700)
        rom, _, digest = files[0]
        (kit / "bios/SHA256SUMS").write_text(f"{digest}  {Path(rom).name}\n", encoding="ascii")
        (kit / "SHA256SUMS").write_text(
            "".join(f"{digest}  {relative}\n" for relative, _, digest in files), encoding="ascii"
        )
    except Exception:
        shutil.rmtree(kit)
        raise
    return kit


def supported_board(board: BoardFirmware) -> bool:
    return board.board == "AMD BC-250" and board.version.strip().lower() in {"p3.00", "p3.0"}


# Commands used by the pinned flash.sh check and its image verifier.
# The optional IOMMU and Secure Boot setup have separate requirements.
TOOLS = {
    "pkexec": "polkit", "flashrom": "flashrom", "python3": "python3", "sudo": "sudo", "bash": "bash",
    "flock": "util-linux", "pgrep": "procps", "grep": "grep", "sed": "sed", "cmp": "diffutils",
    **dict.fromkeys(("sha256sum", "readlink", "dirname", "date", "sort", "rm", "sleep", "sync"), "coreutils"),
}


@dataclass(frozen=True)
class PackagePlan:
    packages: tuple[str, ...]
    command: str
    reboot: bool = False


def missing_tools() -> tuple[str, ...]:
    return tuple(name for name in TOOLS if authorization_command(name) == name and not shutil.which(name))


def package_plan(missing: tuple[str, ...]) -> PackagePlan | None:
    """Only named dependencies from the local catalog can enter a command."""
    if not missing or "sudo" in missing or not regular_user():
        return None
    atomic = Path("/run/ostree-booted").exists()
    family = detect_os_info(has_rpm_ostree=atomic).family
    if family == "steamos":
        return None
    aliases = {}
    if family == "bazzite" or atomic:
        manager, args = "rpm-ostree", "install --idempotent"
        aliases = {"procps": "procps-ng"}
    elif family in {"arch", "cachyos", "manjaro"}:
        manager, args = "pacman", "-S --needed"
        aliases = {"python3": "python", "procps": "procps-ng"}
    elif family == "fedora":
        manager, args = "dnf", "install"
        aliases = {"procps": "procps-ng"}
    elif family in {"debian", "ubuntu"}:
        manager, args = "apt-get", "install"
    else:
        return None
    if not shutil.which(manager):
        return None
    if manager == "apt-get":
        aliases["polkit"] = "pkexec"
    packages = tuple(dict.fromkeys(aliases.get(TOOLS[name], TOOLS[name]) for name in missing))
    return PackagePlan(packages, f"sudo {manager} {args} {' '.join(packages)}", manager == "rpm-ostree")


def install_tools(plan: PackagePlan) -> TerminalLaunchResult:
    """Recheck the approved package list before handing it to the terminal."""
    if package_plan(missing_tools()) != plan:
        raise RuntimeError("The required packages changed. Review the updated list.")
    return TerminalRepository()._abrir_terminal(plan.command, "BC250 · fTPM / Secure Boot")


def regular_user() -> bool:
    return os.geteuid() != 0


@dataclass(frozen=True)
class BootStatus:
    tpm: str
    secure_boot: bool | None
    iommu: str
    gpu_driver: str
    lockdown: bool | None

    def security_rows(self) -> tuple[tuple[str, str, str, str], ...]:
        """Keys, titles, values and details for the graphics dashboard."""
        tpm = {"2": "TPM 2.0", "1": "TPM 1.x", "detected": "Detected", "absent": "Not detected"}
        secure = "Unknown" if self.secure_boot is None else "Enabled" if self.secure_boot else "Disabled"
        group = self.iommu if self.iommu not in {"unknown", "no-group", ""} else ""
        iommu = "Enabled" if group else "Disabled" if self.iommu == "no-group" else "Unknown"
        return (
            ("tpm", "TPM", tpm.get(self.tpm, "Unknown"), ""),
            ("secure_boot", "Secure Boot", secure, ""),
            ("iommu", "IOMMU", iommu, group),
        )


@dataclass(frozen=True)
class IommuFixStatus:
    state: str  # "not-installed", "installed", "active", "pending-reboot", "failed"
    atomic_or_fedora: bool
    iommu_active: bool
    iommu_known: bool = False

    @property
    def can_remove(self) -> bool:
        return self.iommu_known and not self.iommu_active


@dataclass(frozen=True)
class SecureBootSetupStatus:
    sbctl_available: bool
    sbctl_plan: PackagePlan | None
    setup_mode: bool | None
    bootloader: str
    has_limine_enroll: bool
    distribution: str = ""

    @property
    def uses_distribution_keys(self) -> bool:
        return self.distribution in {"fedora", "bazzite", "steamos"} or self.bootloader == "ostree"


IOMMU_BIN = Path("/usr/local/bin/bc250-iommu-gpu-passthrough")
IOMMU_UNIT = Path("/etc/systemd/system/bc250-iommu-gpu-passthrough.service")
IOMMU_BLOCK = Path("/etc/modprobe.d/bc250-iommu-gpu-passthrough.conf")
_IOMMU_KARG = "modprobe.blacklist=amdgpu"


def _is_atomic_or_fedora(root: Path = Path("/")) -> bool:
    if (root / "run/ostree-booted").exists():
        return True
    return (root / "etc/fedora-release").exists() and bool(shutil.which("grubby"))


def kernel_has_builtin_iommu_identity(release: str | None = None) -> bool:
    """Linux 7.4+ places AMD integrated GPUs (including BC-250) in identity mode natively."""
    raw = os.uname().release if release is None else str(release)
    head = raw.strip().split("-", 1)[0]
    parts = head.split(".")
    if len(parts) < 2 or not (parts[0].isdigit() and parts[1].isdigit()):
        return False
    return (int(parts[0]), int(parts[1])) >= (7, 4)


def iommu_ready_for_secure_boot(
    fix: IommuFixStatus,
    boot: BootStatus,
    *,
    release: str | None = None,
) -> bool:
    """True when Secure Boot signing does not need to wait for linux/iommu.sh."""
    if boot.gpu_driver != "amdgpu" or fix.state in {"failed", "pending-reboot"}:
        return False
    if boot.iommu == "identity":
        return True
    if boot.iommu != "no-group":
        return False
    return fix.state in {"active", "installed"} or kernel_has_builtin_iommu_identity(release)


def iommu_fix_status(root: Path = Path("/"), status: BootStatus | None = None) -> IommuFixStatus:
    """Inspect Ciphay's IOMMU passthrough service without privileges."""
    boot = status if status is not None else boot_status(root / "sys")
    iommu_active = boot.iommu not in {"unknown", "no-group", ""}
    iommu_known = boot.iommu == "no-group" or iommu_active
    by_kargs = _is_atomic_or_fedora(root)
    unit = root / IOMMU_UNIT.relative_to("/")
    if by_kargs:
        if not unit.exists():
            return IommuFixStatus("not-installed", True, iommu_active, iommu_known)
        cmdline = ""
        try:
            cmdline = (root / "proc/cmdline").read_text(encoding="utf-8", errors="replace")
        except OSError:
            pass
        if _IOMMU_KARG not in cmdline.split():
            return IommuFixStatus("pending-reboot", True, iommu_active, iommu_known)
        try:
            active = bool(shutil.which("systemctl")) and subprocess.run(
                ["systemctl", "is-active", "-q", IOMMU_UNIT.name], check=False, timeout=3,
            ).returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            active = False
        # The oneshot can remain active even if the GPU never bound to amdgpu.
        if not active or boot.gpu_driver != "amdgpu" or not iommu_known or (iommu_active and boot.iommu != "identity"):
            return IommuFixStatus("failed", True, iommu_active, iommu_known)
        return IommuFixStatus("active", True, iommu_active, iommu_known)
    installed = all(
        (root / p.relative_to("/")).exists() for p in (IOMMU_BIN, IOMMU_UNIT, IOMMU_BLOCK)
    )
    if not installed:
        return IommuFixStatus("not-installed", False, iommu_active, iommu_known)
    return IommuFixStatus("active" if iommu_active and boot.iommu == "identity" else "installed", False, iommu_active, iommu_known)


def _path_exists(path: Path, *, directory: bool = False) -> bool:
    """Probe a boot path without letting an unreadable mount break the UI.

    EFI mounts are commonly root-only (and may be deliberately inaccessible in
    containers or test runners).  Lack of permission means that the bootloader
    is unknown, not that the whole firmware status is unavailable.
    """
    try:
        return path.is_dir() if directory else path.exists()
    except OSError:
        return False


def _detect_bootloader(root: Path = Path("/")) -> str:
    if _path_exists(root / "run/ostree-booted"):
        return "ostree"
    if any(_path_exists(root / p) for p in ("etc/default/limine", "boot/limine.conf", "boot/limine/limine.conf")):
        return "limine"
    if any(_path_exists(root / p, directory=True) for p in ("boot/loader/entries", "efi/loader/entries", "boot/efi/loader/entries")):
        return "systemd-boot"
    if any(_path_exists(root / p) for p in ("etc/default/grub", "boot/grub", "boot/grub2")):
        return "grub"
    return "unknown"


def _sbctl_package_plan() -> PackagePlan | None:
    if shutil.which("sbctl") or not shutil.which("sudo") or not regular_user():
        return None
    atomic = Path("/run/ostree-booted").exists()
    family = detect_os_info(has_rpm_ostree=atomic).family
    # sbctl is in official Arch/CachyOS/Manjaro repositories; Fedora/Debian/Bazzite
    # do not ship it in default repos (or use distro-specific enrollment like ujust).
    if family in {"arch", "cachyos", "manjaro"} and shutil.which("pacman"):
        return PackagePlan(("sbctl",), "sudo pacman -S --needed sbctl", False)
    return None


def secure_boot_setup_status(root: Path = Path("/")) -> SecureBootSetupStatus:
    """Read Secure Boot Setup Mode, bootloader and sbctl availability passively."""
    setup_mode: bool | None = None
    variable = root / "sys/firmware/efi/efivars/SetupMode-8be4df61-93ca-11d2-aa0d-00e098032b8c"
    try:
        data = variable.read_bytes()
        if len(data) == 5 and data[4] in (0, 1):
            setup_mode = bool(data[4])
    except OSError:
        pass
    atomic = (root / "run/ostree-booted").exists()
    family = detect_os_info(has_rpm_ostree=atomic).family
    return SecureBootSetupStatus(
        sbctl_available=bool(shutil.which("sbctl")),
        sbctl_plan=_sbctl_package_plan(),
        setup_mode=setup_mode,
        bootloader=_detect_bootloader(root),
        has_limine_enroll=bool(shutil.which("limine-enroll-config")),
        distribution=family,
    )


def run_iommu_action(action: str, store: FirmwareStore) -> TerminalLaunchResult:
    """Verify the pinned linux/iommu.sh script and run install or remove in the embedded terminal."""
    if action not in {"install", "remove"}:
        raise ValueError("Unsupported IOMMU action.")
    if not supported_board(read_board_firmware()) or not regular_user():
        raise RuntimeError("This action requires a regular user session on an AMD BC-250 with P3.00.")
    fix = iommu_fix_status()
    if action == "install" and not fix.can_remove:
        raise RuntimeError("Disable IOMMU in the BIOS and verify the GPU has no IOMMU group before installing the fix.")
    if action == "remove" and not fix.can_remove:
        raise RuntimeError("Disable IOMMU in the BIOS before removing the fix, then reboot and verify the GPU has no IOMMU group.")
    entry, source = next(
        (item, src) for item, src in zip(FILES, sources()) if item[0] == "linux/iommu.sh"
    )
    cached = store.ensure(source)
    if cached.stat().st_size != entry[1] or sha256_of(cached) != entry[2]:
        raise ValueError("SHA-256 mismatch: linux/iommu.sh")
    stage = Path(tempfile.mkdtemp(prefix="bc250-iommu-"))
    script = stage / "iommu.sh"
    shutil.copyfile(cached, script)
    script.chmod(0o700)
    if sha256_of(script) != entry[2]:
        shutil.rmtree(stage, ignore_errors=True)
        raise ValueError("SHA-256 mismatch after staging linux/iommu.sh")
    import shlex
    quoted_script = shlex.quote(str(script))
    quoted_stage = shlex.quote(str(stage))
    command = (
        f"bc250_rc=0; "
        f"(sudo bash {quoted_script} {action} && bash {quoted_script} status) || "
        f"{{ bc250_rc=$?; echo \"BC250_IOMMU_FAILURE: linux/iommu.sh {action} failed (exit $bc250_rc)\" >&2; }}; "
        f"rm -rf -- {quoted_stage}; "
        f"(exit $bc250_rc)"
    )
    title = "BC250 · IOMMU GPU passthrough"
    return TerminalRepository()._abrir_terminal(command, title)


def run_secure_boot_action(action: str, *, revision: str = REVISION) -> TerminalLaunchResult:
    """Run an allowlisted Secure Boot preparation command in the embedded terminal."""
    kit_files(revision)
    if action not in {"install-sbctl", "enroll-and-sign", "verify"}:
        raise ValueError("Unsupported Secure Boot action.")
    if not regular_user():
        raise RuntimeError("Use a regular user session.")
    if action == "enroll-and-sign":
        atomic = Path("/run/ostree-booted").exists()
        family = detect_os_info(has_rpm_ostree=atomic).family
        if atomic or family in {"fedora", "bazzite", "steamos"}:
            raise RuntimeError("Use your distribution's Secure Boot enrollment procedure.")
        boot = boot_status()
        setup = secure_boot_setup_status()
        if boot.secure_boot is not False or setup.setup_mode is not True:
            raise RuntimeError("New keys require Secure Boot off and confirmed Setup Mode.")
        if revision == MASTAG:
            if not supported_board(read_board_firmware()) or boot.tpm != "2":
                raise RuntimeError("MastaG requires an AMD BC-250 with P3.00 and TPM 2.0 for new keys.")
            if setup.bootloader == "limine" and not (setup.has_limine_enroll and shutil.which("limine-update")):
                raise RuntimeError("Limine requires limine-enroll-config and limine-update before signing.")
            if setup.bootloader not in {"limine", "grub", "systemd-boot"}:
                raise RuntimeError("Cannot identify the bootloader. Check the distribution's Secure Boot guide.")
        without_iommu = revision == MASTAG and boot.iommu == "no-group" and boot.gpu_driver == "amdgpu"
        if not without_iommu and not iommu_ready_for_secure_boot(iommu_fix_status(status=boot), boot):
            raise RuntimeError("Verify the IOMMU fix first.")
    if action == "install-sbctl":
        plan = _sbctl_package_plan()
        if plan is None:
            raise RuntimeError("Automatic sbctl installation is not available on this distribution.")
        return TerminalRepository()._abrir_terminal(plan.command, "BC250 · Secure Boot (sbctl)")
    if not shutil.which("sbctl"):
        raise RuntimeError("sbctl is not installed.")
    if action == "verify":
        command = "sudo sbctl status && sudo sbctl verify"
        return TerminalRepository()._abrir_terminal(command, "BC250 · Secure Boot verify")
    # enroll-and-sign: create keys if needed, enroll keeping Microsoft keys (-m)
    # only while BIOS is in Setup Mode, then sign boot entries and fallback EFI.
    setup_var = "/sys/firmware/efi/efivars/SetupMode-8be4df61-93ca-11d2-aa0d-00e098032b8c"
    setup_check = (
        f'bc250_setup=$(od -An -tx1 -j4 -N1 {setup_var}) && '
        '[[ "$bc250_setup" == " 01" ]] || '
        '{ echo "ERROR: Secure Boot enrollment requires confirmed Setup Mode." >&2; exit 62; }'
    )
    fallback_sign = (
        "for efi in /boot/EFI/BOOT/BOOTX64.EFI /efi/EFI/BOOT/BOOTX64.EFI /boot/efi/EFI/BOOT/BOOTX64.EFI; do "
        'if sudo test -f "$efi"; then sudo sbctl sign -s "$efi" || exit $?; fi; done'
    )
    sign_step = (
        f"sudo limine-enroll-config && sudo limine-update && {fallback_sign}"
        if _detect_bootloader() == "limine"
        else f"sudo sbctl sign-all && {fallback_sign}"
    )
    command = (
        "bc250_rc=0; "
        f"( {setup_check}; "
        "(sudo test -f /var/lib/sbctl/keys/db/db.key || sudo sbctl create-keys) && "
        "sudo sbctl enroll-keys -m && "
        f"{sign_step} && "
        "{ echo ''; sudo sbctl status && sudo sbctl verify; }) || "
        '{ bc250_rc=$?; echo "BC250_SECUREBOOT_FAILURE: Secure Boot enrollment/signing failed (exit $bc250_rc)" >&2; }; '
        "(exit $bc250_rc)"
    )
    return TerminalRepository()._abrir_terminal(command, "BC250 · Secure Boot setup")


def boot_status(root: Path = Path("/sys")) -> BootStatus:
    """Read the running kernel's view without invoking firmware tools."""
    tpm = "unknown"
    try:
        devices = sorted((root / "class/tpm").glob("tpm[0-9]*"))
        if devices:
            tpm = "detected"
            version = (devices[0] / "tpm_version_major").read_text().strip()
            if version in {"1", "2"}:
                tpm = version
        elif (root / "class/tpm").is_dir():
            tpm = "absent"
    except OSError:
        pass

    secure = None
    variable = root / "firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c"
    try:
        # efivarfs prefixes the one-byte UEFI value with four attribute bytes.
        data = variable.read_bytes()
        if len(data) == 5 and data[4] in (0, 1):
            secure = bool(data[4])
    except OSError:
        pass

    lockdown = None
    try:
        modes = (root / "kernel/security/lockdown").read_text().split()
        if "[none]" in modes:
            lockdown = False
        elif "[integrity]" in modes or "[confidentiality]" in modes:
            lockdown = True
    except OSError:
        pass

    iommu, driver = "unknown", ""
    for device in (root / "bus/pci/devices").glob("*"):
        try:
            if (device / "vendor").read_text().strip() != "0x1002":
                continue
            if (device / "device").read_text().strip() != "0x13fe":
                continue
            link = device / "driver"
            driver = link.readlink().name if link.is_symlink() else "none"
            group = device / "iommu_group"
            if group.is_symlink():
                iommu = (group / "type").read_text().strip() or "unknown"
            elif (root / "kernel/iommu_groups").is_dir():
                iommu = "no-group"
        except OSError:
            continue
        break
    return BootStatus(tpm, secure, iommu, driver, lockdown)


# No user paths or downloaded code cross the privilege boundary. The reader
# only sends the two verified reads back over a private pipe, never a log.
_READER = r"""
import fcntl, re, subprocess, sys, tempfile
from pathlib import Path

def fail(message):
    sys.exit(message)

def read():
    if Path("/sys/class/dmi/id/board_name").read_text().strip() != "AMD BC-250":
        fail("Unsupported board")
    if Path("/sys/class/dmi/id/bios_version").read_text().strip().lower() not in ("p3.00", "p3.0"):
        fail("Unsupported BIOS")
    lockdown = Path("/sys/kernel/security/lockdown")
    if lockdown.exists() and "[none]" not in lockdown.read_text().split():
        fail("Kernel lockdown is active")
    if not RESTORE:
        secure = Path("/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c")
        if not lockdown.is_file() or not secure.is_file():
            fail("Cannot verify Secure Boot and kernel lockdown")
        value = secure.read_bytes()
        if len(value) != 5 or value[4] != 0:
            fail("Secure Boot must be confirmed off")
    if subprocess.run(["/usr/bin/pgrep", "-x", "flashrom"], capture_output=True).returncode != 1:
        fail("Cannot confirm exclusive flashrom access")
    command = ["/usr/bin/flashrom", "-p", "internal:laptop=this_is_not_a_laptop"]
    probe = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    names = set(re.findall(r'^Found .* flash chip "([^"]+)" \(16384 kB', probe.stdout, re.M))
    chips = [name for name in names if name == "W25Q128.V" or "MX25L12835F" in name.split("/")]
    if len(chips) != 1:
        fail("No unique supported 16 MiB chip found. " + probe.stdout[-500:])
    with tempfile.TemporaryDirectory(dir="/run") as tmp:
        data = []
        for name in ("first", "second"):
            target = Path(tmp) / name
            result = subprocess.run(command + ["-c", chips[0], "-r", str(target)],
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if result.returncode or target.stat().st_size != 16777216:
                fail("Could not read the chip. " + result.stdout[-500:].decode(errors="replace"))
            data.append(target.read_bytes())
        if data[0] != data[1]:
            fail("The two BIOS reads differ")
        deliver(chips[0], data[0], command, Path(tmp))

def deliver(chip, data, command, tmp):
    sys.stdout.buffer.write(chip.encode("ascii") + b"\n" + data)


with open("/run/bc250-firmware-read.lock", "a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    read()
"""


@dataclass(frozen=True)
class ChipResult:
    chip: str
    backup: Path
    compatible: bool
    detail: str = ""
    digest: str = ""
    revision: str = REVISION


def can_restore(board: BoardFirmware, status: BootStatus) -> bool:
    # Only a verified, same-boot recovery may tolerate unavailable EFI readings.
    return (supported_board(board) and regular_user() and not missing_tools()
            and status.lockdown is not True and status.secure_boot is not True)


def can_check(board: BoardFirmware, status: BootStatus) -> bool:
    return status.lockdown is False and status.secure_boot is False and can_restore(board, status)


def mastag_preflight(status: BootStatus, *, check_service: bool = True) -> str:
    """Check known conflicts without changing the user's boot or systemd configuration."""
    if status.iommu == "unknown":
        return "MastaG · No se pudo confirmar el estado de IOMMU. Comprueba la BIOS y vuelve a intentarlo."
    if status.iommu != "no-group":
        return "MastaG · IOMMU activo. Desactívalo en la BIOS y reinicia antes de continuar."
    release = os.uname().release
    if "cachyos-bc250" in release or "cachyos-rc-bc250" in release:
        version = re.match(r"(\d+)\.(\d+)\.(\d+)-(\d+)\.(\d+)", release)
        if not version or tuple(map(int, version.groups())) < (7, 4, 0, 6, 560):
            return "MastaG · Actualiza linux-cachyos-bc250 a 7.4.0-6.560 o posterior antes de continuar."
    if check_service and Path("/run/systemd/system").is_dir():
        try:
            service = subprocess.run(
                ["systemctl", "show", "bc250-smu-metrics-patch.service", "-p", "ActiveState", "-p", "UnitFileState"],
                capture_output=True, text=True, timeout=3, check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return "MastaG · No se pudo comprobar bc250-smu-metrics-patch.service."
        if service.returncode or "ActiveState=" not in service.stdout:
            return "MastaG · No se pudo comprobar bc250-smu-metrics-patch.service."
        if "ActiveState=active" in service.stdout or "UnitFileState=enabled" in service.stdout:
            return "MastaG · Desactiva bc250-smu-metrics-patch.service antes de continuar."
    return ""


def read_chip(*, restoring: bool = False) -> tuple[str, bytes]:
    script = ("RESTORE = True\n" if restoring else "RESTORE = False\n") + _READER
    # A single Polkit authorization covers the probe and both reads.
    result = subprocess.run(
        pkexec_argv("/usr/bin/pkexec", "/usr/bin/python3", "-I", "-c", script),
        capture_output=True, check=False,
    )
    if result.returncode:
        if result.returncode == 126:
            raise RuntimeError("Authorization cancelled.")
        raise RuntimeError(result.stderr.decode(errors="replace").strip()[-600:] or "Cannot read the BIOS.")
    model, _, data = result.stdout.partition(b"\n")
    if len(data) != 16777216 or not model or len(model) > 100:
        raise ValueError("Incomplete BIOS read.")
    return model.decode("ascii"), data


def check_chip(kit: Path, revision: str = REVISION) -> ChipResult:
    status = boot_status()
    if not can_check(read_board_firmware(), status):
        raise RuntimeError("Check the board, tools and boot status again.")
    if revision == MASTAG and (problem := mastag_preflight(status)):
        raise RuntimeError(problem)
    verify_kit(kit, revision)
    chip, data = read_chip()
    backup, digest = save_backup(kit, data, "bios-backup")
    compatible, detail = compare_kit(kit, backup, revision)
    return ChipResult(chip, backup, compatible, detail, digest, revision)


def save_backup(kit: Path, data: bytes, prefix: str) -> tuple[Path, str]:
    """Create a private, durable snapshot without replacing an older copy."""
    if len(data) != 16777216:
        raise ValueError("Incomplete BIOS read.")
    stamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    descriptor, name = tempfile.mkstemp(prefix=f"{prefix}-{stamp}-", suffix=".rom", dir=kit)
    backup = Path(name)
    with os.fdopen(descriptor, "wb") as output:
        output.write(data)
        output.flush()
        os.fsync(output.fileno())
    digest = hashlib.sha256(data).hexdigest()
    if sha256_of(backup) != digest:
        raise ValueError("Backup verification failed.")
    _sync_directory(kit)
    return backup, digest


def verify_kit(kit: Path, revision: str = REVISION) -> None:
    for relative, size, digest in kit_files(revision):
        target = kit / relative
        if target.stat().st_size != size or sha256_of(target) != digest:
            raise ValueError(f"SHA-256 mismatch: {relative}")


def compare_kit(kit: Path, backup: Path, revision: str = REVISION) -> tuple[bool, str]:
    # Run Ciphay's pinned comparison without privileges or a write operation.
    image = kit / kit_files(revision)[0][0]
    with tempfile.TemporaryDirectory() as work:
        result = subprocess.run(
            ["/usr/bin/python3", "-I", str(kit / "tools/image.py"), "merge",
             str(backup), str(image), str(image), str(Path(work) / "candidate.rom")],
            capture_output=True, text=True, check=False,
        )
    return result.returncode == 0, result.stderr.strip() if result.returncode else ""


# Same layout and order as Ciphay's pinned tools/regions.txt and tools/flash.sh.
# Keep these fixed in the privileged program. Only the published ROM is accepted.
REGIONS = (
    ("trustlet", 0xa00000, 0xa21000),
    ("directory", 0x8e0000, 0x8e1000),
    ("modules", 0xae0000, 0xe00000),
    ("startup", 0xef8000, 0xf0a000),
)
FLASH_STEPS = ("read", "compare", *(f"{action}-{name}" for name, _, _ in REGIONS
                                      for action in ("write", "verify")), "final")

_WRITER = r"""
import hashlib

def deliver(chip, data, command, tmp):
    expected, expected_chip = sys.argv[1:3]
    if chip != expected_chip or hashlib.sha256(data).hexdigest() != expected:
        fail("The chip or BIOS changed since the backup. Check again.")
    image = sys.stdin.buffer.read(16777216)
    if len(image) != 16777216 or hashlib.sha256(image).hexdigest() != ROM_HASH:
        fail("Invalid firmware image")
    original = sys.stdin.buffer.read(16777217) if RESTORE else data
    if RESTORE and (len(original) != 16777216 or hashlib.sha256(original).hexdigest() != sys.argv[3]):
        fail("The original backup is invalid.")
    print("compare", flush=True)
    if data[40:44] != b"_FVH" or original[40:44] != b"_FVH":
        fail("Invalid settings area")
    variable = ((0, 0x20000), (0x9e0000, 0xa00000), (0xab1000, 0xab5000))
    allowed = variable + tuple((start, end) for _, start, end in REGIONS)
    for offset in range(0, len(data), 4096):
        block = original[offset:offset+4096]
        source = image[offset:offset+4096]
        if block != source and not any(a <= offset < b for a, b in allowed):
            fail("Incompatible BIOS block")
        if RESTORE and not any(a <= offset < b for a, b in allowed) and data[offset:offset+4096] != block:
            fail("The current chip differs outside the four recovery regions.")
        if 0xa00000 <= offset < 0xa21000 and block not in (source, b"\xff"*4096):
            fail("Incompatible fTPM area")
    candidate = bytearray(data)
    replacement = original if RESTORE else image
    for name, start, end in REGIONS:
        candidate[start:end] = replacement[start:end]
    layout = tmp / "regions.txt"
    layout.write_text("".join(f"{a:08x}:{b-1:08x} {name}\n" for name, a, b in REGIONS))
    target = tmp / "candidate.rom"
    target.write_bytes(candidate)
    command += ["-c", chip]
    for name, _, _ in REGIONS:
        select = command + ["-l", str(layout), "-i", name]
        for action, flags in (("write", ["-N", "-w"]), ("verify", ["-v"])):
            print(action + "-" + name, flush=True)
            with subprocess.Popen(select + flags + [str(target)], stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, errors="replace") as process:
                for line in process.stdout:
                    print("log:" + line.rstrip(), flush=True)
                if process.wait():
                    fail(f"flashrom failed: {action} {name} (code {process.returncode})")
    print("final", flush=True)
    final = tmp / "final.rom"
    with subprocess.Popen(command + ["-r", str(final)], stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, errors="replace") as process:
        for line in process.stdout:
            print("log:" + line.rstrip(), flush=True)
        if process.wait():
            fail("Final read failed")
    actual = final.read_bytes()
    if len(actual) != len(candidate):
        fail("Incomplete final read")
    for offset in range(0, len(actual), 4096):
        if not any(a <= offset < b for a, b in variable) and actual[offset:offset+4096] != candidate[offset:offset+4096]:
            fail("Final verification failed")
    print("complete", flush=True)
"""

_WRITER_BASE = _READER[:_READER.index("def deliver(")] + (
    f"ROM_HASH = {FILES[0][2]!r}\nREGIONS = {REGIONS!r}\n"
) + _WRITER + _READER[_READER.index('with open("/run/'):]


_FLASH = "RESTORE = False\n" + _WRITER_BASE
_RESTORE = "RESTORE = True\n" + _WRITER_BASE


@dataclass(frozen=True)
class FlashResult:
    success: bool
    writing_started: bool
    detail: str = ""
    snapshot: Path | None = None


def recovery_path() -> Path:
    root = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    return root / "bc250-control-center" / "firmware" / "pending.json"


@contextmanager
def recovery_lock():
    """Keep concurrent Desktop instances from replacing a pending backup."""
    folder = recovery_path().parent
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (folder / "operation.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("A BIOS operation is already in progress.") from error
        yield


def _sync_directory(folder: Path) -> None:
    directory = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def _boot_id() -> str:
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


def recovery_log() -> list[str]:
    path = recovery_path().with_suffix(".log")
    try:
        with path.open("rb") as stream:
            stream.seek(max(0, path.stat().st_size - 128 * 1024))
            return stream.read().decode("utf-8", errors="replace").splitlines()
    except OSError:
        return []


def _record_recovery(checked: ChipResult) -> None:
    """Publish the intent durably before launching the privileged writer."""
    path = recovery_path()
    record = {"revision": checked.revision, "boot": _boot_id(), "chip": checked.chip,
              "backup": str(checked.backup.absolute()), "sha256": checked.digest}
    path.with_suffix(".log").unlink(missing_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        json.dump(record, stream)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        os.link(temporary, path)
        _sync_directory(path.parent)
    finally:
        temporary.unlink(missing_ok=True)


def pending_recovery() -> ChipResult | None:
    """An interrupted operation is never resumed automatically."""
    path = recovery_path()
    if not path.exists():
        return None
    with recovery_lock():
        if not path.exists():
            return None
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
            backup = Path(record["backup"])
            digest = record["sha256"]
            chip = record["chip"]
            if (record["revision"] not in (REVISION, MASTAG) or record["boot"] != _boot_id()
                    or not backup.is_absolute() or not isinstance(chip, str)
                    or not isinstance(digest, str) or len(digest) != 64):
                raise ValueError("Recovery information does not match this boot or firmware revision.")
        except (KeyError, TypeError, json.JSONDecodeError) as error:
            raise ValueError("Invalid recovery information.") from error
        checked = ChipResult(chip, backup, True, digest=digest, revision=record["revision"])
        if not supported_board(read_board_firmware()):
            raise ValueError("The board does not match the pending recovery.")
        _verify_backup(checked)
        return checked


def _verify_backup(checked: ChipResult) -> None:
    if not checked.compatible or not checked.digest:
        raise ValueError("A compatible BIOS and a verified backup are required.")
    kit = checked.backup.parent
    verify_kit(kit, checked.revision)
    if checked.backup.is_symlink() or checked.backup.stat().st_size != 16777216:
        raise ValueError("Invalid original backup.")
    if sha256_of(checked.backup) != checked.digest or not compare_kit(kit, checked.backup, checked.revision)[0]:
        raise ValueError("The original backup has changed. Do not write to the chip.")


def install_firmware(checked: ChipResult, progress: Callable[[str], None]) -> FlashResult:
    """The GUI must explicitly confirm the verified backup before entering here."""
    return _write_firmware(checked, progress, restoring=False)


def restore_firmware(checked: ChipResult, progress: Callable[[str], None]) -> FlashResult:
    """Restore only the four changed regions from the original checked copy."""
    return _write_firmware(checked, progress, restoring=True)


def _write_firmware(checked: ChipResult, progress: Callable[[str], None], *, restoring: bool) -> FlashResult:
    with recovery_lock():
        return _run_writer(checked, progress, restoring=restoring)


def _run_writer(checked: ChipResult, progress: Callable[[str], None], *, restoring: bool) -> FlashResult:
    allowed = can_restore if restoring else can_check
    status = boot_status()
    if not restoring and checked.revision == MASTAG and (problem := mastag_preflight(status)):
        raise RuntimeError(problem)
    if not allowed(read_board_firmware(), status):
        raise ValueError("Check the board, tools and boot status again.")
    _verify_backup(checked)
    kit = checked.backup.parent
    marker = recovery_path()
    if restoring:
        record = json.loads(marker.read_text(encoding="utf-8"))
        if (record["revision"], record["boot"], record["backup"], record["sha256"], record["chip"]) != (
            checked.revision, _boot_id(), str(checked.backup.absolute()), checked.digest, checked.chip,
        ):
            raise ValueError("The selected backup does not match the interrupted installation.")
    elif marker.exists():
        raise RuntimeError("Resolve the pending BIOS recovery first.")
    image = (kit / kit_files(checked.revision)[0][0]).read_bytes()
    snapshot = None
    expected = checked.digest
    if restoring:
        progress("snapshot")
        chip, data = read_chip(restoring=True)
        if chip != checked.chip:
            raise ValueError("The chip model does not match the backup.")
        snapshot, expected = save_backup(kit, data, "bios-before-restore")
    writer = _RESTORE if restoring else _FLASH
    if checked.revision == MASTAG:
        # Only the pinned ROM changes. The privileged checks and write layout are identical.
        writer = writer.replace(f"ROM_HASH = {FILES[0][2]!r}", f"ROM_HASH = {MASTAG_FILES[0][2]!r}")
        if f"ROM_HASH = {MASTAG_FILES[0][2]!r}" not in writer:
            raise ValueError("The writer does not match the selected firmware.")
    argv = pkexec_argv("/usr/bin/pkexec", "/usr/bin/python3", "-I", "-c",
                       writer, expected, checked.chip, checked.digest)
    progress("read")
    with tempfile.TemporaryFile() as source, tempfile.TemporaryFile() as errors:
        source.write(image)
        if restoring:
            source.write(checked.backup.read_bytes())
        source.seek(0)
        if not restoring:
            _record_recovery(checked)
        log_path = marker.with_suffix(".log")
        with os.fdopen(os.open(log_path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600),
                       "a", encoding="utf-8") as log, subprocess.Popen(
            argv, stdin=source, stdout=subprocess.PIPE, stderr=errors, text=True
        ) as process:
            steps = []
            for line in process.stdout:
                step = line.strip()
                if step.startswith("log:") or step in FLASH_STEPS or step == "complete":
                    try:
                        log.write("".join(c for c in step.removeprefix("log:") if c.isprintable()) + "\n")
                        log.flush()
                    except OSError:
                        # A logging failure must never interrupt a region write.
                        pass
                if step.startswith("log:"):
                    progress(step)
                elif step in FLASH_STEPS or step == "complete":
                    steps.append(step)
                    progress(step)
            code = process.wait()
        errors.seek(0)
        detail = errors.read()[-800:].decode(errors="replace").strip()
    success = code == 0 and steps == [*FLASH_STEPS[1:], "complete"]
    if code == 126 and not steps:
        detail = "Authorization cancelled."
    elif not success and not detail:
        detail = f"Firmware operation stopped at {steps[-1] if steps else 'read'} (code {code})."
    started = any(step.startswith("write-") for step in steps)
    if detail:
        try:
            with log_path.open("a", encoding="utf-8") as log:
                log.write("".join(c for c in detail if c.isprintable()) + "\n")
        except OSError:
            pass
    if success or (not restoring and not started and code in (1, 126, 127)):
        marker.unlink()
        _sync_directory(marker.parent)
    return FlashResult(success, started or marker.exists(), detail, snapshot)
