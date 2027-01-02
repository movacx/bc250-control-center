"""The Linux BIOS workflow for frontends that run each operation in a separate process."""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path

from bc250cc.application.firmware import secure_boot as bios
from bc250cc.application.firmware.guide import CIPHAY_URL as PROJECT

WRITE_ACTIONS = {"install": "FLASH", "restore": "RESTORE"}
CHECK_NOTICE = "Control Center will verify the files, ask for administrator access and read the chip twice. It will save a backup only if both reads match."
SIGN_NOTICE = "Runs sbctl create-keys, sbctl enroll-keys -m and signs your bootloader/kernel in the embedded terminal. Secure Boot stays off until you enable it in the BIOS."


def _iommu_step(fix: bios.IommuFixStatus, boot: bios.BootStatus) -> str:
    if not fix.iommu_known:
        return "Check GPU IOMMU status"
    if fix.state == "not-installed":
        if fix.iommu_active and boot.iommu == "identity" and boot.gpu_driver == "amdgpu":
            return "Ready · GPU in identity mode"
        return ("Disable IOMMU and restart first" if fix.iommu_active
                else "Install fix before enabling BIOS IOMMU")
    if fix.state == "pending-reboot":
        return "Restart with IOMMU still off"
    if fix.state == "failed":
        return "Leave IOMMU off and inspect service"
    if fix.iommu_active:
        return "Ready · GPU in identity mode" if boot.iommu == "identity" else "Check GPU group before continuing"
    return "Enable AMD CBS › NB Configuration › IOMMU"


def _signer_hint(signer: bios.SecureBootSetupStatus, boot: bios.BootStatus, fix: bios.IommuFixStatus) -> str:
    if signer.uses_distribution_keys:
        if signer.distribution == "bazzite":
            return "Use Bazzite’s Secure Boot guide to enroll its key with ujust enroll-secure-boot-key. EAC requires distribution-managed keys."
        if signer.distribution == "steamos":
            return "SteamOS has no verified EAC Linux v2 setup on the BC-250."
        return "Use the distribution’s signed boot chain. Personal sbctl keys do not meet EAC requirements."
    if not signer.sbctl_available:
        return "Install sbctl with your distribution’s package manager to manage Secure Boot keys."
    if boot.secure_boot:
        return "Secure Boot is active on this boot."
    if boot.secure_boot is None or signer.setup_mode is None:
        return "Check Secure Boot and Setup Mode in the BIOS before enrolling keys."
    if not bios.iommu_ready_for_secure_boot(fix, boot):
        return "Install the IOMMU fix above first so the updated initramfs is included before signing."
    if signer.setup_mode is False:
        return "In BIOS › Security › Secure Boot, switch to Custom › Reset To Setup Mode before enrolling keys."
    return "Enroll keys (keeping Microsoft keys) and sign boot, then enable Security › Secure Boot in the BIOS."


def _receipt() -> Path:
    return bios.recovery_path().with_name("checked.json")


def _reference(checked: bios.ChipResult) -> str:
    # Bind confirmation to this exact read, even when two backups have the same bytes.
    return hashlib.sha256(f"{checked.revision}:{checked.backup}:{checked.digest}:{bios._boot_id()}".encode()).hexdigest()


def _checked() -> bios.ChipResult | None:
    path = _receipt()
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["boot"] != bios._boot_id() or data["revision"] != bios.REVISION:
            return None
        backup = Path(data["backup"])
        if not backup.is_absolute() or not backup.name.startswith("bios-backup-"):
            raise ValueError("Invalid backup path.")
        return bios.ChipResult(data["chip"], backup, data["compatible"], data["detail"], data["digest"])
    except (KeyError, TypeError, json.JSONDecodeError) as error:
        raise ValueError("Invalid BIOS check result.") from error


