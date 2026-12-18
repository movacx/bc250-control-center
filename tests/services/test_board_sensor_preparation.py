"""Sensor preparation is explicit and respects immutable distributions."""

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


@pytest.mark.parametrize("family", ["fedora", "debian", "ubuntu", "arch", "bazzite", "steamos"])
def test_sensor_preparation_is_valid_shell_and_respects_host(family):
    script = object.__new__(DependenciasRepository)._join_shell_commands(
        _board_sensor_commands(family)
    )
    result = subprocess.run(["bash", "-n"], input=script, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    assert "then;" not in script
    if family in {"bazzite", "steamos"}:
        assert "No kernel driver was installed" in script
        assert "dkms install" not in script
        assert 'bc250_sensors_missing=1' in script and 'exit 67' in script
        assert 'sudo modprobe "$bc250_sensor"' in script
        assert 'bc250-memory.service' in script and 'apu-telemetry.service' in script
        assert 'bc250_sensors=(bc250_vrm)' in script
        assert 'bc250_sensors+=(bc250_memory)' in script
        assert "SKIPPED: power readings can be prepared" in script
        assert script.index("bc250-memory.service") < script.index('for bc250_sensor in "${bc250_sensors[@]}"')
    else:
        assert "bc250-vrm" in script and "bc250-memory" in script
        assert 'bc250_live_log="$bc250_dkms_root/build/make.log"' in script
        assert script.index("dkms build bc250-vrm") < script.index("dkms install bc250-vrm")
        assert script.index("dkms build bc250-memory") < script.index("dkms install bc250-memory")
        assert '"$bc250_sensor_bios" = p3.00' in script
        assert "SKIPPED: power readings are prepared" in script
        assert 'echo "SKIPPED:' in script
