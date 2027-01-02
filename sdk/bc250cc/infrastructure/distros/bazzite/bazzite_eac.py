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
BAZZITE_ANTICHEAT_JUST = Path("/usr/share/ublue-os/just/96-bazzite-anticheat.just")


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
    """Build Bazzite's official ujust check-anticheat command with rpm-ostree fallback for older images."""
    key = str(action or "").strip().lower()
    commands = {
        "enable": "ujust check-anticheat --set-kargs",
        "revert": "ujust check-anticheat --unset-kargs",
        "status": "ujust check-anticheat",
    }
    if key not in commands:
        raise ValueError(f"Unsupported Bazzite EAC action: {action}")
    just_file = str(BAZZITE_ANTICHEAT_JUST)
    if key == "enable":
        return (
            "set -euo pipefail\n"
            "if ! command -v ujust >/dev/null 2>&1; then\n"
            "  echo 'ERROR: ujust is not available on this system.' >&2\n"
            "  exit 1\n"
            "fi\n"
            f"if [ -r '{just_file}' ] && ! grep -q -- '--set-kargs' '{just_file}'; then\n"
            "  if [ \"$(cat /sys/class/tpm/tpm0/tpm_version_major 2>/dev/null || true)\" != 2 ]; then\n"
            "    echo 'ERROR: Easy Anti-Cheat Linux v2 requires TPM 2.0, IOMMU and Secure Boot (such as the Ciphay or MastaG P3.00 BIOS).' >&2\n"
            "    exit 1\n"
            "  fi\n"
            "  bc250_efi=/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c\n"
            "  if [ -r \"$bc250_efi\" ] && [ \"$(od -An -tu1 -j4 -N1 \"$bc250_efi\" | tr -d ' ')\" = 0 ]; then\n"
            "    echo 'ERROR: Bazzite requires Secure Boot before enabling EAC boot arguments.' >&2\n"
            "    echo 'Follow the Bazzite Secure Boot guide. Enroll the distribution key if needed, enable Secure Boot and check again.' >&2\n"
            "    exit 1\n"
            "  fi\n"
            "  echo '[INFO] This Bazzite build predates ujust check-anticheat --set-kargs; applying official EAC Linux v2 arguments directly via rpm-ostree kargs.'\n"
            "  command -v rpm-ostree >/dev/null 2>&1 || { echo 'ERROR: rpm-ostree is not available on this system.' >&2; exit 1; }\n"
            "  bc250_next_kargs=\"$(rpm-ostree kargs)\"\n"
            "  for bc250_off in iommu=off amd_iommu=off intel_iommu=off; do\n"
            "    case \" $bc250_next_kargs \" in\n"
            "      *\" $bc250_off \"*) echo \"ERROR: IOMMU is disabled via $bc250_off in kernel arguments. Remove it and enable IOMMU first.\" >&2; exit 1 ;;\n"
            "    esac\n"
            "  done\n"
            "  sudo rpm-ostree kargs \\\n"
            "    --delete-if-present=iommu=pt \\\n"
            "    --delete-if-present=iommu.passthrough=1 \\\n"
            "    --delete-if-present=amd_iommu=pt \\\n"
            "    --delete-if-present=lockdown=confidentiality \\\n"
            "    --append-if-missing=lockdown=integrity \\\n"
            "    --append-if-missing=iommu.passthrough=0 \\\n"
            "    --append-if-missing=intel_iommu=on \\\n"
            "    --append-if-missing=sysctl.kernel.kexec_load_disabled=1\n"
            "  echo 'OK: staged Easy Anti-Cheat Linux v2 kernel arguments via rpm-ostree kargs. Reboot to apply.'\n"
            "  exit 0\n"
            "fi\n"
            "bc250_rc=0\n"
            f"{commands[key]} || bc250_rc=$?\n"
            "if [ \"$bc250_rc\" -ne 0 ]; then\n"
            "  echo '' >&2\n"
            "  if [ \"$(cat /sys/class/tpm/tpm0/tpm_version_major 2>/dev/null || true)\" != 2 ]; then\n"
            "    echo 'ERROR: Easy Anti-Cheat Linux v2 requires TPM 2.0, IOMMU and Secure Boot (such as the Ciphay or MastaG P3.00 BIOS).' >&2\n"
            "    exit \"$bc250_rc\"\n"
            "  fi\n"
            "  bc250_efi=/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c\n"
            "  if [ -r \"$bc250_efi\" ] && [ \"$(od -An -tu1 -j4 -N1 \"$bc250_efi\" | tr -d ' ')\" = 0 ]; then\n"
            "    echo 'ERROR: Bazzite requires Secure Boot before enabling EAC boot arguments.' >&2\n"
            "    echo 'Follow the Bazzite Secure Boot guide. Enroll the distribution key if needed, enable Secure Boot and check again.' >&2\n"
            "    exit \"$bc250_rc\"\n"
            "  fi\n"
            "  echo 'NOTE: If ujust check-anticheat --set-kargs refused because mokutil cannot read EFI variables (duplicate ConOut/ConIn NVRAM entries), unsigned BC-250 sensor modules tainted this boot, or pkexec failed in Game Mode, open Additional settings -> Boot parameters in Control Center to enable lockdown=integrity, iommu.passthrough=0, intel_iommu=on and sysctl.kernel.kexec_load_disabled=1 via rpm-ostree kargs.' >&2\n"
            "  exit \"$bc250_rc\"\n"
            "fi\n"
        )
    if key == "revert":
        return (
            "set -euo pipefail\n"
            "if ! command -v ujust >/dev/null 2>&1; then\n"
            "  echo 'ERROR: ujust is not available on this system.' >&2\n"
            "  exit 1\n"
            "fi\n"
            f"if [ -r '{just_file}' ] && ! grep -q -- '--unset-kargs' '{just_file}'; then\n"
            "  echo '[INFO] This Bazzite build predates ujust check-anticheat --unset-kargs; removing EAC Linux v2 arguments directly via rpm-ostree kargs.'\n"
            "  command -v rpm-ostree >/dev/null 2>&1 || { echo 'ERROR: rpm-ostree is not available on this system.' >&2; exit 1; }\n"
            "  bc250_next_kargs=\"$(rpm-ostree kargs)\"\n"
            "  bc250_intel=(--delete-if-present=intel_iommu=on)\n"
            "  case \" $bc250_next_kargs \" in\n"
            "    *' rd.driver.pre=vfio-pci '*|*' vfio_pci.ids='*)\n"
            "      bc250_intel=()\n"
            "      echo '[INFO] Keeping intel_iommu=on for VFIO.' ;;\n"
            "  esac\n"
            "  sudo rpm-ostree kargs \\\n"
            "    --delete-if-present=lockdown=integrity \\\n"
            "    --delete-if-present=iommu.passthrough=0 \\\n"
            "    \"${bc250_intel[@]}\" \\\n"
            "    --delete-if-present=sysctl.kernel.kexec_load_disabled=1\n"
            "  echo 'OK: removed Easy Anti-Cheat Linux v2 kernel arguments via rpm-ostree kargs. Reboot to apply.'\n"
            "  exit 0\n"
            "fi\n"
            f"{commands[key]}\n"
        )
    return (
        "set -euo pipefail\n"
        "if ! command -v ujust >/dev/null 2>&1; then\n"
        "  echo 'ERROR: ujust is not available on this system.' >&2\n"
        "  exit 1\n"
        "fi\n"
        f"{commands[key]}\n"
    )
