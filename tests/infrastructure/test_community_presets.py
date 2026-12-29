"""Comprehensive unit tests for MastaG + BC-250 community per-game presets."""

from __future__ import annotations

import gzip
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from bc250cc.infrastructure.steam import community_presets, steam_launch_options
from bc250cc.shared.errors import ActionNeeded


def _setup_steam_home(home: Path) -> tuple[Path, Path]:
    steam_root = home / ".local" / "share" / "Steam"
    apps_dir = steam_root / "steamapps"
    common_dir = apps_dir / "common" / "CodeVein2" / "Binaries" / "Win64"
    common_dir.mkdir(parents=True, exist_ok=True)
    (common_dir / "CodeVein2-Win64-Shipping.exe").write_bytes(b"MZ")

    (apps_dir / "appmanifest_2362060.acf").write_text(
        '"AppState"\n{\n\t"appid"\t\t"2362060"\n\t"name"\t\t"Code Vein 2"\n\t"installdir"\t\t"CodeVein2"\n}\n',
        encoding="utf-8",
    )

    compat_dir = steam_root / "compatibilitytools.d" / "GE-Proton10-34"
    compat_dir.mkdir(parents=True, exist_ok=True)

    localcfg = steam_root / "userdata" / "12345" / "config" / "localconfig.vdf"
    localcfg.parent.mkdir(parents=True, exist_ok=True)
    localcfg.write_text(
        '"UserLocalConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n\t\t\t\t"apps"\n\t\t\t\t{\n\t\t\t\t\t"2362060"\n\t\t\t\t\t{\n\t\t\t\t\t\t"LaunchOptions"\t\t"--skip-intro"\n\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n',
        encoding="utf-8",
    )

    globalcfg = steam_root / "config" / "config.vdf"
    globalcfg.parent.mkdir(parents=True, exist_ok=True)
    globalcfg.write_text(
        '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t\t"Steam"\n\t\t\t{\n\t\t\t}\n\t\t}\n\t}\n}\n',
        encoding="utf-8",
    )
    return localcfg, globalcfg


def _write_catalogs(home: Path) -> None:
    cache = home / ".cache" / "bc250-control-center"
    cache.mkdir(parents=True, exist_ok=True)
    mastag = {
        "schema": 1,
        "generated": "2026-12-19T00:00:00Z",
        "games": [
            {
                "title": "Code Vein II",
                "compat": "working",
                "proxy": ["dxgi.dll"],
                "match": {"exe": ["CodeVein2-Win64-Shipping.exe"], "title": ["code vein ii"]},
                "notes": [
                    {"fg_advice": {"advice": "works", "input": "dlssg", "when": {"upscaler_input": "fsr31"}}},
                    {"fg_advice": {"advice": "broken", "input": "dlssg", "when": {"gpu": "nvidia"}}},
                ],
                "settings": [
                    {"key": "Spoofing.Dxgi", "value": "false", "when": {"gpu": "amd, intel"}},
                    {"key": "NvidiaOnly.Flag", "value": "true", "when": {"gpu": "nvidia"}},
                ],
            }
        ],
    }
    (cache / "mastag-game-presets.json.gz").write_bytes(gzip.compress(json.dumps(mastag).encode()))
    community = {
        "_meta": {"version": "5", "updated": "2026-12-18"},
        "2362060": {
            "name": "Code Vein 2",
            "stability": "stable",
            "proton": "GE-Proton10-34",
            "compat_tool": "GE-Proton10-34",
            "launch_options": "MANGOHUD=1 gamemoderun %command%",
            "radv": {
                "match": "CodeVein2-Win64-Shipping.exe",
                "options": {"radv_enable_unified_heap_on_apu": False},
            },
            "requires": {"uma_min_mb": 4096, "note": "Set UMA >= 4G in BIOS"},
            "notes": "UE5 DX12 fix",
            "configs": [
                {
                    "label": "Experimental",
                    "stability": "testing",
                    "compat_tool": "proton_experimental",
                    "launch_options": "RADV_PERFTEST=gpl %command%",
                }
            ],
        },
    }
    (cache / "community-game-presets.json").write_text(json.dumps(community), encoding="utf-8")


