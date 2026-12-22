from subprocess import CompletedProcess
from types import SimpleNamespace

import pytest

from bc250cc.infrastructure.gpu.governors import smu_contention


@pytest.mark.parametrize(("mode", "fix_freq", "expected"), [
    ("smu", False, "conflict"),
    ("smu", True, "timeout"),
    ("kernel", True, "conflict"),
    ("kernel", False, "clear"),
])
def test_active_cyan_uses_the_service_configuration(tmp_path, monkeypatch, mode, fix_freq, expected):
    config = tmp_path / "cyan.toml"
    config.write_text(f'[gpu]\nset-method = "{mode}"\n[gpu-usage]\nfix-freq = {str(fix_freq).lower()}\n')
    monkeypatch.setattr(smu_contention, "MEMORY_DRIVER", tmp_path)
    monkeypatch.setattr(smu_contention, "detect_init_manager", lambda: SimpleNamespace(kind="systemd"))
    status = f"LoadState=loaded\nActiveState=active\nSubState=running\nExecStart={{ argv[]=/usr/bin/cyan {config} ; }}\n"
    monkeypatch.setattr(
        smu_contention, "_run", lambda *args: CompletedProcess(
            args, 0, status if args[0] == "systemctl" else "Smu(Timeout)" if mode == "smu" and fix_freq else "", ""
        ),
    )
    assert smu_contention.read_smu_contention() == expected


def test_restart_loop_with_smu_timeout_is_reported_without_sensor_reads(tmp_path, monkeypatch):
    monkeypatch.setattr(smu_contention, "MEMORY_DRIVER", tmp_path)
    monkeypatch.setattr(smu_contention, "detect_init_manager", lambda: SimpleNamespace(kind="systemd"))
    calls = []

    def command(*args):
        calls.append(args[0])
        if args[0] == "systemctl":
            return CompletedProcess(args, 0, "ActiveState=activating\nSubState=auto-restart\n", "")
        return CompletedProcess(args, 0, "Error: Smu(Timeout)", "")

    monkeypatch.setattr(smu_contention, "_run", command)
    assert smu_contention.read_smu_contention() == "timeout"
    assert calls == ["systemctl", "journalctl"]

    monkeypatch.setattr(smu_contention, "MEMORY_DRIVER", tmp_path / "unloaded")
    calls.clear()
    assert smu_contention.read_smu_contention() == "clear"
    assert not calls
