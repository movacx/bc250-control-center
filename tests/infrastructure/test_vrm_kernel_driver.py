"""On the BC-250 kernel the rails come from its own driver, not from the daemon.

linux-cachyos-bc250 carries ``bc250_vrm``, a driver for the same regulator that
registers an hwmon device when a wired VRM answers. Its client sits at the
PMIC's address on every BC-250, so BC250-Telemetry's daemon is refused the bus
there. The native daemon reads the rails from hwmon and publishes validated
values through shared memory, in the driver's units: mV, mA, m°C and µW.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import pytest
from bc250cc.infrastructure import vrm_telemetry_reader as reader
from bc250cc.infrastructure.telemetry import vrm_telemetry_reader as telemetry_reader
from bc250cc.infrastructure.telemetry.apu_telemetry_service import (
    MARKER,
    apu_telemetry_state,
    apu_telemetry_supported,
)
from bc250cc.infrastructure.telemetry.vrm_telemetry_reader import (
    kernel_vrm_driver_present,
    leer_telemetria_vrm,
    sondear_telemetria_vrm,
)


@pytest.fixture(autouse=True)
def _no_cache(tmp_path, monkeypatch):
    lock = tmp_path / "smu.lock"
    monkeypatch.setattr(reader, "SMU_RUN_LOCK", lock)
    monkeypatch.setattr(telemetry_reader, "SMU_RUN_LOCK", lock)
    reader._kernel_cache.clear()
    telemetry_reader._kernel_cache.clear()
    yield
    reader._kernel_cache.clear()
    telemetry_reader._kernel_cache.clear()


def _driver(root: Path, *, name="bc250_vrm", attributes=None, index=3) -> Path:
    device = root / f"hwmon{index}"
    device.mkdir(parents=True)
    (device / "name").write_text(name + "\n")
    values = {
        "in0_input": 12220, "in1_input": 780, "in2_input": 650,
        "curr1_input": 2800, "curr2_input": 12000,
        "temp1_input": 45000, "temp2_input": 48000,
        "power1_input": 2_184_000, "power2_input": 7_800_000,
    }
    values.update(attributes or {})
    for key, value in values.items():
        if value is not None:
            (device / key).write_text(f"{value}\n")
    return device


def _daemon_snapshot(path: Path, *, valid: bool):
    rail = {"valid": valid, "vin": 12.0, "vout": 0.9, "iout": 3.0, "pout": 2.7, "temp": 50.0}
    path.write_text(json.dumps({"hardware": {
        "cpu": dict(rail), "gpu": dict(rail), "total_power": 5.4, "total_power_valid": valid,
    }}))


def test_the_kernels_rails_are_read_in_their_own_units(tmp_path):
    _driver(tmp_path / "hwmon")
    result = leer_telemetria_vrm(tmp_path / "absent.json", hwmon_root=tmp_path / "hwmon")

    assert result["vrm_available"] is True
    assert result["vrm_input_voltage_v"] == pytest.approx(12.22)
    assert result["vrm_cpu_voltage_v"] == pytest.approx(0.78)
    assert result["vrm_cpu_current_a"] == pytest.approx(2.8)
    assert result["vrm_cpu_temperature_c"] == pytest.approx(45.0)
    assert result["vrm_cpu_power_w"] == pytest.approx(2.184)
    assert result["vrm_gpu_voltage_v"] == pytest.approx(0.65)
    assert result["vrm_gpu_current_a"] == pytest.approx(12.0)
    assert result["vrm_gpu_temperature_c"] == pytest.approx(48.0)
    assert result["vrm_total_power_w"] == pytest.approx(9.984)


def test_fresh_native_daemon_sample_is_the_shared_kernel_source(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from bc250cc.infrastructure.ipc import native_daemon

    sample = {
        "updated_unix_ms": int(time.time() * 1000),
        "vrm_driver_present": True,
        "vrm_available": True,
        "vrm_input_voltage_v": 11.86,
        "vrm_total_power_w": 14.16,
        "vrm_cpu_temperature_c": 53.0,
        "vrm_cpu_voltage_v": 0.83,
        "vrm_cpu_current_a": 0.0,
        "vrm_cpu_power_w": 0.25,
        "vrm_gpu_temperature_c": 55.0,
        "vrm_gpu_voltage_v": 0.794,
        "vrm_gpu_current_a": 17.5,
        "vrm_gpu_power_w": 13.91,
    }
    monkeypatch.setattr(native_daemon, "get_shm_reader", lambda: SimpleNamespace(read_snapshot=lambda: sample))
    monkeypatch.setattr(reader, "_kernel_vrm_hardware", lambda *args, **kwargs: pytest.fail("should use shared sample"))

    result = leer_telemetria_vrm(tmp_path / "missing.json", hwmon_root=tmp_path / "no-hwmon")

    assert result["vrm_source"] == "bc250d-shm"
    assert result["vrm_available"] is True
    assert result["vrm_cpu_current_a"] == 0.0
    assert result["vrm_gpu_current_a"] == pytest.approx(17.5)
    assert result["vrm_gpu_power_w"] == pytest.approx(13.91)


def test_native_driver_presence_keeps_failed_shared_sample_authoritative(monkeypatch):
    from types import SimpleNamespace

    from bc250cc.infrastructure.ipc import native_daemon

    sample = {
        "updated_unix_ms": int(time.time() * 1000),
        "vrm_driver_present": True,
        "vrm_available": False,
        "vrm_input_voltage_v": None,
        "vrm_total_power_w": None,
    }
    monkeypatch.setattr(native_daemon, "get_shm_reader", lambda: SimpleNamespace(read_snapshot=lambda: sample))
    monkeypatch.setattr(reader, "_kernel_vrm_hardware", lambda *args, **kwargs: pytest.fail("must not duplicate failed read"))

    result = leer_telemetria_vrm()

    assert result["vrm_source"] == "bc250d-shm"
    assert result["vrm_available"] is False
    assert result["vrm_total_power_w"] is None


def test_shared_memory_decoder_maps_reserved_vrm_metrics_and_driver_flag():
    from bc250cc.infrastructure.ipc.native_daemon import (
        _PAYLOAD_STRUCT,
        I32_UNAVAILABLE,
        _decode_payload,
    )

    values = [I32_UNAVAILABLE] * 101
    values[20] = 8  # unsigned logical CPU count
    values[84:88] = [0, 0, 0, 0]  # unsigned CU masks
    values[89:93] = [0, 0, 0, 0]  # unsigned memory counters
    values[57:67] = [11_860, 14_160, 53_000, 830, 0, 250, 55_000, 794, 17_500, 13_910]
    raw = _PAYLOAD_STRUCT.unpack(_PAYLOAD_STRUCT.pack(*values))

    snapshot = _decode_payload(raw, (1 << 4) | (1 << 6), int(time.time() * 1000), 500)

    assert snapshot["vrm_driver_present"] is True
    assert snapshot["vrm_available"] is True
    assert snapshot["vrm_source"] == "kernel"
    assert snapshot["vrm_input_voltage_v"] == pytest.approx(11.86)
    assert snapshot["vrm_cpu_current_a"] == 0.0
    assert snapshot["vrm_gpu_power_w"] == pytest.approx(13.91)


def test_the_probe_says_the_kernel_answered(tmp_path):
    _driver(tmp_path / "hwmon")
    probe = sondear_telemetria_vrm(tmp_path / "absent.json", hwmon_root=tmp_path / "hwmon")
    assert probe["daemon"] == "kernel"
    assert probe["rails"]["cpu"]["valid"] and probe["rails"]["gpu"]["valid"]
    assert probe["rails"]["cpu"]["vout"] == pytest.approx(0.78)
    assert probe["total_power_valid"] is True


def test_diagnostics_also_prefer_the_driver_over_a_valid_daemon(tmp_path):
    _driver(tmp_path / "hwmon")
    snapshot = tmp_path / "apu.json"
    _daemon_snapshot(snapshot, valid=True)
    probe = sondear_telemetria_vrm(snapshot, hwmon_root=tmp_path / "hwmon")
    assert probe["daemon"] == "kernel"
    assert probe["rails"]["cpu"]["vout"] == pytest.approx(0.78)


def test_a_daemon_that_gets_no_answer_does_not_hide_the_kernels_reading(tmp_path):
    _driver(tmp_path / "hwmon")
    snapshot = tmp_path / "apu.json"
    _daemon_snapshot(snapshot, valid=False)  # running, but refused the bus
    probe = sondear_telemetria_vrm(snapshot, hwmon_root=tmp_path / "hwmon")
    assert probe["daemon"] == "kernel"
    assert leer_telemetria_vrm(snapshot, hwmon_root=tmp_path / "hwmon")["vrm_cpu_voltage_v"] == pytest.approx(0.78)


def test_without_a_driver_device_nothing_changes(tmp_path):
    (tmp_path / "hwmon").mkdir()
    _driver(tmp_path / "hwmon", name="k10temp")  # some other hwmon device
    probe = sondear_telemetria_vrm(tmp_path / "absent.json", hwmon_root=tmp_path / "hwmon",
                                   module=tmp_path / "no-module")
    assert probe["daemon"] == "missing" and probe["rails"] == {}
    assert leer_telemetria_vrm(tmp_path / "absent.json", hwmon_root=tmp_path / "hwmon")["vrm_available"] is False


def test_a_glitched_rail_is_marked_invalid_and_the_other_still_reads(tmp_path):
    # The driver answers EIO for a glitch; reading the file then raises.
    device = _driver(tmp_path / "hwmon", attributes={"curr2_input": None})
    (device / "curr2_input").mkdir()  # reading a directory fails like an I/O error
    probe = sondear_telemetria_vrm(tmp_path / "absent.json", hwmon_root=tmp_path / "hwmon")
    assert probe["rails"]["cpu"]["valid"] is True
    assert probe["rails"]["gpu"]["valid"] is False
    assert probe["total_power_valid"] is False
    result = leer_telemetria_vrm(tmp_path / "absent.json", hwmon_root=tmp_path / "hwmon")
    assert result["vrm_cpu_voltage_v"] == pytest.approx(0.78)
    assert result["vrm_gpu_voltage_v"] == pytest.approx(0.65)
    assert result["vrm_gpu_current_a"] is None


def test_repeated_asks_in_one_refresh_read_the_hardware_once(tmp_path, monkeypatch):
    device = _driver(tmp_path / "hwmon")
    first = leer_telemetria_vrm(tmp_path / "absent.json", hwmon_root=tmp_path / "hwmon")
    (device / "temp1_input").write_text("90000\n")
    again = leer_telemetria_vrm(tmp_path / "absent.json", hwmon_root=tmp_path / "hwmon")
    assert again["vrm_cpu_temperature_c"] == first["vrm_cpu_temperature_c"] == pytest.approx(45.0)

    real = time.monotonic
    monkeypatch.setattr(reader.time, "monotonic", lambda: real() + 5)
    later = leer_telemetria_vrm(tmp_path / "absent.json", hwmon_root=tmp_path / "hwmon")
    assert later["vrm_cpu_temperature_c"] == pytest.approx(90.0)


# --------------------------------------------------- the daemon is not offered

def test_the_kernel_driver_is_recognised_by_its_module(tmp_path):
    assert kernel_vrm_driver_present(tmp_path / "bc250_vrm") is False
    (tmp_path / "bc250_vrm").mkdir()
    assert kernel_vrm_driver_present(tmp_path / "bc250_vrm") is True


def test_the_daemon_is_offered_beside_the_kernel_driver(tmp_path):
    """Since v0.4 the daemon reads bc250_vrm's hwmon device and leaves the bus alone."""
    module = tmp_path / "bc250_vrm"
    module.mkdir()
    assert apu_telemetry_supported(family="cachyos", kernel_module=module) == (True, "")
    unit = tmp_path / "unit"
    unit.write_text(f"{MARKER}\n[Unit]\n")
    binary = tmp_path / "bin"
    binary.write_text("x")
    state = apu_telemetry_state(
        family="cachyos", unit=unit, binary=binary, snapshot=tmp_path / "run.json", kernel_module=module,
    )
    assert state["supported"] is True and state["managed"] is True


