"""Sensor preparation is explicit and respects immutable distributions."""

import os
import subprocess

import pytest
from bc250cc.application.preparation.component_engine import normalize_components
from bc250cc.infrastructure.distros.common.dependencies_repository import (
    DependenciasRepository,
    _board_sensor_component_ready,
)
from bc250cc.infrastructure.distros.common.preparation_workflow import (
    _board_sensor_commands,
)


def test_sensor_installation_is_not_added_to_legacy_default():
    assert "board_sensors" not in normalize_components(None)
    assert normalize_components(["board_sensors"]) == {"runtime", "board_sensors"}


@pytest.mark.parametrize("reason,integrity,expected", [
    ("Operation not permitted", "1", 62),
    ("Operation not permitted", "0", 69),
    ("Required key not available", "1", 69),
    ("No such device", "1", 69),
])
@pytest.mark.parametrize("loader", ["sudo modprobe bc250_vrm", "sudo insmod bc250_vrm.ko"])
def test_board_sensor_load_failure_preserves_the_actual_reason(loader, reason, integrity, expected):
    from bc250cc.infrastructure.accessories import _dkms, vrm_sensor

    script = 'sudo() { echo "$reason" >&2; return 1; }; ' + _dkms._load_sensor(loader, vrm_sensor.DRIVER)
    result = subprocess.run(
        ["bash", "-ec", script], capture_output=True, text=True,
        env={**os.environ, "reason": reason, "bc250_sensor_integrity": integrity},
    )
    assert result.returncode == expected
    assert reason in result.stdout
    assert ("BC250_SENSOR_LOCKDOWN_INTEGRITY" in result.stdout) == (expected == 62)


@pytest.mark.parametrize(
    ("vrm_loaded", "memory_loaded", "bios", "expected"),
    [
        (True, False, "P2.80", True),
        (True, False, "P3.00", False),
        (True, True, "P3.00", True),
        (False, True, "P2.80", False),
    ],
)
def test_sensor_component_readiness_tracks_only_bios_supported_drivers(
    vrm_loaded, memory_loaded, bios, expected
):
    assert _board_sensor_component_ready(
        vrm_driver_loaded=vrm_loaded,
        memory_driver_loaded=memory_loaded,
        bios_version=bios,
    ) is expected


