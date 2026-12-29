"""Cyan leaves its bind mounts behind on stop; the preflight must clear them."""
from __future__ import annotations

import importlib.machinery
import importlib.util
from pathlib import Path

PREFLIGHT = Path(__file__).resolve().parents[2] / "platform/provisioners/legacy/bc250-cyan-overlay-preflight"


def _preflight():
    loader = importlib.machinery.SourceFileLoader("bc250_cyan_preflight", str(PREFLIGHT))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


def test_deleted_cyan_sources_on_the_device_are_found(tmp_path):
    module = _preflight()
    device = tmp_path / "0000:01:00.0"
    mountinfo = "\n".join([
        f"804 43 0:26 /patched_freq_metrics//deleted {device}/hwmon/hwmon1/freq1_input rw - tmpfs tmpfs rw",
        f"391 43 0:26 /patched_gpu_metrics//deleted {device}/gpu_metrics rw - tmpfs tmpfs rw",
        f"392 43 0:26 /patched_gpu_metrics {device}/gpu_metrics rw - tmpfs tmpfs rw",
    ])

    assert module.stale_cyan_mounts(mountinfo, device) == [
        f"{device}/gpu_metrics",
        f"{device}/gpu_metrics",
        f"{device}/hwmon/hwmon1/freq1_input",
    ]


def test_unrelated_mounts_are_left_alone(tmp_path):
    module = _preflight()
    device = tmp_path / "0000:01:00.0"
    mountinfo = "\n".join([
        f"1 43 0:26 /other {device}/gpu_metrics rw - tmpfs tmpfs rw",
        "2 43 0:26 /patched_gpu_metrics //elsewhere/gpu_metrics rw - tmpfs tmpfs rw",
        f"3 43 0:26 /patched_freq_metrics {device}/hwmon/hwmon1/temp1_input rw - tmpfs tmpfs rw",
    ])

    assert module.stale_cyan_mounts(mountinfo, device) == []


def test_a_probe_left_by_an_earlier_preflight_is_stale(tmp_path):
    # Seen on a BC-250 after a boot-time governor restart: the preflight's
    # own empty root-only probe stayed bound on freq1_input, so every reader
    # of the GPU clock got nothing ("Not detected MHz") until the next boot.
    module = _preflight()
    device = tmp_path / "0000:01:00.0"
    mountinfo = "\n".join([
        f"900 43 0:26 /bc250-cyan-preflight-a53uns7m//deleted {device}/hwmon/hwmon2/freq1_input rw - tmpfs tmpfs rw",
        f"901 43 0:26 /bc250-cyan-preflight-x/y {device}/hwmon/hwmon2/freq1_input rw - tmpfs tmpfs rw",
        f"902 43 0:26 /bc250-cyan-preflight-b {device}/hwmon/hwmon2/temp1_input rw - tmpfs tmpfs rw",
    ])

    assert module.stale_cyan_mounts(mountinfo, device) == [f"{device}/hwmon/hwmon2/freq1_input"]


class _Run:
    """Stands in for subprocess.run; tracks what is bound on the target."""

    def __init__(self, module, mount_outcome, umount_works=True):
        self.module, self.mount_outcome, self.umount_works = module, mount_outcome, umount_works
        self.bound: list[str] = []
        self.umounts = 0

    def __call__(self, argv, **_kwargs):
        if argv[1] == "--bind":
            self.bound.append("/" + Path(argv[2]).name)
            if self.mount_outcome == "timeout":
                raise self.module.subprocess.TimeoutExpired(argv, 4)
            return self.module.subprocess.CompletedProcess(argv, 0 if self.mount_outcome == "ok" else 32)
        self.umounts += 1
        if self.umount_works and self.bound:
            self.bound.pop()
        return self.module.subprocess.CompletedProcess(argv, 0 if self.umount_works else 32)


def _probe(monkeypatch, tmp_path, mount_outcome, umount_works=True):
    module = _preflight()
    run = _Run(module, mount_outcome, umount_works)
    monkeypatch.setattr(module.tempfile, "mkstemp", lambda prefix, dir: (
        __import__("os").open(tmp_path / f"{prefix}abc", __import__("os").O_CREAT | __import__("os").O_RDWR),
        str(tmp_path / f"{prefix}abc"),
    ))
    monkeypatch.setattr(module.subprocess, "run", run)
    monkeypatch.setattr(module, "_mount_roots_on", lambda target: list(run.bound))
    result = module.target_accepts_bind_mount(tmp_path / "freq1_input")
    return result, run


def test_probe_is_unmounted_after_a_good_probe(monkeypatch, tmp_path):
    result, run = _probe(monkeypatch, tmp_path, "ok")
    assert result is True and run.bound == [] and run.umounts == 1


def test_probe_is_unmounted_when_mount_times_out_after_binding(monkeypatch, tmp_path):
    result, run = _probe(monkeypatch, tmp_path, "timeout")
    assert result is False and run.bound == []


def test_probe_is_unmounted_when_mount_reports_failure_after_binding(monkeypatch, tmp_path):
    result, run = _probe(monkeypatch, tmp_path, "error")
    assert result is False and run.bound == []


def test_a_probe_that_will_not_unmount_cannot_hang_the_start(monkeypatch, tmp_path):
    result, run = _probe(monkeypatch, tmp_path, "ok", umount_works=False)
    assert result is True and run.umounts == 8
