"""Bazzite Easy Anti-Cheat (Linux v2) official ujust helper."""

from __future__ import annotations

import shutil
from pathlib import Path

REQUIRED_KARGS = (
    "lockdown=integrity",
    "iommu.passthrough=0",
    "intel_iommu=on",
    "sysctl.kernel.kexec_load_disabled=1",
)
PROC_CMDLINE = Path("/proc/cmdline")


def bazzite_eac_supported(*, distro_id: str, family: str) -> bool:
    """Return True on Bazzite hosts."""
    return str(distro_id or "").strip().lower() == "bazzite" or str(family or "").strip().lower() == "bazzite"


def _cmdline_tokens(proc_cmdline: Path = PROC_CMDLINE) -> set[str]:
    try:
        return set(proc_cmdline.read_text(encoding="utf-8", errors="ignore").split())
    except OSError:
        return set()


def bazzite_eac_state(*, distro_id: str, family: str, proc_cmdline: Path = PROC_CMDLINE) -> dict:
    """Probe Bazzite's EAC kargs and ujust availability without subprocesses."""
    supported = bazzite_eac_supported(distro_id=distro_id, family=family)
    tokens = _cmdline_tokens(proc_cmdline)
    active = all(arg in tokens for arg in REQUIRED_KARGS)
    return {
        "supported": supported,
        "ujust_available": bool(shutil.which("ujust")),
        "kargs_active": active,
        "missing_kargs": [arg for arg in REQUIRED_KARGS if arg not in tokens],
    }


def build_bazzite_eac_command(action: str) -> str:
    """Build Bazzite's official ujust check-anticheat command."""
    key = str(action or "").strip().lower()
    commands = {
        "enable": "ujust check-anticheat --set-kargs",
        "revert": "ujust check-anticheat --unset-kargs",
        "status": "ujust check-anticheat",
    }
    if key not in commands:
        raise ValueError(f"Unsupported Bazzite EAC action: {action}")
    return (
        "set -euo pipefail\n"
        "if ! command -v ujust >/dev/null 2>&1; then\n"
        "  echo 'ERROR: ujust is not available on this system.' >&2\n"
        "  exit 1\n"
        "fi\n"
        f"{commands[key]}\n"
    )