def _hold(path: Path, mode: int):
    import fcntl
    import os

    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
    fcntl.flock(fd, mode)
    return fd


def test_nothing_is_read_from_the_vrm_driver_while_a_cpu_tuning_run_has_the_smu(tmp_path):
    import fcntl
    import os

    _driver(tmp_path / "hwmon")
    lock = tmp_path / "run.lock"
    fd = _hold(lock, fcntl.LOCK_EX)  # the tuning helper's whole-run lock
    try:
        assert reader._kernel_vrm_hardware(tmp_path / "hwmon", run_lock=lock) is None
        probe = sondear_telemetria_vrm(tmp_path / "absent.json", hwmon_root=tmp_path / "hwmon", run_lock=lock)
        assert probe["daemon"] == "missing"
        assert leer_telemetria_vrm(
            tmp_path / "absent.json", hwmon_root=tmp_path / "hwmon", run_lock=lock
        )["vrm_available"] is False
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    # Not remembered as "no reading": the next ask, after the run, reads again.
    assert reader._kernel_vrm_hardware(tmp_path / "hwmon", run_lock=lock) is not None


def test_a_sample_in_flight_prevents_overlapping_vrm_read(tmp_path):
    import fcntl
    import os

    _driver(tmp_path / "hwmon")
    lock = tmp_path / "run.lock"
    fd = _hold(lock, fcntl.LOCK_SH)  # the GDDR6 helpers take it shared
    try:
        assert reader._kernel_vrm_hardware(tmp_path / "hwmon", run_lock=lock) is None
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    assert reader._kernel_vrm_hardware(tmp_path / "hwmon", run_lock=lock) is not None


