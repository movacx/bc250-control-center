"""Compatibility rows shared by TUI and Web, built from the host inventory."""

from __future__ import annotations

import os
from pathlib import Path

from bc250cc.application.preparation.distribution_rows import (
    BAZZITE_EAC_ENABLE,
    BAZZITE_EAC_REVERT,
    CACHYOS_EAC_BOOT,
    CACHYOS_EAC_SETUP,
    acpi_offered,
    directmesh_offered,
    distribution_group,
    dynamic_uma_route,
    native_row_offered,
)

from ..content import Panel
from ..i18n import tr, tr_format
from . import advanced_tools
from .base import guarded

_UMA_TITLE = "Dynamic UMA (512 MiB)"


def load_uma_packages(tools: dict, family: str) -> tuple[str, ...]:
    """Offer reviewed local kmods by name, from the host rather than the web client."""
    if dynamic_uma_route(tools, family) != "rpm-ostree":
        return ()
    data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    output = data / "bc250-control-center" / "dynamic-uma" / os.uname().release / "out"
    paths = set()
    for folder in (output, Path.home() / "Downloads"):
        try:
            paths.update(str(path) for path in folder.glob("kmod-amdgpu-bc250-512mb-*.rpm")
                         if path.is_file() and not path.is_symlink())
        except OSError:
            continue
    return tuple(sorted(paths)[:32])



def _dynamic_uma(service, tools, data, family, compat, *, upstream_action=True):
    from apps.desktop.core.compatibility_dialogs import dynamic_uma_copy

    route = dynamic_uma_route(tools, family)
    if route in {"status", "native"}:
        return None
    uma_copy = dynamic_uma_copy(route)
    uma_built, uma_queued, uma_active = data.get("uma_progress") or (False, False, False)
    actions = [compat.Action(tr("Check status"), lambda: service.gestionar_dynamic_uma("status"), confirm=False)]
    if upstream_action:
        actions.append(compat.Action(tr("Open upstream project"), show=lambda ui: ui.show_text(
            tr(_UMA_TITLE), "https://github.com/alexcid123/bc250-512mb-dynamic-vram-patch")))
    if route in {"dkms", "rpm-ostree"}:
        for verb, label in (
            ("build", "Build UMA module"),
            ("install", "Install UMA module"),
            ("remove", "Uninstall"),
        ):
            actions.append(compat.Action(tr(label), lambda action=verb: service.gestionar_dynamic_uma(action),
                                         tr(uma_copy[verb]), danger=verb == "remove"))
    if route == "rpm-ostree":
        packages = tuple(data.get("uma_packages") or ())
        if packages:
            def install_local(ui):
                label = tr("Install local kmod")
                selected = ui.choose(label, [(path, Path(path).name) for path in packages])
                if selected is not None and ui.confirm(
                    tr(uma_copy["install_local"]), danger=True,
                ):
                    guarded(ui, label, lambda: service.gestionar_dynamic_uma("install_local", selected))
            actions.append(compat.Action(tr("Install local kmod"), show=install_local))
    if uma_active:
        status_label, status_tone = tr("Active"), "ok"
    elif uma_queued:
        status_label, status_tone = tr("Reboot required"), "warn"
    elif uma_built:
        status_label, status_tone = f"{tr('Ready')} · 2/3", "info"
    else:
        status_label, status_tone = tr("Not installed"), "dim"
    step1 = f"1. {tr('Build UMA module')}" + (" ✓" if uma_built or uma_queued or uma_active else "")
    step2 = f"2. {tr('Install UMA module')}" + (" ✓" if uma_queued or uma_active else "")
    step3 = f"3. {tr('Reboot required')}" + (" ✓" if uma_active else "")
    detail = f"{tr(uma_copy['detail'])} ({step1} · {step2} · {step3})"
    return compat.component(
        tr(_UMA_TITLE), status_label, status_tone, detail, actions,
        scope=tr(uma_copy["scope"]),
    )


_DIRECTMESH_DETAIL = "Mesh shaders for DX12 Ultimate games on the BC-250. Development build: a game can hang the GPU."


