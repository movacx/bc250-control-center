"""GitHub issue #15, option A: a root service follows the fan from boot.

The curve used to be followed only by the per-user daemon, whose writes go
through pkexec; after every reboot the NCT chip is back in firmware mode, so
the first write of the session -- and its password prompt -- was nearly
certain. These tests pin the replacement: the policy the desktop hands over,
the root loop that follows it, and the desktop side standing aside.
"""

from __future__ import annotations

import fcntl
import json
import os
import random
import runpy
from contextlib import contextmanager
from pathlib import Path

import pytest

from bc250cc.domain.fan import engine
from bc250cc.infrastructure import system_fan_control
from bc250cc.infrastructure.ipc.daemon import BC250ControlCenterDaemon
from bc250cc.infrastructure.fan.system_fan_control import (
    build_system_fan_policy,
    policy_digest,
    read_system_fan_control,
    system_fan_control_owns_fan,
)

ROOT = Path(__file__).resolve().parents[3]
HELPER = ROOT / "platform" / "provisioners" / "legacy" / "bc250-fan-pwm-helper"
OPENRC_HELPER = ROOT / "platform" / "provisioners" / "openrc" / "bc250-openrc-service-helper"

CURVE_CONFIG = {
    "fan_curve": {
        "enabled": True,
        "pwm": 2,
        "points": [
            {"temperature": 45, "speed": 70},
            {"temperature": 60, "speed": 90},
            {"temperature": 68, "speed": 100},
        ],
    },
    "fan_preset": {"enabled": False},
    "fan_daemon_hysteresis_c": 1.0,
    "fan_daemon_duty_deadband_percent": 2,
    "fan_daemon_max_down_step_percent": 10,
}


def _write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{value}\n", encoding="ascii")


@pytest.fixture
def board(tmp_path, monkeypatch):
    """The helper module with a BC-250-shaped sysfs and every root path in tmp."""
    module = runpy.run_path(str(HELPER))
    g = module["apply_pwm"].__globals__
    hwmon = tmp_path / "hwmon"
    nct = hwmon / "hwmon3"
    _write(nct / "name", "nct6686")
    for index, (label, value) in enumerate(
        (("CPU", 50000), ("System", 45000), ("VRM MOS", 44500), ("PCH", 0)), start=1
    ):
        (nct / f"temp{index}_label").write_text(label + "\n", encoding="utf-8")
        _write(nct / f"temp{index}_input", value)
    _write(nct / "pwm2", 127)
    _write(nct / "pwm2_enable", 2)
    gpu = hwmon / "hwmon1"
    _write(gpu / "name", "amdgpu")
    (gpu / "temp1_label").write_text("edge\n", encoding="utf-8")
    _write(gpu / "temp1_input", 48000)
    k10 = hwmon / "hwmon2"
    _write(k10 / "name", "k10temp")
    (k10 / "temp1_label").write_text("Tctl\n", encoding="utf-8")
    _write(k10 / "temp1_input", 52000)

    state = tmp_path / "state"
    run = tmp_path / "run"
    run.mkdir(parents=True, exist_ok=True)
    monkeypatch.setitem(g, "HWMON_BASE", hwmon)
    monkeypatch.setitem(g, "find_sensor", lambda: nct)
    monkeypatch.setitem(g, "STATE_DIR", state)
    monkeypatch.setitem(g, "STATE_FILE", state / "fan-last-applied.json")
    monkeypatch.setitem(g, "POLICY_FILE", state / "fan-policy.json")
    monkeypatch.setitem(g, "STATUS_FILE", run / "fan-control.json")
    monkeypatch.setitem(g, "OVERRIDE_FILE", run / "fan-override.json")
    monkeypatch.setitem(g, "EXTERNAL_FILE", state / "fan-external.json")
    monkeypatch.setitem(g, "SMU_RUN_LOCK", run / "bc250-smu-run.lock")
    monkeypatch.setattr(g["time"], "sleep", lambda _seconds: None)

    @contextmanager
    def no_lock():
        yield

    monkeypatch.setitem(g, "fan_operation_lock", no_lock)
    g["fan_engine"]()  # load it now: tests that pretend to be root skip the trust walk
    return module, g, nct, k10


def _policy(config=CURVE_CONFIG):
    return build_system_fan_policy(config)


# -- the policy handed across the privilege boundary -------------------------


def test_the_desktop_policy_is_exactly_what_the_root_helper_accepts(board):
    module, _g, _nct, _k10 = board
    for config in (
        CURVE_CONFIG,
        {"fan_curve": {"enabled": False}, "fan_preset": {
            "enabled": True, "preset": "cooling", "percent": 70, "pwm": 2,
        }},
    ):
        policy = _policy(config)
        validated = module["validate_policy"](json.loads(json.dumps(policy)))
        assert validated == policy
        # Both sides must agree on the digest, or the Fans page would call a
        # perfectly synced service "out of date".
        assert module["policy_digest"](validated) == policy_digest(policy)


def test_nothing_to_follow_means_no_policy():
    assert build_system_fan_policy({"fan_curve": {"enabled": False}}) is None
    assert build_system_fan_policy({}) is None


def _channel(p):
    return p["channels"]["2"]


