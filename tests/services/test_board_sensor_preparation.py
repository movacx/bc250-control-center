"""Sensor preparation is explicit and respects immutable distributions."""

import subprocess
import os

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
        assert "No kernel driver was installed" in script
        assert "dkms install" not in script
        assert 'bc250_sensors_missing=1' in script and 'exit 67' in script
        assert 'sudo modprobe "$bc250_sensor"' in script
        assert 'bc250-memory.service' in script and 'apu-telemetry.service' in script
        assert 'bc250_sensors=(bc250_vrm)' in script
        assert 'bc250_sensors+=(bc250_memory)' in script
        assert "SKIPPED: power readings can be prepared" in script
        assert script.index("bc250-memory.service") < script.index('for bc250_sensor in "${bc250_sensors[@]}"')
    elif family == "steamos":
        from bc250cc.infrastructure.accessories import vram_sensor, vrm_sensor
        import shlex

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