def _directmesh(service, state, compat):
    if not state or not (state.get("supported") or state.get("installed")):
        return None
    supported, installed = bool(state.get("supported")), bool(state.get("installed"))
    newer = state.get("newer") or {}
    status, tone = (("Unsupported", "dim") if not supported else ("Update available", "warn") if newer and installed else
                    ("Installed", "ok") if installed else ("Not installed", "dim"))
    run = service.gestionar_directmesh
    tag = str(state.get("selected_tag") or "")

    def version(ui) -> None:
        names = [(r["tag"], r["version"] + ("  " + tr("Recommended") if r.get("default") else "")) for r in state.get("releases") or ()]
        picked = ui.choose(tr("Choose version"), names + [("", tr("Check for new DirectMesh releases"))])
        if picked == "":
            guarded(ui, "DirectMesh", lambda: run("releases"))
        elif picked:
            guarded(ui, "DirectMesh", lambda: run(f"select:{picked}"))

    actions = []
    if supported:
        label = tag.removeprefix("directmesh-v")
        actions.append(compat.Action(tr("Reinstall") if installed else tr_format("Install {name}", name=label) if label else tr("Install"),
                              lambda: run(f"upgrade:{tag}" if tag else "install"), tr(_DIRECTMESH_DETAIL), True))
        actions.append(compat.Action(tr("Choose version"), show=version))
    if installed:
        actions.append(compat.Action(tr("Steam launch option"), show=lambda ui: ui.show_text(
            tr("Steam launch option"), str(state.get("launch_option") or ""))))
        actions.append(compat.Action(tr("Check mesh shaders"), lambda: run("check"), confirm=False))
        actions.append(compat.Action(tr("Remove"), lambda: run("uninstall"), "", True))
    version_text = str(state.get("installed_version") or "")
    return compat.component("DirectMesh" + (f" {version_text}" if version_text else ""), tr(status), tone, tr(_DIRECTMESH_DETAIL),
                     actions, risk=tr("Bazzite · container · experimental") if state.get("experimental") else "",
                     blocked="" if supported else tr(str(state.get("reason") or "")),
                     scope=tr("Bazzite · container · experimental") if state.get("experimental")
                     else tr(str(state.get("host_scope") or "")),
                     launch_option=str(state.get("launch_option") or "") if installed else "")


def _provider_inventory(tools):
    gfx = tools.get("gfx1013_compute") or {}
    return {**tools, "steamos_real_toolkit": gfx.get("steamos_real_toolkit") or tools.get("steamos_real_toolkit") or {}}


def steamos_driver_panels(service, tools, compat, panels):
    if not (tools.get("steamos_real_toolkit") or tools.get("gfx1013_compute")):
        return
    session = (tools.get("steamos_readonly") or {}).get("toolkit_session") or {}
    for panel in compat.real_toolkit(service, _provider_inventory(tools), session):
        if panel.title not in {tr("Audio and TV"), tr("Controllers and wireless")}:
            continue
        existing = next((item for item in panels if item.title == panel.title), None)
        if existing:
            existing.blocks.extend(panel.blocks)
        else:
            panels.append(panel)


def _eac_row(service, tools, compat):
    """Both frontends use the same distribution-specific operations and confirmations."""
    cachy = tools.get("cachyos_eac") or {}
    bazzite = tools.get("bazzite_eac") or {}
    requirements = tr("TPM 2.0, Secure Boot and IOMMU enabled")
    if cachy.get("supported"):
        installed = bool(cachy.get("kernel_installed"))
        active = bool(cachy.get("kernel_active"))
        actions = [compat.Action(
            tr("Repair / update EAC kernel" if installed else "Install / repair EAC kernel"),
            lambda: service.gestionar_cachyos_eac("setup"),
            f"{tr(CACHYOS_EAC_SETUP)}\n\nsudo eac-setup · {requirements}", True,
        )]
        if installed and cachy.get("eac_setup_available"):
            actions.append(compat.Action(
                tr("Reboot into EAC kernel"), lambda: service.gestionar_cachyos_eac("boot"),
                f"{tr(CACHYOS_EAC_BOOT)}\n\nsudo eac-setup boot", True,
            ))
        if cachy.get("eac_status_available"):
            actions.append(compat.Action(tr("Check EAC status"), lambda: service.gestionar_cachyos_eac("status"),
                                         confirm=False))
        status = "Active · EAC kernel" if active else "Installed" if installed else (
            "Available" if cachy.get("eac_setup_available") else "Update cachyos-settings"
        )
        return compat.component(tr("Easy Anti-Cheat kernel (CachyOS)"), tr(status), "ok" if active else "dim",
                                f"{requirements}\n{tr(CACHYOS_EAC_BOOT)}", actions, scope="CachyOS · EAC v2")
    if bazzite.get("supported"):
        active = bool(bazzite.get("kargs_active"))
        available = bool(bazzite.get("ujust_available"))
        actions = []
        if available:
            for op, label, description in (("enable", "Enable EAC boot args", BAZZITE_EAC_ENABLE),
                                           ("revert", "Revert EAC boot args", BAZZITE_EAC_REVERT)):
                actions.append(compat.Action(
                    tr(label), lambda key=op: service.gestionar_bazzite_eac(key),
                    tr(description), True,
                ))
            actions.append(compat.Action(tr("Check EAC status"), lambda: service.gestionar_bazzite_eac("status"),
                                         confirm=False))
        status = "Active · EAC args" if active else "Available" if available else "Unavailable"
        return compat.component(tr("Easy Anti-Cheat (Bazzite)"), tr(status), "ok" if active else "dim",
                                f"{requirements}\nujust check-anticheat", actions, blocked="" if available else "ujust", scope="Bazzite · EAC v2")
    return None