@pytest.mark.parametrize("mutation, message", [
    (lambda p: p.update(extra=1), "Unknown fan policy keys"),
    (lambda p: p.update(schema=3), "schema"),
    (lambda p: p.update(channels={"true": _channel(p)}), "Channel keys"),
    (lambda p: p.update(channels={"13": _channel(p)}), "PWM channels"),
    (lambda p: _channel(p).update(points=[[45, 70], [45, 90], [68, 100]]), "strictly increasing"),
    (lambda p: _channel(p).update(points=[[45, 70], [60, 101], [68, 100]]), "s must be"),
    (lambda p: _channel(p).update(points=[[45, 70]]), "between 2 and 8"),
    (lambda p: p.update(failsafe_percent=20), "failsafe_percent"),
    (lambda p: _channel(p).update(hysteresis_c=float("nan")), "hysteresis_c"),
    (lambda p: p.update(critical_c={"gpu": 200}), "gpu must be"),
    (lambda p: p.update(offsets_c={"nvme": 1}), "offsets_c accepts only"),
    (lambda p: _channel(p).update(mode="turbo"), "mode"),
])
def test_the_root_helper_refuses_rather_than_repairs(board, mutation, message):
    module, _g, _nct, _k10 = board
    policy = json.loads(json.dumps(_policy()))
    mutation(policy)
    with pytest.raises(ValueError, match=message):
        module["validate_policy"](policy)


def test_session_policy_command_saves_the_file_and_ends_a_takeover(board):
    module, g, _nct, _k10 = board
    g["OVERRIDE_FILE"].parent.mkdir(parents=True, exist_ok=True)
    g["OVERRIDE_FILE"].write_text('{"channels": [2]}', encoding="utf-8")
    payload = json.dumps(_policy(), separators=(",", ":"))

    reply = module["session_policy_command"](f"POLICY {payload}")

    assert reply == f"OK POLICY {policy_digest(_policy())}"
    assert json.loads(g["POLICY_FILE"].read_text()) == _policy()
    assert not g["OVERRIDE_FILE"].exists()
    assert module["session_policy_command"]("POLICY {not json").startswith("ERR ")
    assert module["session_policy_command"]("POLICY " + "x" * 20000) == "ERR The fan policy is too large."
    assert module["session_policy_command"]("POLICY-CLEAR") == "OK POLICY CLEARED"
    assert not g["POLICY_FILE"].exists()


# -- the root loop -----------------------------------------------------------


def test_the_hottest_labelled_input_wins_and_disconnected_ones_are_ignored(board):
    module, g, _nct, _k10 = board
    readings = module["read_temperatures"](g["HWMON_BASE"])
    # PCH reads 0 on a BC-250: disconnected, never a real 0 °C.
    assert readings == {"gpu": 48.0, "cpu": 52.0, "vrm": 44.5, "board": 45.0}


def test_chips_the_curve_does_not_use_are_never_read(board, monkeypatch):
    # bc250_memory answers every read with SMU messages; the loop must not
    # touch it (or any other chip it has no use for) every two seconds.
    module, g, _nct, _k10 = board
    memory = g["HWMON_BASE"] / "hwmon4"
    _write(memory / "name", "bc250_memory")
    (memory / "temp1_label").write_text("VRAM Hotspot\n", encoding="utf-8")
    _write(memory / "temp1_input", 70000)
    read = []
    original = g["_read_temperature"]

    def recording(path):
        read.append(path)
        return original(path)

    monkeypatch.setitem(g, "_read_temperature", recording)
    readings = module["read_temperatures"](g["HWMON_BASE"])

    assert readings == {"gpu": 48.0, "cpu": 52.0, "vrm": 44.5, "board": 45.0}
    assert read and not [path for path in read if memory in path.parents]


def _regulator(g, cpu=60000, gpu=100000) -> Path:
    """A wired bc250_vrm: temp1 is "CPU VRM Temp", temp2 "GPU VRM Temp"."""
    regulator = g["HWMON_BASE"] / "hwmon5"
    _write(regulator / "name", "bc250_vrm")
    for index, (label, value) in enumerate(
        (("CPU VRM Temp", cpu), ("GPU VRM Temp", gpu)), start=1
    ):
        (regulator / f"temp{index}_label").write_text(label + "\n", encoding="utf-8")
        _write(regulator / f"temp{index}_input", value)
    return regulator


def _recording_reads(g, monkeypatch) -> list[Path]:
    read = []
    original = g["_read_temperature"]

    def recording(path):
        read.append(path)
        return original(path)

    monkeypatch.setitem(g, "_read_temperature", recording)
    return read


def test_the_gpu_regulator_drives_the_vrm_input(board):
    # kevin-board, 2200 MHz GPU load: the GPU VRM reached 100 C while edge,
    # Tctl and "VRM MOS" stayed under 70 C, so the curve never saw it.
    module, g, nct, _k10 = board
    _regulator(g, cpu=61000, gpu=100000)
    module["save_policy"](_policy())
    clock = iter(range(0, 10_000, 10)).__next__
    controller = module["FanController"](clock=clock)

    controller.step()

    assert controller.snapshot["readings"]["vrm"] == 100.0
    assert controller.snapshot["sensor"] == "vrm"
    assert controller.snapshot["vrm_source"] == "bc250_vrm"
    assert (nct / "pwm2").read_text().strip() == "255"


def test_a_regulator_past_its_critical_limit_is_an_emergency(board):
    module, g, nct, _k10 = board
    _regulator(g, gpu=106000)
    module["save_policy"](_policy())
    controller = module["FanController"](clock=lambda: 0.0)

    controller.step()

    assert controller.snapshot["source"] == "critical"
    assert controller.snapshot["sensor"] == "vrm"
    assert (nct / "pwm2").read_text().strip() == "255"


