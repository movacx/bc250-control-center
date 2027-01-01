"""How the preparation sidebar paints a system state: set_state and the per-card renderers."""

from __future__ import annotations

from collections.abc import Mapping

from bc250cc.application.preparation import distribution_rows
from bc250cc.application.preparation.steamos_providers import (
    real_toolkit_running,
    steamos_ownership,
)
from bc250cc.application.preparation.toolkit_rows import (
    COMBINED_GLIBC_REASON,
    COMBINED_NATIVE_ROUTE,
    RECOVERY_REMOVE,
    alternative_state_from_gfx,
    toolkit_presentation,
)
from bc250cc.application.system.cachyos_kernel import DEPENDENCY_NOTE
from bc250cc.infrastructure.ipc.system_setup import (
    DYNAMIC_UMA_OPTION,
    MASTAG_VALUE_OPTIONS,
)
from PyQt6.QtCore import (
    Qt,
)
from PyQt6.QtWidgets import (
    QBoxLayout,
    QLabel,
)
from PyQt6.QtWidgets import QPushButton as IconButton

from ..core.feature_visibility import (
    FSR4_UI_ENABLED,
    GFX1013_FSR4_UI_ENABLED,
    HELIXSR_UI_ENABLED,
)
from ..core.gfx1013_presenter import (
    RADV_ROUTE_PER_GAME_TIP,
    present_gfx1013,
    present_radv_route,
)
from ..i18n import tr, tr_format
from .buttons import WrappingButton as QPushButton
from .dashboard_widgets import (  # noqa: E402
    _mapping,
    game_matrix_rows,
)
from .real_toolkit import NATIVE_SCOPE, REAL_TOOLKIT_SCOPE
from .responsive import clear_grid


def _directmesh_version(tag: object) -> tuple[int, ...]:
    """``directmesh-v1.4`` -> (1, 4); () for anything else."""
    parts = str(tag or "").removeprefix("directmesh-v").split(".")
    return tuple(int(part) for part in parts) if all(part.isdigit() for part in parts) else ()


#: Hexxeh's kernel drivers (bc250-vrm, bc250-memory) listed on Compatibility.
SENSOR_DRIVERS = frozenset({"vram_sensor", "vrm_sensor", "apu_telemetry"})

_STEAMOS_COMPONENT_NAMES = {
    "amdgpu": "AMDGPU", "radv": "Mesa / RADV", "acpi": "ACPI power management",
    "audio": "Audio and TV", "ac3": "Dolby Digital · AC-3", "dual-audio": "Dual audio output",
    "video": "Hardware video · VA-API", "recovery": "Boot recovery · GRUB", "proton": "Proton · FSR4",
    "alternative-proton": "BC-250 GE-Proton", "xbox-adapter": "Xbox wireless adapter",
    "aic8800": "AIC8800 · Wi-Fi / Bluetooth", "dualsense": "DualSense",
    "cec": "HDMI-CEC", "cec-retrain": "HDMI-CEC", "be200": "Intel BE200",
    "cpu": "CPU / SMU", "gpu": "GPU Governor", "cu": "Compute units", "cores": "Unlock cores",
    "fans": "Fans", "openlinkhub": "OpenLinkHub",
}


#: Games taken off the Upscaling table with their trash button, by key.
HIDDEN_GAMES_KEY = "upscaling/hidden_games"


def _hidden_store():
    from ..core.preferences import application_settings

    return application_settings()


def hidden_upscaling_games() -> list[str]:
    try:
        value = _hidden_store().value(HIDDEN_GAMES_KEY, [])
    except (OSError, RuntimeError):
        return []
    if isinstance(value, str):
        value = [value] if value else []
    return [str(item) for item in value or () if str(item)]


def set_hidden_upscaling_games(keys) -> None:
    keys = sorted({str(key) for key in keys if str(key)})
    store = _hidden_store()
    if keys:
        store.setValue(HIDDEN_GAMES_KEY, keys)
    else:
        store.remove(HIDDEN_GAMES_KEY)

