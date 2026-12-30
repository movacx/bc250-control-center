"""Zero-copy Seqlock SHM reader and persistent Unix socket client for ``bc250d``."""

from __future__ import annotations

import json
import mmap
import os
import socket
import struct
import threading
import time
from pathlib import Path
from typing import Any

SHM_PATH = Path("/run/bc250d/telemetry.shm")
SOCKET_PATH = "/run/bc250d.sock"
TELEMETRY_MAGIC = 0x4243_5431  # "BCT1"
TELEMETRY_VERSION = 1
TELEMETRY_SHM_SIZE = 4096
I32_UNAVAILABLE = -2147483648
U32_UNAVAILABLE = 0xFFFFFFFF


class DaemonOutcomeUnknown(RuntimeError):
    """The request may have been applied; repeating it is unsafe."""

_HEADER_STRUCT = struct.Struct("<IIQQII")
_SEQ_STRUCT = struct.Struct("<Q")
_PAYLOAD_STRUCT = struct.Struct("<16i4iI16i16i4i10i15i2i4Ii4I8i")


def _opt_i32(value: int) -> int | None:
    return None if value == I32_UNAVAILABLE else value


def _opt_temp_c(millic: int) -> float | None:
    return None if millic == I32_UNAVAILABLE else round(millic / 1000.0, 1)


def _opt_tenths(tenths: int) -> float | None:
    return None if tenths == I32_UNAVAILABLE else round(tenths / 10.0, 1)


class NativeShmReader:
    """Zero-copy ``mmap`` Seqlock reader for ``/run/bc250d/telemetry.shm`` (~5 us/read)."""

    def __init__(self, path: Path = SHM_PATH) -> None:
        self._path = path
        self._fd: int | None = None
        self._mm: mmap.mmap | None = None
        self._lock = threading.Lock()

    def _ensure_mapped(self) -> mmap.mmap | None:
        if self._mm is not None:
            return self._mm
        try:
            fd = os.open(self._path, os.O_RDONLY | os.O_CLOEXEC)
        except OSError:
            return None
        try:
            mm = mmap.mmap(fd, TELEMETRY_SHM_SIZE, mmap.MAP_SHARED, mmap.PROT_READ)
        except OSError:
            os.close(fd)
            return None
        self._fd = fd
        self._mm = mm
        return mm

    def close(self) -> None:
        with self._lock:
            if self._mm is not None:
                self._mm.close()
                self._mm = None
            if self._fd is not None:
                os.close(self._fd)
                self._fd = None

    def read_snapshot(self) -> dict[str, Any] | None:
        with self._lock:
            mm = self._ensure_mapped()
            if mm is None:
                return None
            for _ in range(16):
                magic, version, seq1, updated_ms, dur_us, flags = _HEADER_STRUCT.unpack_from(mm, 0)
                if magic != TELEMETRY_MAGIC or version != TELEMETRY_VERSION:
                    return None
                if seq1 & 1:
                    continue
                raw = _PAYLOAD_STRUCT.unpack_from(mm, _HEADER_STRUCT.size)
                (seq2,) = _SEQ_STRUCT.unpack_from(mm, 8)
                if seq1 == seq2:
                    return _decode_payload(raw, flags, updated_ms, dur_us)
            return None


