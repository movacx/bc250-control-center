"""A system update without a reboot must not fail the PWM preparation.

Reported on Manjaro (2026-10-09): the kernel on disk was newer than the running
one, ``nct6687`` had nothing to build against and the whole "Prepare
dependencies" run ended as failed. That state only asks for a reboot.
"""

from __future__ import annotations

import subprocess
from types import SimpleNamespace

import pytest
from bc250cc.infrastructure.terminal.terminal_plan import sensor_lockdown_preflight

import bc250cc.infrastructure.fan.fan_repository as fan_repository_module
from bc250cc.infrastructure.fan.fan_repository import FanRepository


class _Repo(FanRepository):
    def __init__(self, installer: str, family: str = "arch"):
        self.installer = installer
        self.family = family

    def _nct_service_commands(self):
        return {"restart": "echo SERVICE", "status": "true", "logs": "true", "remove": "true", "reload": "true"}

    def _os_repository(self):
        return SimpleNamespace(
            info=SimpleNamespace(family=self.family),
            install_fan_pwm_command=lambda _tools: self.installer,
            install_fan_persistence_command=lambda _tools: "echo PERSIST",
        )

    def _tool_dir(self):
        from pathlib import Path

        return Path("/nonexistent")


def _run(repo: _Repo, tmp_path) -> subprocess.CompletedProcess:
    command = repo._comando_preparar_nct6687_control_pwm()
    # Keep the test away from the real system: sudo and tee become no-ops.
    script = "sudo() { :; }\nBC250_REBOOT_REQUIRED=0\n" + command + '\necho "PWM_DEFERRED=$BC250_PWM_DEFERRED"\n'
    return subprocess.run(
        ["bash", "-c", "set -Eeuo pipefail\n" + script],
        capture_output=True, text=True, timeout=30, cwd=tmp_path,
    )


def test_a_replaced_kernel_defers_the_build_instead_of_failing(tmp_path):
    result = _run(_Repo("(exit 20)"), tmp_path)
    assert result.returncode == 0, result.stderr
    assert "Reboot into the updated kernel" in result.stdout
    assert "PWM_DEFERRED=1" in result.stdout
    assert "Configuring module preference" not in result.stdout
    assert "SERVICE" not in result.stdout


def test_any_other_installer_failure_still_fails(tmp_path):
    result = _run(_Repo("(exit 21)"), tmp_path)
    assert result.returncode == 21


def test_a_successful_installer_continues_with_the_module_setup(tmp_path):
    result = _run(_Repo("true"), tmp_path)
    assert "Configuring module preference" in result.stdout
    assert "PWM_DEFERRED=0" in result.stdout or "PWM_DEFERRED" not in result.stdout