class PreparationRenderMixin:
    """Methods of ``PreparationSidebar`` split out of ``dashboard_widgets``."""

    def _render_mesa(self, tools: Mapping[str, object]) -> None:
        if not hasattr(self, "mesa_card"):
            return
        mesa = _mapping(tools.get("mesa_desktop"))
        route = str(mesa.get("route") or "")
        self.mesa_card.setVisible(bool(mesa.get("offered")))
        self.mesa_card.set_status("Mesa too old for the desktop", "orange")
        if route == "release":
            self.mesa_card.detail.setText(tr(
                "The Mesa of this system does not draw the desktop on the BC-250 GPU, so windows are drawn by the CPU and feel slow, although games using Vulkan already run on the GPU. Fedora 44 ships Mesa 26.1 or newer: upgrade to it with GNOME Software, KDE Discover or dnf system-upgrade."
            ))
        elif route == "backports":
            self.mesa_card.detail.setText(tr(
                "Optional. The Mesa that Debian 13 ships does not recognize the BC-250 GPU, so the desktop is drawn by the CPU and feels slow. This installs the newer Mesa from Debian backports."
            ))
        else:
            self.mesa_card.detail.setText(tr(
                "The Mesa of this system does not draw the desktop on the BC-250 GPU, so windows are drawn by the CPU and feel slow, although games using Vulkan already run on the GPU. Mesa 26.1 or newer fixes it. This adds the kisak-mesa PPA, a third-party source, and updates Mesa from it."
            ))
        self.mesa_card.update_action(
            self.mesa_button,
            text="Install from backports" if route == "backports" else "Update Mesa",
            payload={"action": str(mesa.get("action") or "mesa_ppa_install"), "governor": ""},
            visible=route in {"ppa", "backports"},
        )

    def _render_vaapi(self, tools: Mapping[str, object]) -> None:
        if not hasattr(self, "vaapi_card"):
            return
        vaapi = _mapping(tools.get("vaapi_video"))
        state = str(vaapi.get("state") or "not-installed")
        supported = bool(vaapi.get("supported"))
        status, tone, detail = {
            "active": ("Active", "green",
                       "Programs that use VA-API encode and decode with it. For streaming while you play, choose H.264."),
            "relogin-required": ("Log out to apply", "orange",
                                 "Installed. Log out and back in (or restart) so programs pick it up."),
            "outdated": ("Update available", "orange",
                         "A newer reviewed version is available. Install builds and switches to it."),
            "invalid": ("Incomplete", "orange",
                        "The files that switch it on are there but the driver is missing. Install it again or remove it."),
            "managed-elsewhere": ("Managed externally", "blue",
                                  "Another installer already switches this driver on (its own scripts or the SteamOS toolkit). Remove that one first to manage it here."),
            "hardware-vcn": ("Not needed", "gray",
                             "The kernel's experimental hardware video block is on (amdgpu.bc250_vcn=1), and radeonsi drives it."),
        }.get(state, ("Not installed" if supported else "Not compatible", "gray", ""))
        installed = bool(vaapi.get("installed"))
        self.vaapi_card.setVisible(installed or (supported and state != "unsupported"))
        self.vaapi_card.set_status(status, tone)
        reason = str(vaapi.get("blocked_reason") or "")
        if detail:
            self.vaapi_card.detail.setText(tr(detail))
        elif not supported and reason:
            self.vaapi_card.detail.setText(tr(reason))
        else:
            self.vaapi_card.detail.setText(tr(
                "The BC-250 has no working video block, so programs fall back to software video. This driver encodes H.264 on the GPU and HEVC mostly on the CPU, and decodes both, for Sunshine, OBS, Steam Remote Play, ffmpeg and browsers."
            ))
        flatpak = _mapping(vaapi.get("flatpak"))
        flatpak_missing = (
            installed and state not in {"invalid", "managed-elsewhere"} and bool(flatpak.get("available"))
            # Without the radeonsi alias, programs that clear LIBVA_DRIVER_NAME
            # (GPU Screen Recorder) cannot find the driver even when allowed.
            and (not flatpak.get("applied") or not vaapi.get("alias", True))
        )
        if flatpak_missing:
            self.vaapi_card.detail.setText(
                self.vaapi_card.detail.text() + "\n" + tr(
                    "Flatpak apps such as GPU Screen Recorder cannot see the driver yet, so they list H.264 as not available."
                )
            )
        driver32 = _mapping(vaapi.get("driver32"))
        state32 = str(driver32.get("state") or "unsupported")
        offer32 = installed and state not in {"invalid", "managed-elsewhere", "outdated"} and state32 in {"not-installed", "needs-libs", "outdated"}
        if offer32:
            self.vaapi_card.detail.setText(
                self.vaapi_card.detail.text() + "\n" + tr(
                    "A SteamOS update removed the 32-bit libraries, so Steam Remote Play falls back to software video until they are back."
                    if state32 == "needs-libs" else
                    "The previous 32-bit driver is still installed. Update it to match the 64-bit driver."
                    if state32 == "outdated" else
                    "Steam Remote Play and Steam Link encode with a 32-bit driver; without it they use software video."
                )
            )
        can_install = supported and state not in {"managed-elsewhere", "hardware-vcn", "active", "relogin-required"}
        self.vaapi_card.update_action(
            self.vaapi_install_button,
            text="Update" if state == "outdated" else "Reinstall" if state == "invalid" else "Install",
            enabled=can_install,
            visible=state not in {"active", "relogin-required", "managed-elsewhere", "hardware-vcn"},
            tooltip="" if supported else reason,
        )
        self.vaapi_card.update_action(
            self.vaapi_test_button, text="Test", visible=installed and state != "invalid",
        )
        self.vaapi_card.update_action(
            self.vaapi_flatpak_button, text="Allow Flatpak apps", visible=flatpak_missing,
        )
        self.vaapi_card.update_action(
            self.vaapi_32_button,
            text="Update 32-bit driver" if state32 == "outdated" else
            "Repair 32-bit driver" if state32 == "needs-libs" else "Add 32-bit driver",
            visible=offer32,
        )
        self.vaapi_card.update_action(
            self.vaapi_remove_button, text="Remove", visible=installed,
        )

    def _render_accessories(self, accessories: Mapping[str, object]) -> None:
        for key, card in self._accessory_cards.items():
            info = _mapping(accessories.get(key))
            state = str(info.get("state") or "")
            buttons = self.accessory_buttons[key]
            card.setVisible(key != "real_sleep" or not (
                state == "unsupported" or (
                    state == "not-installed" and (info.get("installable") is False or info.get("reason"))
                )
            ))
            if key == "real_sleep":
                self._render_real_sleep(info)
                continue
            if state not in self._ACCESSORY_STATES:
                card.set_status("Checking", "gray")
                for name in ("install", "configure", "remove"):
                    buttons[name].hide()
                self._accessory_notes[key].hide()
                continue
            status, tone, install_text = self._ACCESSORY_STATES[state]
            installed = state in {"update-available", "relogin-required", "installed", "active"}
            if state == "not-installed" and info.get("device") and key not in SENSOR_DRIVERS:
                # The hardware is there and only the software is missing.
                status, tone = "Device detected", "blue"
            card.set_status(status, tone)
            note = self._ACCESSORY_NOTES.get((key, state), "")
            if key == "hdmi_ac3" and state == "installed":
                # Set up, but the owner picked another output since.
                install_text = "Use 5.1 output"
            if key == "hdmi_ac3" and state in {"installed", "active"} and not info.get("device"):
                note = "The connected display does not list Dolby Digital. Connect a receiver or soundbar that decodes AC-3."
            elif state in {"installed", "active"} and not info.get("device"):
                note = "Nothing is plugged in right now; it starts by itself when the device is connected."
            elif key == "hdmi_cec" and installed and info.get("foreign"):
                note = "MastaG's bc250-cec is installed too and runs on the same CEC adapter. Keep only one of them: remove bc250-cec, or remove this one."
            elif state == "error":
                note = tr_format(
                    "Control Center could not check this on your system ({error}). Send a report from "
                    "Settings › Support so it can be fixed.",
                    error=str(info.get("error") or "unknown error"),
                )
            elif state == "unsupported" and info.get("blocked_reason"):
                note = str(info["blocked_reason"])
            elif key == "hdmi_cec" and state == "not-installed" and not info.get("device"):
                note = "No CEC adapter is connected. CEC needs a DisplayPort-to-HDMI adapter that passes it, such as a Club3D CAC-1080 or CAC-1085."
            install_enabled = True
            install_tooltip = ""
            if key == "apu_telemetry" and install_text:
                install_text = "Install service"
            if key in SENSOR_DRIVERS and not install_text and state in {"unsupported", "managed-elsewhere"}:
                # A board sensor row keeps its action in place, greyed, so the
                # row never ends in an empty gap; the note and the tooltip say why.
                install_enabled = False
                if state == "managed-elsewhere":
                    install_text = "Installed separately" if key == "apu_telemetry" else "Built into this kernel"
                else:
                    install_text = "Install service" if key == "apu_telemetry" else "Install"
                    install_tooltip = str(info.get("blocked_reason") or note or "")
            card.update_action(
                buttons["install"],
                text=install_text or "Install",
                payload={"accessory": key, "op": "install"},
                visible=bool(install_text),
                enabled=install_enabled,
                tooltip=install_tooltip,
            )
            configure_text = self._ACCESSORY_CONFIGURE.get(key, "")
            card.update_action(
                buttons["configure"],
                text=configure_text or "Open configuration",
                payload={"accessory": key, "op": "configure"},
                visible=bool(configure_text) and (installed or state == "managed-elsewhere"),
                enabled=state != "relogin-required",
            )
            # The kernel sensor drivers have nothing to open once they work:
            # Remove is their row's action, not an entry under "More".
            buttons["remove"].setProperty(
                "rowAction", installed and key in SENSOR_DRIVERS and state != "update-available"
            )
            card.update_action(
                buttons["remove"], text="Remove service" if key == "apu_telemetry" else "Remove",
                payload={"accessory": key, "op": "remove"}, visible=installed,
            )
            self._accessory_notes[key].setText(tr(note))
            self._accessory_notes[key].setVisible(bool(note))

    def _render_real_sleep(self, info: Mapping) -> None:
        """Its row exists only where its author supports it."""
        card, buttons = self.real_sleep_card, self.accessory_buttons["real_sleep"]
        state = str(info.get("state") or "")
        card.setVisible(state in {"not-installed", "installed", "broken"})
        if state not in {"not-installed", "installed", "broken"}:
            return
        from bc250cc.application.system import accessory_rows

        alternative = info.get("provider") == "superkeka"
        prefix = "superkeka-" if alternative else ""
        title = "Sleep · superkeka/bc250-sleep" if alternative else "Sleep · bc250-native-sleep"
        detail = accessory_rows.SUPERKEKA_DETAIL if alternative else accessory_rows.REAL_SLEEP_DETAIL
        for label, source in ((card.title, title), (card.detail, detail)):
            label.setProperty("i18nSourceText", source)
            label.setText(tr(source))
        card.update_action(buttons["alternative"], text="Install superkeka/bc250-sleep",
                           visible=bool(info.get("superkeka_available")))
        card.update_action(buttons["sleep_status"], text="Check sleep status",
                           visible=alternative and state == "installed")
        card.update_action(buttons["upstream"], text="Open upstream project",
                           payload={"accessory": "real_sleep", "op": prefix + "upstream"})
        status, tone = {
            "installed": ("Installed", "blue"), "broken": ("Incomplete", "orange"),
        }.get(state, ("Not installed", "gray"))
        card.set_status(status, tone)
        reason = str(info.get("reason") or "") if state != "installed" or not info.get("installable", True) else ""
        # An incomplete install is repairable. Only a conflict or a missing
        # prerequisite should prevent the user from running the installer.
        installable = bool(info.get("installable", True))
        blocked = not installable or (state == "not-installed" and bool(reason))
        hibernate = info.get("mode") == "hibernate"
        note = reason or (
            "Hibernation needs a swap file or partition on the disk; there is only compressed memory now."
            if info.get("needs_swap") and (hibernate or not info.get("s3_supported")) else
            "Only S3 (memory) here: this system's initramfs does not bring a hibernated session back."
            if info.get("hibernate_ready") is False else ""
        )
        if info.get("superkeka_switch") and not reason:
            note = accessory_rows.SUPERKEKA_SWITCH
        if info.get("superkeka_available") and not reason:
            note = accessory_rows.SUPERKEKA_DETAIL
        if alternative and state == "installed" and not reason:
            note = tr_format("Selected mode: {mode} · S3: {s3} · S4: {s4}",
                             mode="S4" if hibernate else "S3",
                             s3=tr("Ready" if info.get("s3_ready") else "Unavailable"),
                             s4=tr("Ready" if info.get("hibernate_ready") else "Unavailable"))
        card.update_action(
            buttons["install"], text="Reinstall" if state in {"installed", "broken"} else "Install",
            payload={"accessory": "real_sleep", "op": prefix + "install"},
            visible=installable, enabled=not blocked, tooltip=reason if blocked else "",
        )
        card.update_action(
            buttons["configure"], text="Use S3 (memory)" if hibernate else "Use hibernation",
            payload={"accessory": "real_sleep", "op": prefix + ("mode-s3" if hibernate else "mode-hibernate")},
            visible=state == "installed" and not blocked and (
                bool(info.get("s3_supported")) and info.get("s3_ready", True) if hibernate
                else info.get("hibernate_ready") is not False and info.get("hibernate_supported", True)
            ),
        )
        card.update_action(
            buttons["remove"], text="Remove", payload={"accessory": "real_sleep", "op": prefix + "remove"},
            visible=state in {"installed", "broken"},
        )
        wake = info.get("power_off") == "wake"
        card.update_action(
            buttons["poweroff"], text="Normal power off" if wake else "Turn on with a gamepad",
            payload={"accessory": "real_sleep", "op": prefix + ("poweroff-default" if wake else "poweroff-wake")},
            visible=state == "installed" and not blocked,
        )
        self._accessory_notes["real_sleep"].setText(tr(note) if note else "")
        self._accessory_notes["real_sleep"].setVisible(bool(note))

    def _reflow(self, width: int) -> None:
        tab_columns = (
            len(self.tab_buttons) - len(self._hidden_tabs)
            if width >= 620
            else 3 if width >= 420 else 2
        )
        self.system_layout.setDirection(
            QBoxLayout.Direction.TopToBottom
            if width < 480
            else QBoxLayout.Direction.LeftToRight
        )
        self.system_layout.setAlignment(self.status, Qt.AlignmentFlag.AlignLeft)
        # Content-sized actions must recover their single-line width after a
        # compact layout. WrappingButton's visible sizeHint follows its width.
        self.prepare_button.setMinimumWidth(
            min(max(0, width - 34), IconButton.sizeHint(self.prepare_button).width())
        )
        for button in (
            self.memory_swap_apply_button,
            self.memory_ttm_apply_button,
            self.mitigations_apply_button,
            self.boot_messages_apply_button,
            self.smt_apply_button,
            self.readonly_button,
        ):
            button.setMinimumWidth(
                min(max(0, (width - 64) // 3), IconButton.sizeHint(button).width())
            )
        compact_mitigations = width < 660
        for panel_layout, panel_button in (
            (self.mitigations_layout, self.mitigations_apply_button),
            (self.boot_messages_layout, self.boot_messages_apply_button),
            (self.smt_layout, self.smt_apply_button),
            (self.readonly_layout, self.readonly_button),
        ):
            panel_layout.setDirection(
                QBoxLayout.Direction.TopToBottom
                if compact_mitigations
                else QBoxLayout.Direction.LeftToRight
            )
            panel_layout.setAlignment(
                panel_button,
                Qt.AlignmentFlag.AlignLeft
                if compact_mitigations
                else Qt.AlignmentFlag.AlignVCenter,
            )
        if hasattr(self, "upscaling_row"):
            # Side by side only while each card keeps its header on one row.
            self.upscaling_row.setDirection(
                QBoxLayout.Direction.LeftToRight
                if width >= 1180
                else QBoxLayout.Direction.TopToBottom
            )
            self._match_upscaler_headers()
        component_columns = (
            4 if width >= 1280 else 3 if width >= 980 else 2 if width >= 650 else 1
        )
        if tab_columns != self._tab_columns:
            self._tab_columns = tab_columns
            clear_grid(self.tabs_grid, reset_columns=6, reset_rows=3)
            shown = [
                self.tab_buttons[i] for i in self.TAB_ORDER if i not in self._hidden_tabs
            ]
            for index, button in enumerate(shown):
                self.tabs_grid.addWidget(
                    button, index // tab_columns, index % tab_columns
                )
            for column in range(tab_columns):
                self.tabs_grid.setColumnStretch(column, 1)
        if component_columns != self._component_columns:
            self._component_columns = component_columns
            clear_grid(self.components_grid, reset_columns=4, reset_rows=8)
            if component_columns == 1:
                row = 0
                for key, card in self.component_cards.items():
                    self.components_grid.addWidget(card, row, 0)
                    row += 1
                    if key == "core_unlock":
                        self.components_grid.addWidget(self.prepare_footer, row, 0)
                        row += 1
            else:
                last = component_columns - 1
                self.components_grid.addWidget(
                    self.component_cards["core_unlock"], 0, last
                )
                self.components_grid.addWidget(self.prepare_footer, 1, last)
                positions = (
                    (r, c)
                    for r in range(7)
                    for c in range(component_columns)
                    if (r, c) not in {(0, last), (1, last)}
                )
                for key, card in self.component_cards.items():
                    if key != "core_unlock":
                        row, column = next(positions)
                        self.components_grid.addWidget(card, row, column)
            for column in range(component_columns):
                self.components_grid.setColumnStretch(column, 1)

    def _render_gfx1013_source(self, source: Mapping[str, object], masta_supported: bool) -> None:
        """Status and actions of the independent GFX1013 source build."""
        state = str(source.get("state") or "not-installed")
        kernel = str(source.get("kernel") or "")
        installed = bool(source.get("installed"))
        enabled = bool(source.get("enabled"))
        self.gfx_card.set_scope("Built for this kernel · independent of MastaG", "blue")
        copy = {
            "not-installed": (
                "Source build available", "blue",
                tr_format(
                    "Builds DryhoppedIPA's V33 amdgpu patches for kernel {kernel} and RADV with the "
                    "compute-queue patch, and installs them beside the stock driver. If a boot with "
                    "the fix fails, the next boot uses the stock driver and switches the fix off by "
                    "itself. Building takes 15-30 minutes.",
                    kernel=kernel,
                ),
            ),
            "active": (
                "Active", "green",
                tr("The patched amdgpu and RADV are in use on this boot. Test stability game by game: async compute raises GPU load."),
            ),
            "reboot-required": (
                "Restart required", "blue",
                tr("Installed and switched on. Restart to load the patched driver."),
            ),
            "rebuild-needed": (
                "Rebuild needed", "orange",
                tr_format(
                    "Kernel {kernel} has no patched module yet, so the stock driver is in use. "
                    "Rebuilding only the module takes a few minutes.",
                    kernel=kernel,
                ),
            ),
            "switched-off": (
                "Switched off", "gray",
                tr("Installed but switched off: the stock amdgpu and system Mesa are in use."),
            ),
            "fell-back": (
                "Switched off after a failed boot", "orange",
                tr("A boot with the fix did not finish, so the stock driver took over and the fix was switched off. Switch it on again only after checking what failed."),
            ),
            "blocked-early-load": (
                "Loaded too early", "orange",
                tr("amdgpu was loaded from the initramfs before the boot service could choose it. Remove amdgpu from MODULES in the initramfs configuration and rebuild the initramfs."),
            ),
        }.get(state)
        if copy is None:
            copy = ("Checking", "gray", "")
        status, tone, detail = copy
        if masta_supported and state == "not-installed":
            detail = f"{detail} {tr('Use either this or the MastaG kernel below, not both.')}"
        self.gfx_card.set_status(status, tone)
        self.gfx_card.detail.setText(detail)
        if not installed:
            primary = ("Build and install the fix", "gfx1013_source_install")
        elif state == "rebuild-needed":
            primary = ("Rebuild for this kernel", "gfx1013_source_rebuild")
        elif enabled:
            primary = ("Switch off", "gfx1013_source_disable")
        else:
            primary = ("Switch on", "gfx1013_source_enable")
        self.gfx_card.update_action(
            self.gfx_primary_button,
            text=primary[0],
            payload={"action": primary[1], "governor": ""},
        )
        self.gfx_card.update_action(
            self.gfx_secondary_button,
            text="Remove the fix",
            payload={"action": "gfx1013_source_uninstall", "governor": ""},
            visible=installed,
        )
        self.gfx_card.update_action(
            self.gfx_tertiary_button if installed else self.gfx_secondary_button,
            text="Open upstream project",
            payload={"action": "gfx1013_upstream", "governor": ""},
        )

    def _render_debian_kernel(self, upgrade: Mapping[str, object]) -> None:
        """Debian 13: install a newer Mesa and kernel from backports, then the GFX1013 build."""
        pending_restart = str(upgrade.get("state") or "") == "reboot-required"
        with_kernel = bool(upgrade.get("install_kernel", True))
        self.gfx_card.set_scope("Debian · Kernel and Mesa too old for the GPU", "orange")
        self.gfx_card.set_status(
            "Restart required" if pending_restart else "Newer kernel and Mesa needed",
            "blue" if pending_restart else "orange",
        )
        self.gfx_card.detail.setText(
            tr("A newer kernel is already installed. Restart to use it, then build the GFX1013 fix.")
            if pending_restart
            else (
                tr(
                    "Optional. The Debian kernel and Mesa do not recognize the BC-250 GPU, so the desktop is drawn by the CPU and feels slow. This installs a newer Mesa and kernel from Debian backports; the current kernel stays in the boot menu."
                )
                if with_kernel
                else tr(
                    "Optional. The Mesa that Debian 13 ships does not recognize the BC-250 GPU, so the desktop is drawn by the CPU and feels slow. This installs the newer Mesa from Debian backports."
                )
            )
        )
        self.gfx_card.update_action(
            self.gfx_primary_button,
            text="Install from backports",
            payload={"action": "debian_kernel_install", "governor": ""},
            enabled=not pending_restart,
        )

    def _render_radv_async(
        self,
        radv: Mapping[str, object],
        source: Mapping[str, object],
        *,
        dryhopped_installed: bool = False,
        fedora: bool = False,
    ) -> None:
        """Async compute from the patched RADV alone, on a kernel 7.2+ (Arch family or Fedora)."""
        route = present_radv_route(
            radv,
            source_installed=bool(source.get("installed")),
            dryhopped_installed=dryhopped_installed,
            fedora=fedora,
        )
        self.gfx_card.set_scope(route.scope, "blue")
        self.gfx_card.set_status(route.status, route.tone)
        state = str(radv.get("state") or "")
        # Installed, but this session does not run it: the same tip as
        # Bazzite's, one game at a time with the launch option below.
        per_game = route.installed and state in {"relogin-required", "switched-off", "mesa-mismatch"}
        detail = [tr_format(part, **route.values) for part in route.detail]
        if state == "relogin-required":
            detail.append(tr(RADV_ROUTE_PER_GAME_TIP))
        self.gfx_card.detail.setText(" ".join(detail))
        self.radv_launch_row.setVisible(per_game)
        self._reveal_next_step(self.gfx_card, "radv_async", per_game)
        if route.build:
            self.gfx_card.update_action(
                self.gfx_primary_button,
                text="Build and install",
                payload={"action": "radv_async_install", "governor": ""},
            )
        else:
            self.gfx_card.update_action(
                self.gfx_primary_button,
                text="Switch off" if route.enabled else "Switch on",
                payload={"action": "radv_async_disable" if route.enabled else "radv_async_enable", "governor": ""},
            )
        self.gfx_card.update_action(
            self.gfx_secondary_button,
            text="Test async compute",
            payload={"action": "radv_async_test", "governor": ""},
            visible=route.testable,
        )
        self.gfx_card.update_action(
            self.gfx_tertiary_button,
            text="Remove",
            payload={"action": "radv_async_uninstall", "governor": ""},
            visible=route.installed,
        )
        self.gfx_card.update_action(
            self.gfx_quaternary_button,
            text="Remove the kernel-side fix",
            payload={"action": route.remove_fix_action, "governor": ""},
            visible=bool(route.remove_fix_action),
        )
        self.gfx_card.update_action(
            self.gfx_quinary_button,
            text="Open upstream project",
            payload={"action": "bazzite_async_upstream", "governor": ""},
        )

    def _reveal_next_step(self, card, key: str, active: bool) -> None:
        """Open a row's details when its tool is installed but still needs to be
        turned on (a command to copy, a launch option to paste): behind "Show
        details" nobody finds them. Only on the change, so a row the user
        closed stays closed on the next refresh."""
        shown = self.__dict__.setdefault("_revealed_steps", {})
        if active and not shown.get(key):
            browser = getattr(self, "compatibility_browser", None)
            if browser is not None:
                browser.show_details(card)
        shown[key] = bool(active)

    def _render_directmesh(self, state: Mapping) -> None:
        """DirectMesh's row: title-row status, launch option, version, actions."""
        supported = bool(state.get("supported"))
        installed = bool(state.get("installed"))
        newer = _mapping(state.get("newer"))
        upgradable = bool(newer) and installed and supported
        card = self.directmesh_card
        if not supported:
            card.set_status("Unsupported", "gray")
        elif upgradable:
            card.set_status("Update available", "orange")
        elif installed:
            card.set_status("Installed", "green")
        else:
            card.set_status("Not installed", "gray")
        if state.get("experimental"):
            scope = tr("Bazzite · container · experimental")
        elif state.get("platform") == "host":
            scope = tr(str(state.get("host_scope") or "Arch family"))
        else:
            scope = tr("Compatibility")
        version = str(state.get("installed_version") or "")
        card.set_scope(scope + (" · v" + version if version else ""))
        detail = tr("Mesh shaders for DX12 Ultimate games on the BC-250. Development build: a game can hang the GPU.")
        reason = str(state.get("reason") or "")
        card.detail.setText(detail + (" " + tr(reason) if not supported and reason else ""))
        self._directmesh_launch_option = str(state.get("launch_option") or "")
        self.directmesh_launch_row.setVisible(installed)
        self._reveal_next_step(card, "directmesh", installed)
        self._render_version_picker(
            self.directmesh_version_combo, self.directmesh_releases_button,
            {**state, "tag": state.get("selected_tag"), "installer_available": supported},
        )
        self._directmesh_selected_tag = str(state.get("selected_tag") or "")
        self.directmesh_card.update_action(
            self.directmesh_version_button,
            text="Choose version" if self.directmesh_version_row.isHidden() else "Hide versions",
            payload={"action": "directmesh_version_toggle", "governor": ""},
            enabled=supported,
        )
        self._directmesh_view = {"installed": installed, "supported": supported,
                                 "installed_tag": str(state.get("installed_tag") or "")}
        self._sync_directmesh_main_action()
        card.update_action(self.directmesh_check_button, text="Check mesh shaders", enabled=installed)
        card.update_action(self.directmesh_remove_button, text="Remove", enabled=installed)
        self.directmesh_check_button.setVisible(installed)
        self.directmesh_remove_button.setVisible(installed)
        card._refresh_action_styles()

    def _sync_directmesh_main_action(self) -> None:
        """The main button follows the picked version: Install 1.4 when none
        is installed, Reinstall for the installed one, Update to a newer one,
        Switch to an older one. Its payload carries the tag, so the pick and
        the install are one step."""
        view = getattr(self, "_directmesh_view", None) or {}
        combo = self.directmesh_version_combo
        tag = str(combo.currentData() or "")
        picked = _directmesh_version(tag)
        mine = _directmesh_version(view.get("installed_tag", ""))
        label = tag.removeprefix("directmesh-v")
        if not view.get("installed"):
            text = tr_format("Install {name}", name=label) if label else tr("Install")
        elif not mine or picked == mine or not picked:
            text = tr("Reinstall")
        elif picked > mine:
            text = tr_format("Update to {version}", version=label)
        else:
            text = tr_format("Switch to {name}", name=label)
        action = f"directmesh_upgrade:{tag}" if tag else "directmesh_install"
        self.directmesh_card.update_action(
            self.directmesh_install_button, text=text,
            payload={"action": action, "governor": ""}, enabled=bool(view.get("supported")),
        )

    def _render_helixsr(self, helixsr: Mapping) -> None:
        """HelixSR's datasheet and actions, from ``helixsr_state``."""
        available = bool(helixsr.get("installer_available"))
        installed = bool(helixsr.get("installed"))
        current = bool(helixsr.get("current"))
        ready = bool(helixsr.get("network_ready"))
        wine = bool(helixsr.get("wine_available", True))
        state = str(helixsr.get("state") or "not-installed")
        games = [dict(game) for game in helixsr.get("games") or () if isinstance(game, Mapping)]
        detail = "DLSS's neural network running on this GPU, in place of a game's FSR 3.1 upscaler."
        hlx_only = (
            str(helixsr.get("layout") or "") == "3" and current
            and bool(_mapping(helixsr.get("ready")).get("hlx"))
        )
        if ready:
            status, tone = "Ready", "green"
        elif hlx_only and wine:
            # HelixSR 3: HLX FSR 4 comes built; only DLSS waits for its network.
            status, tone = "Ready", "green"
            detail = "HLX FSR 4 is ready for games. DLSS needs its network built once on this PC."
        elif not available:
            status, tone = "Unavailable", "gray"
            detail = "HelixSR's setup runs on x86_64 Linux only."
        elif not wine:
            status, tone = "Proton required", "orange"
            detail = "HelixSR's setup compiles its shaders through Proton. Install Proton from Steam first: setting any game to use Proton installs it."
        elif current:
            status, tone = "Network files missing", "orange"
            detail = (
                "HelixSR is installed, but its network files are not built yet. They are built from the copy of NVIDIA's DLSS DLL already on this PC."
                if helixsr.get("local_dlss") else
                "HelixSR is installed, but its network files are not built yet. The setup asks before it downloads NVIDIA's DLSS DLL."
            )
        elif state == "invalid":
            status, tone = "Repair required", "orange"
            detail = "The HelixSR folder is incomplete or was changed. Reinstall it."
        elif state == "update-available":
            status, tone = "Update available", "blue"
            detail = "A newer HelixSR release is available. Games that already use HelixSR keep working."
        elif state == "other-version":
            status, tone = "Other version selected", "blue"
            detail = "The selected HelixSR release is not installed yet. Install brings it in; games that already use HelixSR keep working."
        else:
            status, tone = "Not installed", "gray"
            detail = "Downloads the official release, checks it, and installs it in your user folder. Then build its network files and pick your games."
        self.helixsr_card.set_status(status, tone)
        self.helixsr_card.detail.setText(tr(detail))
        self._helixsr_view = {
            "state": helixsr, "status": status, "tone": tone, "detail": detail,
            "version": str(helixsr.get("version") or "") if current else "",
        }

        # HelixSR 3: upstream's bridge says what is built; HLX FSR 4 comes
        # built, only HLX DLSS (the scaler way) needs the network.
        layout3 = str(helixsr.get("layout") or "") == "3"
        capabilities = _mapping(helixsr.get("capabilities"))
        built = _mapping(helixsr.get("ready"))
        self.helixsr_card.update_action(
            self.helixsr_scan_button, text="Find games" if layout3 else "Find FSR 3.1 games",
            visible=ready or (layout3 and current),
        )
        self.helixsr_card.update_action(
            self.helixsr_network_button,
            text="Build DLSS network" if layout3 else "Build network files",
            enabled=wine,
            visible=current and not ready,
        )
        self.helixsr_card.update_action(
            self.helixsr_preset_k_button,
            text="Rebuild Preset K" if built.get("preset_k") else "Build Preset K",
            enabled=wine,
            # Both build on top of the DLSS network: offered once it is there.
            visible=layout3 and current and ready and bool(capabilities.get("preset_k")),
        )
        self.helixsr_card.update_action(
            self.helixsr_vulkan_button, text="Build Vulkan kernels", enabled=wine,
            visible=layout3 and current and ready and bool(capabilities.get("vulkan")),
        )
        self.helixsr_card.update_action(
            self.helixsr_install_button,
            text="Repair HelixSR" if state == "invalid"
            else "Update HelixSR" if state == "update-available"
            else "Reinstall" if current
            else "Install HelixSR",
            enabled=available and (wine or current),
            visible=available,
        )
        self.helixsr_card.update_action(
            self.helixsr_remove_button, text="Remove", visible=installed,
        )
        scaler_ready = bool(helixsr.get("scaler_supported"))
        fg_ready = bool(helixsr.get("fg_ready"))
        # HelixSR 3.0 dropped its frame generation.
        fg_offered = scaler_ready and (not layout3 or bool(capabilities.get("fg")))
        if hasattr(self, "helixsr_fg_button"):
            self.helixsr_card.update_action(
                self.helixsr_fg_button,
                text="Rebuild frame generation" if fg_ready else "Build frame generation",
                visible=fg_offered,
            )
        self.helixsr_upstream_button.show()
        self.helixsr_card._refresh_action_styles()
        self._helixsr_games = (games if HELIXSR_UI_ENABLED else [], ready)
        # HelixSR 3: one bridge entry per game; None keeps the 2.x columns.
        self._helixsr_bridge = (
            [dict(_mapping(game)) for game in helixsr.get("bridge_games") or ()]
            if layout3 and current and HELIXSR_UI_ENABLED else None
        )
        self._helixsr_layout3 = layout3
        self._helixsr_capabilities = (capabilities, built, str(helixsr.get("status_error") or ""))
        self._helixsr_scaler = (
            [dict(_mapping(game)) for game in helixsr.get("scaler_games") or ()] if HELIXSR_UI_ENABLED else [],
            scaler_ready,
            fg_ready,
        )
        self._helixsr_settings_state = (
            _mapping(helixsr.get("settings")), _mapping(helixsr.get("settings_defaults"))
        )
        self._helixsr_release_settings = (
            list(helixsr.get("scaler_settings") or ()), list(helixsr.get("settings_extra") or ())
        )
        self._helixsr_scaler_count = sum(
            1 for game in helixsr.get("scaler_games") or () if _mapping(game).get("state") == "installed"
        )
        if getattr(self, "_helixsr_bridge", None) is not None:
            # HelixSR 3: the games with DLSS through HelixSR Scaler.
            self._helixsr_scaler_count = sum(
                1 for game in self._helixsr_bridge
                if game.get("installed_way") == "scaler" and game.get("managed_by") == "bridge"
            )
        # Games the settings reach: HelixSR Scaler's get them through its bridge.
        self._helixsr_game_count = sum(
            1 for game in games if str(_mapping(game).get("state") or "") == "installed"
        ) + self._helixsr_scaler_count
        self._helixsr_int8 = bool(helixsr.get("int8_supported", True))
        self._helixsr_fast_output = bool(helixsr.get("fast_output_supported", True))
        if hasattr(self, "helixsr_settings"):
            self.helixsr_settings.set_int8_supported(self._helixsr_int8)
            self.helixsr_settings.set_fast_output_supported(self._helixsr_fast_output)
            self.helixsr_settings.set_release_settings(
                *getattr(self, "_helixsr_release_settings", ([], [])),
                scaler_games=getattr(self, "_helixsr_scaler_count", 0),
            )
            self.helixsr_settings.set_settings(*self._helixsr_settings_state)
            self.helixsr_settings.set_game_count(self._helixsr_game_count)
            bridge = getattr(self, "_helixsr_bridge", None) is not None
            self.helixsr_settings.set_bridge_settings(list(helixsr.get("bridge_settings") or ()) if bridge else [])
            self.helixsr_settings.set_bridge_mode(bridge)
            # HelixSR 3: the settings reach every game the bridge put it in.
            if bridge:
                self.helixsr_settings.set_game_count(sum(
                    1 for game in self._helixsr_bridge
                    if game.get("managed_by") == "bridge" and game.get("installed_way")
                ))

    def _render_upscaling(self) -> None:
        """Both upscalers' cards, then the games table shared by both."""
        if not hasattr(self, "fsr4_section"):
            return
        helixsr_games, ready = getattr(self, "_helixsr_games", ([], False))
        scaler_games, scaler_ready, fg_ready = getattr(self, "_helixsr_scaler", ([], False, False))
        installations, backups = getattr(self, "_fsr4_records", ([], []))
        rows = game_matrix_rows(
            helixsr_games, getattr(self, "_fsr4_games", []), helixsr_ready=ready,
            scaler_games=scaler_games, scaler_ready=scaler_ready, fg_ready=fg_ready,
            fsr4_installations=installations, fsr4_backups=backups,
            bridge_games=getattr(self, "_helixsr_bridge", None),
        )
        self._render_fsr4_section()
        self._render_helixsr_section()
        self._render_upscaling_games(rows, ready)
        self._match_upscaler_headers()

    def _render_fsr4_section(self) -> None:
        """FSR4 INT8: state, active games, the launch option, the version."""
        view = getattr(self, "_fsr4_view", None) or {
            "state": {}, "status": "Checking", "tone": "", "detail": "", "version": "",
        }
        fsr4 = view["state"]
        current = bool(fsr4.get("current"))
        self._render_fsr4_versions(fsr4)
        games = list(getattr(self, "_fsr4_games", []))
        missing = [g for g in games if g.get("state") == "needs-launch-option" and g.get("steam")]
        active = [g for g in games if g.get("state") == "ready"]
        section = self.fsr4_section
        section.set_version(view["version"])
        section.set_status(view["status"], view["tone"])
        section.set_fact("games", "Active games", self._games_reading(len(active), len(games), current))
        if not current:
            notice = view["detail"]
        elif missing:
            notice = tr_format("{count} Steam games do not have the launch option yet.", count=len(missing))
        else:
            notice = ""
        section.set_notice(notice)
        upgrade = self._offer_upgrade(self.fsr4_upgrade_button, fsr4.get("newer"), current)
        more = [self.fsr4_install_button, self.fsr4_legacy_button, self.fsr4_remove_button]
        if not current:
            secondary, primary = [], self.fsr4_install_button
            more = [self.fsr4_legacy_button, self.fsr4_remove_button]
        elif upgrade:
            secondary, primary = [self.fsr4_launch_button], self.fsr4_upgrade_button
        else:
            secondary, primary = [], self.fsr4_launch_button
        # Its own place: the launch option's strip above the games.
        self.fsr4_steam_all_button.setVisible(current and bool(missing))
        section.set_actions(secondary, primary, more)

    @staticmethod
    def _offer_upgrade(button, newer, current: bool) -> bool:
        """The newer release as the card's next step, or nothing."""
        newer = _mapping(newer)
        version, tag = str(newer.get("version") or ""), str(newer.get("tag") or "")
        offered = bool(current and version and tag)
        button.setVisible(offered)
        if offered:
            button.setText(tr_format("Update to {version}", version=version))
            button.setProperty("releaseTag", tag)
            button.setToolTip(
                tr_format("{version} is out.", version=version) + " " + (
                    tr("It was reviewed with this version of Control Center.") if newer.get("reviewed")
                    else tr("It has not been reviewed with Control Center yet.")
                )
            )
        return offered

    def _render_helixsr_versions(self, helixsr: Mapping) -> None:
        """The releases on offer, newest first, the picked one shown."""
        self._render_version_picker(self.helixsr_version_combo, self.helixsr_releases_button, helixsr)

    def _render_fsr4_versions(self, fsr4: Mapping) -> None:
        """The OptiScaler Client builds on offer, as for HelixSR."""
        if hasattr(self, "fsr4_version_combo"):
            self._render_version_picker(self.fsr4_version_combo, self.fsr4_releases_button, fsr4)

    @staticmethod
    def _render_version_picker(combo, button, state: Mapping) -> None:
        releases = [_mapping(item) for item in state.get("releases") or () if isinstance(item, Mapping)]
        combo.blockSignals(True)
        combo.clear()
        for release in releases:
            version = str(release.get("version") or "")
            if release.get("default"):
                text = tr_format("{version} (recommended)", version=version)
            elif release.get("prerelease"):
                text = tr_format("{version} (pre-release)", version=version)
            else:
                text = version
            combo.addItem(text, str(release.get("tag") or ""))
        combo.setCurrentIndex(max(combo.findData(str(state.get("tag") or "")), 0))
        combo.blockSignals(False)
        combo.setEnabled(bool(state.get("installer_available")) and combo.count() > 1)
        button.setEnabled(bool(state.get("installer_available")))

    def _render_helixsr_section(self) -> None:
        """HelixSR: state, active games, frame generation, the version."""
        view = getattr(self, "_helixsr_view", None) or {
            "state": {}, "status": "Checking", "tone": "", "detail": "", "version": "",
        }
        helixsr = view["state"]
        current = bool(helixsr.get("current"))
        ready = bool(helixsr.get("network_ready"))
        scaler_games, scaler_ready, fg_ready = getattr(self, "_helixsr_scaler", ([], False, False))
        games = game_matrix_rows(
            [dict(g) for g in helixsr.get("games") or () if isinstance(g, Mapping)], [],
            helixsr_ready=ready,
            # Only the games HelixSR Scaler is in count here, not every one it could go into.
            scaler_games=[game for game in scaler_games if game.get("state") != "available"],
            bridge_games=[game for game in getattr(self, "_helixsr_bridge", None) or ()
                          if game.get("installed_way") or game.get("managed_by") == "app-2x"]
            if getattr(self, "_helixsr_bridge", None) is not None else None,
        )
        # A game still on an older release is active all the same.
        working = {"Update available", "Other version", "Network files missing"}
        active = [row for row in games if row["helixsr"]
                  and (row["helixsr"][1] == "green" or row["helixsr"][0] in working)]
        section = self.helixsr_section
        subtitle = next((label for label in section.findChildren(QLabel) if label.property("sectionSubtitle")), None)
        if subtitle is not None:
            subtitle.setText(tr(
                "DLSS and FSR 4 networks on this GPU, put into each game by HelixSR's own installer."
                if getattr(self, "_helixsr_layout3", False) else
                "DLSS's neural network on this GPU, installed per game in place of FSR 3.1."
            ))
        section.set_version(view["version"])
        self._render_helixsr_versions(helixsr)
        section.set_status(view["status"], view["tone"])
        section.set_fact(
            "games", "Active games", self._games_reading(len(active), len(games), current and (ready or bool(games)))
        )
        layout3 = bool(getattr(self, "_helixsr_layout3", False))
        capabilities, built, status_error = getattr(self, "_helixsr_capabilities", ({}, {}, ""))
        if layout3 and current:
            # HelixSR 3: HLX FSR 4 comes built; DLSS needs its network.
            section.set_fact(
                "hlx", "HLX FSR 4", "Ready" if built.get("hlx") else "Not built yet",
                "" if built.get("hlx") else "orange",
            )
            section.set_fact(
                "prepare", "DLSS network", "Ready" if ready else "Not built yet", "" if ready else "orange",
            )
            if status_error:
                section.set_fact("bridge", "HelixSR's setup", "Did not answer", "orange")
            elif hasattr(section, "remove_fact"):
                section.remove_fact("bridge")
        # The network files are worth a row only while they are missing.
        elif current and not ready:
            section.set_fact("prepare", "Network files", "Not built yet", "orange")
        elif hasattr(section, "remove_fact"):
            section.remove_fact("prepare")
        if not layout3 and hasattr(section, "remove_fact"):
            section.remove_fact("hlx")
            section.remove_fact("bridge")
        if layout3 or not scaler_ready:
            if hasattr(section, "remove_fact"):
                section.remove_fact("frame_generation")
        elif scaler_ready:
            section.set_fact(
                "frame_generation", "Frame generation",
                "Available" if fg_ready else "Not built",
                "" if fg_ready else "orange",
            )
        if layout3 and current:
            # Games can take HLX FSR 4 already; the network is only DLSS's.
            section.set_notice(
                "" if ready else "HLX FSR 4 is ready for games now. Build the DLSS network once (a few minutes) to add DLSS through HelixSR Scaler."
            )
        else:
            section.set_notice("" if ready else view["detail"])
        upgrade = self._offer_upgrade(self.helixsr_upgrade_button, helixsr.get("newer"), ready or (layout3 and current))
        more = [self.helixsr_install_button, self.helixsr_remove_button]
        if scaler_ready and fg_ready and not layout3:
            more.insert(0, self.helixsr_fg_button)
        if layout3 and current and ready:
            # The setup's optional builds: rare, behind the menu.
            more[:0] = [button for button, offered in (
                (self.helixsr_preset_k_button, capabilities.get("preset_k")),
                (self.helixsr_vulkan_button, capabilities.get("vulkan")),
            ) if offered]
        if not current:
            secondary, primary = [], self.helixsr_install_button
            more = [self.helixsr_remove_button]
        elif not ready and layout3:
            # HLX FSR 4 works without the network: games first, the build beside.
            secondary, primary = [self.helixsr_network_button], (
                self.helixsr_upgrade_button if upgrade else self.helixsr_scan_button
            )
        elif not ready:
            secondary, primary = [], self.helixsr_network_button
        elif upgrade:
            secondary, primary = [self.helixsr_scan_button], self.helixsr_upgrade_button
        else:
            secondary, primary = [], self.helixsr_scan_button
        if scaler_ready and not fg_ready and ready and not layout3:
            # Not built yet: a next step of its own, beside the main one.
            secondary.insert(0, self.helixsr_fg_button)
        section.set_actions(secondary, primary, more)

    def _render_upscaling_games(self, rows: list[dict], ready: bool) -> None:
        """One column per upscaler that is set up, in the cards' order."""
        helixsr = _mapping(_mapping(getattr(self, "_helixsr_view", {})).get("state"))
        fsr4 = _mapping(_mapping(getattr(self, "_fsr4_view", {})).get("state"))
        helixsr_games, _ready = getattr(self, "_helixsr_games", ([], False))
        # HelixSR's column once it can go into games, or while a game still
        # has it (to update or remove it).
        # Also while games still have HelixSR and another release is picked
        # but not installed yet: their rows (and Remove) must not vanish.
        recorded = any(str(_mapping(game).get("state") or "") != "available" for game in helixsr_games)
        helixsr_on = HELIXSR_UI_ENABLED and (
            (bool(helixsr.get("current")) and (
                ready or bool(helixsr_games) or getattr(self, "_helixsr_bridge", None) is not None))
            or recorded
        )
        # FSR4's column also while the client's records or a backup are left
        # without the client: they can still be undone or put back.
        fsr4_on = FSR4_UI_ENABLED and (
            bool(fsr4.get("current")) or any(getattr(self, "_fsr4_records", ([], [])))
        )
        columns = tuple(key for key, on in (("fsr4", fsr4_on), ("helixsr", helixsr_on)) if on)
        hidden = set(hidden_upscaling_games())
        table = []
        for row in rows:
            folder = row.get("folder") or ""
            helixsr_cell = None
            if helixsr_on and row["helixsr"] is not None:
                text, tone, tooltip, actions = row["helixsr"]
                # HelixSR is in the game whenever one of its actions removes it.
                on = any(label.startswith("Remove") for label, _action, _enabled in actions)
                helixsr_cell = {
                    "text": text or "Available", "tone": tone, "tooltip": tooltip,
                    "actions": (
                        *actions,
                        # A folder added by hand can leave the list while HelixSR is not in it.
                        *((("Remove from list", f"helixsr_forget_folder:{row['appid']}", True),)
                          if folder and not on else ()),
                    ),
                }
            fsr4_cell = None
            if fsr4_on and row["fsr4"] is not None:
                text, tone, tooltip, actions = row["fsr4"]
                fsr4_cell = {"text": text or "Available", "tone": tone, "tooltip": tooltip,
                             "actions": actions}
            if helixsr_cell is None and fsr4_cell is None:
                continue
            if str(row["appid"] or row["name"]) in hidden:
                # Taken off the list with its trash button (Add game shows it again).
                continue
            table.append({
                "key": row["appid"] or row["name"], "name": row["name"],
                "detail": (row.get("folder_detail") or "Outside Steam") if folder else "", "tooltip": folder,
                "helixsr": helixsr_cell, "fsr4": fsr4_cell,
            })
        self.upscaling_games.set_rows(
            table,
            "No games yet. Find FSR 3.1 games looks through your Steam library." if helixsr_on
            else "No games yet. Add OptiScaler to a game in OptiScaler Client.",
            columns,
        )
        self.upscaling_games.setVisible(bool(columns))
        # The launch option loads OptiScaler: shown while a game can use it.
        scaler_games, _scaler_ready, _fg = getattr(self, "_helixsr_scaler", ([], False, False))
        uses_optiscaler = bool(fsr4.get("current")) or any(
            game.get("state") == "installed" for game in scaler_games
        ) or any(_mapping(game).get("kind") == "optiscaler" for game in helixsr_games)
        self.fsr4_launch_panel.setVisible(bool(columns) and uses_optiscaler and bool(self._fsr4_launch_option))
        self.fsr4_launch_field.setText(self._fsr4_launch_option)
        self.fsr4_launch_field.setCursorPosition(0)
        # HelixSR 3: games can take HLX FSR 4 before the DLSS network is built.
        bridge = getattr(self, "_helixsr_bridge", None) is not None
        usable = ready or bridge
        self.helixsr_folder_button.setVisible(helixsr_on and usable)
        # OptiScaler put in by hand is HelixSR 2's route; HelixSR 3 brings its own.
        self.helixsr_opti_folder_button.setVisible(helixsr_on and ready and not bridge)
        self.upscaling_add_button.setVisible(helixsr_on and usable)
        outdated = int(helixsr.get("outdated_games") or 0) if helixsr_on and usable else 0
        self.helixsr_update_all_button.setVisible(outdated > 1)
        self.helixsr_update_all_button.setText(tr_format("Update all games ({count})", count=outdated))
        for button in (self.upscaling_add_button, self.helixsr_update_all_button):
            # The header keeps each label on one line.
            button.setProperty("headerActionWidth", IconButton.sizeHint(button).width())
        self.upscaling_games._layout_header(force=True)
        # HelixSR 3: only HelixSR Scaler's group is left, and only while a game has it.
        bridge = getattr(self, "_helixsr_bridge", None)
        self.helixsr_settings.setVisible(
            HELIXSR_UI_ENABLED and bool(helixsr.get("current"))
            and (bridge is None or getattr(self, "_helixsr_scaler_count", 0) > 0)
        )

    def _render_fsr4_games(self, games: list[dict]) -> None:
        """FSR4's games are rows of its section on the Upscaling tab."""
        self._fsr4_games = list(games)

    # Rows of this application that share a SteamOS list with provider rows.
    _STEAMOS_NATIVE_ROWS = (
        "cyan_card", "oberon_card", "mesa_card", "directmesh_card", "vaapi_card",
        "pacman_lock_card", "hdmi_ac3_card", "hdmi_cec_card", "thermalright_card", "corsair_card",
        "network_driver_card", "printing_driver_card", "external_drivers_card", "acpi_card",
    )

    #: Where the provider's own row replaces ours on SteamOS. Ours stays visible for
    #: anyone who already has it installed, so it can still be updated or removed.
    _SUPERSEDED_WHEN = distribution_rows.SUPERSEDED_WHEN

    #: ACPI states that mean this application put something there.
    _NATIVE_ACPI_PRESENT = distribution_rows.NATIVE_ACPI_PRESENT

    def _hide_superseded_native_rows(self) -> None:
        """SteamOS offers the Real Toolkit's VA-API, AC-3, HDMI-CEC and Proton rows.

        Showing this application's own copy beside each one only made people
        choose between two installers of the same thing. A native install that
        already exists is the exception: it must stay manageable (and it makes
        the provider's row read "BC250 Control Center" and turn itself off).
        """
        tools = _mapping(getattr(self, "_tools", None))
        accessories = _mapping(tools.get("accessories"))
        states = {
            "vaapi_card": str(_mapping(tools.get("vaapi_video")).get("state") or ""),
            "hdmi_ac3_card": str(_mapping(accessories.get("hdmi_ac3")).get("state") or ""),
            "hdmi_cec_card": str(_mapping(accessories.get("hdmi_cec")).get("state") or ""),
        }
        for name, state in states.items():
            card = getattr(self, name, None)
            if card is not None and state in self._SUPERSEDED_WHEN:
                card.setVisible(False)
        # Our ACPI correction (offered on SteamOS before the toolkit's): hidden unless
        # one is installed, so whoever has it can still update, repair or remove it.
        acpi = _mapping(_mapping(tools.get("system_setup")).get("acpi"))
        self.acpi_card.setVisible(str(acpi.get("status") or "") in self._NATIVE_ACPI_PRESENT)
        # Its actions are the toolkit's own Proton ones, which have their own row.
        self.steamos_proton_card.setVisible(False)
        # Same here: its buttons were the toolkit's combined fix, verify and Proton,
        # each already a row ("Kernel and Mesa · GFX1013", "Toolkit management", "Proton · FSR4").
        self.gfx_card.setVisible(False)
        self.gfx_tertiary_button.setEnabled(False)
        # No SteamOS route exists behind these two buttons (the backend answers
        # "No reviewed ... workflow for steamos"): SteamOS ships the firmware and
        # BlueZ, and packages added to its read-only root vanish with the next update.
        # The toolkit's AIC8800 and BE200 rows cover the adapters that need more.
        self.network_driver_card.setVisible(False)
        self.printing_driver_card.setVisible(False)
        # DirectMesh's own installer has no SteamOS path; there it comes inside the
        # Mesa / RADV row (keyboardspecialist v0.40 builds DirectMesh 1.4 in).
        self.directmesh_card.setVisible(bool(_mapping(tools.get("directmesh")).get("installed")))

    def _label_steamos_origins(self) -> None:
        """Under every SteamOS row, say whose it is: this application's or a provider's."""
        for name in self._STEAMOS_NATIVE_ROWS:
            card = getattr(self, name, None)
            if card is not None:
                card.set_scope(NATIVE_SCOPE)

    def _render_steamos_provider_details(self, toolkit, alternative) -> None:
        cards = self.real_toolkit_rows.cards
        ownership = steamos_ownership(toolkit, alternative)
        management = cards["verify"]
        summary = [
            tr_format("Files from {provider} were found for {components}.", provider=tr(name),
                      components=", ".join(tr(_STEAMOS_COMPONENT_NAMES[key]) for key in ownership[provider]))
            for provider, name in (("real-toolkit", "Real Toolkit"), ("keyboardspecialist", "keyboardspecialist"),
                                   ("native", "BC250 Control Center")) if ownership[provider]
        ]
        if summary:
            summary.append(tr("To switch providers, remove the component with its current provider, restart, then install it with the other provider."))
        if missing := toolkit.get("lost_after_update"):
            components = ", ".join(tr(_STEAMOS_COMPONENT_NAMES[item["component"]]) for item in missing)
            summary.append(tr_format("Missing since the SteamOS update ({components}).", components=components))
        if summary:
            management.detail.setText(" ".join((management.detail.text(), *summary)))
        if toolkit.get("unsafe_recovery"):
            recovery = cards["recovery-remove"]
            recovery.set_status("Unsafe recovery entry", "red")
            recovery.detail.setText(tr(RECOVERY_REMOVE))
        if toolkit.get("combined_build_blocked") and not toolkit.get("foreign_graphics"):
            cards["combined-install"].detail.setText(" ".join((tr(COMBINED_GLIBC_REASON), tr(COMBINED_NATIVE_ROUTE))))

    def _apply_compatibility_filter(self) -> None:
        self._restore_compatibility_preview_actions()
        actual = self._distribution_group(str(self._tools.get("os_family") or ""))
        choice = str(self.compatibility_filter.currentData() or "detected")
        selected = actual if choice == "detected" else choice
        show_all = selected == "all"
        preview = choice not in {"detected", "all"} and selected != actual
        labels = {
            "steamos": "SteamOS",
            "bazzite": "Bazzite",
            "arch": "Arch / CachyOS / Manjaro",
            "fedora": "Fedora",
            "debian": "Ubuntu / Debian",
            "other": "Other distributions",
        }
        # SteamOS uses the toolkit's ACPI row instead; ours stays for the others.
        # Bazzite takes the same tables through grubenv (beta).
        self.acpi_card.setVisible(show_all or selected in {"arch", "bazzite"})
        self.acpi_card.set_scope(
            "Beta · Bazzite" if selected == "bazzite"
            else "Validated · Arch / CachyOS / Manjaro"
        )
        self.cyan_card.setVisible(True)
        self.oberon_card.setVisible(True)
        self.gfx_card.setVisible(
            (
                show_all or selected != "arch"
                or (selected == actual and bool(getattr(self, "_gfx_source_offered", False)))
            )
            # Debian family on a kernel too old for any route: nothing to offer.
            and not (selected == actual and bool(getattr(self, "_gfx_hidden_old_kernel", False)))
        )
        stack = _mapping(self._tools.get("masta_bc250_stack"))
        self.cachyos_stack_card.setVisible(show_all or (selected == "arch" and (
            preview or bool(stack.get("supported", self._tools.get("masta_bc250_stack_supported")))
        )))
        eac_state = _mapping(self._tools.get("cachyos_eac"))
        self.cachyos_eac_card.setVisible(
            show_all or (selected == "arch" and (preview or bool(eac_state.get("supported"))))
        )
        bazzite_eac = _mapping(self._tools.get("bazzite_eac"))
        self.bazzite_eac_card.setVisible(
            show_all or (selected == "bazzite" and (preview or bool(bazzite_eac.get("supported"))))
        )
        mesh = _mapping(self._tools.get("directmesh"))
        self.directmesh_card.setVisible(
            show_all or (preview and selected in {"arch", "bazzite", "fedora", "debian"})
            or (selected == actual and bool(mesh.get("supported") or mesh.get("installed")))
        )
        self.steamos_proton_card.setVisible(show_all or selected == "steamos")
        self.steamos_proton_card.setEnabled(actual == "steamos" and not preview)
        for rows in (self.real_toolkit_rows, self.steamos_alternative_rows):
            rows.set_visible(show_all or selected == "steamos")
            rows.set_enabled(actual == "steamos" and not preview)
        self.fsr4_card.setVisible(FSR4_UI_ENABLED)
        self.helixsr_card.setVisible(HELIXSR_UI_ENABLED)
        if selected == "steamos":
            self._label_steamos_origins()
            if actual == "steamos":
                from bc250cc.application.preparation import toolkit_rows
                gfx = _mapping(self._tools.get("gfx1013_compute"))
                toolkit = _mapping(gfx.get("steamos_real_toolkit")) or _mapping(self._tools.get("steamos_real_toolkit"))
                alternative = alternative_state_from_gfx(gfx)
                presented = toolkit_rows.alternative_presentation(alternative, toolkit)
                real = toolkit_rows.toolkit_presentation(toolkit)
                for head, card in self.real_toolkit_rows.cards.items():
                    card.setVisible(toolkit_rows.toolkit_row_offered(head, toolkit, real))
                for head, card in self.steamos_alternative_rows.cards.items():
                    card.setVisible(toolkit_rows.alternative_row_offered(head, alternative, toolkit, presented))
                self._hide_superseded_native_rows()
        self._refresh_compatibility_summary()

        if not preview:
            return

        self.gfx_card.set_scope(labels.get(selected, "Compatibility preview"), "blue")
        self.gfx_card.set_status("Preview only", "blue")
        preview_copy = {
            "steamos": "SteamOS 3.8/3.9 provides a reviewed two-stage path: install the matching AMDGPU module, reboot, then install the matched Mesa/RADV runtime.",
            "bazzite": "Bazzite is immutable. Direct kernel/Mesa patching is blocked; use a BC-250 image or a matching rpm-ostree package instead.",
            "arch": "Available only on plain Arch Linux or CachyOS",
            "fedora": "Fedora uses DryhoppedIPA's official current GFX1013 workflow. Control Center adds local safety gates, then leaves kernel and Mesa compatibility checks to upstream.",
            "debian": "Ubuntu and Debian can build the GFX1013 fix from source when the running kernel is 6.14 or newer (Ubuntu 25.04 and later, 24.04 with the HWE kernel, Debian with a backports kernel). Older kernels keep the manual upstream path.",
            "other": "This distribution can use common governors when its packages are available. Kernel/Mesa compatibility stays manual until a reviewed path exists.",
        }
        self.gfx_card.detail.setText(tr(preview_copy[selected]))
        self.steamos_graphics_state.setVisible(selected == "steamos")
        self.steamos_fsr4_launch_row.hide()
        if selected == "steamos":
            pills = [
                self.steamos_kernel_status,
                self.steamos_radv_status,
            ]
            if GFX1013_FSR4_UI_ENABLED:
                pills.append(self.steamos_fsr4_status)
            for pill in pills:
                pill.setText(tr("Available on SteamOS"))
                pill.set_tone("gray")
            self.gfx_card.update_action(
                self.gfx_primary_button,
                text="1 · Install kernel",
                payload={"action": "steamos_compat", "governor": ""},
                enabled=False,
            )
            self.gfx_card.update_action(
                self.gfx_secondary_button,
                text="2 · Install Mesa RADV",
                payload={"action": "steamos_graphics_install", "governor": ""},
                enabled=False,
            )
            if GFX1013_FSR4_UI_ENABLED:
                self.gfx_card.update_action(
                    self.gfx_tertiary_button,
                    text="3 · Install per-game FSR4",
                    payload={
                        "action": "steamos_graphics_fsr4_install",
                        "governor": "",
                    },
                    enabled=False,
                )
            self.gfx_card.update_action(
                self.gfx_quaternary_button,
                text="Open upstream project",
                payload={"action": "gfx1013_upstream", "governor": ""},
            )
            self.gfx_quinary_button.hide()
        else:
            self.gfx_card.update_action(
                self.gfx_primary_button,
                text="Open upstream project",
                payload={"action": "gfx1013_upstream", "governor": ""},
            )
            for button in (
                self.gfx_secondary_button,
                self.gfx_tertiary_button,
                self.gfx_quaternary_button,
                self.gfx_quinary_button,
            ):
                button.hide()
        if selected == "arch":
            self.cachyos_stack_card.set_status("Available on Arch family", "blue")
            self.cachyos_eac_card.set_status("Available on CachyOS", "blue")
        if selected == "bazzite":
            self.bazzite_eac_card.set_status("Available on Bazzite", "blue")
        # A filter is allowed to demonstrate coverage, never to run another
        # distribution's installer on the detected host. Keep documentation
        # links usable and disable every mutating preview action.
        for card in (
            self.acpi_card,
            self.cyan_card,
            self.oberon_card,
            self.gfx_card,
            self.directmesh_card,
            self.cachyos_stack_card,
            self.cachyos_eac_card,
            self.bazzite_eac_card,
            self.steamos_proton_card,
            *self.real_toolkit_rows.all_cards(),
            *self.steamos_alternative_rows.all_cards(),
        ):
            for button in card.findChildren(QPushButton):
                action = str(getattr(button, "request_payload", {}).get("action") or "")
                if "upstream" not in action and "diagnostic" not in action:
                    self._preview_button_states[button] = button.isEnabled()
                    button.setEnabled(False)
                    button.setToolTip(
                        tr(
                            "Preview only: select the detected system to install or change components."
                        )
                    )

    def _update_dynamic_uma_card(self, tools: Mapping[str, object]) -> None:
        option = DYNAMIC_UMA_OPTION
        setup = _mapping(tools.get("system_setup"))
        kernel = _mapping(setup.get("kernel_options"))
        arguments = _mapping(kernel.get("arguments"))
        item = _mapping(arguments.get(option))
        managed = bool(item.get("managed"))
        route = distribution_rows.dynamic_uma_route(tools, str(tools.get("os_family") or ""))
        native = route == "native"
        can_change = bool(
            setup.get("helper_available") and kernel.get("available")
            and option in (kernel.get("allowed") or ()) and not item.get("external")
        )
        card = self.dynamic_uma_card
        if self._standalone:
            card.setVisible(route in {"dkms", "rpm-ostree"})
        for button in self.dynamic_uma_module_buttons:
            button.setVisible(route in {"dkms", "rpm-ostree"})
        self.dynamic_uma_local_button.setVisible(route == "rpm-ostree")

        from ..core import compatibility_dialogs

        uma_copy = compatibility_dialogs.dynamic_uma_copy(route)
        detail = (
            "MastaG's kernel includes the scanout fix. Changes apply after reboot."
            if native else
            distribution_rows.STEAMOS_UMA_DETAIL
            if route == "status" and str(tools.get("os_family") or "") == "steamos" else
            uma_copy["detail"]
        )
        card.detail.setProperty("i18nSourceText", detail)
        card.detail.setText(tr(detail))
        card.set_scope("MastaG kernel" if native else uma_copy["scope"])
        if hasattr(self, "dynamic_uma_reboot_step"):
            self.dynamic_uma_reboot_step.setVisible(route in {"dkms", "rpm-ostree"})
        active = bool(item.get("active"))
        uma_built = False
        uma_installed = False
        uma_active = False
        if route in {"dkms", "rpm-ostree"}:
            import json
            import os
            import subprocess
            from pathlib import Path

            kver = os.uname().release
            data_home = Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local/share"))
            out_dir = data_home / "bc250-control-center" / "dynamic-uma" / kver / "out"
            uma_active = Path("/sys/module/amdgpu/parameters/cyan_skillfish_dynamic_uma").exists()
            uma_staged = False
            if route == "rpm-ostree":
                uma_built = out_dir.is_dir() and any(out_dir.glob("kmod-amdgpu-bc250-512mb-*.rpm"))
                try:
                    uma_installed = subprocess.run(
                        ("rpm", "-q", "kmod-amdgpu-bc250-512mb"),
                        check=False,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=2,
                    ).returncode == 0
                except (OSError, subprocess.SubprocessError):
                    uma_installed = False
                if not uma_active and not uma_installed:
                    try:
                        ostree = subprocess.run(
                            ("rpm-ostree", "status", "--json"),
                            check=False,
                            capture_output=True,
                            text=True,
                            timeout=3,
                            env={**os.environ, "LANG": "C", "LC_ALL": "C"},
                        )
                        if ostree.returncode == 0:
                            deployments = (json.loads(ostree.stdout or "")).get("deployments") or []
                            for dep in deployments:
                                if dep.get("booted"):
                                    break
                                names = set(dep.get("requested-local-packages") or ())
                                names.update(dep.get("requested-packages") or ())
                                names.update(dep.get("packages") or ())
                                if any(str(n).startswith("kmod-amdgpu-bc250-512mb") for n in names):
                                    uma_staged = True
                                    break
                    except (OSError, subprocess.SubprocessError, ValueError):
                        uma_staged = False
            else:
                uma_built = (out_dir / f"amdgpu-{kver}.ko").is_file()
                uma_installed = any(
                    Path(candidate).exists()
                    for candidate in (
                        f"/var/lib/dkms/amdgpu-bc250-512mb/1.0.0/{kver}",
                        f"/lib/modules/{kver}/updates/dkms/amdgpu.ko",
                        f"/lib/modules/{kver}/updates/dkms/amdgpu.ko.zst",
                        f"/lib/modules/{kver}/updates/dkms/amdgpu.ko.xz",
                        f"/usr/lib/modules/{kver}/updates/dkms/amdgpu.ko",
                        f"/usr/lib/modules/{kver}/updates/dkms/amdgpu.ko.zst",
                        f"/usr/lib/modules/{kver}/updates/dkms/amdgpu.ko.xz",
                    )
                )
            uma_queued = uma_installed or uma_staged
            if uma_active:
                card.set_status("Active", "green")
            elif uma_queued:
                card.set_status("Reboot required", "orange")
            elif uma_built:
                card.set_status(f"{tr('Ready')} · 2/3", "blue")
            else:
                card.set_status("Not installed", "gray")
            if hasattr(self, "dynamic_uma_build_button"):
                self.dynamic_uma_build_button.setText(
                    f"1. {tr('Build UMA module')}" + (" ✓" if uma_built or uma_queued or uma_active else "")
                )
            if hasattr(self, "dynamic_uma_install_button"):
                self.dynamic_uma_install_button.setText(
                    f"2. {tr('Install UMA module')}" + (" ✓" if uma_queued or uma_active else "")
                )
            if hasattr(self, "dynamic_uma_reboot_step"):
                self.dynamic_uma_reboot_step.setVisible(True)
                self.dynamic_uma_reboot_step.setText(
                    f"3. {tr('Reboot required')}" + (" ✓" if uma_active else "")
                )
            if hasattr(self, "dynamic_uma_remove_button"):
                if route == "rpm-ostree":
                    self.dynamic_uma_remove_button.setVisible(uma_queued or uma_active)
                else:
                    self.dynamic_uma_remove_button.setVisible(True)
                    self.dynamic_uma_remove_button.setEnabled(uma_queued or uma_active)
        elif not native:
            card.set_status("Not available" if route == "status" else "Optional", "gray")
        elif item.get("external"):
            card.set_status("Set outside Control Center", "gray")
            card.detail.setText(f"{tr(detail)} {option.split('=', 1)[0]}: {tr('Enabled' if active else 'Disabled')}")
        elif bool(item.get("configured")) != active:
            card.set_status("Reboot required", "orange")
        else:
            card.set_status("Enabled" if active else "Disabled", "green" if active else "gray")

        wanted = {key for key, value in arguments.items() if _mapping(value).get("managed")}
        if managed:
            wanted.discard(option)
        else:
            wanted.add(option)
        card.update_action(
            self.dynamic_uma_native_button,
            text="Disable Dynamic UMA" if managed else "Enable Dynamic UMA",
            payload={"action": "kernel_options_set", "governor": "", "kernel_options": sorted(wanted),
                     "kernel_option_changed": option},
            visible=native and can_change and not self._standalone,
        )

    def _update_mastag_boot_controls(self, tools) -> None:
        setup = _mapping(tools.get("system_setup"))
        kernel = _mapping(setup.get("kernel_options"))
        values = _mapping(kernel.get("values"))
        for key, button in self.mastag_value_buttons.items():
            item = _mapping(values.get(MASTAG_VALUE_OPTIONS[key]))
            button.setVisible(bool(setup.get("helper_available") and kernel.get("available") and kernel.get("backend") != "steamos-grub"
                                   and (item.get("supported") or item.get("managed"))))
            is_external = bool(item.get("external") and not item.get("managed"))
            button.setEnabled(not is_external)
            tip_source = getattr(self.mastag_boot_card, "TOOLTIPS", {}).get(key, "")
            if hasattr(self.mastag_boot_card, "tooltip_for"):
                tip_text = self.mastag_boot_card.tooltip_for(key, external=is_external)
            else:
                tip_text = tr("Set outside Control Center") if is_external else ""
            for tip_target in (button, button.parentWidget()):
                if tip_target is not None:
                    tip_target.setProperty("i18nSourceToolTip", "" if is_external else tip_source)
                    tip_target.setToolTip(tip_text)
        if hasattr(self.mastag_boot_card, "sync_rows"):
            self.mastag_boot_card.sync_rows(values)
        self.mastag_boot_card.setVisible(any(not button.isHidden() for button in self.mastag_value_buttons.values()))

    def set_state(self, state) -> None:
        # Restore the last authoritative enabled states before new runtime
        # evidence updates the buttons. Otherwise leaving preview mode could
        # reapply an older disabled snapshot over freshly detected components.
        self._restore_compatibility_preview_actions()
        self._last_preparation_state = state
        tools = dict(_mapping(getattr(state, "preparation_tools", {})))
        # A failed or partial inventory cannot erase the already known platform.
        if not any(tools.get(key) for key in ("os_family", "os_id", "os_label")):
            for key in ("os_family", "os_id", "os_label", "os_variant", "os_immutable", "os_rpm_ostree"):
                if key in self._tools:
                    tools[key] = self._tools[key]
        self._tools = tools
        setup = _mapping(tools.get("system_setup"))
        acpi = _mapping(setup.get("acpi"))
        status_text = {
            "active": "Active",
            "pending-reboot": "Reboot required",
            "not-active": "Not active",
            "incomplete": "Incomplete",
            "managed-elsewhere": "Managed externally",
            "needs-check": "Not verified",
            "outdated": "Update available",
            "needs-repair": "Repair required",
        }.get(acpi.get("status"), "Not installed")
        acpi_tone = (
            "green"
            if acpi.get("status") == "active"
            else "orange"
            if acpi.get("status") in {"pending-reboot", "incomplete", "not-active", "outdated", "needs-repair"}
            else "blue"
            if acpi.get("status") == "managed-elsewhere"
            else "gray"
        )
        self._render_vaapi(tools)
        self._render_mesa(tools)
        self.acpi_card.set_status(status_text, acpi_tone)
        reason = str(setup.get("reason") or acpi.get("reason") or "")
        self.acpi_install_button.setEnabled(
            bool(
                setup.get("helper_available")
                and acpi.get("available")
                and not acpi.get("installed")
            )
        )
        self.acpi_remove_button.setEnabled(
            bool(setup.get("helper_available") and acpi.get("installed"))
        )
        self.acpi_install_button.setVisible(not bool(acpi.get("installed")))
        # An earlier pinned release: v1.1.0's C3 idle state freezes the board.
        # On SteamOS the same action writes the tables back after an update.
        outdated = acpi.get("status") in {"outdated", "needs-repair"}
        self.acpi_update_button.setText(
            tr("Repair correction" if acpi.get("status") == "needs-repair" else "Update correction")
        )
        self.acpi_update_button.setEnabled(bool(setup.get("helper_available") and outdated))
        self.acpi_update_button.setVisible(outdated)
        self.acpi_remove_button.setVisible(bool(acpi.get("installed")))
        self.acpi_card.setToolTip(tr(reason))
        capabilities = _mapping(tools.get("prepare_components"))
        fallback = {
            "runtime": bool(getattr(state, "dependencies_ready", False)),
            "governor": bool(getattr(state, "governor_tool_ready", False)),
            "cpu_oc": bool(getattr(state, "cpu_tools_ready", False)),
            "core_unlock": bool(getattr(state, "core_unlock_ready", False)),
            "umr": bool(getattr(state, "umr_ready", False)),
            "cu_manager": bool(getattr(state, "cu_manager_ready", False)),
            "fan_pwm": bool(getattr(state, "nct_ready", False)),
            "board_sensors": bool(getattr(state, "sensors_ready", False)),
        }
        installed_values = []
        for key, card in self.component_cards.items():
            capability = _mapping(capabilities.get(key))
            if not capability:
                installed = fallback[key] or (key == "board_sensors" and card.property("installed"))
                capability = {"available": True, "installed": bool(installed)}
            card.set_capability(capability)
            installed_values.append(bool(capability.get("installed")))
        self._sync_components()
        all_ready = bool(installed_values) and all(installed_values)
        known = (
            bool(tools)
            or bool(getattr(state, "tools_state_available", False))
            or any(installed_values)
        )
        self.status.setText(
            "Operational" if all_ready else "Attention" if known else "Not detected"
        )
        self.status.set_tone("green" if all_ready else "orange" if known else "gray")

        os_label = str(tools.get("os_label") or tr("Not detected"))
        family = str(tools.get("os_family") or "")
        system_identity = (
            os_label
            if family.lower() in os_label.lower()
            else (f"{os_label} · {family}" if family else os_label)
        )
        self.system_label.setText(
            tr_format("Detected system: {distribution}", distribution=system_identity)
        )
        detected = bool(tools.get("os_label") or family)
        self.system_status.setText("Detected" if detected else "Not detected")
        self.system_status.set_tone("green" if detected else "gray")
        couch = _mapping(tools.get("couch_memory"))
        self.couch_memory_card.setVisible(bool(couch.get("supported") and couch.get("board")))
        self.couch_launcher_button.setVisible(bool(couch.get("grub") and couch.get("installed") and couch.get("memcfg")))
        self.couch_memory_card.update_action(
            self.couch_memory_button, text="Memory profiles" if couch.get("installed") and couch.get("memcfg")
            else "Prepare memory profiles", enabled=bool(couch.get("grub")),
            tooltip="" if couch.get("grub") else "Couch 250 requires booting through GRUB.",
        )
        self._update_dynamic_uma_card(tools)
        self._update_memory_controls(tools)

        family = str(tools.get("os_family") or "").lower()
        detected_governors = _mapping(tools.get("supported_gpu_governors"))
        for identifier, card in (
            ("cyan-skillfish-governor-smu", self.cyan_card),
            ("oberon-governor", self.oberon_card),
        ):
            if card.secondary_button is None:
                continue
            evidence = _mapping(detected_governors.get(identifier))
            installed = bool(evidence.get("detected"))
            active = bool(evidence.get("active"))
            # Control Center's own copy of Cyan is an older release (or the
            # patched build of an earlier version): Update / repair moves it
            # to the reviewed upstream one.
            outdated = installed and identifier == "cyan-skillfish-governor-smu" and bool(
                tools.get("cyan_runtime_update_available")
            )
            card.set_status(
                "Update available" if outdated
                else "Active" if active else "Installed" if installed else "Not installed",
                "orange" if outdated else "green" if active else "blue" if installed else "gray",
            )
            if card.primary_button is not None:
                card.update_action(
                    card.primary_button,
                    text="Update / repair" if installed else "Install / update",
                    enabled=True,
                )
            card.secondary_button.setEnabled(installed)
            card.secondary_button.setVisible(installed)
            card.secondary_button.setToolTip("" if installed else tr("Not installed"))
        masta = _mapping(tools.get("masta_bc250_stack"))
        masta_supported = bool(
            masta.get("supported", tools.get("masta_bc250_stack_supported"))
        )
        kernel_installed = bool(masta.get("kernel_installed"))
        kernel_active = bool(masta.get("kernel_active"))
        mesa_installed = bool(masta.get("mesa_installed"))
        pahole = _mapping(masta.get("pahole_dependency"))
        dependency_missing = masta_supported and bool(pahole.get("requirement")) and not pahole.get("ready")
        self.cachyos_dependency_note.setText(tr(DEPENDENCY_NOTE))
        self.cachyos_dependency_note.setVisible(dependency_missing)
        self.cachyos_stack_card.update_action(
            self.cachyos_pahole_button, text="Prepare dependencies",
            enabled=dependency_missing, visible=dependency_missing,
            tooltip=DEPENDENCY_NOTE,
        )
        if not masta_supported:
            self.cachyos_stack_card.set_status("Not compatible", "gray")
        elif kernel_installed and mesa_installed and kernel_active:
            self.cachyos_stack_card.set_status("Full stack installed", "green")
        elif kernel_installed and mesa_installed:
            self.cachyos_stack_card.set_status("Installed · reboot required", "orange")
        elif kernel_installed or mesa_installed:
            self.cachyos_stack_card.set_status("Partially installed", "orange")
        else:
            self.cachyos_stack_card.set_status("Available", "blue")
        kernel_text = (
            tr("Active")
            if kernel_active
            else tr("Installed")
            if kernel_installed
            else tr("Not installed")
        )
        # RC and BORE are installed by hand beside the stable kernel; name the
        # one in use so "Active" is not read as the stable build.
        variant = {"rc": "RC", "bore": "BORE"}.get(str(masta.get("kernel_variant") or ""))
        if kernel_installed and variant:
            kernel_text = f"{kernel_text} · {variant}"
        self.cachyos_kernel_status.setText(kernel_text)
        self.cachyos_kernel_status.set_tone(
            "green" if kernel_active else "gray"
        )
        self.cachyos_mesa_status.setText(
            tr("Mesa Git (experimental)") if masta.get("mesa_git") else tr("Patched installed") if mesa_installed else tr("Not installed")
        )
        self.cachyos_mesa_status.set_tone("green" if mesa_installed else "gray")
        unsupported_tip = "Available only on plain Arch Linux or CachyOS"
        proton = _mapping(masta.get("proton_installed"))
        proton_names = {"native": "Proton BC-250", "ge": "Proton-GE BC-250", "slr": "Proton SLR BC-250"}
        proton_have = [name for key, name in proton_names.items() if proton.get(key)]
        self.cachyos_proton_status.setText(
            ", ".join(proton_have) if proton_have else tr("Not installed")
        )
        self.cachyos_proton_status.set_tone("green" if proton_have else "gray")
        release = str(masta.get("kernel_release") or "")
        if masta_supported and release:
            fallbacks = [str(item) for item in masta.get("kernel_fallbacks") or []]
            kernel_line = tr_format(
                "Running kernel: {release} ({kind}).",
                release=release,
                kind=tr("BC-250 kernel") if masta.get("kernel_is_bc250") else tr("not the BC-250 kernel"),
            )
            if fallbacks:
                kernel_line += " " + tr_format(
                    "Boot fallback kept: {fallbacks}.", fallbacks=", ".join(fallbacks[:3])
                )
            kernel_line += " " + tr(
                "CachyOS's Kernel Manager lists only CachyOS's own repositories, so the BC-250 kernel does not appear there; check with uname -r."
            )
            self.cachyos_kernel_detail.setText(kernel_line)
            self.cachyos_kernel_detail.show()
        else:
            self.cachyos_kernel_detail.hide()
        self.cachyos_stack_card.update_action(
            self.cachyos_proton_native_button,
            text="Update / repair Proton BC-250" if proton.get("native") else "Install Proton BC-250 (recommended)",
            enabled=masta_supported,
            tooltip="" if masta_supported else unsupported_tip,
        )
        self.cachyos_stack_card.update_action(
            self.cachyos_proton_ge_button,
            text="Update / repair Proton-GE BC-250" if proton.get("ge") else "Install Proton-GE BC-250",
            enabled=masta_supported,
            tooltip="" if masta_supported else unsupported_tip,
        )
        self.cachyos_stack_card.update_action(
            self.cachyos_proton_remove_button,
            text="Remove Proton BC-250",
            enabled=masta_supported and bool(proton_have),
            visible=bool(proton_have),
        )
        extras = _mapping(masta.get("extras_installed"))
        for key, install_text, remove_text, install_button, remove_button in (
            ("fixes", "Install BC-250 fixes", "Remove BC-250 fixes",
             self.cachyos_fixes_button, self.cachyos_fixes_remove_button),
            ("paccache", "Install pacman cache cleanup", "Remove pacman cache cleanup",
             self.cachyos_paccache_button, self.cachyos_paccache_remove_button),
            ("ch7218", "Install UGREEN adapter firmware files", "Remove UGREEN adapter firmware files",
             self.cachyos_ch7218_button, self.cachyos_ch7218_remove_button),
            ("dual-audio", "Install dual audio output (Dolby 5.1)", "Remove dual audio output",
             self.cachyos_dual_audio_button, self.cachyos_dual_audio_remove_button),
        ):
            have = bool(extras.get(key))
            # Control Center's own 5.1 output does the same job: never both.
            own_ac3 = key == "dual-audio" and str(
                _mapping(_mapping(tools.get("accessories")).get("hdmi_ac3")).get("state") or ""
            ) in {"installed", "active", "reboot-required"}
            self.cachyos_stack_card.update_action(
                install_button, text=install_text, enabled=masta_supported and not have and not own_ac3,
                visible=not have,
                tooltip=(
                    "Control Center's own Dolby Digital 5.1 output is set up. Remove it first; two 5.1 outputs get in each other's way."
                    if own_ac3 else "" if masta_supported else unsupported_tip
                ),
            )
            self.cachyos_stack_card.update_action(
                remove_button, text=remove_text, enabled=masta_supported and have, visible=have,
            )
        variants = _mapping(masta.get("variants_installed"))
        for variant, button, install_text, update_text in (
            ("rc", self.cachyos_rc_button, "Install RC kernel", "Update / repair RC kernel"),
            ("bore", self.cachyos_bore_button, "Install BORE kernel", "Update / repair BORE kernel"),
        ):
            self.cachyos_stack_card.update_action(
                button, text=update_text if variants.get(variant) else install_text,
                enabled=masta_supported, tooltip="" if masta_supported else unsupported_tip,
            )
        self.cachyos_stack_card.update_action(
            self.cachyos_meta_button,
            text="Update / repair the BC-250 bundle" if masta.get("meta_installed") else "Install the full BC-250 bundle",
            enabled=masta_supported, tooltip="" if masta_supported else unsupported_tip,
        )
        self.cachyos_stack_card.update_action(
            self.cachyos_kernel_button,
            text="Update / repair kernel" if kernel_installed else "Install kernel",
            enabled=masta_supported,
            tooltip="" if masta_supported else unsupported_tip,
        )
        mesa_git = bool(masta.get("mesa_git"))
        self.cachyos_mesa_git_button.setVisible(masta_supported and not mesa_git)
        self.cachyos_stack_card.update_action(
            self.cachyos_mesa_button,
            text="Switch to stable Mesa" if mesa_git else "Update / repair Mesa" if mesa_installed else "Install Mesa",
            enabled=masta_supported,
            tooltip="" if masta_supported else unsupported_tip,
        )
        self.cachyos_stack_card.update_action(
            self.cachyos_full_button,
            text="Install kernel + stable Mesa" if mesa_git else "Update / repair full stack"
            if kernel_installed and mesa_installed
            else "Install kernel + Mesa",
            enabled=masta_supported,
            tooltip="" if masta_supported else unsupported_tip,
        )

        eac = _mapping(tools.get("cachyos_eac"))
        eac_supported = bool(eac.get("supported"))
        eac_installed = bool(eac.get("kernel_installed"))
        eac_active = bool(eac.get("kernel_active"))
        eac_setup_ok = bool(eac.get("eac_setup_available"))
        eac_status_ok = bool(eac.get("eac_status_available"))
        if not eac_supported:
            self.cachyos_eac_card.set_status("CachyOS only", "gray")
        elif eac_active:
            self.cachyos_eac_card.set_status("Active · EAC kernel", "green")
        elif eac_installed:
            self.cachyos_eac_card.set_status("Installed", "blue")
        elif eac_setup_ok:
            self.cachyos_eac_card.set_status("Available", "blue")
        else:
            self.cachyos_eac_card.set_status("Update cachyos-settings", "orange")
        eac_unsupported_tip = "Available only on CachyOS."
        self.cachyos_eac_card.update_action(
            self.cachyos_eac_setup_button,
            text="Repair / update EAC kernel" if eac_installed else "Install / repair EAC kernel",
            enabled=eac_supported,
            tooltip="" if eac_supported else eac_unsupported_tip,
        )
        self.cachyos_eac_card.update_action(
            self.cachyos_eac_boot_button,
            text="Reboot into EAC kernel",
            enabled=eac_supported and eac_installed and eac_setup_ok,
            tooltip=(
                "" if (eac_supported and eac_installed and eac_setup_ok)
                else (
                    eac_unsupported_tip if not eac_supported
                    else "Install the EAC kernel first with eac-setup."
                )
            ),
        )
        self.cachyos_eac_card.update_action(
            self.cachyos_eac_status_button,
            text="Check EAC status",
            enabled=eac_supported and eac_status_ok,
            tooltip="" if (eac_supported and eac_status_ok) else eac_unsupported_tip,
        )

        bz_eac = _mapping(tools.get("bazzite_eac"))
        bz_supported = bool(bz_eac.get("supported"))
        bz_ujust = bool(bz_eac.get("ujust_available"))
        bz_active = bool(bz_eac.get("kargs_active"))
        if not bz_supported:
            self.bazzite_eac_card.set_status("Bazzite only", "gray")
        elif bz_active:
            self.bazzite_eac_card.set_status("Active · EAC args", "green")
        elif bz_ujust:
            self.bazzite_eac_card.set_status("Available", "blue")
        else:
            self.bazzite_eac_card.set_status("Unavailable", "orange")
        bz_tip = "Available only on Bazzite."
        self.bazzite_eac_card.update_action(
            self.bazzite_eac_enable_button,
            text="Enable EAC boot args",
            enabled=bz_supported and bz_ujust,
            tooltip="" if (bz_supported and bz_ujust) else bz_tip,
        )
        self.bazzite_eac_card.update_action(
            self.bazzite_eac_revert_button,
            text="Revert EAC boot args",
            enabled=bz_supported and bz_ujust,
            tooltip="" if (bz_supported and bz_ujust) else bz_tip,
        )
        self.bazzite_eac_card.update_action(
            self.bazzite_eac_status_button,
            text="Check EAC status",
            enabled=bz_supported and bz_ujust,
            tooltip="" if (bz_supported and bz_ujust) else bz_tip,
        )

        gfx_state = _mapping(tools.get("gfx1013_compute"))
        # On the Arch family this card normally steps aside for MastaG's
        # stack card. The independent source build is rendered into it, so
        # the card has to stay visible whenever that build is on offer.
        self._gfx_source_offered = False
        kernel_upgrade = _mapping(gfx_state.get("kernel_upgrade"))
        self._gfx_hidden_old_kernel = (
            bool(_mapping(gfx_state.get("source")).get("hide_offer"))
            and not _mapping(gfx_state.get("radv_async")).get("supported")
            and not bool(gfx_state.get("masta_async_compute_ready"))
            # Debian 13 gets the backports kernel in this card instead.
            and not bool(kernel_upgrade.get("offered"))
        )
        gfx = present_gfx1013(gfx_state, include_fsr4=GFX1013_FSR4_UI_ENABLED)
        reason_key = str(gfx_state.get("reason_key") or "manual-patches-only")
        gfx_scope = {
            "steamos-dedicated-backend": "SteamOS · BC-250 toolkit",
            "fedora-upstream-managed": "Fedora · Official upstream main",
            "arch-family-manual-untested": (
                "Arch / CachyOS · Included in MastaG stack"
                if masta_supported
                else "Arch family · Manual only"
            ),
            "bazzite-release-managed": "Bazzite 44/45 · Reviewed v0.3.1 release",
            "bazzite-release-kernel-unsupported": "Bazzite 44 · Compatible kernel required",
            "bazzite-release-version-unsupported": "Bazzite · Version not supported",
        }.get(reason_key, "Ubuntu / Debian / other · Manual only")
        self.gfx_card.set_scope(
            gfx_scope,
            "blue"
            if reason_key in {"steamos-dedicated-backend", "fedora-upstream-managed", "bazzite-release-managed"}
            or masta_supported
            else "gray",
        )
        self.gfx_card.set_status(gfx.status, gfx.tone)
        self.gfx_card.detail.setText(
            " ".join(tr_format(part, **gfx.detail_values) for part in gfx.detail)
        )
        for button in (
            self.gfx_primary_button,
            self.gfx_secondary_button,
            self.gfx_tertiary_button,
            self.gfx_quaternary_button,
            self.gfx_quinary_button,
        ):
            button.hide()
        self.steamos_graphics_state.setVisible(
            reason_key == "steamos-dedicated-backend"
        )
        self._steamos_fsr4_launch_option = ""
        self.steamos_fsr4_launch_row.hide()
        self.bazzite_enable_row.hide()
        self.bazzite_launch_row.hide()
        self.radv_launch_row.hide()
        real_toolkit = _mapping(gfx_state.get("steamos_real_toolkit")) or _mapping(tools.get("steamos_real_toolkit"))
        self.real_toolkit_rows.set_provider_state(real_toolkit)
        # Someone who installed with an earlier version has keyboardspecialist's kernel
        # fix and Mesa/RADV: show that on its own rows so it stays manageable.
        alternative = alternative_state_from_gfx(gfx_state)
        self.steamos_alternative_rows.set_provider_state(alternative, real_toolkit)
        if real_toolkit:
            self._render_steamos_provider_details(real_toolkit, alternative)
        if reason_key == "steamos-dedicated-backend":
            proton = _mapping(real_toolkit.get("proton"))
            tk_graphics = _mapping(real_toolkit.get("graphics"))
            alt_kernel = _mapping(alternative.get("kernel"))
            tk_presented = toolkit_presentation(real_toolkit)
            tk_busy = real_toolkit_running()
            graphics_label, graphics_tone = gfx.status, gfx.tone
            self.gfx_card.set_scope(REAL_TOOLKIT_SCOPE, "blue")
            self.gfx_card.set_status(graphics_label, graphics_tone)
            if alt_kernel.get("installed") or alt_kernel.get("ready"):
                kernel_label, kernel_tone = "keyboardspecialist", "orange"
            elif tk_graphics.get("kernel_override_installed"):
                kernel_label, kernel_tone = "Installed", "blue"
            elif tk_graphics.get("kernel_override_installed") is False:
                kernel_label, kernel_tone = "Not installed", "gray"
            else:
                kernel_label, kernel_tone = "Unknown", "gray"
            self.steamos_kernel_status.setText(tr(kernel_label))
            self.steamos_kernel_status.set_tone(kernel_tone)
            self.steamos_radv_status.setText(tr(graphics_label))
            self.steamos_radv_status.set_tone(graphics_tone)
            proton_state = str(proton.get("state") or "unknown")
            self.steamos_fsr4_status.setText(tr({"installed": "Installed", "incomplete": "Incomplete",
                                               "not-installed": "Optional"}.get(proton_state, "Unknown")))
            self.steamos_fsr4_status.set_tone("blue" if proton_state == "installed" else
                                            "orange" if proton_state == "incomplete" else "gray")
            for button, text, action in (
                (self.gfx_primary_button, "Install / update", "combined-install"),
                (self.gfx_secondary_button, "Check", "verify"),
                (self.gfx_tertiary_button, "Proton", "proton-install"),
                (self.gfx_quaternary_button, "Uninstall", "combined-revert"),
            ):
                self.gfx_card.update_action(
                    button,
                    text=text,
                    payload={"action": "real_toolkit:" + action, "governor": ""},
                    enabled=not tk_busy and action not in tk_presented.blocked,
                    visible=True,
                )
        elif reason_key == "fedora-upstream-managed" and gfx.radv_route is None:
            # Fedora on a kernel older than 7.2: DryhoppedIPA's installer. On
            # 7.2 or newer the patched RADV alone takes over (below).
            installed = bool(gfx_state.get("dryhopped_installed"))
            patched_boot = installed and bool(gfx_state.get("dryhopped_boot_active"))
            buttons = iter((
                self.gfx_primary_button,
                self.gfx_secondary_button,
                self.gfx_tertiary_button,
                self.gfx_quaternary_button,
            ))
            if installed:
                # Upstream boots the patched entry once; these switch it on.
                self.gfx_card.update_action(
                    next(buttons),
                    text="Make the fix the default" if patched_boot else "Boot with the fix",
                    payload={
                        "action": "gfx1013_fedora_activate"
                        if patched_boot
                        else "gfx1013_fedora_boot_patched",
                        "governor": "",
                    },
                )
            self.gfx_card.update_action(
                next(buttons),
                text="Install / update",
                payload={"action": "gfx1013_fedora_install", "governor": ""},
            )
            if installed:
                self.gfx_card.update_action(
                    next(buttons),
                    text="Uninstall",
                    payload={"action": "gfx1013_fedora_uninstall", "governor": ""},
                )
            self.gfx_card.update_action(
                next(buttons),
                text="Open upstream project",
                payload={"action": "gfx1013_upstream", "governor": ""},
            )
        elif reason_key.startswith("bazzite-release-"):
            installed = bool(gfx_state.get("bazzite_async_installed"))
            installer_allowed = bool(gfx_state.get("direct_installer_allowed"))
            self.gfx_card.update_action(
                self.gfx_primary_button,
                text="Repair / update" if installed else "Install / update",
                payload={"action": "gfx1013_bazzite_install", "governor": ""},
                enabled=installer_allowed,
                tooltip="" if installer_allowed else "Requires Bazzite 44 with kernel 7.2.0-ogc4.1 or newer.",
            )
            self.gfx_card.update_action(
                self.gfx_secondary_button,
                text="Uninstall",
                payload={"action": "gfx1013_bazzite_uninstall", "governor": ""},
                visible=installed,
            )
            status_button = (
                self.gfx_tertiary_button if installed else self.gfx_secondary_button
            )
            self.gfx_card.update_action(
                status_button,
                text="Check status" if installed else "Open upstream project",
                payload={
                    "action": "gfx1013_bazzite_status"
                    if installed
                    else "bazzite_async_upstream",
                    "governor": "",
                },
            )
            self.gfx_card.update_action(
                self.gfx_quaternary_button,
                text="Open upstream project",
                payload={"action": "bazzite_async_upstream", "governor": ""},
                visible=installed,
            )
            # Only while the reviewed driver is in place but not always-on:
            # a damaged install needs Repair first, and an enabled one needs
            # neither the command nor a launch option.
            per_game = bool(gfx_state.get("bazzite_async_current")) and not bool(
                gfx_state.get("bazzite_async_enabled")
            )
            self.bazzite_enable_row.setVisible(per_game)
            self.bazzite_launch_row.setVisible(per_game)
            self._reveal_next_step(self.gfx_card, "bazzite_async", per_game)
        elif (
            _mapping(gfx_state.get("radv_async")).get("supported")
            and not bool(gfx_state.get("masta_async_compute_ready"))
        ):
            # Linux 7.2 or newer on the Arch family or Fedora: the patched RADV
            # alone, on the stock amdgpu that Bazzite's async-compute release uses.
            self._gfx_source_offered = True
            self._render_radv_async(
                _mapping(gfx_state.get("radv_async")),
                _mapping(gfx_state.get("source")),
                # Its uninstall runs DryhoppedIPA's Fedora-only installer.
                dryhopped_installed=reason_key == "fedora-upstream-managed"
                and bool(gfx_state.get("dryhopped_installed")),
                fedora=reason_key == "fedora-upstream-managed",
            )
        elif (
            _mapping(gfx_state.get("source")).get("supported")
            and not bool(gfx_state.get("masta_async_compute_ready"))
        ):
            # The independent source build: DryhoppedIPA's V33 patches for the
            # running kernel plus the patched RADV, beside the stock driver.
            self._gfx_source_offered = True
            self._render_gfx1013_source(_mapping(gfx_state.get("source")), masta_supported)
        elif (
            bool(kernel_upgrade.get("offered"))
            and bool(_mapping(gfx_state.get("source")).get("hide_offer"))
        ):
            # Debian 13: kernel 6.12 and Mesa 25.0 cannot drive the GPU, so the
            # desktop runs on the CPU. The backports kernel is the way out.
            self._render_debian_kernel(kernel_upgrade)
        else:
            if masta_supported:
                if not bool(gfx_state.get("masta_async_compute_ready")):
                    self.gfx_card.set_status("Available in stack below", "blue")
                    self.gfx_card.detail.setText(
                        tr(
                            "Use the matched MastaG kernel and Mesa buttons below. Installing only one half can hang the GPU."
                        )
                    )
            self.gfx_card.update_action(
                self.gfx_primary_button,
                text="View original GFX1013 project"
                if masta_supported
                else "Open upstream manual path",
                payload={"action": "gfx1013_upstream", "governor": ""},
            )

        fsr4 = _mapping(tools.get("fsr4"))
        fsr4_available = bool(fsr4.get("installer_available"))
        fsr4_installed = bool(fsr4.get("installed"))
        fsr4_current = bool(fsr4.get("current"))
        fsr4_state = str(fsr4.get("state") or "not-installed")
        self._fsr4_launch_option = str(fsr4.get("steam_launch_option") or "")
        self.fsr4_card.set_scope("All distributions · per game · no root", "purple")
        if fsr4_current:
            status, tone = ("Open" if fsr4.get("running") else "Ready"), "green"
            detail = tr(
                "Open the client, choose Scan Games, select games and press Install / update selected. "
                "Then add the launch option below to each game in Steam. Restore / recover selected undoes it."
            )
        elif fsr4_state == "invalid":
            status, tone = "Repair required", "orange"
            detail = tr("The client folder is incomplete or was changed. Reinstall it; your game backups are kept.")
        elif fsr4_state == "update-available":
            status, tone = "Update available", "blue"
            detail = tr("A newer BC250 build of the client is available. Updating keeps your games and backups.")
        elif fsr4_state == "other-version":
            status, tone = "Other version selected", "blue"
            detail = tr("The selected client build is not installed yet. Install brings it in; your games and backups are kept.")
        elif not fsr4_available:
            status, tone = "Unavailable", "gray"
            detail = tr("The client is built for x86_64 Linux only.")
        else:
            status, tone = "Not installed", "gray"
            detail = tr(
                "Downloads the pinned BC250 release, checks every file, and installs it in your user folder. "
                "Then open it and pick your games."
            )
        self.fsr4_card.set_status(status, tone)
        self.fsr4_card.detail.setText(detail)
        self._fsr4_view = {
            "state": fsr4, "status": status, "tone": tone, "detail": detail,
            # The build in use, not the one picked for the next install.
            "version": str(fsr4.get("version") or "") if fsr4_current else "",
        }
        self.fsr4_card.update_action(
            self.fsr4_install_button,
            text="Repair FSR4 client" if fsr4_state == "invalid"
            else "Update FSR4 client" if fsr4_state == "update-available"
            else "Reinstall" if fsr4_current
            else "Install FSR4",
            enabled=fsr4_available,
            visible=fsr4_available,
        )
        self.fsr4_card.update_action(
            self.fsr4_launch_button,
            text="Open OptiScaler Client",
            visible=fsr4_current,
            enabled=not fsr4.get("running"),
        )
        self.fsr4_card.update_action(
            self.fsr4_steam_all_button,
            text="Add to every Steam game",
            visible=fsr4_current,
        )
        self.fsr4_card.update_action(
            self.fsr4_remove_button, text="Remove", visible=fsr4_installed,
        )
        self.fsr4_card.update_action(
            self.fsr4_legacy_button,
            text="Remove old FSR4 V3 runtime",
            visible=bool(fsr4.get("legacy_v3_installed")),
        )
        self.fsr4_upstream_button.show()
        games = [dict(game) for game in fsr4.get("games") or () if isinstance(game, Mapping)]
        self._render_fsr4_games(games if FSR4_UI_ENABLED and fsr4_current else [])
        # The client's records outlive it: they are read with or without it.
        self._fsr4_records = (
            [dict(_mapping(item)) for item in fsr4.get("installations") or ()] if FSR4_UI_ENABLED else [],
            [dict(_mapping(item)) for item in fsr4.get("backups") or ()] if FSR4_UI_ENABLED else [],
        )

        self._render_directmesh(_mapping(tools.get("directmesh")))
        self._render_helixsr(_mapping(tools.get("helixsr")))
        self._render_upscaling()
        if hasattr(self, "community_presets_section"):
            self.community_presets_section.set_catalog_state(_mapping(tools.get("community_presets")))

        if hasattr(self, "advanced_tool_cards"):
            from bc250cc.application.preparation.advanced_tools import (
                AI_TOOL_KEYS,
                LABELS,
                tool_rows,
            )

            rows = {key: (status, detail, actions) for key, status, detail, actions in tool_rows(tools)}
            for key, (card, buttons) in self.advanced_tool_cards.items():
                card.setVisible(key in rows)
                if key in rows:
                    status, detail, actions = rows[key]
                    card.set_status(detail or status, "green" if status == "Installed" else "")
                    for action, button in buttons.items():
                        if key in AI_TOOL_KEYS:
                            button.setProperty("rowAction", bool(actions and action == actions[0]))
                        card.update_action(button, text=LABELS[action], visible=action in actions)

        self._render_accessories(_mapping(tools.get("accessories")))

        quick = _mapping(tools.get("quick_access"))
        if quick:
            ready = bool(quick.get("ready"))
            decky_detected = bool(quick.get("decky_detected"))
            decky_frontend_compatible = bool(
                quick.get("decky_frontend_compatible", True)
            )
            self.decky_card.detail.setText(
                tr(
                    "Quick Access is ready. Restart Game Mode or reload Decky if the panel is not visible yet."
                    if ready
                    else "Decky must be updated because this Steam client uses the renamed initialization API."
                    if decky_detected and not decky_frontend_compatible
                    else "Decky is detected, but the BC250 Quick Access plugin or its protected helper needs installation or repair."
                    if decky_detected
                    else "Decky is optional. It is never installed by generic dependency preparation."
                )
            )
        self._apply_compatibility_filter()