def test_vrm_read_holds_the_run_lock_until_hwmon_reads_finish(tmp_path, monkeypatch):
    import fcntl
    import os

    _driver(tmp_path / "hwmon")
    lock = tmp_path / "run.lock"
    lock.touch()
    original = reader._attribute
    checked = []

    def check_lock(*args):
        fd = os.open(lock, os.O_RDWR)
        try:
            with pytest.raises(BlockingIOError):
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            checked.append(True)
        finally:
            os.close(fd)
        return original(*args)

    monkeypatch.setattr(reader, "_attribute", check_lock)
    assert reader._kernel_vrm_hardware(tmp_path / "hwmon", run_lock=lock) is not None
    assert checked


def test_first_vrm_sample_creates_coordination_file_when_permitted(tmp_path):
    _driver(tmp_path / "hwmon")
    lock = tmp_path / "run.lock"
    assert not lock.exists()
    assert reader._kernel_vrm_hardware(tmp_path / "hwmon", run_lock=lock) is not None
    assert lock.is_file()


def test_cached_vrm_sample_is_available_without_touching_busy_hardware(tmp_path, monkeypatch):
    import fcntl
    import os

    _driver(tmp_path / "hwmon")
    lock = tmp_path / "run.lock"
    lock.touch()
    first = reader._kernel_vrm_hardware(tmp_path / "hwmon", run_lock=lock)
    assert first is not None
    fd = _hold(lock, fcntl.LOCK_EX)
    try:
        monkeypatch.setattr(reader, "_attribute", lambda *_args: pytest.fail("unexpected hwmon read"))
        assert reader._kernel_vrm_hardware(tmp_path / "hwmon", run_lock=lock) == first
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


