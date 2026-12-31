"""A patch bc250_memory left behind is read by loading that driver again, never by writing over it."""
from __future__ import annotations

import contextlib
import importlib.machinery
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

HELPER = Path(__file__).resolve().parents[2] / "platform/provisioners/legacy/bc250-gddr6-temp-helper"


@pytest.fixture
def helper(monkeypatch):
    loader = importlib.machinery.SourceFileLoader("gddr6_helper_resume", str(HELPER))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    module.calls, module.published = [], False

    def run(argv, **_kw):
        module.calls.append(argv)
        if argv == ["modprobe", "bc250_memory"]:
            module.published = module.will_publish
        if argv == ["modprobe", "-r", "bc250_memory"]:
            module.published = False
        return SimpleNamespace(returncode=0, stdout=module.log, stderr="")

    module.will_publish, module.log = True, ""
    monkeypatch.setattr(module.subprocess, "run", run)
    monkeypatch.setattr(module, "smn_window_lock", contextlib.nullcontext)
    monkeypatch.setattr(module, "external_collector_lock", contextlib.nullcontext)
    monkeypatch.setattr(module, "governor_unsettled", lambda: "")
    monkeypatch.setattr(module, "_installed_reader", lambda: "reader")
    monkeypatch.setattr(module, "kernel_driver_loaded", lambda: module.published)
    monkeypatch.setattr(module, "kernel_driver_silent", lambda: False)
    monkeypatch.setattr(module.time, "sleep", lambda _s: None)
    monkeypatch.setattr(module, "_read_once", lambda *_a, **_k: {
        "payload": "legacy", "patch_active": module.published, "blocked_reason": ""})
    return module


def monitor(helper):
    return helper._do_monitor(Path("/repo"), 1000, 1000, 0.0001)


def test_smu_protection_refuses_a_live_session_before_loading_the_driver(helper, monkeypatch):
    monkeypatch.setattr(helper, "_read_once", lambda *_a, **_k: {"blocked_reason": "GDDR6_SMU_PROTECTED"})
    with pytest.raises(RuntimeError, match="GDDR6_SMU_PROTECTED"):
        helper._do_monitor(Path("/repo"), 1000, 1000, 1, ignore_governor=True)
    assert not helper.calls


def test_it_loads_the_driver_reads_and_leaves_it_unloaded(helper, capsys):
    helper.log = f"[1.0] bc250_memory {helper.DRIVER_PATCHED}"
    assert monitor(helper) == 0
    assert [argv for argv in helper.calls if argv[0] == "modprobe"] == [
        ["modprobe", "bc250_memory"], ["modprobe", "-r", "bc250_memory"]]
    assert json.loads(capsys.readouterr().out.splitlines()[0])["patch_active"]


def test_interrupting_the_load_still_unloads_the_temporary_driver(helper, monkeypatch):
    helper.log = helper.DRIVER_PATCHED

    def interrupted(**_kwargs):
        helper.published = True
        raise SystemExit(143)

    monkeypatch.setattr(helper, "_resume_kernel_driver", interrupted)
    with pytest.raises(SystemExit, match="143"):
        monitor(helper)
    assert helper.calls == [["dmesg"], ["modprobe", "-r", "bc250_memory"]]
    assert not helper.published


def test_a_patch_nobody_here_made_is_still_refused(helper, monkeypatch):
    monkeypatch.setattr(helper, "bios_version", lambda: "P3.00")
    monkeypatch.setattr(helper, "staged_checkout", lambda *_a: contextlib.nullcontext(Path("/staging")))
    with pytest.raises(RuntimeError, match="GDDR6_PATCH_EXISTING"):
        monitor(helper)
    assert not [argv for argv in helper.calls if argv[0] == "modprobe"]


def test_a_starting_governor_is_waited_for(helper, monkeypatch):
    helper.log = helper.DRIVER_PATCHED
    monkeypatch.setattr(helper, "governor_unsettled", lambda: "starting")
    with pytest.raises(RuntimeError, match="GDDR6_GOVERNOR_UNSETTLED"):
        monitor(helper)
    assert not [argv for argv in helper.calls if argv[0] == "modprobe"]


def test_it_is_unloaded_even_when_reading_fails(helper, monkeypatch):
    helper.log = helper.DRIVER_PATCHED

    def broken(*_a, **_k):
        raise KeyboardInterrupt

    monkeypatch.setattr(helper, "_sample_until", broken)
    with pytest.raises(KeyboardInterrupt):
        monitor(helper)
    assert helper.calls[-1] == ["modprobe", "-r", "bc250_memory"]


def test_a_driver_that_publishes_nothing_does_not_stay_loaded(helper):
    helper.log, helper.will_publish = helper.DRIVER_PATCHED, False
    assert not helper._resume_kernel_driver()
    assert helper.calls[-1] == ["modprobe", "-r", "bc250_memory"]


@pytest.mark.parametrize("owner,mode,bios,system_driver,expected", [
    (0, 0o755, "P3.00", False, "insmod"),
    (0, 0o755, "P3.00", True, "modprobe"),
    (0, 0o755, "P5.00", False, "modprobe"),
    (1000, 0o755, "P3.00", False, "modprobe"),
    (0, 0o775, "P3.00", False, "modprobe"),
    (0, 0o120777, "P3.00", False, "modprobe"),
])
def test_atomic_driver_load_requires_trusted_files(helper, monkeypatch, owner, mode, bios, system_driver, expected):
    monkeypatch.setattr(helper, "_bc250_identity_present", lambda: True)
    monkeypatch.setattr(helper, "bios_version", lambda: bios)
    monkeypatch.setattr(helper.subprocess, "run", lambda *a, **kw: SimpleNamespace(returncode=0 if system_driver else 1))
    with monkeypatch.context() as patch:
        patch.setattr(Path, "is_file", lambda self: True)
        patch.setattr(Path, "lstat", lambda self: SimpleNamespace(st_uid=owner, st_mode=mode))
        patch.setattr(Path, "stat", lambda self: SimpleNamespace(st_size=16))
        command = helper._driver_load_command()
    assert command[0] == expected
    if expected == "insmod":
        assert command[1] == f"/var/lib/bc250-control-center/kernel-modules/{helper.os.uname().release}/bc250_memory.ko"
