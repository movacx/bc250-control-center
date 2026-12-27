"""The Decky path uses Desktop's Bazzite transactions without touching the host."""
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

LIB = Path(__file__).resolve().parents[3] / "platform/provisioners/system"
sys.path.insert(0, str(LIB))
import system_setup_bazzite_boot as adapter  # noqa: E402
from system_setup_common import Host, SetupError  # noqa: E402


def test_loads_actual_desktop_builders_from_the_protected_sdk(tmp_path, monkeypatch):
    source = Path(__file__).resolve().parents[3] / "sdk/bc250cc/infrastructure/distros/bazzite"
    target = tmp_path / adapter._SDK.lstrip("/")
    target.mkdir(parents=True)
    for name in ("bazzite_kargs", "bazzite_mitigations", "bazzite_smt", "bazzite_boot_messages"):
        shutil.copyfile(source / f"{name}.py", target / f"{name}.py")
    monkeypatch.delitem(sys.modules, adapter._KARGS_NAME, raising=False)
    modules = adapter._load(Host(tmp_path))
    for key, action in (("bazzite_mitigations", "disable"), ("bazzite_smt", "disable"),
                        ("bazzite_boot_messages", "hide")):
        name = "build_" + key + "_command"
        script = getattr(modules[key], name)(action)
        assert subprocess.run(["bash", "-n"], input=script, text=True).returncode == 0
        assert "rpm-ostree kargs" in script


def test_decky_status_uses_the_three_desktop_probes(monkeypatch, tmp_path):
    host = Host(tmp_path)
    monkeypatch.setattr(host, "bc250", lambda: True)
    def result(active, configured, managed):
        return lambda: {"available": True, "active": active, "configured": configured, "managed": managed}
    modules = {
        "bazzite_mitigations": SimpleNamespace(probe_bazzite_mitigations=result(True, True, False)),
        "bazzite_smt": SimpleNamespace(probe_bazzite_smt=result(False, True, True)),
        "bazzite_boot_messages": SimpleNamespace(probe_bazzite_boot_messages=result(True, False, False)),
    }
    monkeypatch.setattr(adapter, "_load", lambda _host: modules)
    state = adapter.status(host)
    assert state["available"] and state["backend"] == "rpm-ostree"
    assert state["arguments"]["mitigations=off"]["external"]
    assert state["arguments"]["nosmt"] == {"active": False, "configured": True, "managed": True, "external": False}
    # Restored in this session: the old active argument is pending reboot,
    # rather than evidence that someone else configured it.
    assert not state["arguments"]["loglevel=0"]["external"]


@pytest.mark.parametrize("option", ["mitigations=off", "nosmt", "loglevel=0"])
@pytest.mark.parametrize("enabled", [True, False])
def test_decky_dispatches_only_the_chosen_desktop_transaction(tmp_path, monkeypatch, option, enabled):
    ostree = tmp_path / "run/ostree-booted"
    ostree.parent.mkdir(parents=True)
    ostree.touch()
    host = Host(tmp_path)
    monkeypatch.setattr(host, "bc250", lambda: True)
    source = Path(__file__).resolve().parents[3] / "sdk/bc250cc/infrastructure/distros/bazzite"
    target = tmp_path / adapter._SDK.lstrip("/")
    target.mkdir(parents=True)
    for name in ("bazzite_kargs", "bazzite_mitigations", "bazzite_smt", "bazzite_boot_messages"):
        shutil.copyfile(source / f"{name}.py", target / f"{name}.py")
    state = {"available": True, "arguments": {option: {"managed": not enabled, "external": False}}}
    monkeypatch.setattr(adapter, "status", lambda host: state)
    calls = []
    monkeypatch.setattr(host, "run", lambda *args, **kw: calls.append(args))
    assert adapter.toggle(host, option, enabled) == state
    shell, flag, script = calls[0]
    assert (shell, flag) == ("bash", "-c")
    assert option in script and "rpm-ostree kargs" in script
    assert "sudo " not in script and "run this workflow as the Desktop Mode user" not in script
    assert subprocess.run(["bash", "-n"], input=script, text=True).returncode == 0


def test_external_or_unsupported_options_are_never_changed(tmp_path, monkeypatch):
    host = Host(tmp_path)
    monkeypatch.setattr(host, "bc250", lambda: True)
    p = tmp_path / "run/ostree-booted"
    p.parent.mkdir(parents=True)
    p.touch()
    monkeypatch.setattr(adapter, "status", lambda host: {"available": True, "arguments": {
        "nosmt": {"managed": False, "external": True}}})
    with pytest.raises(SetupError, match="outside Control Center"):
        adapter.toggle(host, "nosmt", False)
    with pytest.raises(SetupError, match="unavailable"):
        adapter.toggle(host, "init=/bin/sh", True)