def test_exe_matching_amd_filtering_and_frame_gen_extraction(tmp_path: Path):
    _setup_steam_home(tmp_path)
    _write_catalogs(tmp_path)

    info = community_presets.lookup_game_presets("2362060", "Code Vein 2", home=tmp_path)
    assert info["loaded"] is True
    assert info["found"] is True
    # Matched via .exe even though manifest title is "Code Vein 2" and MastaG has "code vein ii"
    assert info["mastag"] is True
    details = info["mastag_details"]
    assert details["compat"] == "working"
    assert details["has_frame_gen"] is True
    assert len(details["fg_advice"]) == 1
    assert details["fg_advice"][0]["input"] == "dlssg"
    # NVIDIA-only settings filtered out
    assert info["settings"] == ["Spoofing.Dxgi"]

    # Variants normalized + Proton installation detected
    assert len(info["community"]) == 2
    assert info["community"][0]["proton_installed"] is True
    assert info["community"][0]["radv"]["options"]["radv_enable_unified_heap_on_apu"] is False


def test_apply_plan_and_full_restore_preserves_user_drirc(tmp_path: Path):
    localcfg, globalcfg = _setup_steam_home(tmp_path)
    _write_catalogs(tmp_path)
    fake_proc = tmp_path / "fake_proc"
    fake_proc.mkdir()

    # Pre-existing user rule in ~/.drirc must survive both apply and restore
    drirc = tmp_path / ".drirc"
    original_drirc = (
        b'<?xml version="1.0"?>\n<!-- before -->\n<driconf>\n'
        b'<device driver="radeonsi"><application name="Work"/></device>\n'
        b'<device><application name="UserCustomApp" executable="CodeVein2-Win64-Shipping.exe">'
        b'<option name="mesa_glthread" value="true"/></application></device>\n'
        b'</driconf>\n<!-- after -->\n'
    )
    drirc.write_bytes(original_drirc)

    res = community_presets.apply_game_preset_plan(
        "2362060",
        mastag_mode="matching",
        variant_index=0,
        apply_launch=True,
        apply_proton=True,
        apply_radv=True,
        home=tmp_path,
        proc=fake_proc,
    )
    assert res["changed"] is True
    assert res["changed_launch"] is True
    assert res["changed_proton"] is True
    assert res["changed_radv"] is True

    # Verify VDF files
    saved_launch = steam_launch_options.read_launch_options(localcfg.read_text(encoding="utf-8"), "2362060")
    assert saved_launch == "BC250_GAME_PRESET=matching MANGOHUD=1 gamemoderun %command%"
    saved_proton = steam_launch_options.read_compat_tool(globalcfg.read_text(encoding="utf-8"), "2362060")
    assert saved_proton == "GE-Proton10-34"

    # Verify ~/.drirc contains BOTH user's app and CodeVein2 rule
    root = ET.parse(drirc).getroot()
    apps = {el.attrib.get("name"): el for el in root.findall("./device/application")}
    assert "UserCustomApp" in apps
    assert "BC250 Control Center: CodeVein2-Win64-Shipping.exe" in apps

    # Now restore defaults
    restored = community_presets.restore_game_preset("2362060", home=tmp_path, proc=fake_proc)
    assert restored["restored"] is True
    assert restored["changed"] is True

    assert steam_launch_options.read_launch_options(localcfg.read_text(encoding="utf-8"), "2362060") == "--skip-intro"
    assert steam_launch_options.read_compat_tool(globalcfg.read_text(encoding="utf-8"), "2362060") == ""

    root_after = ET.parse(drirc).getroot()
    apps_after = {el.attrib.get("name"): el for el in root_after.findall("./device/application")}
    assert "UserCustomApp" in apps_after
    assert drirc.read_bytes() == original_drirc
    assert "BC250 Control Center: CodeVein2-Win64-Shipping.exe" not in apps_after


def test_preset_launch_options_validation():
    with pytest.raises(ActionNeeded):
        community_presets.preset_launch_options("FOO=1 BC250_GAME_PRESET=0 %command%", "matching")
    with pytest.raises(ValueError):
        community_presets.merge_community_launch_options("", "bad\nline")


def _select_account(profile, account):
    root = profile.parents[3]
    steam_id = 76561197960265728 + int(account)
    (root / "config/loginusers.vdf").write_text(
        f'"users" {{ "{steam_id}" {{ "MostRecent" "1" }} }}', encoding="utf-8",
    )


