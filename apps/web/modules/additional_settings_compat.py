"""Presentación web basada en apps/tui/pages/compat.py.

Compatibility as rows: one line per component, what it is in Details, what it offers under Enter.

Every row reads the tools snapshot the desktop's cards read and calls the
service method the desktop's buttons call. Texts are the desktop's own.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from bc250cc.application.preparation import toolkit_rows
from bc250cc.application.preparation.steamos_providers import ALTERNATIVE_ACTIONS
from bc250cc.application.system import accessory_rows, kernel_option_rows

from apps.desktop.core import compatibility_dialogs as dialogs
from apps.tui.content import Choice, Info, Panel
from apps.tui.i18n import tr, tr_format
from apps.tui.pages.base import guarded

TONES = {"green": "ok", "orange": "warn", "red": "bad", "blue": "accent", "gray": "dim"}
#: (key, title, what it is) of each accessory; the sleep row has its own function.
SENSORS = (
    ("apu_telemetry", "Power delivery readings (I2C mod)",
     "Author: onlinermm, BC250-Telemetry. A service that reads the voltage regulators: input voltage, rails and VRM "
     "temperatures. With the bc250_vrm driver loaded it reads that driver and needs no modification; without it, it "
     "needs the I2C wires soldered to the board. It also writes the readings to /run/bc250 for CoolerControl and MangoHud."),
    ("vrm_sensor", "Power delivery readings (kernel driver)",
     "Author: Liam McLoughlin (Hexxeh), bc250-vrm-dkms. Reads the voltage regulator through the fan chip, without the "
     "I2C wires: input voltage, CPU and GPU rails and VRM temperatures. Builds with DKMS for the running kernel."),
    ("vram_sensor", "VRAM temperature (kernel driver)",
     "Author: Liam McLoughlin (Hexxeh), bc250-memory-dkms. Reads the eight GDDR6 chips through the SMU and shows them "
     "as a normal sensor in Control Center, sensors and MangoHud. Builds with DKMS for the running kernel and "
     "follows kernel updates."),
)
ACCESSORIES = (
    ("hdmi_ac3", "HDMI audio · Dolby Digital 5.1",
     "Encodes 5.1 sound to AC-3 in real time for receivers and soundbars that only take Dolby Digital over HDMI, with "
     "PipeWire's own AC-3 profile and ALSA's a52 encoder."),
    ("hdmi_cec", "TV control · HDMI-CEC",
     "Valve's cecd, the CEC daemon SteamOS uses: the TV turns on when the BC-250 wakes and sleeps when it suspends, and "
     "its remote works as input. Needs a DisplayPort-to-HDMI adapter that passes CEC."),
    ("thermalright", "Thermalright cooler display",
     "TRCC Linux drives the LCD on Thermalright coolers. After you save a theme once, it plays in Desktop and Game Mode "
     "without any window open."),
    ("corsair", "Corsair fans and RGB",
     "OpenLinkHub replaces iCUE on Linux for Corsair hubs, AIOs, fans and lighting, with its own control panel. The "
     "NexGen3D Steam Machine PRO case uses it for its Commander Duo."),
)
SLEEP_DETAIL = accessory_rows.REAL_SLEEP_DETAIL
LOCK_DETAIL = ("pacman keeps a lock file while it changes packages. An update that was cut off (power loss, a closed "
               "terminal) leaves it behind, and every later install fails with \"unable to lock database\".")
LOCK_QUESTION = ("No package manager is running, so the lock was left behind by an interrupted update. This removes it "
                 "with your password in the terminal. It checks again first and stops, removing nothing, if a package "
                 "manager has started meanwhile.")
HEADERS_DETAIL = ("Drivers built with DKMS (fans, power and memory sensors) need the headers of the running kernel. A "
                  "partial update can leave them for another version, and those drivers stop loading at the next restart.")
HEADERS_QUESTION = ("The running kernel and its headers do not match, so drivers built with DKMS (fans, sensors) stop "
                    "loading after the next restart. This installs the right headers with your password in the "
                    "terminal; when your distribution no longer has them, it updates the kernel and its headers "
                    "together. Then it rebuilds the DKMS drivers. If the kernel was updated, restart the computer "
                    "afterwards.")
#: VA-API states as the desktop's card words them: (status, tone, sentence).
VAAPI = {
    "active": ("Active", "ok", "Programs that use VA-API encode and decode with it. For streaming while you play, "
               "choose H.264."),
    "relogin-required": ("Log out to apply", "warn",
                         "Installed. Log out and back in (or restart) so programs pick it up."),
    "outdated": ("Update available", "warn",
                 "A newer reviewed version is available. Install builds and switches to it."),
    "invalid": ("Incomplete", "warn", "The files that switch it on are there but the driver is missing. Install it "
                "again or remove it."),
    "managed-elsewhere": ("Managed externally", "accent", "Another installer already switches this driver on (its own "
                          "scripts or the SteamOS toolkit). Remove that one first to manage it here."),
    "hardware-vcn": ("Not needed", "dim", "The kernel's experimental hardware video block is on (amdgpu.bc250_vcn=1), "
                     "and radeonsi drives it."),
}
VAAPI_DETAIL = ("The BC-250 has no working video block, so programs fall back to software video. This driver encodes "
                "H.264 on the GPU and HEVC mostly on the CPU, and decodes both, for Sunshine, OBS, Steam Remote Play, "
                "ffmpeg and browsers.")


@dataclass
class Action:
    """One thing a row can do. ``question`` "" runs at once: it only reads, or only shows something."""

    label: str
    work: Callable[[], Any] | None = None
    question: str = ""
    danger: bool = False
    show: Callable[[Any], None] | None = None  # instead of running: a text, a picker
    enabled: bool = True
    confirm: bool = True
    placement: str = ""


@dataclass
class Fila(Choice):
    """Fila de escritorio y sus operaciones, sin widgets ni ejecución al dibujar."""

    acciones: list[Action] | None = None
    encendida: bool | None = None
    scope: str = ""
    argument: str = ""
    launch_option: str = ""
    game_id: str = ""
    game_name: str = ""
    upscaler: str = ""


def component(title: str, status: str, tone: str, detail: str, actions: list[Action], *, risk: str = "", undo: str = "",
              blocked: str = "", on: bool | None = None, scope: str = "", argument: str = "", launch_option: str = "") -> Fila:
    return Fila(label=title, badge=status, badge_tone=tone, info=Info(detail, risk, undo, blocked),
                enabled=bool(actions), acciones=actions, encendida=on, scope=scope, argument=argument, launch_option=launch_option)


def more(title: str, detail: str, actions: list[Action]) -> Choice:
    return component(title, "", "dim", detail, actions)


# -- System -----------------------------------------------------------------------------------------


def pacman_lock(service, state: dict) -> Choice | None:
    kind = state.get("state")
    words = {"stale": ("Stuck", "warn"), "in-use": ("In use", "dim"), "free": ("Not locked", "dim")}
    if kind not in words:
        return None
    holders = ", ".join(state.get("holders") or ())
    detail = tr(LOCK_DETAIL) + (" " + tr_format("Running now: {names}", names=holders) if holders else "")
    actions = [Action(tr("Release lock"), service.liberar_bloqueo_pacman, tr(LOCK_QUESTION))] if kind == "stale" else []
    status, tone = words[kind]
    return component(tr("Package manager lock · pacman"), tr(status), tone, detail, actions)


def kernel_headers(service, state: dict) -> Choice | None:
    kind = state.get("state")
    words = {"mismatch": ("Mismatched", "warn"), "missing": ("Missing", "warn"),
             "modules-missing": ("Drivers not built", "warn"), "reboot-pending": ("Restart needed", "warn"),
             "ok": ("Ready", "ok")}
    if kind not in words:
        return None
    said = {
        "mismatch": lambda: tr_format("Running kernel: {kernel}. Installed headers: {headers}.",
                                      kernel=state.get("kernel_package") or state.get("kernel"), headers=state.get("headers")),
        "missing": lambda: tr_format("No headers for the running kernel {kernel}.", kernel=state.get("kernel")),
        "modules-missing": lambda: tr_format("Not built for this kernel: {names}.", names=", ".join(state.get("modules") or ())),
        "reboot-pending": lambda: tr("The kernel was updated. Restart the computer to use it."),
    }.get(kind, str)()
    actions = [Action(tr("Repair"), service.reparar_cabeceras_kernel, tr(HEADERS_QUESTION))] \
        if kind in ("mismatch", "missing", "modules-missing") else []
    status, tone = words[kind]
    return component(tr("Kernel headers · DKMS"), tr(status), tone, " ".join(filter(None, (tr(HEADERS_DETAIL), said))), actions)


def real_sleep(service, info: dict) -> Choice | None:
    state = info.get("state")
    words = {"installed": ("Installed", "accent"), "broken": ("Incomplete", "warn"), "not-installed": ("Not installed", "dim")}
    if state not in words:
        return None
    reason = str(info.get("reason") or "") if state == "not-installed" else ""
    hibernate = info.get("mode") == "hibernate"
    note = ("Hibernation needs a swap file or partition on the disk; there is only compressed memory now."
            if info.get("needs_swap") and (hibernate or not info.get("s3_supported")) else
            "Only S3 (memory) here: this system's initramfs does not bring a hibernated session back."
            if info.get("hibernate_ready") is False else "")

    def manage(action):
        return lambda: service.manage_accessory("real_sleep", action)

    actions = []
    if not reason and info.get("installable", True):
        actions.append(Action(tr("Reinstall" if state == "installed" else "Install"), manage("install"), "\n\n".join(
            (tr(accessory_rows.REAL_SLEEP_INSTALL), tr(accessory_rows.REAL_SLEEP_POWER_OFF))), True))
    if state == "installed":
        if (info.get("s3_supported") if hibernate
                else info.get("hibernate_ready") is not False and info.get("hibernate_supported", True)):
            actions.append(Action(tr("Use S3 (memory)" if hibernate else "Use hibernation"),
                                  manage("mode-s3" if hibernate else "mode-hibernate")))
        wake = info.get("power_off") == "wake"
        actions.append(Action(tr("Normal power off" if wake else "Turn on with a gamepad"),
                              manage("poweroff-default" if wake else "poweroff-wake")))
    if state in ("installed", "broken"):
        actions.append(Action(tr("Remove"), manage("remove"), tr(accessory_rows.REAL_SLEEP_REMOVE), True))
    if not actions:
        return None
    status, tone = words[state]
    return component(f"Sleep · bc250-native-sleep · {tr(accessory_rows.REAL_SLEEP_TAG)}", tr(status), tone, " ".join(filter(None, (tr(SLEEP_DETAIL), tr(note)))),
                     actions, risk=tr(accessory_rows.REAL_SLEEP_INSTALL), undo=tr(accessory_rows.REAL_SLEEP_REMOVE),
                     blocked=tr(reason))


def accessory(service, key: str, title: str, detail: str, info: dict) -> Choice | None:
    state = str(info.get("state") or "")
    if state == "unsupported" or state not in accessory_rows.STATES:
        return None
    status, tone, install = accessory_rows.STATES[state]
    note = accessory_rows.NOTES.get((key, state), "")
    blocked = tr(str(info.get("blocked_reason") or note)) if state == "unsupported" else ""
    if state == "error":
        note = tr_format("Control Center could not check this on your system ({error}). Send a report from "
                         "Settings › Support so it can be fixed.", error=str(info.get("error") or "unknown error"))
    installed = state in ("update-available", "relogin-required", "installed", "active")
    actions = []
    if install:
        label = "Install service" if key == "apu_telemetry" and install == "Install" else install
        work = (lambda: service.gestionar_apu_telemetry("install")) if key == "apu_telemetry" else \
            (lambda: service.manage_accessory(key, "install"))
        actions.append(Action(tr(label), work, ""))
    if key == "hdmi_cec" and (installed or state == "managed-elsewhere"):
        actions.append(Action(tr("Open TV control"), show=lambda ui: tv_control(ui, service)))
    if installed:
        work = (lambda: service.gestionar_apu_telemetry("uninstall")) if key == "apu_telemetry" else \
            (lambda: service.manage_accessory(key, "remove"))
        actions.append(Action(tr("Remove service" if key == "apu_telemetry" else "Remove"), work, tr(accessory_rows.removal_text(key)), True))
    return component(tr(title), tr(status), TONES.get(tone, "dim"),
                     " ".join(filter(None, (tr(detail), "" if blocked else tr(note)))), actions, blocked=blocked)


#: The CEC actions of the TV remote that make sense without its picture.
TV_ACTIONS = (("tv-on", "Turn the TV on"), ("tv-off", "Turn the TV off"), ("switch", "Use this input"),
              ("amp-on", "Wake the receiver"), ("volume-up", "Volume up"), ("volume-down", "Volume down"), ("mute", "Mute"))


def tv_control(ui, service) -> None:
    ok, status = ui.run(tr("TV control · HDMI-CEC"), service.tv_control_status)
    if not ok or not isinstance(status, dict):
        return
    picked = ui.choose(tr("TV control · HDMI-CEC"), [(key, tr(label)) for key, label in TV_ACTIONS])
    if picked is not None:
        guarded(ui, tr("TV control · HDMI-CEC"), lambda: service.tv_control_action(picked))


# -- Kernel boot options ----------------------------------------------------------------------------


#: Options whose name already says what switching them on does.
TITLED = (kernel_option_rows.CU_UNLOCK_OPTION, kernel_option_rows.CH7218_QUIRK_OPTION, kernel_option_rows.CH7218_VRR_OPTION,
          kernel_option_rows.PCON_FORCE_DSC_OPTION, kernel_option_rows.RELINK_AT_BOOT_OPTION, kernel_option_rows.MEMORY_SENSOR_OPTION,
          kernel_option_rows.DYNAMIC_UMA_OPTION)


def _bazzite_kernel_options_state(tools: dict) -> dict | None:
    from bc250cc.infrastructure.distros.bazzite.bazzite_extra_kargs import EXTRAS

    base_map = (
        ("mitigations=off", tools.get("bazzite_mitigations") or {}),
        ("nosmt", tools.get("bazzite_smt") or {}),
        ("loglevel=0", tools.get("bazzite_boot_messages") or {}),
    )
    extra = tools.get("bazzite_extra") or {}
    if not any(item.get("available") for _, item in base_map) and not any(
        (extra.get(spec.key) or {}).get("available") for spec in EXTRAS
    ):
        return None
    arguments: dict[str, dict] = {}
    parameters: dict[str, dict] = {}
    allowed: list[str] = []
    for arg, item in base_map:
        if not item.get("available"):
            continue
        managed, configured = bool(item.get("managed")), bool(item.get("configured"))
        active = bool(item.get("active"))
        if item.get("reboot_required") and active == configured:
            active = not configured
        arguments[arg] = {
            "managed": managed,
            "configured": configured,
            "active": active,
            "external": configured and not managed,
        }
        allowed.append(arg)
    for spec in EXTRAS:
        arg = spec.spec.argument
        item = extra.get(spec.key) or {}
        if not item.get("available"):
            continue
        managed, configured = bool(item.get("managed")), bool(item.get("configured"))
        active = bool(item.get("active"))
        if item.get("reboot_required") and active == configured:
            active = not configured
        arguments[arg] = {
            "managed": managed,
            "configured": configured,
            "active": active,
            "external": bool(item.get("external", configured and not managed)),
        }
        parameters[arg] = {"supported": bool(item.get("supported"))}
        allowed.append(arg)
    return {
        "available": bool(allowed),
        "backend": "rpm-ostree",
        "distro": "bazzite",
        "allowed": allowed,
        "arguments": arguments,
        "parameters": parameters,
        "cu_unlock": {
            "supported": bool((parameters.get(kernel_option_rows.CU_UNLOCK_OPTION) or {}).get("supported")),
            "mode": "",
        },
        "values": {},
    }


def _bazzite_toggle_work(service, option: str, on: bool):
    from bc250cc.infrastructure.distros.bazzite.bazzite_extra_kargs import EXTRAS

    if option == "mitigations=off":
        return lambda: service.gestionar_mitigaciones_bazzite("restore" if on else "disable")
    if option == "nosmt":
        return lambda: service.gestionar_smt_bazzite("restore" if on else "disable")
    if option == "loglevel=0":
        return lambda: service.gestionar_mensajes_arranque_bazzite("restore" if on else "hide")
    by_arg = {spec.spec.argument: spec.key for spec in EXTRAS}
    key = by_arg.get(option)
    if key:
        return lambda k=key, a=("restore" if on else "enable"): service.gestionar_karg_bazzite(k, a)
    return None


def kernel_options(service, setup: dict, mine: dict | None = None, *, bazzite_tools: dict | None = None) -> Panel | None:
    state = setup.get("kernel_options") or {}
    if not (setup.get("helper_available") and state.get("available")):
        synthesized = _bazzite_kernel_options_state(bazzite_tools or {}) if bazzite_tools else None
        if synthesized is None:
            return None
        state = synthesized
    is_rpm_ostree = state.get("backend") == "rpm-ostree"
    arguments = state.get("arguments") or {}
    allowed = set(state.get("allowed") or (row[0] for row in kernel_option_rows.ROWS))
    managed = {key for key, value in arguments.items() if (value or {}).get("managed")}
    rows, missing = [], []
    for option, title, add, restore in kernel_option_rows.ROWS:
        if option == kernel_option_rows.MEMORY_SENSOR_OPTION and (
            arguments.get(kernel_option_rows.MEMORY_SMU_GUARD_OPTION) or {}
        ).get("configured"):
            continue
        item = arguments.get(option) or {}
        parameter = option in kernel_option_rows.PARAMETER_OPTIONS
        supported = ((state.get("parameters") or {}).get(option) or {}).get("supported") if parameter else \
            (state.get("cu_unlock") or {}).get("supported") if option == kernel_option_rows.CU_UNLOCK_OPTION else True
        if option not in allowed:
            continue  # another boot loader's or another distribution's option
        offered = bool(supported or item.get("managed") or item.get("configured") or item.get("external"))
        status, tone = (("Set outside Control Center", "accent") if item.get("external") else
                        ("Reboot required", "warn") if bool(item.get("configured")) != bool(item.get("active")) else
                        ("Enabled", "ok") if item.get("active") else ("Disabled", "dim") if offered else ("Not available here", "dim"))
        on = option in managed
        wanted = tuple(sorted(managed - {option} if on else managed | {option}))
        name, text, button, weight = kernel_option_rows.CONFIRMATIONS.get(option, kernel_option_rows.CONFIRMATIONS["nosmt"])
        question = "" if on else tr(text)
        is_danger = not on and (weight == "red" or option not in kernel_option_rows.NEUTRAL)
        work = (
            _bazzite_toggle_work(service, option, on)
            if is_rpm_ostree
            else (lambda w=wanted: service.gestionar_opciones_kernel(w))
        )
        restore_label = "Restore SMT" if (is_rpm_ostree and option == "nosmt") else restore
        actions = [] if item.get("external") or not offered or work is None else [
            Action(tr(restore_label if on else add), work, question, is_danger, confirm=not on)
        ]
        row = component(tr(title), "" if status in ("Enabled", "Disabled") else tr(status), tone,
                        f"{tr(title)} · {tr('Kernel argument')}: {option}\n\n{tr(text)}", actions, undo=tr(restore_label),
                        on=bool(item.get("configured")) if offered else None, argument=option,
                        blocked=tr("Set outside Control Center") if item.get("external") else
                        "" if offered else tr("Not available here"))
        (rows if offered else missing).append(row)
    for key, argument, title, hint, placeholder in kernel_option_rows.MASTAG_VALUES:
        if state.get("backend") == "steamos-grub":
            continue
        item = (state.get("values") or {}).get(argument) or {}
        if not (item.get("supported") or item.get("managed")):
            continue
        external = bool(item.get("external") and not item.get("managed"))
        configured, active = item.get("configured"), item.get("active")
        status = "Set outside Control Center" if external else "Reboot required" if configured != active else str(active or "Default")
        actions = []
        if item.get("supported") and not item.get("external"):
            def edit(ui, k=key, label=title, current=str(configured or placeholder), format_hint=hint):
                value = ui.ask_kernel_value(tr(label), current, k, tr(format_hint))
                if ui.confirm(tr("The change applies after reboot."), danger=True):
                    ui.run(tr(label), lambda: service.gestionar_valor_kernel_mastag(k, value))
            actions.append(Action(tr("Configure"), show=edit))
        if item.get("managed"):
            actions.append(Action(tr("Restore"), lambda k=key: service.gestionar_valor_kernel_mastag(k, ""), tr("Restore"), True))
        rows.append(component(tr(title), tr(status), "accent" if external else "warn" if configured != active else "dim",
                              f"{argument}\n{tr(hint)}", actions, argument=argument,
                              blocked=tr("Set outside Control Center") if external else ""))
    if missing:  # what this kernel or board cannot offer is there to look up, not to scroll past
        mine = {} if mine is None else mine
        shown = bool(mine.get("missing"))
        rows.append(Choice(f"{'-' if shown else '+'} {tr('Not available here')} ({len(missing)})", lambda ui: mine.update(missing=not shown),
                           tone="dim", id="missing", badge=" "))
        missing = missing if shown else []
    return Panel(tr("Kernel boot options"), rows + missing, badge=str(state.get("backend") or "")) if rows or missing else None


def live_smt(service, setup: dict) -> Choice | None:
    state = setup.get("kernel_options") or {}
    smt = state.get("smt") or {}
    if not (setup.get("helper_available") and state.get("available") and smt.get("supported")):
        return None
    if "nosmt" not in (state.get("allowed") or ("nosmt",)):
        return None
    now = smt.get("control") == "on"
    return component(tr("SMT right now"), "", "dim",
                     tr("The CPU runs one thread per core until you turn it back on or restart: some games run "
                        "smoother, others slower. Nothing is saved: the next boot starts as the kernel boot options say."),
                     [Action(tr("Turn SMT off now" if now else "Turn SMT on now"),
                             lambda: service.gestionar_smt_vivo("off" if now else "on"))],
                     on=now, argument=tr("Current session"))


# -- Graphics ---------------------------------------------------------------------------------------


def vaapi(service, state: dict) -> Choice:
    kind, supported = str(state.get("state") or "not-installed"), bool(state.get("supported", True))
    status, tone, sentence = VAAPI.get(kind, ("Not installed" if supported else "Not compatible", "dim", VAAPI_DETAIL))
    installed = bool(state.get("installed"))
    title = tr("Hardware video · VA-API")

    def manage(action):
        return lambda: service.gestionar_vaapi(action)

    actions = []
    if supported and kind not in ("managed-elsewhere", "hardware-vcn", "active", "relogin-required"):
        actions.append(Action(tr("Update" if kind == "outdated" else "Reinstall" if kind == "invalid" else "Install"), manage("install"), tr(dialogs.VAAPI["install"][1]), True))
    if installed and kind != "invalid":
        actions.append(Action(tr("Test"), manage("test"), confirm=False))
    flatpak = state.get("flatpak") or {}
    if installed and kind not in ("invalid", "managed-elsewhere") and flatpak.get("available") \
            and (not flatpak.get("applied") or not state.get("alias", True)):
        actions.append(Action(tr("Allow Flatpak apps"), manage("flatpak"), tr(dialogs.VAAPI["flatpak"][1])))
    driver32 = str((state.get("driver32") or {}).get("state") or "unsupported")
    if installed and kind not in ("invalid", "managed-elsewhere") and kind != "outdated" and driver32 in ("not-installed", "needs-libs", "outdated"):
        is_steamos = str(state.get("family") or "").strip().lower() == "steamos" or driver32 == "needs-libs"
        actions.append(Action(tr("Update 32-bit driver" if driver32 == "outdated" else "Repair 32-bit driver" if driver32 == "needs-libs" else "Add 32-bit driver"), manage("install32"), tr(dialogs.vaapi_copy("install32", steamos=is_steamos)[1]), True))
    if installed:
        actions.append(Action(tr("Remove"), manage("uninstall"), tr(dialogs.VAAPI["uninstall"][1]), True))
    return component(title, tr(status), tone, tr(sentence), actions,
                     blocked="" if supported else tr(str(state.get("blocked_reason") or "")))


# -- SteamOS ----------------------------------------------------------------------------------------


def read_only_mode(service, state: dict) -> Choice | None:
    if not state.get("available"):
        return None
    mode, session = str(state.get("state") or "unknown"), state.get("toolkit_session") or {}
    running = bool(session.get("running"))
    status, tone = (("In use", "accent") if running else ("Interrupted", "warn") if session.get("restore_pending") else
                    {"enabled": ("Protected", "ok"), "disabled": ("Writable", "warn")}.get(mode, ("Unknown", "dim")))

    def manage(action):
        return lambda: service.gestionar_solo_lectura_steamos(action)

    actions = [Action(tr("Status"), manage("status"), confirm=False)]
    if not running:
        actions += [Action(tr("Disable"), manage("disable"), "", True), Action(tr("Enable"), manage("enable")),
                    Action(tr("Free /var space"), manage("free-var"))]
    return component(tr("SteamOS read-only mode"), tr(status), tone,
                     "", actions)


def real_toolkit(service, tools: dict, session: dict) -> list[Panel]:
    state = tools.get("steamos_real_toolkit") or {}
    presented = toolkit_rows.toolkit_presentation(state)
    running = str(session.get("action") or "toolkit") if session.get("running") else ""
    groups: dict[str, list[Choice]] = {}
    for category, names, descriptions, keys in toolkit_rows.TOOLS:
        if not toolkit_rows.toolkit_row_offered(keys[0], state, presented):
            continue
        note = presented.notes.get(keys[0])
        detail = " ".join(tr(part) for part in ((note,) if isinstance(note, str) else note or (descriptions[0],)))
        status = toolkit_rows.installed_status(keys[0], state)
        status = ("", "dim") if status is None else (tr(status[0]), TONES.get(status[1], "dim"))
        owned = any(key in presented.protected for key in keys)
        if owned:
            status = ("BC250 Control Center", "accent")
        if keys[0] == "verify" and state.get("lost_after_update"):
            status = (tr("Incomplete"), "warn")
        actions = []
        for index, key in enumerate(keys):
            if key in presented.blocked or (key == "put-back" and not state.get("lost_after_update")):
                continue
            label = tr(toolkit_rows.LABELS[key][0]) if index or len(keys) == 1 else tr(toolkit_rows.primary_label(key))
            actions.append(Action(label, lambda k=key: service.gestionar_real_toolkit_steamos(k), "",
                                  toolkit_rows.is_removal(key), confirm=not toolkit_rows.reads_only(key)))
        blocked = ""
        if running:
            shown = toolkit_rows.LABELS.get(running)
            blocked, actions = tr_format("Another toolkit action is running: {name}", name=tr(shown[0]) if shown else running), []
        elif not actions and owned:
            blocked = "BC250 Control Center"
        groups.setdefault(category, []).append(component(
            tr(names[0]), *status, detail, actions, blocked=blocked, scope="SteamOS · rpf16rj",
        ))
    titles = {"toolkit": "SteamOS toolkit", "system": "System", "graphics": "Kernel and graphics", "video": "Video",
              "audio": "Audio and TV", "drivers": "Controllers and wireless"}
    return [Panel(tr(titles[key]), rows, badge="rpf16rj") for key, rows in groups.items()]


def alternative(service, tools: dict) -> Panel:
    toolkit = tools.get("steamos_real_toolkit") or {}
    alt_state = toolkit_rows.alternative_state_from_gfx(tools.get("gfx1013_compute") or {})
    presented = toolkit_rows.alternative_presentation(alt_state, toolkit)
    rows = []
    for _category, names, descriptions, keys in toolkit_rows.ALTERNATIVE_TOOLS:
        head = keys[0]
        if not toolkit_rows.alternative_row_offered(head, alt_state, toolkit, presented):
            continue
        note = presented.notes.get(head)
        detail = " ".join(tr(part) for part in ((note,) if isinstance(note, str) else note or (descriptions[0],)))
        if presented.foreign and head in {"kernel-install", "graphics-install"}:
            status = ("rpf16rj", "warn")
        else:
            evidence = toolkit_rows.alternative_installed_status(head, alt_state, toolkit)
            status = ("", "dim") if evidence is None else (tr(evidence[0]), TONES.get(evidence[1], "dim"))
        actions = [
            Action(tr(ALTERNATIVE_ACTIONS[key][0]), lambda k=key: service.gestionar_alternativa_steamos(k), "",
                   toolkit_rows.is_removal(key), confirm=not toolkit_rows.reads_only(key))
            for key in keys if key not in presented.blocked
        ]
        rows.append(component(tr(names[0]), *status, detail, actions,
                              scope="SteamOS · keyboardspecialist", blocked="rpf16rj" if presented.foreign and not actions else ""))
    return Panel(tr("Kernel and graphics"), rows, badge="keyboardspecialist")
