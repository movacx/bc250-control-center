"""Settings actions shared by the terminal and web presentations."""
from __future__ import annotations

from bc250cc.application.preparation.advanced_tools import AI_CATEGORY as AI_CATEGORY
from bc250cc.application.preparation.advanced_tools import (
    AI_GUIDES,
    AI_PROJECTS,
    AI_TOOL_KEYS,
    LABELS,
    TITLES,
    run_tool,
    tool_rows,
)
from bc250cc.infrastructure.steam.community_presets import (
    FRAME_GENERATION,
    MODES,
    SCALERS,
)

from ..content import Panel
from ..i18n import tr
from .base import guarded, has_display


def _tool_action(service, compat, key, action):
    label = tr(LABELS[action])
    title = tr(TITLES[key][0])
    if action == "guide":
        guide = "\n\n".join(f"{index}. {tr(step)}" for index, step in enumerate(AI_GUIDES[key], 1))
        return compat.Action(label, show=lambda ui: ui.show_text(title, guide))
    if action == "upstream":
        return compat.Action(label, show=lambda ui: ui.show_text(title, AI_PROJECTS[key]))
    return compat.Action(
        label, lambda: run_tool(service, key, action),
        question=tr("SteamOS will restart now. Save your work before continuing.") if action == "reboot" else "",
        danger=action in {"stage", "reboot", "remove"}, confirm=action != "status",
    )


def compatibility_rows(service, tools, compat, *, upstream_action=True):
    system_rows, graphics_rows, ai_rows = [], [], []
    for key, status, detail, actions in tool_rows(tools):
        row = compat.component(
            tr(TITLES[key][0]), detail or tr(status), "ok" if status == "Installed" else "dim",
            tr(TITLES[key][1]), [
                _tool_action(service, compat, key, action)
                for action in actions if upstream_action or action != "upstream"
            ],
        )
        rows = ai_rows if key in AI_TOOL_KEYS else graphics_rows if key == "hdr_dynamic" else system_rows
        rows.append(row)
    return system_rows, graphics_rows, ai_rows


def community_panels(service, tools, compat):
    title = tr("Community game presets")
    state = tools.get("community_presets") or {}
    games = {row["appid"]: row for row in state.get("games") or ()}

    def configure(ui):
        appid = ui.choose(tr("Choose a Steam game"), [(key, game["name"]) for key, game in games.items()])
        if appid is None:
            return
        game = games[appid]
        current = game.get("current") or {}
        variants = {variant["index"]: variant for variant in game.get("community") or ()}
        actions = [("details", tr("Details"))]
        if game.get("mastag"):
            actions.append(("mode", tr("Preset mode")))
        if game.get("graphics_supported") or game.get("mastag"):
            actions += [("scaler", tr("Upscaler")), ("frame_generation", tr("Frame generation"))]
        if variants:
            actions.append(("variant", tr("Community profile")))
        if current.get("has_backup"):
            actions.append(("restore", tr("Restore")))
        selected = ui.choose(game["name"], actions)
        if selected is None:
            return
        if selected == "details":
            settings = (game.get("mastag_details") or {}).get("settings_detail") or ()
            notes = [f'{item["key"]} = {item["value"]}' for item in settings]
            notes += [variant["notes"] for variant in variants.values() if variant.get("notes")]
            ui.show_text(game["name"], "\n".join(notes) or tr("No additional details."))
            return
        if selected == "restore":
            if ui.confirm(tr("Restore the Steam settings saved for this account? Close Steam first."), danger=True):
                guarded(ui, title, lambda: service.restaurar_community_game_preset(appid))
            return
        options = {
            "mode": {name: name.capitalize() for name in MODES},
            "scaler": SCALERS, "frame_generation": FRAME_GENERATION,
            "variant": {key: entry["label"] for key, entry in variants.items()},
        }[selected]
        value = ui.choose(game["name"], [(key, tr(label)) for key, label in options.items()])
        if value is None:
            return
        field = {"mode": "mastag_mode", "variant": "variant_index"}.get(selected, selected)
        preview = tr(options[value])
        if selected == "variant":
            entry = variants[value]
            preview += "\n" + "\n".join(str(entry[key]) for key in ("compat_tool", "launch_options") if entry.get(key))
        if ui.confirm(f"{preview}\n\n{tr('Close Steam before saving. Changes apply the next time the game starts.')}",
                      danger=selected == "variant"):
            guarded(ui, title, lambda: service.aplicar_plan_community_game_preset(appid, **{field: value}))

    def refresh(ui):
        if ui.confirm(tr("Refresh game catalogs")):
            ok, data = ui.run(title, lambda: service.community_game_presets(refresh=True))
            if isinstance(data, Exception):
                ui.notify(str(data), "warn")
            elif ok and isinstance(data, dict):
                failed = data.get("refresh_failed") or ()
                ui.notify(", ".join(failed) if failed else tr("Done"), "warn" if failed else "ok")
            ui.refresh()

    actions = [compat.Action(tr("Refresh game catalogs"), show=refresh)]
    if games:
        actions.insert(0, compat.Action(tr("Browse game presets"), show=configure))
    return [Panel(title, [compat.component(
        title, str(len(games)), "dim", tr("MastaG and Necrosiak presets for installed Steam games."), actions,
    )])]


def couch_panels(service, tools, compat):
    state = tools.get("couch_memory") or {}
    if not (state.get("supported") and state.get("board")):
        return []
    title = tr("Couch 250 memory profiles")
    detail = tr("Manage UMA, GTT, ZRAM and kernel settings with a backup.")
    actions = []
    if not state.get("grub"):
        detail = tr("Couch 250 requires booting through GRUB.")
    elif not (state.get("installed") and state.get("memcfg")):
        actions.append(compat.Action(tr("Prepare"), lambda: service.gestionar_couch_memory("install"), danger=True))
    else:
        def profiles(ui):
            data = service.estado_perfiles_couch()
            available = {profile["id"]: profile for profile in data.get("profiles") or ()}
            if not available:
                ui.notify(tr("No memory profiles found."), "warn")
                return
            profile = ui.choose(title, [(key, item.get("label") or key) for key, item in available.items()])
            if profile is None:
                return
            item = available[profile]
            summary = str(item.get("summary") or item.get("description") or profile)
            if ui.confirm(f"{tr('Apply profile')} · {profile}\n\n{summary}", danger=True):
                guarded(ui, title, lambda: service.gestionar_couch_memory("apply", profile_id=profile))

        actions += [
            compat.Action(tr("Memory profiles"), show=profiles),
            compat.Action(tr("Restore previous memory settings"),
                          lambda: service.gestionar_couch_memory("restore"), danger=True),
        ]
        if has_display():
            actions.append(compat.Action(tr("Open Couch 250 launcher"),
                                         lambda: service.gestionar_couch_memory("launch"), confirm=False))
    return [Panel(title, [compat.component(title, "", "dim", detail, actions)])]