def test_the_regulator_is_read_on_its_own_slow_clock(board, monkeypatch):
    # Every bc250_vrm read is an I2C transaction: never on the 2 s tick.
    module, g, _nct, _k10 = board
    regulator = _regulator(g)
    module["save_policy"](_policy())
    read = _recording_reads(g, monkeypatch)
    moments = iter([float(second) for second in range(0, 32, 2)])
    controller = module["FanController"](clock=lambda: next(moments))

    reads_per_tick = []
    for _ in range(16):
        before = len([path for path in read if regulator in path.parents])
        controller.step()
        after = len([path for path in read if regulator in path.parents])
        reads_per_tick.append(after - before)
        assert controller.snapshot["readings"]["vrm"] == 100.0

    # t=0 and t=16: two inputs each, nothing in between.
    assert reads_per_tick == [2] + [0] * 7 + [2] + [0] * 7
    # The 2 s scan itself still skips the chip, as before.
    read.clear()
    module["read_temperatures"](g["HWMON_BASE"])
    assert read and not [path for path in read if regulator in path.parents]


def test_without_the_regulator_the_vrm_input_stays_on_the_nuvoton(board):
    module, _g, _nct, _k10 = board
    module["save_policy"](_policy())
    controller = module["FanController"](clock=lambda: 0.0)

    controller.step()

    assert controller.state == "active"
    assert controller.snapshot["source"] == "curve"
    assert controller.snapshot["readings"]["vrm"] == 44.5
    assert controller.snapshot["vrm_source"] == "nct"


def test_a_failing_regulator_keeps_its_last_sample_then_falls_back(board):
    module, g, _nct, _k10 = board
    regulator = _regulator(g, gpu=90000)
    module["save_policy"](_policy())
    moments = iter([0.0, 16.0, 44.0, 46.0])
    controller = module["FanController"](clock=lambda: next(moments))
    controller.step()
    assert controller.snapshot["readings"]["vrm"] == 90.0
    for path in regulator.glob("temp*_input"):
        path.unlink()  # the driver answering EIO, or unloaded

    controller.step()  # t=16: a failed read, the t=0 sample stands in
    assert controller.snapshot["readings"]["vrm"] == 90.0
    controller.step()  # t=44: still inside the stale window
    assert controller.snapshot["readings"]["vrm"] == 90.0
    controller.step()  # t=46: too old, back to "VRM MOS", no failsafe
    assert controller.snapshot["readings"]["vrm"] == 44.5
    assert controller.snapshot["vrm_source"] == "nct"
    assert controller.snapshot["source"] == "curve"


@pytest.mark.parametrize(
    ("failing_input", "cpu", "gpu"),
    [("temp2_input", 60000, 100000), ("temp1_input", 100000, 60000)],
)
def test_a_failed_rail_keeps_its_reading_while_the_other_still_answers(
    board, failing_input, cpu, gpu
):
    # CPU VRM 61 C and GPU VRM 100 C: losing only the GPU's transaction must
    # not drop `vrm` to 61 at the next poll. Either rail can be the failed one.
    module, g, _nct, _k10 = board
    regulator = _regulator(g, cpu=cpu, gpu=gpu)
    module["save_policy"](_policy())
    moments = iter([0.0, 16.0, 44.0, 60.0, 76.0])
    controller = module["FanController"](clock=lambda: next(moments))

    controller.step()
    assert controller.snapshot["readings"]["vrm"] == 100.0

    healthy_input = "temp1_input" if failing_input == "temp2_input" else "temp2_input"
    (regulator / failing_input).unlink()  # one transaction now answers EIO
    _write(regulator / healthy_input, 70000)  # the other rail keeps moving

    controller.step()  # t=16: the failed rail's t=0 sample stands in
    assert controller.snapshot["readings"]["vrm"] == 100.0
    controller.step()  # t=44: still inside its 45 s window
    assert controller.snapshot["readings"]["vrm"] == 100.0
    controller.step()  # t=60: expired; the rail read all along decides
    assert controller.snapshot["readings"]["vrm"] == 70.0
    assert controller.snapshot["vrm_source"] == "bc250_vrm"

    _write(regulator / failing_input, 100000)
    controller.step()  # t=76: the failed rail answers again and recovers
    assert controller.snapshot["readings"]["vrm"] == 100.0


def test_the_regulator_is_left_alone_during_a_cpu_tuning_run(board, monkeypatch):
    module, g, _nct, _k10 = board
    regulator = _regulator(g)
    module["save_policy"](_policy())
    read = _recording_reads(g, monkeypatch)
    moments = iter([0.0, 2.0])
    controller = module["FanController"](clock=lambda: next(moments))
    lock = g["SMU_RUN_LOCK"]
    lock.parent.mkdir(parents=True, exist_ok=True)

    with lock.open("w") as run:
        fcntl.flock(run, fcntl.LOCK_EX)
        controller.step()
        fcntl.flock(run, fcntl.LOCK_UN)
    assert not [path for path in read if regulator in path.parents]
    assert controller.snapshot["readings"]["vrm"] == 44.5

    controller.step()  # the run is over: read now, not 15 s later
    assert controller.snapshot["readings"]["vrm"] == 100.0