def test_a_wedged_bus_reads_as_no_reading_not_797_degrees(tmp_path):
    """2026-11-21: bc250_vrm returned the raw word 797 for every register."""
    from bc250cc.infrastructure import vrm_telemetry_reader as reader
from bc250cc.infrastructure.telemetry import vrm_telemetry_reader as telemetry_reader

    device = tmp_path / "hwmon4"
    device.mkdir()
    (device / "name").write_text("bc250_vrm\n")
    for name, value in {
        "in0_input": 7970, "in1_input": 797, "in2_input": 797,
        "curr1_input": 79700, "curr2_input": 79700,
        "temp1_input": 797000, "temp2_input": 797000,
        "power1_input": 63520900, "power2_input": 63520900,
    }.items():
        (device / name).write_text(f"{value}\n")
    reader._kernel_cache.clear()
    missing = tmp_path / "no-snapshot.json"
    lock = tmp_path / "no-lock"
    result = reader.leer_telemetria_vrm(missing, hwmon_root=tmp_path, run_lock=lock)
    assert result["vrm_cpu_temperature_c"] is None and result["vrm_gpu_temperature_c"] is None
    assert result["vrm_input_voltage_v"] is None and not result["vrm_available"]
    reader._kernel_cache.clear()
    probe = reader.sondear_telemetria_vrm(missing, hwmon_root=tmp_path, run_lock=lock)
    assert probe["rails"]["cpu"]["implausible"] and not probe["rails"]["cpu"]["valid"]
    assert not probe["total_power_valid"]