def test_clean_install_loads_after_install_with_integrity_warning(tmp_path):
    (tmp_path / "cmdline").write_text("quiet lockdown=integrity")
    (tmp_path / "lockdown").write_text("none [integrity] confidentiality")
    preflight = sensor_lockdown_preflight().replace("/proc/cmdline", "cmdline").replace(
        "/sys/kernel/security/lockdown", "lockdown")
    command = _Repo('echo BUILD; touch installed')._comando_preparar_nct6687_control_pwm()
    script = """
sudo() {
    if [ "$1" = modprobe ] && [ "$2" = nct6687 ]; then
        test -f installed || exit 90
        echo LOAD
    fi
}
sensors() { printf '%s\\n' nct6686-isa 'Fan 1: 1200 RPM'; }
lsmod() { echo nct6687; }
"""
    result = subprocess.run(
        ["bash", "-ec", script + preflight + "; " + command],
        capture_output=True, text=True, cwd=tmp_path, timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.index("WARNING:") < result.stdout.index("BUILD") < result.stdout.index("LOAD")
    assert "PERSIST" in result.stdout and "hwmon is ready" in result.stdout
    assert "BC250_SENSOR_LOCKDOWN_INTEGRITY" not in result.stdout


def test_bazzite_per_kernel_module_load_is_checked_after_install(tmp_path):
    command = _Repo("touch nct6687.ko", "bazzite")._comando_preparar_nct6687_control_pwm()
    command = command.replace('/var/lib/bc250-control-center/kernel-modules/$(uname -r)/', '')
    command = command.replace('/sys/module/nct6687', 'absent')
    script = """
BC250_REBOOT_REQUIRED=0
bc250_sensor_integrity=1
modinfo() { return 1; }
sudo() {
    test "$1" = insmod && test -f "$2" || exit 90
    echo "Operation not permitted" >&2
    return 1
}
"""
    result = subprocess.run(["bash", "-ec", script + command], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 62, result.stderr
    assert "BC250_SENSOR_LOCKDOWN_INTEGRITY: nct6687" in result.stdout
    assert "PERSIST" not in result.stdout


def test_pwm_creates_missing_module_configuration_directories(tmp_path):
    command = _Repo('true')._comando_preparar_nct6687_control_pwm()
    start = command.index('sudo install -d -m 0755 /etc/modprobe.d /etc/modules-load.d')
    end = command.index('sudo modprobe -r nct6683', start)
    # Exercise only file setup in a fresh fake /etc, with no hardware commands.
    fragment = command[start:end].replace('/etc/', f'{tmp_path}/etc/')
    result = subprocess.run(
        ['bash', '-c', 'set -euo pipefail\nsudo() { "$@"; }\n' + fragment],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / 'etc/modules-load.d/nct6687.conf').read_text() == 'nct6687\n'
    assert (tmp_path / 'etc/modprobe.d/nct6687.conf').read_text() == 'options nct6687 force=true\n'


def test_systemd_loader_refresh_is_nonblocking(monkeypatch):
    monkeypatch.setattr(
        fan_repository_module,
        'detect_init_manager',
        lambda: SimpleNamespace(kind='systemd'),
    )
    repository = FanRepository.__new__(FanRepository)
    restart = repository._nct_service_commands()['restart']
    assert 'systemctl restart --no-block nct6687-load.service' in restart
    assert 'systemctl restart nct6687-load.service' not in restart


@pytest.mark.parametrize("args,mode,reason,expected", [
    ("lockdown=integrity", "none [integrity] confidentiality", "Operation not permitted", True),
    ("lockdown=integrity", "none [integrity] confidentiality", "Key was rejected", False),
    ("lockdown=integrity", "none [integrity] confidentiality", "Required key not available", False),
    ("lockdown=confidentiality", "none integrity [confidentiality]", "Operation not permitted", False),
    ("lockdown=integrity", "[none] integrity confidentiality", "Operation not permitted", False),
    ("iommu.passthrough=0 intel_iommu=on", "none [integrity] confidentiality", "Operation not permitted", False),
    ("other=lockdown=integrity", "none [integrity] confidentiality", "Operation not permitted", False),
])
def test_lockdown_rejection_stops_before_persistence_changes(tmp_path, args, mode, reason, expected):
    (tmp_path / "cmdline").write_text(args)
    (tmp_path / "lockdown").write_text(mode)
    preflight = sensor_lockdown_preflight().replace("/proc/cmdline", "cmdline").replace(
        "/sys/kernel/security/lockdown", "lockdown")
    command = _Repo('touch installed')._comando_preparar_nct6687_control_pwm()
    script = """
sudo() {
    if [ "${1:-}" = modprobe ]; then
        test -f installed || exit 90
        echo "modprobe: ERROR: could not insert nct6687: $reason" >&2
        return 1
    fi
    :
}
"""
    result = subprocess.run(
        ['bash', '-c', 'set -Eeuo pipefail\n' + script + preflight + '; ' + command, 'test'],
        env={"PATH": "/usr/bin:/bin", "reason": reason},
        capture_output=True, text=True, timeout=30, cwd=tmp_path,
    )
    assert result.returncode == 62
    assert ('BC250_SENSOR_LOCKDOWN_INTEGRITY' in result.stdout) is expected
    assert reason in result.stdout
    assert 'PERSIST' not in result.stdout
    assert 'Configuring module preference' not in result.stdout
