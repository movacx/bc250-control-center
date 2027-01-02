"""The BIOS this computer runs now, as its firmware reports it through DMI.

World-readable and cheap. DMI cannot tell a modded P3.00 from the stock one:
both report "P3.00". :func:`identify_installed_bios` adds what else the
running system gives away without root, and says which of it it used.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

from bc250cc.shared.paths import state_root

DMI_ROOT = Path("/sys/class/dmi/id")
EFIVARS_ROOT = Path("/sys/firmware/efi/efivars")
TPM_ROOT = Path("/sys/class/tpm")

# The VRAM carve-out is deliberately not evidence: the CMOS UMA_SIZE write
# (fanoush/bc250_memcfg, and this application's VRAM setting) sets any size
# on ASRock's own P3.00 and P5.00, so a large VRAM says nothing about which
# image is flashed. Nor are eight running cores: the SMU core unlock and its
# EFI shim bring them back on stock firmware too.
#: Where the firmware page notes the kit it last wrote.
KIT_RECORD_NAME = "firmware-kit.json"


@dataclass(frozen=True)
class BoardFirmware:
    board: str = ""
    vendor: str = ""
    version: str = ""
    date: str = ""

    @property
    def is_bc250(self) -> bool:
        return "bc-250" in self.board.lower() or "bc250" in self.board.lower()


@dataclass(frozen=True)
class InstalledBios:
    """What is known about the firmware image the board runs."""

    #: As DMI reports it: "P3.00".
    version: str = ""
    #: "ASRock", "Chipset Menu", "MeiMeiDXE v3", or "" when DMI's version is
    #: shared by images nothing here can tell apart.
    variant: str = ""
    #: The catalog family, when the variant is known.
    family: str = ""
    #: One sentence: how the variant was told, or why it could not be.
    evidence: str = ""


def _read(root: Path, name: str) -> str:
    try:
        return (root / name).read_text(encoding="utf-8", errors="ignore").strip()
    except OSError:
        return ""


def read_board_firmware(root: Path = DMI_ROOT) -> BoardFirmware:
    return BoardFirmware(
        board=_read(root, "board_name") or _read(root, "product_name"),
        vendor=_read(root, "bios_vendor"),
        version=_read(root, "bios_version"),
        date=_read(root, "bios_date"),
    )


def _major(version: str) -> str:
    """"P3.00", "p3.0" and "P3" are the same release: "P3"."""
    text = str(version or "").strip().upper()
    return text.split(".", 1)[0]


def kit_record_path() -> Path:
    return state_root() / "bc250-control-center" / KIT_RECORD_NAME


def record_prepared_kit(family: str, version: str, board_version: str, path: Path | None = None) -> None:
    """Note the image a USB was just prepared with, and the BIOS seen then.

    If DMI later reports the kit's version where it reported another one,
    that USB is what was flashed: nothing else changes a BIOS version.
    """
    target = path or kit_record_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(".tmp")
    temporary.write_text(
        json.dumps({"family": str(family), "version": str(version), "seen": str(board_version)}),
        encoding="utf-8",
    )
    os.replace(temporary, target)


def load_prepared_kit(path: Path | None = None) -> dict[str, str]:
    try:
        payload = json.loads((path or kit_record_path()).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(payload, dict):
        return {}
    return {key: str(payload.get(key) or "") for key in ("family", "version", "seen")}


def efi_variable_names(root: Path = EFIVARS_ROOT) -> tuple[str, ...]:
    """The names alone: listing the directory needs no privilege."""
    try:
        return tuple(sorted(entry.name for entry in root.iterdir()))
    except OSError:
        return ()


def read_tpm_version(root: Path = TPM_ROOT) -> str:
    """Major TPM version reported by sysfs, or an empty string."""
    try:
        for device in sorted(root.glob("tpm[0-9]*")):
            version = _read(device, "tpm_version_major")
            if version in {"1", "2"}:
                return version
    except OSError:
        pass
    return ""


_STOCK = {
    "P2": ("p2-stock", "ASRock"),
    "P5": ("p5-stock", "ASRock"),
}
_P3_VARIANTS = {
    "p3-stock": "ASRock",
    "p3-chipset-menu": "Chipset Menu",
    "meimeidxe-v3": "MeiMeiDXE v3",
    "bc250-native": "BC250 Native",
    "p3-ftpm-secureboot": "fTPM 2.0 & Secure Boot",
    "p3-mastag": "MastaG · fTPM 2.0",
}

# MastaG combines Ciphay's fTPM with MeiMeiDXE v3. NVRAM can survive a
# flash, so a single MeiMei variable is not enough to identify the image.
_FTPM_VARIABLE = "ftpmestado-5b2c0f7e-3a41-4c7e-9d15-bc250f796001"
_MEIMEI_GUID = "49cc168d-e8b0-4613-a807-16969986726f"
_MASTAG_VARIABLES = {
    f"meimeidxev3{setting}var-{_MEIMEI_GUID}" for setting in ("cu", "smupatch", "smuunlock", "core")
}


def identify_installed_bios(
    board: BoardFirmware,
    *,
    efi_variables: tuple[str, ...] = (),
    prepared_kit: dict[str, str] | None = None,
    tpm_version: str = "",
) -> InstalledBios:
    """Name the image as far as the evidence goes, and never further."""
    version = board.version.strip()
    if not version:
        return InstalledBios(evidence="The firmware did not report a BIOS version.")
    major = _major(version)
    if major in _STOCK:
        family, variant = _STOCK[major]
        # No mod is built on these two, so the version alone settles it.
        return InstalledBios(version, variant, family, "Only ASRock publishes this version.")
    if major != "P3":
        return InstalledBios(version, evidence="Not a version any known BC-250 image reports.")

    if tpm_version == "2":
        names = {name.lower() for name in efi_variables}
        if board.is_bc250 and _FTPM_VARIABLE in names:
            if _MASTAG_VARIABLES <= names:
                return InstalledBios(
                    version, _P3_VARIANTS["p3-mastag"], "p3-mastag",
                    "TPM 2.0 and the MeiMeiDXE v3 CU, core and SMU settings match MastaG. "
                    "EFI settings can persist after a firmware change.",
                )
            if not any(name.startswith("meimeidxe") for name in names):
                return InstalledBios(
                    version, _P3_VARIANTS["p3-ftpm-secureboot"], "p3-ftpm-secureboot",
                    "TPM 2.0 and the fTPM EFI variable match Ciphay.",
                )
        return InstalledBios(
            version, "fTPM 2.0", evidence="TPM 2.0 is active, but the BIOS variant could not be confirmed.",
        )

    # MeiMeiDXE v3 keeps its menu in EFI variables of its own, named
    # MeiMeiDXEv3CoreVar, MeiMeiDXEv3SmuUnlockVar... under the vendor GUID
    # 49cc168d-e8b0-4613-a807-16969986726f (read on a flashed board). Their
    # names are world-readable; their contents are not needed.
    # onlinermm's BC250 Native is built on MeiMeiDXE and keeps those same names.
    # Its own variable (Bc250GpuConfig) has no runtime attribute, so Linux never
    # sees it: only the USB prepared here can tell the two apart.
    kit = prepared_kit or {}
    changed_to_kit = (
        kit.get("family") in _P3_VARIANTS
        and _major(kit.get("version", "")) == "P3"
        and kit.get("seen")
        and _major(kit["seen"]) != "P3"
    )
    if any(name.lower().startswith("meimeidxe") for name in efi_variables) and not (
        changed_to_kit and kit["family"] == "bc250-native"
    ):
        return InstalledBios(
            version, _P3_VARIANTS["meimeidxe-v3"], "meimeidxe-v3",
            "The firmware keeps MeiMeiDXE's own settings variable.",
        )
    if changed_to_kit:
        return InstalledBios(
            version, _P3_VARIANTS[kit["family"]], kit["family"],
            "This board changed to P3.00 after this application prepared that USB.",
        )
    return InstalledBios(
        version,
        evidence=(
            "ASRock's P3.00, the Chipset Menu mod and MeiMeiDXE report the same "
            "version, and nothing readable without root tells them apart."
        ),
    )


def read_installed_bios(
    *,
    dmi_root: Path = DMI_ROOT,
    efivars_root: Path = EFIVARS_ROOT,
    kit_path: Path | None = None,
    tpm_root: Path | None = None,
) -> InstalledBios:
    effective_tpm_root = (
        tpm_root if tpm_root is not None
        else (TPM_ROOT if dmi_root == DMI_ROOT else dmi_root.parent / "tpm")
    )
    return identify_installed_bios(
        read_board_firmware(dmi_root),
        efi_variables=efi_variable_names(efivars_root),
        prepared_kit=load_prepared_kit(kit_path),
        tpm_version=read_tpm_version(effective_tpm_root),
    )