def test_a_driver_whose_every_read_fails_is_reported_as_unresponsive(tmp_path):
    """The device exists (its regulator answered at load) but every attribute errors now."""
    from bc250cc.infrastructure import vrm_telemetry_reader as reader
from bc250cc.infrastructure.telemetry import vrm_telemetry_reader as telemetry_reader

    device = tmp_path / "hwmon4"
    device.mkdir()
    (device / "name").write_text("bc250_vrm\n")  # no readable attribute at all
    reader._kernel_cache.clear()
    probe = reader.sondear_telemetria_vrm(tmp_path / "none.json", hwmon_root=tmp_path, run_lock=tmp_path / "lock")
    assert probe["rails"]["cpu"]["unresponsive"] and not probe["rails"]["cpu"]["valid"]


def test_a_loaded_driver_with_no_regulator_is_reported_as_unresponsive(tmp_path):
    """After a restart the regulator did not answer, so no hwmon device exists."""
    from bc250cc.infrastructure import vrm_telemetry_reader as reader
from bc250cc.infrastructure.telemetry import vrm_telemetry_reader as telemetry_reader

    module = tmp_path / "module"
    module.mkdir()
    reader._kernel_cache.clear()
    probe = reader.sondear_telemetria_vrm(tmp_path / "none.json", hwmon_root=tmp_path,
                                          run_lock=tmp_path / "lock", module=module)
    assert probe["rails"]["cpu"]["unresponsive"]
    reader._kernel_cache.clear()
    missing = reader.sondear_telemetria_vrm(tmp_path / "none.json", hwmon_root=tmp_path,
                                            run_lock=tmp_path / "lock", module=tmp_path / "absent")
    assert missing["rails"] == {}


def test_the_kernel_driver_wins_over_the_daemons_republished_copy(tmp_path):
    """BC250-Telemetry 0.4 republishes bc250_vrm, holding channels and calling a lost current 0 A."""
    import json
    import time

    from bc250cc.infrastructure.telemetry.vrm_telemetry_reader import (
        leer_telemetria_vrm,
    )

    _driver(tmp_path / "hwmon")
    snapshot = tmp_path / "apu_telemetry.json"
    rail = {"valid": True, "vin": 12.0, "vout": 0.9, "iout": 0.0, "pout": 0.0, "temp": 99.0}
    snapshot.write_text(json.dumps({"timestamp": time.time(), "hardware": {
        "cpu": rail, "gpu": rail, "total_power": 0.0, "total_power_valid": True}}))
    result = leer_telemetria_vrm(snapshot, hwmon_root=tmp_path / "hwmon", run_lock=tmp_path / "lock")
    kernel = leer_telemetria_vrm(tmp_path / "none.json", hwmon_root=tmp_path / "hwmon", run_lock=tmp_path / "lock")
    assert result == kernel and result["vrm_cpu_temperature_c"] != 99.0