def _decode_payload(
    raw: tuple[int, ...],
    flags: int,
    updated_ms: int,
    dur_us: int,
) -> dict[str, Any]:
    i = 0
    gpu_core, gpu_mem, gpu_soc, gpu_fabric, gpu_volt, gpu_busy, gpu_temp = raw[i:i + 7]
    i += 7
    rmin, rmax, amin, amax, vram_u, vram_t, gtt_u, gtt_t, perf = raw[i:i + 9]
    i += 9
    cpu_freq, cpu_temp, cpu_volt, cpu_usage_x10, cpu_count = raw[i:i + 5]
    i += 5
    core_mhz = raw[i:i + 16]
    i += 16
    core_usage_x10 = raw[i:i + 16]
    i += 16
    board_t, vrm_mos_t, nvme_t, nvme_hot_t = raw[i:i + 4]
    i += 4
    vin_mv, tot_mw, c_t, c_v, c_i, c_p, g_t, g_v, g_i, g_p = raw[i:i + 10]
    i += 10
    fan_duty = raw[i:i + 5]
    fan_enable = raw[i + 5:i + 10]
    fan_rpm = raw[i + 10:i + 15]
    i += 15
    cu_active, cu_total = raw[i], raw[i + 1]
    cu_masks = raw[i + 2:i + 6]
    ace_x10, ram_t, ram_a, swap_t, swap_f = raw[i + 6:i + 11]
    i += 11
    gddr6 = raw[i:i + 8]

    return {
        "source": "bc250d-shm",
        "updated_unix_ms": updated_ms,
        "sample_duration_us": dur_us,
        "bc250": bool(flags & 1),
        "cyan_active": bool(flags & 2),
        "gpu_dbus_responsive": bool(flags & 8),
        "gpu_core_mhz": _opt_i32(gpu_core),
        "gpu_memory_clock_mhz": _opt_i32(gpu_mem),
        "gpu_soc_clock_mhz": _opt_i32(gpu_soc),
        "gpu_fabric_clock_mhz": _opt_i32(gpu_fabric),
        "gpu_voltage_mv": _opt_i32(gpu_volt),
        "gpu_busy_percent": _opt_i32(gpu_busy),
        "gpu_temperature_c": _opt_temp_c(gpu_temp),
        "gpu_range": [rmin, rmax] if rmin != I32_UNAVAILABLE and rmax != I32_UNAVAILABLE else None,
        "gpu_allowed_range": [amin, amax] if amin != I32_UNAVAILABLE and amax != I32_UNAVAILABLE else None,
        "gpu_vram_used_mib": _opt_i32(vram_u),
        "gpu_vram_total_mib": _opt_i32(vram_t),
        "gpu_gtt_used_mib": _opt_i32(gtt_u),
        "gpu_gtt_total_mib": _opt_i32(gtt_t),
        "gpu_performance_enabled": None if perf < 0 else bool(perf),
        "vrm_driver_present": bool(flags & 64),
        "vrm_source": "kernel" if flags & 64 else None,
        "vrm_available": bool(flags & 16),
        "vrm_input_voltage_v": None if vin_mv == I32_UNAVAILABLE else round(vin_mv / 1000.0, 3),
        "vrm_total_power_w": None if tot_mw == I32_UNAVAILABLE else round(tot_mw / 1000.0, 2),
        "vrm_cpu_temperature_c": _opt_temp_c(c_t),
        "vrm_cpu_voltage_v": None if c_v == I32_UNAVAILABLE else round(c_v / 1000.0, 3),
        "vrm_cpu_current_a": None if c_i == I32_UNAVAILABLE else round(c_i / 1000.0, 2),
        "vrm_cpu_power_w": None if c_p == I32_UNAVAILABLE else round(c_p / 1000.0, 2),
        "vrm_gpu_temperature_c": _opt_temp_c(g_t),
        "vrm_gpu_voltage_v": None if g_v == I32_UNAVAILABLE else round(g_v / 1000.0, 3),
        "vrm_gpu_current_a": None if g_i == I32_UNAVAILABLE else round(g_i / 1000.0, 2),
        "vrm_gpu_power_w": None if g_p == I32_UNAVAILABLE else round(g_p / 1000.0, 2),
        "cpu_frequency_mhz": _opt_i32(cpu_freq),
        "cpu_temperature_c": _opt_temp_c(cpu_temp),
        "cpu_voltage_mv": _opt_i32(cpu_volt),
        "cpu_usage_percent": _opt_tenths(cpu_usage_x10),
        "cpu_logical_count": cpu_count,
        "cpu_core_mhz": [_opt_i32(v) for v in core_mhz[:cpu_count]],
        "cpu_core_usage_percent": [_opt_tenths(v) for v in core_usage_x10[:cpu_count]],
        "board_temperature_c": _opt_temp_c(board_t),
        "vrm_mos_temperature_c": _opt_temp_c(vrm_mos_t),
        "nvme_temperature_c": _opt_temp_c(nvme_t),
        "nvme_hotspot_temperature_c": _opt_temp_c(nvme_hot_t),
        "fan_pwm_duty": [_opt_i32(v) for v in fan_duty],
        "fan_pwm_enable": [_opt_i32(v) for v in fan_enable],
        "fan_rpm": [_opt_i32(v) for v in fan_rpm],
        "cu_active_cus": _opt_i32(cu_active),
        "cu_total_cus": _opt_i32(cu_total),
        "cu_masks": None if any(m == U32_UNAVAILABLE for m in cu_masks) else list(cu_masks),
        "ace_busy_percent": _opt_tenths(ace_x10),
        "memory_ram_total_bytes": ram_t * 1024 * 1024,
        "memory_ram_available_bytes": ram_a * 1024 * 1024,
        "memory_swap_total_bytes": swap_t * 1024 * 1024,
        "memory_swap_free_bytes": swap_f * 1024 * 1024,
        "gddr6_chips_c": [_opt_temp_c(v) for v in gddr6],
    }


