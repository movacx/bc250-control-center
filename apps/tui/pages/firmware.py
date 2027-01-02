"""Firmware (BIOS): the board, the catalog and the USB update kit."""

from __future__ import annotations

from pathlib import Path

from bc250cc.application.firmware import (
    firmware_snapshot,
    firmware_store,
    linux_session,
    prepare_update_usb,
)
from bc250cc.application.firmware.guide import MANUAL_STEPS, RECOVERY_NOTES
from bc250cc.domain.firmware.catalog import FIRMWARE_FAMILIES
from bc250cc.domain.firmware.usb import format_size

from ..content import Choice, Field, Gap, Heading, Note
from ..i18n import tr
from .base import Page, guarded


class FirmwarePage(Page):
    key = "firmware"
    title = "Firmware (BIOS)"
    interval = 6.0

    def load(self, ctx):
        snapshot = firmware_snapshot()
        return {"board": snapshot.board, "installed": snapshot.installed, "drives": list(snapshot.drives),
                "linux": linux_session.status(snapshot.board, firmware_store())}

    def build(self, ctx, data, tab, ui):
        if not data:
            return [Note(ctx.page_error.get(self.key) or tr("Waiting for data…"), "dim")]
        board, installed, drives = data["board"], data["installed"], data["drives"]
        out = [
            Heading(tr("Firmware")),
            Field(tr("Board"), board.board or "--", "ok" if board.is_bc250 else "warn"),
            Field(tr("Vendor"), board.vendor or "--"),
            Field(tr("Version"), f"{board.version or '--'}  {board.date}".strip()),
        ]
        if installed.variant:
            out.append(Field(tr("Firmware"), installed.variant))
        if installed.evidence:
            out.append(Note(tr(installed.evidence), "dim"))
        if data.get("linux"):
            out.extend(self._linux(data["linux"]))
            if data["linux"]["pending"]:
                return out
        out += [Gap(), Heading(tr("USB drives"))]
        if not drives:
            out.append(Note(tr("Not detected"), "dim"))
        for drive in drives:
            blocker = drive.blocker()
            out.append(Field(drive.display_name, f"{format_size(drive.size)}  {tr(blocker) if blocker else tr('Ready')}",
                             "bad" if blocker else "ok"))
        out += [Gap(), Heading(tr("Erase and prepare"))]
        for family in FIRMWARE_FAMILIES:
            def prepare(ui_, family=family):
                self._prepare(ctx, ui_, family, drives)

            out.append(Choice(family.title, prepare, f"{family.version} · {tr('Recommended')}" if family.recommended else family.version,
                              tone="ok" if family.recommended else ""))
        return out

    @staticmethod
    def _linux(state):
        def configure(ui, action, title, message):
            if ui.confirm(message, danger=action in {"enroll-and-sign", "iommu-install", "iommu-remove"}):
                guarded(ui, title, lambda: linux_session.configure(action, firmware_store()))

        def check(ui):
            destination = ui.ask_text(tr("Backup folder"), state["folder"])
            if not destination:
                return
            folder = Path(destination).expanduser()
            if not folder.is_dir() and folder != Path(state["folder"]):
                ui.notify(tr("Not available here"), "warn")
                return
            if ui.confirm(f"{tr(linux_session.CHECK_NOTICE)}\n{folder}\n{tr('Use the regular kernel with Secure Boot off.')}"):
                guarded(ui, tr("Check chip and back up"), lambda: linux_session.check(firmware_store(), folder))

        def write(ui, action):
            word = linux_session.WRITE_ACTIONS[action]
            label = tr("Restore backup" if action == "restore" else "Install firmware")
            if action == "restore":
                warning = tr("Keep the board powered on. Control Center will save the current chip separately, then restore the four regions from your original backup and verify them.")
                notice = tr("You may be asked to authorize reading and writing separately. Type RESTORE to confirm.")
            else:
                warning = tr("This writes four BIOS regions. A power loss may prevent booting. Keep the board powered on until verification ends.")
                notice = tr("Copy the backup to another device and have a 3.3 V SPI programmer ready. Suspend BitLocker if used. Type FLASH to confirm.")
            if not ui.confirm(f"{label}\n{state['chip']}\n{state['backup']}\n{warning}\n{notice}", danger=True):
                return
            if ui.ask_text(f"{tr('Confirm')} · {word}") == word:
                guarded(ui, label, lambda: linux_session.write(action, state["reference"], word), protected=True)

        mastag = state.get("revision") == linux_session.bios.MASTAG
        author = "MastaG" if mastag else "Ciphay"
        out = [Gap(), Heading(state["title"]), Field(tr("Project"), author + " · " + state["revision"]),
               Field(tr("Tools"), ", ".join(state["missing"]) or tr("Available")),
               Heading(tr("Current boot"))]
        for row in state["security"]:
            out.append(Field(tr(row["label"]), " · ".join(filter(None, (tr(row["value"]), row["detail"])))))
        out.extend([Field(tr("Kernel lockdown"), tr("Unknown" if state["lockdown"] is None else
                                                     "Enabled" if state["lockdown"] else "Disabled")),
                    Field(tr("GPU driver"), state["driver"] or "--"),
                    Choice(tr("Installation and recovery guide"), lambda ui: ui.show_text(
                        state["title"], state["project"] if mastag else state["project"] + "\n\n" + "\n\n".join(
                            f"{tr(title)}\n{tr(body)}" for title, body in (*MANUAL_STEPS, *RECOVERY_NOTES))))])
        if state.get("has_log"):
            out.append(Choice(tr("View log"), lambda ui: ui.show_text(
                tr("View log"), "\n".join(linux_session.bios.recovery_log()))))
        if state["error"]:
            out.append(Note(tr(state["error"]), "bad"))
            return out
        if state["backup"]:
            out.extend([Field("SPI", state["chip"]), Field(tr("Backup"), state["backup"]),
                        Note(tr(state["detail"]) or tr("Compatible" if state["compatible"] else "Incompatible"))])
            if not state["pending"]:
                out.append(Note(tr("Copy the backup to another device before installing.")))
        if state["pending"]:
            out.append(Note(tr("Do not power off or restart. Restore the original backup first."), "bad"))
        elif state["command"]:
            out.append(Choice(tr("Install missing tools"), lambda ui: configure(
                ui, "tools", tr("Install missing tools"), state["command"])))
        elif state["missing"]:
            out.append(Note(tr("Install these tools with your distribution’s package manager."), "warn"))
        if not state["pending"] and (state["secure_boot"] is None or state["lockdown"] is None):
            out.append(Note(f"Secure Boot / {tr('Kernel lockdown')} · {tr('Unknown')}", "warn"))
        elif not state["pending"] and (state["secure_boot"] or state["lockdown"]):
            out.append(Note(tr("Boot the regular kernel with Secure Boot off before checking the chip."), "warn"))
        elif not state["pending"] and not state["supported"]:
            out.append(Note(tr("Checking requires an AMD BC-250 with P3.00."), "warn"))
        if not state["pending"]:
            out.extend([Field(tr("Download"), tr("Already downloaded") if state["cached"] else "16.8 MB"),
                        Note(tr("Two reads, one verified backup. The chip stays unchanged."))])
            out.append(Choice(tr("Check chip and back up"), check, enabled=state["can_check"]))
        if state["compatible"] and state["can_restore" if state["pending"] else "can_check"]:
            action = "restore" if state["pending"] else "install"
            out.append(Choice(tr("Restore backup" if state["pending"] else "Install firmware"),
                              lambda ui: write(ui, action)))
        if state["pending"]:
            return out
        installing = state["fix"] == "not-installed"
        label = tr("Install IOMMU fix" if installing else "Remove IOMMU fix")
        fix_label = {"not-installed": "Not installed", "installed": "Installed", "active": "Active",
                     "pending-reboot": "Restart needed", "failed": "Service failed"}
        out.extend([Heading("IOMMU"), Field(tr("Fix status"), tr(fix_label[state["fix"]])),
                    Field(tr("Next step"), tr(state["fix_step"])),
                    Choice(label, lambda ui: configure(ui, "iommu-install" if installing else "iommu-remove", label,
                           tr(state["fix_notice"])),
                           enabled=state["can_change_fix"] and state["supported"]),
                    Heading("Secure Boot"), Field(tr("Bootloader"), state["bootloader"]),
                    Field(tr("BIOS mode"), tr("Unknown") if state["setup_mode"] is None else
                          "Setup Mode" if state["setup_mode"] else "User Mode"),
                    Field(tr("Signer"), tr("Distribution keys" if state["distribution_keys"] else
                                            "sbctl ready" if state["sbctl"] else "sbctl missing")),
                    Note(tr(state["signer_hint"]))])
        if state["distribution_keys"]:
            return out
        if state["sbctl"]:
            out.append(Choice(tr("Verify signatures"), lambda ui: configure(ui, "verify", tr("Verify signatures"), "sbctl verify")))
            out.append(Choice(tr("Enroll keys & sign boot"), lambda ui: configure(
                ui, "enroll-and-sign", tr("Enroll keys & sign boot"), tr(linux_session.SIGN_NOTICE)),
                enabled=bool(state.get("can_sign", state["fix"] in ("installed", "active")))))
        elif state["sbctl_command"]:
            out.append(Choice(tr("Install sbctl"), lambda ui: configure(ui, "install-sbctl", tr("Install sbctl"), state["sbctl_command"])))
        return out

    def _prepare(self, ctx, ui, family, drives):
        eligible = [drive for drive in drives if drive.eligible]
        if not eligible:
            ui.notify(tr("Not detected"), "warn")
            return
        image = family.image()
        if family.has_variants:
            key = ui.choose(family.variant_title or tr("Firmware"),
                            [(item.key, item.label) for item in family.images])
            if key is None:
                return
            image = family.image(key)
        drive = ui.choose(tr("USB drives"), [(item, f"{item.display_name}  {format_size(item.size)}") for item in eligible])
        if drive is None:
            return
        note = f"{family.caution}\n\n" if family.caution else ""
        if not ui.confirm(
            f"{note}{tr('Erase this USB drive?')}\n{drive.display_name}\n\n"
            + tr("Everything on it will be erased and replaced by the BIOS update kit. This cannot be undone."),
            danger=True,
        ):
            return
        def work():
            def progress(step, fraction, detail):
                print(f"{step:<8} {fraction * 100:5.1f} %  {detail}", flush=True)

            console = getattr(ui, "job", None)
            report, _steps = prepare_update_usb(family, image, drive, progress=progress,
                                                cancelled=lambda: bool(console is not None and console.interrupted))
            return f"{tr('Done')}: {report.files} · {format_size(report.bytes_written)}"

        guarded(ui, family.title, work)