def test_the_smu_lock_covers_the_first_regulator_read(board, monkeypatch):
    # A run that starts once the read is already in flight must not get in:
    # the shared lock is held for the whole I2C transaction, and the first
    # read creates the lock file when no CPU tuning run has happened yet.
    module, g, _nct, _k10 = board
    regulator = _regulator(g)
    module["save_policy"](_policy())
    lock = g["SMU_RUN_LOCK"]
    assert not lock.exists()
    blocked = []
    original = g["_read_temperature"]

    def read_while_a_run_tries_to_start(path):
        if regulator in path.parents and not blocked:
            fd = os.open(lock, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
            try:
                with pytest.raises(OSError):
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            finally:
                os.close(fd)
            blocked.append(True)
        return original(path)

    monkeypatch.setitem(g, "_read_temperature", read_while_a_run_tries_to_start)
    controller = module["FanController"](clock=lambda: 0.0)
    controller.step()

    assert blocked == [True]  # the run could not have started during the read
    assert lock.exists()  # created, so the first read is covered too
    assert controller.snapshot["readings"]["vrm"] == 100.0
    fd = os.open(lock, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
    try:  # and released once the read is done
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def test_the_loop_follows_the_curve_from_firmware_mode(board):
    module, g, nct, k10 = board
    module["save_policy"](_policy())
    clock = iter(range(0, 10_000, 10)).__next__
    controller = module["FanController"](clock=clock)

    controller.step()
    assert controller.state == "active"
    assert (nct / "pwm2_enable").read_text().strip() == "1"
    # CPU 52 C, on the line from 45 C / 70 % to 60 C / 90 %: 79 %.
    assert (nct / "pwm2").read_text().strip() == str(round(79 * 255 / 100))

    _write(k10 / "temp1_input", 63000)
    controller.step()
    # 63 C, on the line from 60 C / 90 % to 68 C / 100 %: 94 %.
    assert (nct / "pwm2").read_text().strip() == str(round(94 * 255 / 100))
    status = controller.status()
    assert status["state"] == "active" and status["sensor"] == "cpu"
    assert status["policy_digest"] == policy_digest(_policy())


def test_a_takeover_pauses_the_loop_until_a_critical_reading(board):
    module, g, nct, k10 = board
    module["save_policy"](_policy())
    clock = iter(range(0, 10_000, 10)).__next__
    controller = module["FanController"](clock=clock)
    controller.step()
    _write(nct / "pwm2", 40)
    g["OVERRIDE_FILE"].parent.mkdir(parents=True, exist_ok=True)
    g["OVERRIDE_FILE"].write_text('{"channels": [2], "source": "decky"}', encoding="utf-8")

    for _ in range(5):
        controller.step()
    assert controller.state == "override"
    assert (nct / "pwm2").read_text().strip() == "40"

    _write(k10 / "temp1_input", 97000)
    controller.step()
    assert (nct / "pwm2").read_text().strip() == "255"
    assert controller.snapshot["source"] == "critical"
    assert not g["OVERRIDE_FILE"].exists()


def test_missing_sensors_fall_back_to_the_failsafe_after_the_timeout(board):
    module, g, nct, _k10 = board
    module["save_policy"](_policy())
    for hwmon in g["HWMON_BASE"].iterdir():
        for path in hwmon.glob("temp*_input"):
            _write(path, 0)
    moments = iter([0.0, 5.0, 20.0])
    controller = module["FanController"](clock=lambda: next(moments))

    controller.step()
    assert controller.state == "waiting-sensor"
    controller.step()
    assert controller.state == "waiting-sensor"
    controller.step()
    assert (nct / "pwm2").read_text().strip() == "255"
    assert controller.snapshot["source"] == "failsafe"


def test_drift_is_repaired_on_the_verify_interval(board):
    module, _g, nct, _k10 = board
    module["save_policy"](_policy())
    moments = iter([0.0, 10.0, 40.0])
    controller = module["FanController"](clock=lambda: next(moments))
    controller.step()
    _write(nct / "pwm2_enable", 2)  # a driver reload put firmware back in charge
    controller.step()
    assert (nct / "pwm2_enable").read_text().strip() == "2"  # not due yet
    controller.step()
    assert (nct / "pwm2_enable").read_text().strip() == "1"


def test_removing_the_policy_hands_the_fan_back_to_firmware(board):
    module, g, nct, _k10 = board
    module["save_policy"](_policy())
    clock = iter(range(0, 10_000, 10)).__next__
    controller = module["FanController"](clock=clock)
    controller.step()
    g["POLICY_FILE"].unlink()

    controller.step()

    assert controller.state == "idle"
    assert (nct / "pwm2_enable").read_text().strip() == "2"


def test_an_invalid_policy_file_is_reported_and_never_followed(board):
    module, g, nct, _k10 = board
    g["POLICY_FILE"].parent.mkdir(parents=True, exist_ok=True)
    g["POLICY_FILE"].write_text('{"schema": 1, "mode": "curve", "pwm": 2}', encoding="utf-8")
    controller = module["FanController"](clock=lambda: 0.0)

    controller.step()

    assert controller.state == "idle"
    assert "invalid" in controller.error
    assert (nct / "pwm2_enable").read_text().strip() == "2"


def test_the_root_loop_writes_exactly_what_the_engine_plans(board, monkeypatch):
    """The service may not pick another duty than the shared engine: drive both
    through the same random walk and compare every tick."""
    module, g, nct, _k10 = board
    module["save_policy"](_policy())
    rng = random.Random(15)
    moments = iter([100.0 + step * 2.0 for step in range(300)])
    controller = module["FanController"](clock=lambda: next(moments))
    temperature = 50.0
    readings = {}
    monkeypatch.setitem(g, "read_temperatures", lambda base=None: dict(readings))
    memories = {}
    for step in range(300):
        temperature = max(30.0, min(90.0, temperature + rng.uniform(-2.0, 2.0)))
        readings = {"cpu": temperature}
        now = 100.0 + step * 2.0
        decisions, memories = engine.plan(
            controller.policy or engine.validate_policy(_policy()), readings, memories, now,
            expected={"cpu"},
        )
        controller.step()
        expected_raw = decisions[2].raw
        assert controller.snapshot["channels"]["2"]["raw"] == expected_raw, step
        assert int((nct / "pwm2").read_text()) == expected_raw, step


def test_restore_boot_stands_aside_for_the_control_service(board, monkeypatch):
    module, g, nct, _k10 = board
    module["save_policy"](_policy())
    g["_remember_applied"](2, 60)
    monkeypatch.setitem(g, "control_service_enabled", lambda: True)
    monkeypatch.setitem(g, "bc250_identity_present", lambda: True)
    monkeypatch.setattr(g["os"], "geteuid", lambda: 0)

    assert module["restore_boot_state"]() == 0
    assert (nct / "pwm2").read_text().strip() == "127"  # untouched


def test_the_unit_is_hardened_and_never_replaces_a_foreign_file(board, tmp_path, monkeypatch):
    module, g, _nct, _k10 = board
    text = module["control_unit_text"](Path("/usr/libexec/bc250-control-center/bc250-fan-pwm-helper"))
    assert "ExecStart=/usr/libexec/bc250-control-center/bc250-fan-pwm-helper --control-loop" in text
    for directive in ("NoNewPrivileges=yes", "ProtectHome=yes", "ProtectSystem=full",
                      "RestartPreventExitStatus=19 77", "WantedBy=multi-user.target"):
        assert directive in text
    assert text.startswith(g["CONTROL_MARKER"])

    unit = tmp_path / "etc" / "bc250-fan-control.service"
    unit.parent.mkdir()
    unit.write_text("[Service]\nExecStart=/bin/true\n", encoding="utf-8")
    calls = []
    monkeypatch.setitem(g, "CONTROL_UNIT_PATH", unit)
    monkeypatch.setitem(g, "_init_system", lambda: "systemd")
    monkeypatch.setitem(g, "_trusted_self", lambda: Path("/usr/libexec/x"))
    monkeypatch.setitem(g, "_run", lambda argv: calls.append(argv))
    module["save_policy"](_policy())

    assert module["enable_control_service"]().startswith("ERR Refusing to replace")
    assert module["disable_control_service"]().startswith("ERR Refusing to remove")
    assert calls == []
    assert unit.read_text() == "[Service]\nExecStart=/bin/true\n"


def test_enabling_without_a_policy_is_refused(board):
    module, _g, _nct, _k10 = board
    assert module["enable_control_service"]() == (
        "ERR Save a fan curve or preset before enabling system fan control."
    )


def test_openrc_knows_the_control_service():
    helper = OPENRC_HELPER.read_text(encoding="utf-8")
    assert "'bc250-fan-control'" in helper
    assert 'command_args="--control-loop"' in helper
    assert 'supervisor="supervise-daemon"' in helper


# -- the desktop side stands aside --------------------------------------------


def _paths(tmp_path, monkeypatch):
    monkeypatch.setattr(system_fan_control, "POLICY_FILE", tmp_path / "fan-policy.json")
    monkeypatch.setattr(system_fan_control, "STATUS_FILE", tmp_path / "fan-control.json")
    monkeypatch.setattr(system_fan_control, "OVERRIDE_FILE", tmp_path / "fan-override.json")
    monkeypatch.setattr(system_fan_control, "UNIT_WANTS", tmp_path / "wants.service")
    monkeypatch.setattr(system_fan_control, "OPENRC_LINK", tmp_path / "runlevel")
    monkeypatch.setattr(system_fan_control, "EXTERNAL_FILE", tmp_path / "fan-external.json")


def test_a_stale_heartbeat_is_reported_as_stopped(tmp_path, monkeypatch):
    _paths(tmp_path, monkeypatch)
    (tmp_path / "wants.service").symlink_to("/dev/null")
    (tmp_path / "fan-policy.json").write_text(json.dumps(_policy()))
    (tmp_path / "fan-control.json").write_text(json.dumps({"heartbeat": 100.0, "state": "active"}))

    fresh = read_system_fan_control(now=105.0)
    stale = read_system_fan_control(now=200.0)

    assert fresh["running"] and fresh["state"] == "active"
    assert not stale["running"] and stale["state"] == "stopped"
    assert fresh["policy_digest"] == policy_digest(_policy())
    # Enabled with a policy owns the fan even before the first heartbeat:
    # early boot is exactly when a desktop write would prompt.
    assert system_fan_control_owns_fan(stale)


def test_a_heartbeat_rounded_into_the_future_is_still_running(tmp_path, monkeypatch):
    """The service rounds its heartbeat to 0.1 s: read right after a write it
    can sit a few ms ahead, and the Fans page flickered Active / Stopped."""
    _paths(tmp_path, monkeypatch)
    (tmp_path / "wants.service").symlink_to("/dev/null")
    (tmp_path / "fan-policy.json").write_text(json.dumps(_policy()))
    (tmp_path / "fan-control.json").write_text(json.dumps({"heartbeat": 100.1, "state": "active"}))

    snapshot = read_system_fan_control(now=100.05)

    assert snapshot["running"] and snapshot["state"] == "active"
    assert read_system_fan_control(now=90.0)["state"] == "stopped", "a clock far behind is not trusted"


def test_disabled_service_owns_nothing(tmp_path, monkeypatch):
    _paths(tmp_path, monkeypatch)
    (tmp_path / "fan-policy.json").write_text(json.dumps(_policy()))
    snapshot = read_system_fan_control(now=0.0)
    assert snapshot["state"] == "off"
    assert not system_fan_control_owns_fan(snapshot)


def test_the_desktop_daemon_never_writes_while_the_service_owns_the_fan(monkeypatch):
    daemon = object.__new__(BC250ControlCenterDaemon)
    daemon.ultimo_fan_curve_apply = 0
    daemon.ultimo_fan_curve_percent = None
    daemon.ultimo_fan_curve_error = 0
    daemon._health_enabled = False
    applied = []
    daemon.servicio = type("Service", (), {
        "aplicar_pwm_fan": lambda self, pwm, value: applied.append((pwm, value)),
    })()
    daemon._system_fan_control_snapshot = lambda: {"enabled": True, "policy": {"mode": "curve"}}
    monkeypatch.setattr("bc250cc.infrastructure.ipc.daemon.time.monotonic", lambda: 10.0)

    daemon.aplicar_ventilador_persistente_si_corresponde({"gpu_temp": 70}, CURVE_CONFIG)

    assert applied == []


# -- the fan handed to another program (CoolerControl, fancontrol...) --------


def _session(module, g, monkeypatch, capsys, *lines: str) -> list[str]:
    monkeypatch.setitem(g, "bc250_identity_present", lambda: True)
    monkeypatch.setattr(g["os"], "geteuid", lambda: 0)
    monkeypatch.setattr(g["sys"], "stdin", iter(line + "\n" for line in (*lines, "EXIT")))
    capsys.readouterr()
    assert module["session"]() == 0
    return capsys.readouterr().out.splitlines()[1:-1]


def test_handing_the_fan_over_writes_nothing_and_forgets_every_bc250_claim(board, monkeypatch):
    module, g, nct, _k10 = board
    module["save_policy"](_policy())
    g["_remember_applied"](2, 200)
    g["OVERRIDE_FILE"].parent.mkdir(parents=True, exist_ok=True)
    g["OVERRIDE_FILE"].write_text('{"channels": [2], "source": "decky"}', encoding="utf-8")
    disabled = []
    monkeypatch.setitem(g, "control_service_enabled", lambda: True)
    monkeypatch.setitem(g, "disable_control_service", lambda: disabled.append(True) or "OK CONTROL DISABLED")
    # CoolerControl holds the channel in manual mode at its own duty.
    _write(nct / "pwm2_enable", 1)
    _write(nct / "pwm2", 90)

    assert module["external_command"](True) == "OK EXTERNAL ON"

    assert disabled == [True]
    assert g["EXTERNAL_FILE"].is_file()
    assert not g["POLICY_FILE"].exists() and not g["OVERRIDE_FILE"].exists()
    assert g["_load_state"]()["channels"] == {}, "nothing replayed at the next boot"
    assert (nct / "pwm2_enable").read_text().strip() == "1"
    assert (nct / "pwm2").read_text().strip() == "90"


def test_the_service_on_its_way_out_leaves_the_other_programs_channel_alone(board):
    module, g, nct, _k10 = board
    module["save_policy"](_policy())
    clock = iter(range(0, 10_000, 10)).__next__
    controller = module["FanController"](clock=clock)
    controller.step()
    assert controller.channel == 2
    g["EXTERNAL_FILE"].parent.mkdir(parents=True, exist_ok=True)
    g["EXTERNAL_FILE"].write_text("{}", encoding="utf-8")
    _write(nct / "pwm2", 90)  # the other program takes over

    controller.step()
    controller.release()

    assert controller.state == "external"
    assert (nct / "pwm2_enable").read_text().strip() == "1", "no return to automatic"
    assert (nct / "pwm2").read_text().strip() == "90"


def test_every_session_write_is_refused_until_the_fan_is_taken_back(board, monkeypatch, capsys):
    module, g, nct, _k10 = board
    monkeypatch.setitem(g, "control_service_enabled", lambda: False)
    monkeypatch.setitem(g, "CONTROL_UNIT_PATH", g["STATE_DIR"] / "no-such.service")
    payload = json.dumps(_policy(), separators=(",", ":"))

    replies = _session(
        module, g, monkeypatch, capsys,
        "EXTERNAL ON", "2 255", "AUTO 2", f"POLICY {payload}", "CONTROL ENABLE",
        "EXTERNAL OFF", "AUTO 2",
    )

    refusal = g["EXTERNAL_REFUSAL"]
    assert replies == [
        "OK EXTERNAL ON", refusal, refusal, refusal, refusal, "OK EXTERNAL OFF", "OK PWM 2 AUTO",
    ]
    assert not g["EXTERNAL_FILE"].exists()
    assert not g["POLICY_FILE"].exists()


def test_running_toolkit_curve_prevents_native_writes_and_takeback(board, monkeypatch, capsys):
    module, g, nct, _k10 = board
    events = g['STATE_DIR'] / 'toolkit.cgroup.events'
    events.parent.mkdir(parents=True, exist_ok=True)
    events.write_text('populated 1\nfrozen 0\n')
    monkeypatch.setitem(g, 'TOOLKIT_FAN_CGROUP', events)
    _write(nct / 'pwm2', 90)
    _write(nct / 'pwm2_enable', 1)
    replies = _session(module, g, monkeypatch, capsys, '2 255', 'AUTO 2', 'CONTROL ENABLE', 'EXTERNAL OFF')
    assert replies[:3] == [g['EXTERNAL_REFUSAL']] * 3
    assert 'Stop Toolkit SteamOS fan control' in replies[3]
    assert (nct / 'pwm2').read_text().strip() == '90'
    assert (nct / 'pwm2_enable').read_text().strip() == '1'
    assert not g['EXTERNAL_FILE'].exists(), 'Detection is passive; no handoff file is invented'


def test_stopped_toolkit_service_does_not_block_native_control(board, monkeypatch):
    module, g, _nct, _k10 = board
    events = g['STATE_DIR'] / 'toolkit.cgroup.events'
    events.parent.mkdir(parents=True, exist_ok=True)
    events.write_text('populated 0\nfrozen 0\n')
    monkeypatch.setitem(g, 'TOOLKIT_FAN_CGROUP', events)
    assert module['fan_external']() is False
    assert module['external_command'](False) == 'OK EXTERNAL OFF'


def test_desktop_detects_toolkit_without_a_native_handoff_file(tmp_path, monkeypatch):
    events = tmp_path / 'cgroup.events'
    events.write_text('populated 1\nfrozen 0\n')
    monkeypatch.setattr(system_fan_control, 'TOOLKIT_FAN_CGROUP', events)
    monkeypatch.setattr(system_fan_control, 'EXTERNAL_FILE', tmp_path / 'absent-marker')
    assert system_fan_control.fan_handed_to_external() is True
    assert system_fan_control.running_fan_managers(tmp_path / 'absent-proc') == ['Toolkit SteamOS Control']
    events.write_text('populated 0\n')
    assert system_fan_control.fan_handed_to_external() is False


def test_restore_boot_replays_nothing_for_a_handed_over_fan(board, monkeypatch):
    module, g, nct, _k10 = board
    g["_remember_applied"](2, 60)
    g["EXTERNAL_FILE"].parent.mkdir(parents=True, exist_ok=True)
    g["EXTERNAL_FILE"].write_text("{}", encoding="utf-8")
    monkeypatch.setitem(g, "bc250_identity_present", lambda: True)
    monkeypatch.setattr(g["os"], "geteuid", lambda: 0)

    assert module["restore_boot_state"]() == 0
    assert (nct / "pwm2").read_text().strip() == "127"
    assert (nct / "pwm2_enable").read_text().strip() == "2"


def test_the_desktop_reads_the_hand_off_and_the_running_fan_managers(tmp_path, monkeypatch):
    _paths(tmp_path, monkeypatch)
    assert read_system_fan_control(now=0.0)["external"] is False
    (tmp_path / "fan-external.json").write_text("{}")
    assert read_system_fan_control(now=0.0)["external"] is True

    proc = tmp_path / "proc"
    for pid, name in (("1", "systemd"), ("812", "coolercontrold"), ("813", "coolercontrold"),
                      ("900", "fan2go"), ("self", "coolercontrold")):
        (proc / pid).mkdir(parents=True)
        (proc / pid / "comm").write_text(name + "\n")
    (proc / "77").mkdir()  # a process that exited while being read

    assert system_fan_control.running_fan_managers(proc) == ["CoolerControl", "fan2go"]
    assert system_fan_control.running_fan_managers(tmp_path / "missing") == []


def test_the_desktop_daemon_never_writes_while_another_program_has_the_fan(monkeypatch):
    daemon = object.__new__(BC250ControlCenterDaemon)
    daemon.ultimo_fan_curve_apply = 0
    daemon.ultimo_fan_curve_percent = None
    daemon.ultimo_fan_curve_error = 0
    daemon._health_enabled = False
    applied = []
    daemon.servicio = type("Service", (), {
        "aplicar_pwm_fan": lambda self, pwm, value: applied.append((pwm, value)),
        "leer_pwm_fan": lambda self, pwm: {"value": 0, "sensor_path": ""},
    })()
    daemon._system_fan_control_snapshot = lambda: {"external": True}
    monkeypatch.setattr("bc250cc.infrastructure.ipc.daemon.time.monotonic", lambda: 10.0)

    daemon.aplicar_ventilador_persistente_si_corresponde({"gpu_temp": 70}, CURVE_CONFIG)

    assert applied == []


def test_the_repository_refuses_every_route_while_another_program_has_the_fan(monkeypatch):
    from bc250cc.infrastructure import fan_repository

    repository = object.__new__(fan_repository.FanRepository)
    touched = []
    for name in ("_usar_steamos_fan_daemon_helper", "_usar_steamos_game_helper", "_sensor_nct_principal"):
        monkeypatch.setattr(repository, name, lambda *a, _n=name: touched.append(_n), raising=False)
    monkeypatch.setattr(fan_repository, "fan_handed_to_external", lambda: True)

    with pytest.raises(RuntimeError, match="handed to another program"):
        repository.aplicar_pwm_fan(2, 128)
    with pytest.raises(RuntimeError, match="handed to another program"):
        repository.restaurar_pwm_automatico(2)
    assert touched == [], "refused before any route is even chosen"


def test_an_emergency_after_a_takeover_writes_at_once(board):
    # Codex review: the cached duty must not survive someone else's write.
    module, g, nct, k10 = board
    module["save_policy"](_policy())
    moments = iter([0.0, 2.0, 4.0])
    controller = module["FanController"](clock=lambda: next(moments))
    controller.step()
    _write(k10 / "temp1_input", 99000)  # Tctl far past its limit
    controller.step()
    assert (nct / "pwm2").read_text().strip() == "255"
    g["OVERRIDE_FILE"].parent.mkdir(parents=True, exist_ok=True)
    g["OVERRIDE_FILE"].write_text('{"channels": [2], "source": "session"}', encoding="utf-8")
    _write(nct / "pwm2", 60)  # the takeover's own write

    controller.step()  # still critical: the policy takes the channel back now

    assert (nct / "pwm2").read_text().strip() == "255"
    assert not g["OVERRIDE_FILE"].exists()


def test_a_failed_hand_back_is_retried_and_reported(board, monkeypatch):
    module, g, nct, _k10 = board
    module["save_policy"](_policy())
    moments = iter([0.0, 2.0, 4.0])
    controller = module["FanController"](clock=lambda: next(moments))
    controller.step()
    assert controller.driven == {2}
    answers = iter(["ERR busy", "ERR busy", "OK PWM 2 AUTO"])
    monkeypatch.setitem(g, "restore_automatic", lambda _channel: next(answers))
    g["POLICY_FILE"].unlink()

    controller.step()  # policy gone: the hand-back fails, twice this tick
    assert controller.driven == {2}
    assert controller.errors[2] == "busy"
    controller.step()  # next tick: retried, and it works
    assert controller.driven == set()
    assert 2 not in controller.errors


def _two_channel_policy(pwm3_points=((40, 30), (80, 100))):
    return engine.validate_policy({"schema": 2, "channels": {
        "2": {"mode": "fixed", "percent": 90, "role": "pump"},
        "3": {"mode": "curve", "points": [list(p) for p in pwm3_points]},
    }})


def _sensor_board(board):
    module, g, nct, k10 = board
    for index in (2, 3):
        _write(nct / f"pwm{index}", 127)
        _write(nct / f"pwm{index}_enable", 2)
    return module, g, nct, k10


def test_editing_one_channel_keeps_the_others_memory(board):
    # Codex final review: an unrelated edit must not reset every channel.
    module, g, nct, _k10 = _sensor_board(board)
    module["save_policy"](_two_channel_policy())
    moments = iter([0.0, 2.0, 4.0])
    controller = module["FanController"](clock=lambda: next(moments))
    controller.step()
    first_write = controller.last_write[2]

    module["save_policy"](_two_channel_policy(((30, 40), (70, 100))))
    controller.step()

    assert controller.memories[2].source == "fixed"
    assert controller.applied[2] == round(90 * 255 / 100)
    assert controller.last_write[2] == first_write, "the pump was not rewritten"


def test_an_emergency_survives_a_failed_write_and_is_retried(board, monkeypatch):
    module, g, nct, k10 = board
    module["save_policy"](_policy())
    moments = iter([0.0, 2.0, 4.0])
    controller = module["FanController"](clock=lambda: next(moments))
    controller.step()
    _write(k10 / "temp1_input", 99000)
    answers = iter(["ERR busy", "OK PWM 2 255"])

    def flaky(channel, value, remember=True):
        answer = next(answers)
        if answer.startswith("OK"):
            _write(nct / f"pwm{channel}", value)
        return answer

    monkeypatch.setitem(g, "apply_pwm", flaky)
    controller.step()
    assert controller.memories[2].source == "critical"
    # ...and now every sensor that answered before is gone: no evidence the
    # emergency is over, so the retry still goes to 100 %.
    monkeypatch.setitem(g, "read_temperatures", lambda base=None: {})
    controller.step()
    assert (nct / "pwm2").read_text().strip() == "255"


def test_an_emergency_rereads_the_register_every_tick(board):
    module, g, nct, k10 = board
    module["save_policy"](_policy())
    moments = iter([0.0, 2.0, 4.0])
    controller = module["FanController"](clock=lambda: next(moments))
    _write(k10 / "temp1_input", 99000)
    controller.step()
    _write(nct / "pwm2", 60)  # a takeover that came and went between ticks

    controller.step()

    assert (nct / "pwm2").read_text().strip() == "255"


@pytest.mark.parametrize("refusal", [
    "ERR Unknown fan policy keys: channels.", "ERR Unsupported fan policy schema.",
])
def test_an_old_helper_gets_a_lossless_schema_1_policy(refusal):
    from bc250cc.infrastructure.fan.fan_repository import FanRepository

    sent = []

    class Repository(FanRepository):
        def __init__(self):
            pass

        def _requerir_helper_control_sistema(self):
            return None

        def _comando_fan_helper(self, line, *, timeout=60):
            sent.append(json.loads(line.split(" ", 1)[1]))
            if sent[-1]["schema"] == 2:
                raise RuntimeError(refusal[4:])
            return "OK POLICY abc"

    result = Repository().sincronizar_control_fan_sistema(_policy())

    assert [payload["schema"] for payload in sent] == [2, 1]
    assert sent[1]["pwm"] == 2 and sent[1]["mode"] == "curve"
    assert result["digest"] == "abc"

    sent.clear()
    multi = build_system_fan_policy({"fan_channels": {
        "1": {"mode": "fixed", "percent": 50}, "3": {"mode": "fixed", "percent": 60},
    }})
    with pytest.raises(RuntimeError, match="Reinstall"):
        Repository().sincronizar_control_fan_sistema(multi)
