"""Unit tests for Couch 250 complete memory profile integration."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest
from bc250cc.infrastructure.distros.cachyos import couch_memory
from bc250cc.shared.errors import ActionNeeded


def _patch_supported(monkeypatch, *, installed: bool = True, memcfg: bool = True, grub: bool = True, board: bool = True):
    monkeypatch.setattr(
        couch_memory,
        "availability",
        lambda distro_id: {
            "supported": distro_id in {"cachyos", "cachy"},
            "grub": grub,
            "board": board,
            "installed": installed,
            "memcfg": memcfg,
        },
    )


def test_inventory_returns_profiles_and_status(monkeypatch):
    _patch_supported(monkeypatch, installed=True, memcfg=True)

    def fake_run(cmd, **_kwargs):
        if "list-profiles" in cmd:
            payload = [
                {"id": "gaming", "label": "Gaming 8G", "uma_mb": 8192, "builtin": True, "summary": "UMA 8G · GTT 8G"},
                {"id": "INVALID ID!", "label": "Ignored"},
            ]
        else:
            payload = {"profile": "gaming", "reboot_required": False}
        return SimpleNamespace(returncode=0, stdout=json.dumps(payload), stderr="")

    monkeypatch.setattr(couch_memory.subprocess, "run", fake_run)
    inv = couch_memory.inventory("cachyos")
    assert inv["installed"] is True
    assert len(inv["profiles"]) == 1
    assert inv["profiles"][0]["id"] == "gaming"
    assert inv["status"]["profile"] == "gaming"


def test_inventory_rejects_non_cachyos_or_non_grub(monkeypatch):
    _patch_supported(monkeypatch, grub=False)
    with pytest.raises(ActionNeeded):
        couch_memory.inventory("cachyos")

    _patch_supported(monkeypatch, grub=True)
    with pytest.raises(ActionNeeded):
        couch_memory.inventory("fedora")


def test_command_apply_restore_delete_and_save(monkeypatch):
    _patch_supported(monkeypatch, installed=True, memcfg=True)

    apply_cmd = couch_memory.command("cachyos", "apply", profile_id="gaming-8g")
    assert "/usr/bin/couch250-ctl apply gaming-8g" in apply_cmd

    restore_cmd = couch_memory.command("cachyos", "restore")
    assert "/usr/bin/couch250-ctl restore" in restore_cmd

    delete_cmd = couch_memory.command("cachyos", "delete", profile_id="my-custom")
    assert "/usr/bin/couch250-ctl delete-profile my-custom" in delete_cmd

    toml_doc = 'id = "my-custom"\nlabel = "Custom"\numa_mb = 4096\n'
    save_cmd = couch_memory.command("cachyos", "save", document=toml_doc)
    assert "/usr/bin/couch250-ctl install-profile" in save_cmd
    # couch250-ctl rejects "-" as an unknown option flag
    assert "install-profile -" not in save_cmd


def test_command_save_validates_id_and_control_chars(monkeypatch):
    _patch_supported(monkeypatch, installed=True, memcfg=True)
    with pytest.raises(ValueError):
        couch_memory.command("cachyos", "save", document='id = "BAD ID"\n')
    with pytest.raises(ValueError):
        couch_memory.command("cachyos", "save", document='id = "ok"\x00')


def test_profile_template_produces_valid_toml():
    import tomllib

    profile = {
        "id": "gaming",
        "label": "Gaming",
        "description": "Balanced gaming",
        "uma_mb": 4096,
        "swappiness": 100,
        "kernel_params": {"amdgpu.gttsize": 12288},
        "zram": {"enabled": True, "algorithm": "zstd"},
    }
    text = couch_memory.profile_template(profile)
    parsed = tomllib.loads(text)
    assert parsed["id"] == "gaming-custom"
    assert parsed["uma_mb"] == 4096
    assert parsed["kernel_params"]["amdgpu.gttsize"] == 12288
    assert parsed["zram"]["enabled"] is True