def test_a_driver_that_lost_its_currents_is_not_replaced_by_the_daemons_zeros(tmp_path):
    import json
    import time

    from bc250cc.infrastructure.telemetry.vrm_telemetry_reader import (
        leer_telemetria_vrm,
    )

    _driver(tmp_path / "hwmon", attributes={"curr1_input": None, "curr2_input": None,
                                             "power1_input": None, "power2_input": None})
    snapshot = tmp_path / "apu_telemetry.json"
    rail = {"valid": True, "vin": 12.0, "vout": 0.9, "iout": 0.0, "pout": 0.0, "temp": 50.0}
    snapshot.write_text(json.dumps({"timestamp": time.time(), "sources": {"vrm": "hwmon"}, "hardware": {
        "cpu": rail, "gpu": rail, "total_power": 0.0, "total_power_valid": True}}))
    result = leer_telemetria_vrm(snapshot, hwmon_root=tmp_path / "hwmon", run_lock=tmp_path / "lock")
    assert result["vrm_total_power_w"] is None and result["vrm_cpu_current_a"] is None
    assert result["vrm_available"] is True
    assert result["vrm_cpu_temperature_c"] == pytest.approx(45.0)
    assert result["vrm_cpu_voltage_v"] == pytest.approx(0.78)
    assert result["vrm_input_voltage_v"] == pytest.approx(12.22)


def test_voltage_remains_available_when_both_temperature_channels_fail(tmp_path):
    _driver(tmp_path / "hwmon", attributes={"temp1_input": None, "temp2_input": None})
    result = leer_telemetria_vrm(tmp_path / "none.json", hwmon_root=tmp_path / "hwmon", run_lock=tmp_path / "lock")
    assert result["vrm_available"] is True
    assert result["vrm_cpu_temperature_c"] is None
    assert result["vrm_cpu_voltage_v"] == pytest.approx(0.78)


def test_input_voltage_remains_available_when_all_rail_channels_fail(tmp_path):
    names = ("in1", "in2", "curr1", "curr2", "power1", "power2", "temp1", "temp2")
    _driver(tmp_path / "hwmon", attributes={f"{name}_input": None for name in names})
    result = leer_telemetria_vrm(tmp_path / "none.json", hwmon_root=tmp_path / "hwmon", run_lock=tmp_path / "lock")
    assert result["vrm_available"] is True
    assert result["vrm_input_voltage_v"] == pytest.approx(12.22)
    assert result["vrm_cpu_current_a"] is None


def test_a_hwmon_copy_without_the_driver_is_not_shown(tmp_path):
    import json
    import time

    from bc250cc.infrastructure.telemetry.vrm_telemetry_reader import (
        leer_telemetria_vrm,
    )

    (tmp_path / "hwmon").mkdir()
    snapshot = tmp_path / "apu_telemetry.json"
    rail = {"valid": True, "vin": 12.0, "vout": 0.9, "iout": 3.0, "pout": 2.7, "temp": 50.0}
    snapshot.write_text(json.dumps({"timestamp": time.time(), "sources": {"vrm": "hwmon"}, "hardware": {
        "cpu": rail, "gpu": rail, "total_power": 5.4, "total_power_valid": True}}))
    result = leer_telemetria_vrm(snapshot, hwmon_root=tmp_path / "hwmon", run_lock=tmp_path / "lock")
    assert result["vrm_available"] is False


def test_a_busy_driver_never_falls_back_to_the_daemons_snapshot(tmp_path):
    import fcntl
    _driver(tmp_path / 'hwmon')
    snapshot = tmp_path / 'snapshot.json'
    _daemon_snapshot(snapshot, valid=True)
    lock = tmp_path / 'lock'
    with lock.open('w') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = leer_telemetria_vrm(snapshot, hwmon_root=tmp_path / 'hwmon', run_lock=lock)
        probe = sondear_telemetria_vrm(snapshot, hwmon_root=tmp_path / 'hwmon', run_lock=lock)
    assert not result['vrm_available'] and result['vrm_total_power_w'] is None
    assert probe['rails'] == {} and probe['total_power_w'] is None