def _save(checked: bios.ChipResult) -> None:
    path = _receipt()
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        json.dump({"boot": bios._boot_id(), "revision": bios.REVISION, "chip": checked.chip,
                   "backup": str(checked.backup), "compatible": checked.compatible,
                   "detail": checked.detail, "digest": checked.digest}, stream)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def status(board, store) -> dict:
    boot = bios.boot_status()
    missing = bios.missing_tools()
    plan = bios.package_plan(missing)
    fix = bios.iommu_fix_status(status=boot)
    signer = bios.secure_boot_setup_status()
    result = {
        "title": bios.TITLE, "project": PROJECT, "revision": bios.REVISION[:7],
        "board": board.board, "version": board.version, "supported": bios.supported_board(board),
        "security": [{"label": title, "value": value, "detail": detail}
                     for _, title, value, detail in boot.security_rows()],
        "secure_boot": boot.secure_boot, "lockdown": boot.lockdown, "driver": boot.gpu_driver, "missing": list(missing),
        "command": plan.command if plan else "", "restart": bool(plan and plan.reboot),
        "can_restore": bios.can_restore(board, boot),
        "can_check": bios.can_check(board, boot), "fix": fix.state, "can_change_fix": fix.can_remove,
        "can_sign": (boot.secure_boot is False and signer.setup_mode is True
                     and not signer.uses_distribution_keys and bios.iommu_ready_for_secure_boot(fix, boot)),
        "fix_step": _iommu_step(fix, boot), "signer_hint": _signer_hint(signer, boot, fix),
        "fix_notice": (
            "Keep IOMMU disabled in the BIOS while removing this fix." if fix.state != "not-installed" else
            "After this finishes with OK, restart once with IOMMU still off and verify 'Active' before enabling IOMMU in the BIOS."
            if fix.atomic_or_fedora else
            "Keep IOMMU disabled in the BIOS until this finishes with OK, then enable AMD CBS › NB Configuration › IOMMU."
        ),
        "bootloader": signer.bootloader, "setup_mode": signer.setup_mode,
        "distribution_keys": signer.uses_distribution_keys, "distribution": signer.distribution,
        "sbctl": signer.sbctl_available, "sbctl_command": signer.sbctl_plan.command if signer.sbctl_plan else "",
        "cached": all(store.is_cached(source) for source in bios.sources()),
        "folder": str(bios.recovery_path().parent), "pending": bios.recovery_path().exists(),
        "error": "", "backup": "", "reference": "", "compatible": False,
        "has_log": bios.recovery_path().with_suffix(".log").is_file(),
    }
    try:
        checked = bios.pending_recovery() if result["pending"] else _checked()
        if checked:
            if checked.backup.is_symlink() or not checked.backup.is_file():
                raise ValueError("The original backup has changed. Do not write to the chip.")
            if checked.revision == bios.MASTAG:
                result.update(title=bios.MASTAG_TITLE, project=bios.MASTAG_URL, revision=bios.MASTAG,
                              can_check=False, can_change_fix=False, can_sign=False)
            result.update(backup=str(checked.backup), chip=checked.chip, compatible=checked.compatible,
                          detail=checked.detail, reference=_reference(checked))
    except (OSError, ValueError, RuntimeError) as error:
        result["error"] = str(error)
        result["can_check"] = result["can_restore"] = False
    return result


def check(store, folder: Path | None = None) -> str:
    with bios.recovery_lock():
        if bios.recovery_path().exists():
            raise RuntimeError("Resolve the pending BIOS recovery first.")
        if not bios.can_check(bios.read_board_firmware(), bios.boot_status()):
            raise RuntimeError("Check the board, tools and boot status again.")
        _receipt().unlink(missing_ok=True)
        kit = bios.prepare(folder or bios.recovery_path().parent, store)
        checked = bios.check_chip(kit)
        _save(checked)
        return f"{checked.chip} · {checked.detail}\n{checked.backup}"


def write(action: str, reference: str, confirmation: str) -> str:
    if action not in WRITE_ACTIONS or confirmation != WRITE_ACTIONS[action]:
        raise ValueError("Invalid firmware confirmation.")
    restoring = action == "restore"
    checked = bios.pending_recovery() if restoring else _checked()
    if not checked or not checked.compatible or _reference(checked) != reference:
        raise ValueError("The verified backup has changed. Check the chip again.")
    if not restoring:
        if not bios.can_check(bios.read_board_firmware(), bios.boot_status()):
            raise RuntimeError("Check the board, tools and boot status again.")
        _receipt().unlink(missing_ok=True)
    operation = bios.restore_firmware if restoring else bios.install_firmware
    result = operation(checked, lambda step: print(step.removeprefix("log:"), flush=True))
    if not result.success:
        if result.writing_started or restoring:
            raise RuntimeError(f"{result.detail} Keep the board powered on. Open Firmware to resume recovery.")
        raise RuntimeError(result.detail)
    if checked.revision == bios.MASTAG:
        return "Shut down and unplug power for 10 seconds. Check GPU temperature before playing."
    return "Power off completely, then turn the board back on."


def configure(action: str, store):
    if bios.recovery_path().exists():
        raise RuntimeError("Resolve the pending BIOS recovery first.")
    if not bios.supported_board(bios.read_board_firmware()):
        raise RuntimeError("Checking requires an AMD BC-250 with P3.00.")
    if action == "tools":
        plan = bios.package_plan(bios.missing_tools())
        if not plan:
            raise RuntimeError("No automatic installation is available.")
        return bios.install_tools(plan)
    if action in ("iommu-install", "iommu-remove"):
        return bios.run_iommu_action(action.removeprefix("iommu-"), store)
    if action in ("install-sbctl", "verify", "enroll-and-sign"):
        return bios.run_secure_boot_action(action)
    raise ValueError("Unsupported firmware action.")