class NativeDaemonClient:
    """Persistent thread-safe Unix domain socket client for ``/run/bc250d.sock``."""

    def __init__(self, socket_path: str = SOCKET_PATH, timeout: float = 5.0) -> None:
        self._path = socket_path
        self._timeout = timeout
        self._sock: socket.socket | None = None
        self._rfile = None
        self._last_used: float = 0.0
        self._lock = threading.Lock()

    def close(self) -> None:
        with self._lock:
            self._reset_unlocked()

    def _reset_unlocked(self) -> None:
        if self._rfile is not None:
            try:
                self._rfile.close()
            except OSError:
                pass
            self._rfile = None
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
            self._sock = None
        self._last_used = 0.0

    def _probe_alive_unlocked(self) -> bool:
        """Verify an idle persistent socket is still open before sending a mutating request."""
        if self._sock is None or self._rfile is None:
            return False
        prev_timeout = self._sock.gettimeout()
        try:
            self._sock.settimeout(min(2.0, self._timeout))
            self._sock.sendall(b'{"op":"ping"}\n')
            line = self._rfile.readline()
            if not line:
                return False
            data = json.loads(line)
            if isinstance(data, dict) and data.get("ok") is True:
                self._last_used = time.monotonic()
                return True
            return False
        except (OSError, ValueError):
            return False
        finally:
            if self._sock is not None:
                try:
                    self._sock.settimeout(prev_timeout)
                except OSError:
                    pass

    def request(self, op: str, **kwargs: Any) -> dict[str, Any] | None:
        """Send one finite request over persistent socket; returns None if daemon unavailable."""
        payload = json.dumps({"op": op, **{k: str(v) for k, v in kwargs.items()}}, separators=(",", ":")) + "\n"
        encoded = payload.encode("utf-8")
        read_only = op in {"ping", "qam-sensors", "cpu-telemetry", "cu-status", "gddr6-sensors", "gpu-resets"}
        with self._lock:
            if not read_only and self._sock is not None and (time.monotonic() - self._last_used > 2.0):
                if not self._probe_alive_unlocked():
                    self._reset_unlocked()
            for attempt in range(2):
                reused = self._sock is not None
                if self._sock is None:
                    try:
                        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                        sock.settimeout(self._timeout)
                        sock.connect(self._path)
                        self._sock = sock
                        self._rfile = sock.makefile("r", encoding="utf-8")
                    except OSError:
                        self._reset_unlocked()
                        return None
                try:
                    self._sock.sendall(encoded)
                except (BrokenPipeError, ConnectionResetError):
                    self._reset_unlocked()
                    if reused and attempt == 0:
                        continue
                    if not read_only:
                        raise DaemonOutcomeUnknown(f"Connection lost during {op}; check its state before retrying.") from None
                    if attempt == 1:
                        return None
                    continue
                except OSError:
                    self._reset_unlocked()
                    if not read_only:
                        raise DaemonOutcomeUnknown(f"Connection lost during {op}; check its state before retrying.") from None
                    if attempt == 1:
                        return None
                    continue
                try:
                    line = self._rfile.readline()
                    if not line:
                        self._reset_unlocked()
                        if not read_only:
                            raise DaemonOutcomeUnknown(f"No response to {op}; check its state before retrying.")
                        continue
                    self._last_used = time.monotonic()
                    data = json.loads(line)
                    if isinstance(data, dict):
                        return data
                    if not read_only:
                        raise DaemonOutcomeUnknown(f"Invalid response to {op}; check its state before retrying.")
                    return None
                except (OSError, ValueError):
                    self._reset_unlocked()
                    if not read_only:
                        raise DaemonOutcomeUnknown(f"Connection lost during {op}; check its state before retrying.") from None
                    if attempt == 1:
                        return None
        return None


_SINGLETON_LOCK = threading.Lock()
_SHM_READERS: dict[str, NativeShmReader] = {}
_DAEMON_CLIENTS: dict[tuple[str, float], NativeDaemonClient] = {}


def get_shm_reader(path: str = SHM_PATH) -> NativeShmReader:
    """Return a shared thread-safe NativeShmReader instance for ``path``."""
    with _SINGLETON_LOCK:
        reader = _SHM_READERS.get(path)
        if reader is None:
            reader = NativeShmReader(path=path)
            _SHM_READERS[path] = reader
        return reader


def get_daemon_client(socket_path: str = SOCKET_PATH, timeout: float = 5.0) -> NativeDaemonClient:
    """Return a shared thread-safe persistent NativeDaemonClient for ``socket_path``."""
    with _SINGLETON_LOCK:
        key = (socket_path, timeout)
        client = _DAEMON_CLIENTS.get(key)
        if client is None:
            client = NativeDaemonClient(socket_path=socket_path, timeout=timeout)
            _DAEMON_CLIENTS[key] = client
        return client
