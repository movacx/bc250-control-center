"""The readings that share the SMU's channel are not asked for every second."""

import threading

from bc250cc.infrastructure import vrm_telemetry_reader as reader
from bc250cc.infrastructure.telemetry import sensor_inventory


def memory_driver(root, value=60000):
    device = root / "hwmon3"
    device.mkdir(parents=True)
    (device / "name").write_text("bc250_memory\n")
    for index in range(1, 11):
        (device / f"temp{index}_input").write_text(f"{value}\n")
    return device


def test_the_sensor_list_reads_the_memory_chips_every_fifteen_seconds(tmp_path, monkeypatch):
    device, now = memory_driver(tmp_path), [100.0]
    monkeypatch.setattr(sensor_inventory, "SMU_RUN_LOCK", tmp_path / "smu.lock")
    inventory = sensor_inventory.SensorInventory(hwmon_root=tmp_path, clock=lambda: now[0])

    def chip():
        return next(item.value for item in inventory.read({}) if item.key == "hwmon/bc250_memory/temp3")

    assert chip() == 60
    (device / "temp3_input").write_text("70000\n")
    now[0] += 10
    assert chip() == 60
    now[0] += 6
    assert chip() == 70


def test_the_dashboard_keeps_its_sample_and_stands_aside_during_a_cpu_run(tmp_path, monkeypatch):
    import fcntl
    import os

    reader._memory_cache.clear()
    device = memory_driver(tmp_path)
    lock = tmp_path / "smu.lock"
    lock.touch()
    monkeypatch.setattr(reader, "SMU_RUN_LOCK", lock)
    assert len(reader._kernel_memory_chips(tmp_path)) == 8
    (device / "temp3_input").write_text("70000\n")
    assert reader._kernel_memory_chips(tmp_path)[0]["temperature_c"] == 60
    reader._memory_cache.clear()
    fd = os.open(lock, os.O_RDWR)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert reader._kernel_memory_chips(tmp_path) == []
    finally:
        os.close(fd)


def test_an_unavailable_memory_sample_is_retried_sooner_than_a_good_one(tmp_path, monkeypatch):
    now = [100.0]
    monkeypatch.setattr(reader.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(reader, "SMU_RUN_LOCK", tmp_path / "smu.lock")
    device = memory_driver(tmp_path)
    chip = device / "temp3_input"
    chip.unlink()

    assert reader._kernel_memory_chips(tmp_path) == []
    chip.write_text("60000\n")
    now[0] += reader.KERNEL_MEMORY_RETRY_SECONDS / 2
    assert reader._kernel_memory_chips(tmp_path) == []
    now[0] += reader.KERNEL_MEMORY_RETRY_SECONDS
    assert reader._kernel_memory_chips(tmp_path)[0]["temperature_c"] == 60


def test_simultaneous_memory_reads_share_one_kernel_sample(tmp_path, monkeypatch):
    reader._memory_cache.clear()
    memory_driver(tmp_path)
    lock = tmp_path / "smu.lock"
    lock.touch()
    monkeypatch.setattr(reader, "SMU_RUN_LOCK", lock)
    original = reader._read_kernel_memory_chips
    calls = []
    gate = threading.Barrier(2)

    def read(root):
        calls.append(1)
        return original(root)

    monkeypatch.setattr(reader, "_read_kernel_memory_chips", read)
    result = []

    def sample():
        gate.wait()
        result.append(reader._kernel_memory_chips(tmp_path))

    threads = [threading.Thread(target=sample) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=2)
    assert len(result) == 2 and all(len(sample) == 8 for sample in result)
    assert len(calls) == 1


def test_a_hung_read_is_not_repeated_at_once(monkeypatch):
    from apps.tui import runtime

    waits = []
    ctx = runtime.Context(service=type("S", (), {"metricas_tiempo_real": lambda self: {}})())
    poller = runtime.Poller(ctx, {})
    clock = iter([0.0, 5.0, 5.0, 5.0, 5.0, 5.0])
    monkeypatch.setattr(runtime.time, "monotonic", lambda: next(clock, 5.0))

    class Stop(threading.Event):
        def wait(self, timeout=None):
            waits.append(timeout)
            self.set()

    poller._stop = Stop()
    poller._metrics_loop()
    assert waits == [runtime.BACK_OFF]


def test_inventory_with_separate_gddr6_session_never_reads_memory_hwmon(tmp_path, monkeypatch):
    memory_driver(tmp_path)
    inventory = sensor_inventory.SensorInventory(hwmon_root=tmp_path)

    def read_memory(_channel):
        raise AssertionError("The general inventory must not start a GDDR6 read.")

    monkeypatch.setattr(inventory, "_raw", read_memory)
    rows = inventory.read({}, include_gddr6=False, gddr6_chips=[(0, 71.0)])
    assert rows
    assert all(row.group != sensor_inventory.GROUP_GDDR6 for row in rows)
