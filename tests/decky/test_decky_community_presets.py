"""Unit tests for Decky Quick Access community presets, pre-launch browser & RADV."""

from __future__ import annotations

import asyncio
import gzip
import importlib.util
import json
import sys
import types
import xml.etree.ElementTree as ET
from pathlib import Path


def _load_decky_main():
    if "decky" not in sys.modules:
        fake = types.ModuleType("decky")
        fake.DECKY_PLUGIN_SETTINGS_DIR = "/tmp"
        fake.DECKY_USER_HOME = "/tmp"
        fake.logger = types.SimpleNamespace(
            info=lambda *a, **k: None,
            warning=lambda *a, **k: None,
            error=lambda *a, **k: None,
        )
        sys.modules["decky"] = fake
    path = Path(__file__).resolve().parents[2] / "apps" / "decky" / "main.py"
    spec = importlib.util.spec_from_file_location("decky_main_community_test", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_decky_community_presets_installed_discovery_and_radv(tmp_path: Path):
    mod = _load_decky_main()
    cache = tmp_path / ".cache" / "bc250-control-center"
    cache.mkdir(parents=True, exist_ok=True)

    # Installed Steam game manifest
    apps_dir = tmp_path / ".local" / "share" / "Steam" / "steamapps"
    apps_dir.mkdir(parents=True, exist_ok=True)
    (apps_dir / "appmanifest_1245620.acf").write_text(
        '"AppState"\n{\n\t"appid"\t\t"1245620"\n\t"name"\t\t"ELDEN RING"\n}\n',
        encoding="utf-8",
    )

    mastag = {
        "schema": 1,
        "generated": "2026-12-19T12:00:00Z",
        "games": [
            {
                "compat": "working",
                "proxy": ["dxgi.dll"],
                "match": {"steam": ["1245620"], "title": ["elden ring"]},
                "notes": [{"fg_advice": {"advice": "works", "input": "dlssg", "when": {"upscaler_input": "fsr31"}}}],
                "settings": [
                    {"key": "FSR.Sharpness", "value": "0.5", "when": {"gpu": "amd"}},
                    {"key": "Nvidia.Only", "value": "1", "when": {"gpu": "nvidia"}},
                ],
            }
        ],
    }
    (cache / "mastag-game-presets.json.gz").write_bytes(gzip.compress(json.dumps(mastag).encode()))
    community = {
        "_meta": {"version": "5"},
        "1245620": {
            "label": "Stable BC-250",
            "stability": "Verified",
            "compat_tool": "Proton-Experimental",
            "launch_options": "RADV_PERFTEST=gpl %command%",
            "radv": {"match": "eldenring.exe", "options": {"radv_enable_unified_heap_on_apu": False}},
            "requires": {"uma_min_mb": 4096},
        },
    }
    (cache / "community-game-presets.json").write_text(json.dumps(community), encoding="utf-8")

    # Existing manual ~/.drirc rule
    drirc = tmp_path / ".drirc"
    drirc.write_text(
        '<driconf><device><application name="MyManualGame"><option name="allow_glsl_extension_directive_midshader" value="true"/></application></device></driconf>\n',
        encoding="utf-8",
    )

    plugin = mod.Plugin()
    plugin._community_home = lambda: tmp_path  # type: ignore[method-assign]

    # Query without running game -> discovers installed_matches for pre-launch setup
    browse = asyncio.run(plugin.game_community_presets("", "", False))
    assert browse["ok"] is True
    assert len(browse["installed_matches"]) == 1
    assert browse["installed_matches"][0]["app_id"] == "1245620"

    # Query specific game
    res = asyncio.run(plugin.game_community_presets("1245620", "ELDEN RING", False))
    assert res["ok"] is True
    assert res["found"] is True
    assert res["installed_game"] is True
    assert res["mastag"] is True
    assert res["mastag_details"]["has_frame_gen"] is True
    assert res["settings"] == ["FSR.Sharpness"]
    assert res["community"][0]["radv"]["match"] == "eldenring.exe"
    tool_root = apps_dir.parent / "compatibilitytools.d" / "proton-cachyos-native-bc250"
    tool_root.mkdir(parents=True)
    (tool_root / "compatibilitytool.vdf").touch()
    coach = asyncio.run(plugin.game_community_presets("1245620", "ELDEN RING", False))
    assert coach["coach_graphics"] is True
    assert "proton-cachyos-native-bc250" in coach["coach_proton"]
    valve_proton = apps_dir / "common" / "Proton - Experimental"
    valve_proton.mkdir(parents=True)
    (valve_proton / "proton").touch()
    (valve_proton / "toolmanifest.vdf").touch()
    manifest = apps_dir / "appmanifest_1493710.acf"
    partial = '"AppState" { "name" "Proton Experimental" "installdir" "Proton - Experimental" '
    manifest.write_text(partial + '"StateFlags" "2" }')
    assert "proton_experimental" not in mod._installed_valve_proton(tmp_path)
    manifest.write_text(partial + '"StateFlags" "4" }')
    coach = asyncio.run(plugin.game_community_presets("1245620", "ELDEN RING", False))
    assert "proton_experimental" in coach["coach_proton"]

    async def step(account, action, data=None):
        result = await plugin.community_preset_transaction("1245620", account, action, data)
        assert result["ok"] is True, result
        return result

    account = "12345"
    choice = {"mastag_mode": "matching", "variant_index": 0, "applied_variant": "Stable BC-250",
              "radv": {"match": "eldenring.exe", "options": {"radv_enable_unified_heap_on_apu": False}}}
    before = {"launch_options": "--user-args", "compat_tool": "proton_9"}
    after = {"launch_options": "RADV_PERFTEST=gpl %command%", "compat_tool": "proton_experimental"}
    original_drirc = drirc.read_bytes()
    state_path = cache.parents[1] / ".config/bc250-control-center/community_game_state.json"
    state_path.parent.mkdir(parents=True)
    desktop = {"1245620": {"backup": {"launch_options": "--legacy-user"}}}
    state_path.write_text(json.dumps({"version": 1, "games": desktop}))

    started = asyncio.run(step(account, "begin", {"before": before, "after": after, "choice": choice}))
    operation = started["pending"]
    assert drirc.read_bytes() == original_drirc
    assert asyncio.run(step("67890", "status"))["pending"] is None
    assert asyncio.run(step("67890", "status"))["current"] == {}
    assert asyncio.run(step(account, "status"))["pending"]["before"] == before
    asyncio.run(step(account, "abort", {"id": operation["id"]}))
    assert asyncio.run(step(account, "status"))["current"] == {}
    assert drirc.read_bytes() == original_drirc

    started = asyncio.run(step(account, "begin", {"before": before, "after": after, "choice": choice}))
    asyncio.run(step(account, "commit", {"id": started["pending"]["id"]}))
    root = ET.parse(drirc).getroot()
    apps = {el.attrib.get("name"): el for el in root.findall("./device/application")}
    assert "MyManualGame" in apps
    assert "BC250 Control Center: eldenring.exe" in apps
    blocked = asyncio.run(plugin.community_preset_transaction(
        "1245620", "67890", "begin", {"before": before, "after": after, "choice": choice}))
    assert blocked["ok"] is False

    restore = asyncio.run(step(account, "begin", {"restore": True, "before": after}))
    assert restore["pending"]["after"] == before
    asyncio.run(step(account, "commit", {"id": restore["pending"]["id"]}))
    assert drirc.read_bytes() == original_drirc
    assert json.loads(state_path.read_text())["games"] == desktop


def test_superkeka_controls_use_only_supported_commands(monkeypatch):
    mod = _load_decky_main()
    plugin = mod.Plugin()
    monkeypatch.setattr(mod, "_superkeka_active", lambda: True)
    monkeypatch.setattr(mod.os, "access", lambda *_: True)
    monkeypatch.setattr(mod, "_decky_read_text", lambda path: "hibernate")
    monkeypatch.setattr(mod.pathlib.Path, "exists", lambda path: False)
    monkeypatch.setattr(mod.pathlib.Path, "is_file", lambda path: path.name == "hib")
    calls = []

    def run(argv, **kwargs):
        calls.append(argv)
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(mod.subprocess, "run", run)
    status = asyncio.run(plugin.sleep_status())
    assert status["provider"] == "superkeka"
    assert status["mode"] == "hibernate"
    assert status["hibernate_ready"] and not status["s3_ready"]
    assert not asyncio.run(plugin.set_sleep_mode("pause"))["ok"]
    assert asyncio.run(plugin.set_sleep_mode("hibernate"))["ok"]
    assert asyncio.run(plugin.set_sleep_shutdown_mode("default"))["ok"]
    assert calls == [
        ["/etc/bc250-sleep/bc250-sleep", "mode", "hibernate"],
        ["/etc/bc250-sleep/bc250-sleep", "shutdown", "default"],
    ]


def test_sleep_provider_changes_in_one_decky_session(monkeypatch, tmp_path):
    mod = _load_decky_main()
    plugin = mod.Plugin()
    monkeypatch.setattr(mod, "_decky_os_release", lambda: {"ID": "bazzite"})
    service = tmp_path / "systemd-suspend.service.d"
    service.mkdir()
    native = service / "bc250-native-sleep.conf"
    alternative = service / "bc250-sleep.conf"
    original_path = Path
    monkeypatch.setattr(mod, "pathlib", types.SimpleNamespace(
        Path=lambda path: service / original_path(path).name
    ))
    installed = {plugin._NATIVE_SLEEP_BIN}
    monkeypatch.setattr(mod.os, "access", lambda path, _: path in installed)
    monkeypatch.setattr(mod.subprocess, "run", lambda *args, **kwargs: types.SimpleNamespace(
        returncode=0, stdout='{"installed":true,"mode":"pause"}', stderr=""
    ))
    native.touch()
    assert asyncio.run(plugin.sleep_status())["provider"] == "movacx"
    alternative.touch()
    assert "conflict" in asyncio.run(plugin.sleep_status())["error"]
    native.unlink()
    installed.clear()
    assert not asyncio.run(plugin.sleep_status())["ok"]
    installed.add("/etc/bc250-sleep/bc250-sleep")
    assert asyncio.run(plugin.sleep_status())["provider"] == "superkeka"
    alternative.unlink()
    assert not asyncio.run(plugin.sleep_status())["installed"]
    native.touch()
    installed.add(plugin._NATIVE_SLEEP_BIN)
    assert asyncio.run(plugin.sleep_status())["provider"] == "movacx"
