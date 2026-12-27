"""Compatibility rows shared by TUI and Web, built from the host inventory."""

from __future__ import annotations

import os
from pathlib import Path

from bc250cc.application.preparation.distribution_rows import (
    acpi_offered,
    directmesh_offered,
    distribution_group,
    dynamic_uma_route,
    native_row_offered,
    STEAMOS_UMA_DETAIL,
)

from ..content import Panel
from ..i18n import tr, tr_format
from . import advanced_tools
from .base import guarded

_UMA_TITLE = "Dynamic UMA (512 MiB)"
_UMA_DETAIL = "Prepare the BC-250 scanout patch for your kernel. The workflow selects DKMS or rpm-ostree for this system."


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
    route = dynamic_uma_route(tools, family)
    if route == "native":
        return None  # The active kernel exposes it on the Boot parameters tab.
    actions = [compat.Action(tr("Check status"), lambda: service.gestionar_dynamic_uma("status"), confirm=False)]
    if upstream_action:
        actions.append(compat.Action(tr("Open upstream project"), show=lambda ui: ui.show_text(
            tr(_UMA_TITLE), "https://github.com/alexcid123/bc250-512mb-dynamic-vram-patch")))
    if route in {"dkms", "rpm-ostree"}:
        for verb, label, detail in (
            ("build", "Build UMA module",
             "Use the original UMA build script for the running kernel. On rpm-ostree systems it creates a local kmod RPM."),
            ("install", "Install UMA module",
             "Install the UMA module using DKMS or the local kmod previously built on this rpm-ostree system. Follow the terminal instructions for initramfs and reboot."),
            ("remove", "Uninstall",
             "Remove the UMA module installed with DKMS or rpm-ostree. Follow the terminal instructions to return to the distribution driver."),
        ):
            actions.append(compat.Action(tr(label), lambda action=verb: service.gestionar_dynamic_uma(action),
                                         tr(detail), danger=verb == "remove"))
    if route == "rpm-ostree":
        packages = tuple(data.get("uma_packages") or ())
        if packages:
            def install_local(ui):
                label = tr("Install local kmod")
                selected = ui.choose(label, [(path, Path(path).name) for path in packages])
                if selected is not None and ui.confirm(
                    tr("Stage a local UMA kmod built for the running kernel on an rpm-ostree deployment."), danger=True,
                ):
                    guarded(ui, label, lambda: service.gestionar_dynamic_uma("install_local", selected))
            actions.append(compat.Action(tr("Install local kmod"), show=install_local))
    return compat.component(
        tr(_UMA_TITLE), tr("Not available" if route == "status" else "Optional"), "dim", tr(STEAMOS_UMA_DETAIL if route == "status" and family == "steamos" else _UMA_DETAIL), actions,
        blocked=tr(STEAMOS_UMA_DETAIL if family == "steamos" else "This deployment is read-only and has no rpm-ostree route.") if route == "status" else "",
        scope=tr({"dkms": "DKMS", "rpm-ostree": "rpm-ostree"}.get(route, "")),
    )


_DIRECTMESH_DETAIL = "Mesh shaders for DX12 Ultimate games on the BC-250. Development build: a game can hang the GPU."


def _directmesh(service, state, compat):
    if not state:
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
    if video and native_row_offered(group, str(video.get("state") or "")):
        out.append(Panel(tr("Video"), [compat.vaapi(service, video)]))
    sensors = [
        compat.accessory(service, key, title, detail, accessories.get(key) or {})
        or compat.component(tr(title), tr("Checking"), "dim", tr(detail), [])
        for key, title, detail in compat.SENSORS
    ]
    out.append(Panel(tr("Board sensors"), sensors))
    if group == "steamos" and (tools.get("steamos_real_toolkit") or tools.get("gfx1013_compute")):
        session = (tools.get("steamos_readonly") or {}).get("toolkit_session") or {}
        out += compat.real_toolkit(service, tools, session)
        out.append(compat.alternative(service, tools))
    if ai_rows:
        out.append(Panel(tr(advanced_tools.AI_CATEGORY), ai_rows))
    return out