def compatibility_panels(service, tools, data, family, compat, graphics, *, acpi, governors, web=False):
    family = str(tools.get("os_family") or family)
    group = distribution_group(family)
    setup = tools.get("system_setup") or {}
    accessories = tools.get("accessories") or {}
    acpi_state = setup.get("acpi") or {}
    system_rows, graphics_rows, ai_rows = advanced_tools.compatibility_rows(
        service, tools, compat, upstream_action=not web,
    )
    system = [
        acpi(service, acpi_state, bool(setup.get("helper_available")))
        if acpi_offered(group, str(acpi_state.get("status") or "")) else None,
        _eac_row(service, tools, compat),
        compat.pacman_lock(service, data.get("lock") or {}),
        compat.kernel_headers(service, data.get("headers") or {}),
        compat.real_sleep(service, accessories.get("real_sleep") or {}),
        compat.read_only_mode(service, tools.get("steamos_readonly") or {}) if group == "steamos" else None,
        *system_rows,
    ]
    if group == "steamos":
        system.append(compat.component(tr("BC250 SteamOS diagnostics"), "", "dim", "", [
            compat.Action(tr("BC250 SteamOS diagnostics"), lambda: service.diagnostico_steamos(), confirm=False),
        ]))
    mesh = tools.get("directmesh") or {}
    rows = [graphics.mesa(service, tools), graphics.gfx1013(service, tools, family),
            _directmesh(service, mesh, compat) if directmesh_offered(group, mesh) else None,
            _dynamic_uma(service, tools, data, family, compat, upstream_action=not web),
            *graphics_rows, *graphics.mastag(service, tools, family)]
    out = [
        Panel(tr("System"), [row for row in system if row is not None]),
        Panel(tr("GPU governor"), governors),
        Panel(tr("Kernel and graphics"), [row for row in rows if row is not None]),
    ]
    video = tools.get("vaapi_video") or {}
    video_state = str(video.get("state") or "")
    if video and native_row_offered(group, video_state) and (
        video.get("installed") or (video.get("supported", True) and video_state != "unsupported")
    ):
        out.append(Panel(tr("Video"), [compat.vaapi(service, video)]))
    sensors = [
        compat.accessory(service, key, title, detail, accessories.get(key) or {})
        or compat.component(tr(title), tr("Checking"), "dim", tr(detail), [])
        for key, title, detail in compat.SENSORS
    ]
    out.append(Panel(tr("Board sensors"), sensors))
    if group == "steamos" and (tools.get("steamos_real_toolkit") or tools.get("gfx1013_compute")):
        tools = _provider_inventory(tools)
        session = (tools.get("steamos_readonly") or {}).get("toolkit_session") or {}
        providers = compat.real_toolkit(service, tools, session)
        providers.append(compat.alternative(service, tools))
        categories = {panel.title: panel for panel in out}
        for panel in providers:
            if not panel.blocks or panel.title in {tr("Audio and TV"), tr("Controllers and wireless")}:
                continue
            if panel.title not in categories:
                categories[panel.title] = Panel(panel.title, [])
                if panel.title == tr("Video"):
                    out.insert(out.index(categories[tr("Board sensors")]), categories[panel.title])
                else:
                    out.append(categories[panel.title])
                    if not web:
                        categories[panel.title].badge = panel.badge
            categories[panel.title].blocks.extend(panel.blocks)
    if ai_rows:
        out.append(Panel(tr(advanced_tools.AI_CATEGORY), ai_rows))
    return [panel for panel in out if panel.blocks]
