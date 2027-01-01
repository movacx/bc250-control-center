"""CachyOS Easy Anti-Cheat (Linux v2) signed kernel setup and one-time boot."""

from __future__ import annotations

import platform
import shutil
from pathlib import Path

from bc250cc.application.firmware.secure_boot import iommu_fix_status

PACMAN_LOCAL_DIR = Path("/var/lib/pacman/local")
MODULES_DIR = Path("/usr/lib/modules")
TPM_VERSION_PATH = Path("/sys/class/tpm/tpm0/tpm_version_major")
EFIVARS_DIR = Path("/sys/firmware/efi/efivars")


def cachyos_eac_supported(*, distro_id: str, family: str) -> bool:
    """Return True on CachyOS hosts (or when eac-setup is present)."""
    distro = str(distro_id or "").strip().lower()
    fam = str(family or "").strip().lower()
    return distro == "cachyos" or fam == "cachyos" or bool(shutil.which("eac-setup"))


def _eac_kernel_installed() -> bool:
    if PACMAN_LOCAL_DIR.is_dir():
        for entry in PACMAN_LOCAL_DIR.iterdir():
            name = entry.name
            if name.startswith("linux-cachyos-eac-") and not name.startswith(
                ("linux-cachyos-eac-headers-", "linux-cachyos-eac-nvidia-", "linux-cachyos-eac-zfs-", "linux-cachyos-eac-r8125-")
            ):
                return True
    if MODULES_DIR.is_dir():
        for entry in MODULES_DIR.iterdir():
            if entry.name.endswith("-cachyos-eac"):
                return True
    return False


def _tpm2_ready() -> bool:
    try:
        return TPM_VERSION_PATH.read_text(encoding="utf-8", errors="ignore").strip() == "2"
    except OSError:
        return False


def _secure_boot_enabled() -> bool:
    if not EFIVARS_DIR.is_dir():
        return False
    for path in EFIVARS_DIR.glob("SecureBoot-*"):
        try:
            raw = path.read_bytes()
            if len(raw) >= 5:
                return raw[4] == 1
        except OSError:
            continue
    return False


def cachyos_eac_state(*, distro_id: str, family: str) -> dict:
    """Probe the local CachyOS Easy Anti-Cheat kernel state without subprocesses."""
    supported = cachyos_eac_supported(distro_id=distro_id, family=family)
    release = platform.release()
    kernel_active = "cachyos-eac" in release.lower()
    kernel_installed = kernel_active or (supported and _eac_kernel_installed())
    eac_setup_available = bool(shutil.which("eac-setup"))
    eac_status_available = bool(shutil.which("eac-status"))
    tpm_ready = _tpm2_ready()
    secure_boot_enabled = _secure_boot_enabled()
    iommu_active = bool(iommu_fix_status().iommu_active)
    return {
        "supported": supported,
        "eac_setup_available": eac_setup_available,
        "eac_status_available": eac_status_available,
        "kernel_installed": kernel_installed,
        "kernel_active": kernel_active,
        "kernel_release": release,
        "tpm_ready": tpm_ready,
        "secure_boot_enabled": secure_boot_enabled,
        "iommu_active": iommu_active,
    }


def build_cachyos_eac_command(action: str) -> str:
    """Build the shell workflow for CachyOS's official eac-setup / eac-status tools."""
    key = str(action or "").strip().lower()
    if key == "setup":
        return (
            "set -euo pipefail\n"
            "if ! command -v eac-setup >/dev/null 2>&1; then\n"
            "  echo 'Installing cachyos-settings (provides eac-setup and eac-status)...'\n"
            "  sudo pacman -Syu --needed cachyos-settings\n"
            "fi\n"
            "sudo eac-setup\n"
        )
    if key == "boot":
        return (
            "set -euo pipefail\n"
            "if ! command -v eac-setup >/dev/null 2>&1; then\n"
            "  echo 'ERROR: eac-setup is not installed. Run Install / repair EAC kernel first.' >&2\n"
            "  exit 1\n"
            "fi\n"
            "sudo eac-setup boot\n"
        )
    if key == "status":
        return (
            "set -euo pipefail\n"
            "if ! command -v eac-status >/dev/null 2>&1; then\n"
            "  echo 'ERROR: eac-status is not installed. Run Install / repair EAC kernel first.' >&2\n"
            "  exit 1\n"
            "fi\n"
            "sudo eac-status\n"
        )
    raise ValueError(f"Unsupported CachyOS EAC action: {action}")