@pytest.mark.parametrize("family", ["fedora", "debian", "ubuntu", "arch", "cachyos", "manjaro", "bazzite", "steamos"])
def test_sensor_preparation_is_valid_shell_and_respects_host(family):
    script = object.__new__(DependenciasRepository)._join_shell_commands(
        _board_sensor_commands(family)
    )
    result = subprocess.run(["bash", "-n"], input=script, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    assert "then;" not in script
    if family == "bazzite":
        assert "dkms install" not in script
        assert "Bazzite per-kernel build" in script
        assert "/var/lib/bc250-control-center/kernel-modules/$bc250_kernel" in script
        assert "include/config/kernel.release" in script
        assert "vermagic" in script
        assert "chcon -t modules_object_t" in script
        assert 'sudo insmod "$bc250_module_dest"' in script
        assert 'bc250-memory.service' in script and 'apu-telemetry.service' in script
        assert '"$bc250_sensor_bios" = p3.00' in script
        assert "SKIPPED: power readings are prepared" in script
    elif family == "steamos":
        import shlex

        from bc250cc.infrastructure.accessories import vram_sensor, vrm_sensor

        for component in (vrm_sensor, vram_sensor):
            outer = shlex.split(component.install_command("steamos"))
            assert outer[1].endswith("with-steamos-writable-root.sh")
            assert outer[2:4] == ["/usr/bin/bash", "-lc"]
            inner = outer[4]
            parsed = subprocess.run(["bash", "-n"], input=inner, text=True, capture_output=True)
            assert parsed.returncode == 0, parsed.stderr
            assert 'include/config/kernel.release' in inner
            assert 'dkms build' in inner and 'dkms install' in inner
            assert 'No sensor driver was installed' in inner
    else:
        assert "bc250-vrm" in script and "bc250-memory" in script
        assert 'bc250_live_log="$bc250_dkms_root/build/make.log"' in script
        assert script.index("dkms build bc250-vrm") < script.index("dkms install bc250-vrm")
        assert script.index("dkms build bc250-memory") < script.index("dkms install bc250-memory")
        assert '"$bc250_sensor_bios" = p3.00' in script
        assert "SKIPPED: power readings are prepared" in script
        assert 'echo "SKIPPED:' in script


@pytest.mark.parametrize("header_release", ["wrong-kernel", "test-kernel"])
def test_steamos_sensor_dependencies_require_exact_headers_before_pacman(tmp_path, header_release):
    from bc250cc.infrastructure.accessories import _dkms

    build = tmp_path / "headers"
    (build / "include/config").mkdir(parents=True)
    (build / "Makefile").write_text("")
    (build / "include/config/kernel.release").write_text(header_release)
    (build / ".config").write_text("CONFIG_CC_IS_GCC=y\n")
    bindir = tmp_path / "bin"
    bindir.mkdir()
    marker = tmp_path / "pacman-ran"
    sudo = bindir / "sudo"
    sudo.write_text(f"#!/bin/sh\ntouch '{marker}'\n")
    sudo.chmod(0o755)
    lines = _dkms._package_setup_lines("steamos")
    lines[0] = f'bc250_build="{build}"'
    script = 'set -Eeuo pipefail\nbc250_kernel=test-kernel\n' + "\n".join(lines)
    result = subprocess.run(
        ["bash", "-c", script], text=True, capture_output=True,
        env={**os.environ, "PATH": f"{bindir}:{os.environ['PATH']}"},
    )
    assert (result.returncode == 0) == (header_release == "test-kernel")
    assert marker.exists() == (header_release == "test-kernel")
    if header_release != "test-kernel":
        assert "matching the running kernel" in result.stdout


@pytest.mark.parametrize("value, expected", [("53000", 0), ("", 69), ("0", 69), ("65535000", 69)])
def test_power_preparation_requires_a_plausible_reading(tmp_path, value, expected):
    from bc250cc.infrastructure.accessories import _dkms, vrm_sensor

    hwmon = tmp_path / "hwmon0"
    hwmon.mkdir()
    (hwmon / "name").write_text("bc250_vrm")
    (hwmon / "temp1_input").write_text(value)
    script = "sleep() { :; }; sudo() { :; };\n" + "\n".join(_dkms._reading_check(vrm_sensor.DRIVER, tmp_path))
    result = subprocess.run(["bash", "-c", script], capture_output=True, text=True, check=False)
    assert result.returncode == expected
    assert ("OK: first reading" in result.stdout) == (expected == 0)


def test_bazzite_multi_component_preparation_does_not_abort_on_missing_sensors(tmp_path):
    from types import SimpleNamespace

    from bc250cc.infrastructure.distros.common.preparation_workflow import (
        PreparationContext,
        build_preparation_command,
    )

    repo = object.__new__(DependenciasRepository)
    repo._accept_reboot_required = lambda cmd, msg: "true"
    repo._clone_or_update_commit_with_archive_command = lambda *a: "true"
    repo._hardware_source_checkout_command = lambda *a: "true"
    repo._generic_cu_privileged_backend_stage_command = lambda *a: "true"
    repo._cyan_upstream_runtime_command = lambda *a: "true"
    repo._cyan_runtime_verification_command = lambda **kwargs: "true"
    repo._comando_preparar_nct6687_control_pwm = lambda: "true"

    os_repo = SimpleNamespace(
        info=SimpleNamespace(label="Bazzite", family="bazzite"),
        prepare_dependencies_command=lambda *a, **k: "true",
        install_umr_command=lambda *a: "true",
    )

    def build(selected):
        return build_preparation_command(
            PreparationContext(
                repository=repo,
                os_repository=os_repo,
                selected_components=frozenset(selected),
                selected_governor="cyan-skillfish-governor-smu",
                conflicts=(),
                disable_conflicts=False,
                include_pwm="fan_pwm" in selected,
                paths={},
                tool_dir=tmp_path / "tools",
                cpu_destination=tmp_path / "cpu",
                core_repository="https://example.invalid/core",
                core_destination=tmp_path / "core",
                core_script=tmp_path / "core/unlock.py",
                cu_spec={
                    "repository": "https://example.invalid/cu",
                    "destination": tmp_path / "cu",
                    "reviewed_commit": "0",
                    "upstream_script": tmp_path / "cu/u",
                    "script": tmp_path / "cu/s",
                },
                prepare_cu_backend="",
                cpu_repository="https://example.invalid/cpu",
                cpu_reviewed_revision="0",
                cyan_directory="cyan",
                steamos_fix_directory="steamos",
            )
        )

    multi = build(["runtime", "governor", "cpu_oc", "board_sensors", "fan_pwm"])
    assert subprocess.run(["bash", "-n"], input=multi, text=True, capture_output=True).returncode == 0
    assert "PENDING: power and VRAM kernel sensors will be built after the Bazzite reboot activates kernel-devel." in multi
    assert "SKIPPED: matching kernel-devel is not active on this Bazzite kernel yet" in multi

    solo = build(["runtime", "board_sensors"])
    assert subprocess.run(["bash", "-n"], input=solo, text=True, capture_output=True).returncode == 0
    assert "PENDING: power and VRAM kernel sensors will be built after the Bazzite reboot activates kernel-devel." not in solo
    assert "Bazzite per-kernel build" in solo
    assert "exit 67" in solo

    # Exercise the generated supervisor without running any hardware operations.
    prefix, _, _ = solo.partition("(\n")
    script = prefix + '(\nif test -e /proc/self/fd/9; then exit 1; fi; exit 0\n) 9>&-'
    env = dict(os.environ, XDG_RUNTIME_DIR=str(tmp_path))
    lock = tmp_path / f"bc250-control-center-{os.getuid()}.lock"
    with lock.open("w") as handle:
        import fcntl

        fcntl.flock(handle, fcntl.LOCK_EX)
        assert subprocess.run(["bash", "-c", script], env=env).returncode == 40
    assert subprocess.run(["bash", "-c", script], env=env).returncode == 0


def test_preparation_defers_only_locked_gddr6_readings(tmp_path):
    from bc250cc.infrastructure.accessories import _dkms, vram_sensor

    check = "\n".join(_dkms._reading_check(vram_sensor.DRIVER, tmp_path))
    for message, expected in [("SMU debug access is locked", 0), ("sensor missing", 69)]:
        script = 'sleep() { :; }; sudo() { echo "bc250_memory: $message"; }; bc250_prepare_gddr6=1\n' + check
        result = subprocess.run(["bash", "-ec", script], env=dict(os.environ, message=message),
                                capture_output=True, text=True)
        assert result.returncode == expected
        assert ("PENDING:" in result.stdout) == (expected == 0)


@pytest.mark.parametrize("key", ["vrm_sensor", "vram_sensor"])
def test_bazzite_compatibility_uses_only_the_running_kernels_managed_build(tmp_path, monkeypatch, key):
    from bc250cc.infrastructure import accessories
    from bc250cc.infrastructure.accessories import _dkms, vram_sensor, vrm_sensor

    sensor = {"vrm_sensor": vrm_sensor, "vram_sensor": vram_sensor}[key]
    driver = sensor.DRIVER
    (tmp_path / "board").write_text("AMD BC-250")
    (tmp_path / "bios").write_text("P3.00")
    monkeypatch.setattr(sensor, "BOARD_NAME_PATH", tmp_path / "board")
    monkeypatch.setattr(sensor, "BIOS_VERSION_PATH", tmp_path / "bios")
    monkeypatch.setattr(sensor, "HWMON_ROOT", tmp_path / "empty")
    monkeypatch.setattr(sensor, "_module_file", lambda: "")
    monkeypatch.setattr(_dkms, "ATOMIC_MODULES", tmp_path)
    for kernel in ("previous", os.uname().release):
        folder = tmp_path / kernel
        folder.mkdir()
        (folder / f"{driver.module}.ko").touch()
        assert sensor.inventory("bazzite")["state"] == "not-installed"
        marker = folder / f"{driver.module}.build"
        marker.write_text(driver.build_id)
    assert sensor.inventory("bazzite")["state"] == "installed"
    marker.write_text("older-build")
    assert sensor.inventory("bazzite")["state"] == "update-available"
    for action in ("install", "remove"):
        command = accessories.accessory_command(key, action, family="bazzite", tool_dir=tmp_path)
        subprocess.run(["bash", "-n"], input=command, text=True, check=True)
        assert "sudo dkms" not in command and "sudo dnf" not in command
        if action == "install":
            assert 'sudo insmod "$bc250_module_dest"' in command
            assert "sha256sum --check" in command
            if key == "vram_sensor":
                assert "P3.00" in command
            else:
                assert "bc250_restore_reader" in command and "podman run" in command
        else:
            assert command.index("command -v modinfo") < command.index("exit 69") < command.index("sudo rmmod")
            assert command.index('[ -s "$base.build" ]') < command.index("sudo rmmod")
            assert 'sudo rm -f -- "$base.ko" "$base.build"' in command
    monkeypatch.setattr(sensor, "_module_file", lambda: "/kernel/drivers/hwmon/bundled.ko")
    assert sensor.inventory("bazzite")["state"] == "managed-elsewhere"