def test_desktop_restore_keeps_each_steam_account(tmp_path):
    first, config = _setup_steam_home(tmp_path)
    _write_catalogs(tmp_path)
    proc = tmp_path / "proc"
    proc.mkdir()
    second = first.parents[2] / "67890/config/localconfig.vdf"
    second.parent.mkdir(parents=True)
    second.write_text(first.read_text().replace("--skip-intro", "--account-two"))
    _select_account(first, 12345)
    community_presets.apply_game_preset_plan("2362060", mastag_mode="matching", variant_index=0,
                                             apply_radv=False, home=tmp_path, proc=proc)
    _select_account(first, 67890)
    with pytest.raises(ActionNeeded, match="account that applied"):
        community_presets.apply_game_preset_plan("2362060", variant_index=0, home=tmp_path, proc=proc)
    community_presets.apply_game_preset_plan("2362060", mastag_mode="off", home=tmp_path, proc=proc)
    community_presets.restore_game_preset("2362060", home=tmp_path, proc=proc)
    assert steam_launch_options.read_launch_options(second.read_text(), "2362060") == "--account-two"
    assert "BC250_GAME_PRESET=matching" in steam_launch_options.read_launch_options(first.read_text(), "2362060")
    assert steam_launch_options.read_compat_tool(config.read_text(), "2362060") == "GE-Proton10-34"
    _select_account(first, 12345)
    community_presets.restore_game_preset("2362060", home=tmp_path, proc=proc)
    assert steam_launch_options.read_launch_options(first.read_text(), "2362060") == "--skip-intro"
    assert steam_launch_options.read_compat_tool(config.read_text(), "2362060") == ""


@pytest.mark.parametrize("target_name", ["config.vdf", "community_game_state.json"])
def test_desktop_apply_and_restore_roll_back_after_a_write_fails(tmp_path, monkeypatch, target_name):
    local, config = _setup_steam_home(tmp_path)
    _write_catalogs(tmp_path)
    proc = tmp_path / "proc"
    proc.mkdir()
    drirc = tmp_path / ".drirc"
    drirc.write_text('<driconf><device driver="radeonsi"/></driconf>\n')
    state = community_presets.state_path(tmp_path)
    paths = (local, config, drirc, state)
    def snapshot():
        return {path: path.read_bytes() if path.exists() else None for path in paths}
    def apply():
        return community_presets.apply_game_preset_plan(
            "2362060", mastag_mode="matching", variant_index=0, home=tmp_path, proc=proc)
    def restore():
        return community_presets.restore_game_preset("2362060", home=tmp_path, proc=proc)
    replace = Path.replace

    def fail_write(path, target):
        if target.name == target_name:
            raise PermissionError("simulated write failure")
        return replace(path, target)

    for action in (apply, restore):
        before = snapshot()
        with monkeypatch.context() as patch:
            patch.setattr(Path, "replace", fail_write)
            with pytest.raises(PermissionError, match="simulated write"):
                action()
        assert snapshot() == before
        action()

    config.unlink()
    before = snapshot()
    with pytest.raises(ActionNeeded, match="missing"):
        apply()
    assert snapshot() == before


def test_recovery_undoes_interrupted_desktop_update(tmp_path):
    import base64

    from bc250cc.infrastructure.steam import preset_files

    local, config = _setup_steam_home(tmp_path)
    path = community_presets.state_path(tmp_path)
    path.parent.mkdir(parents=True)
    def encode(value):
        return base64.b64encode(value).decode()
    old_local, old_config = local.read_bytes(), config.read_bytes()
    new_local, new_config = old_local + b" ", old_config + b" "
    preset_files.recovery_path(path).write_text(json.dumps([
        [str(local), encode(old_local), encode(new_local)],
        [str(config), encode(old_config), encode(new_config)],
    ]))
    local.write_bytes(new_local)
    assert preset_files.recover_files(path, {local, config}) is True
    assert local.read_bytes() == old_local
    assert config.read_bytes() == old_config


def test_scaler_and_frame_generation_use_closed_values_and_restore(tmp_path):
    local, _ = _setup_steam_home(tmp_path)
    _write_catalogs(tmp_path)
    proc = tmp_path / "proc"
    proc.mkdir()
    result = community_presets.apply_game_preset_plan(
        "2362060", scaler="freefg-hlxfsr4", frame_generation="true", home=tmp_path, proc=proc,
    )
    assert result["changed_launch"]
    options = steam_launch_options.read_launch_options(local.read_text(), "2362060")
    assert options == "BC250_OPTISCALER_EXTRA=FrameGen.Enabled=true PROTON_USE_OPTISCALER=freefg-hlxfsr4 %command% --skip-intro"
    assert community_presets.graphics_options(options) == {"scaler": "freefg-hlxfsr4", "frame_generation": "true"}
    with pytest.raises(ActionNeeded, match="existing OptiScaler"):
        community_presets.graphics_launch_options('BC250_OPTISCALER_EXTRA="A=B;C=D" %command%', None, "false")
    with pytest.raises(ValueError, match="requires OptiScaler"):
        community_presets.graphics_launch_options("PROTON_USE_OPTISCALER=0 %command%", None, "true")
    community_presets.restore_game_preset("2362060", home=tmp_path, proc=proc)
    assert steam_launch_options.read_launch_options(local.read_text(), "2362060") == "--skip-intro"
