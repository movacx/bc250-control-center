"""Decky backend for BC250 Quick Access.

Decky runs this plugin as root by declaration.  The plugin never receives a
shell command from its frontend; every write is delegated to the root-owned
BC250 helper using a named, finite operation.
"""
from __future__ import annotations

import ast
import asyncio
import configparser
import functools
import importlib.util
import inspect
import json
import math
import mmap
import os
import pathlib
import pwd
import re
import socket
import stat
import struct
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import asdict

import decky

# Decky loads plugin modules by filename and does not guarantee that the
# plugin directory is on ``sys.path``. Keep the bundled immutable policy
# runtime importable on every loader version without reaching into the
# user-writable Desktop application tree.
PLUGIN_ROOT = pathlib.Path(__file__).resolve().parent
if str(PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(PLUGIN_ROOT))

from bc250cc.domain.gpu.profiles import profiles_payload  # noqa: E402

HELPER = pathlib.Path("/usr/libexec/bc250-control-center/bc250-quick-access-helper")
CONTRACT_PATH = pathlib.Path(
    "/usr/libexec/bc250-control-center/lib/bc250_contract.py"
)
# Protocol 13 adds the Oberon 2000 MHz Benchmark profile and the conservative
# 1000 MHz clock-only idle fallback used when Fedora omits gpu_busy_percent.
# Protocol 14 adds the read-only "gddr6-sensors" action.
# Protocol 15 adds "gpu-high-points" (Cyan TOML safe-points above 2000 MHz).
# Protocol 16 adds "vram-apply" (write the UMA_SIZE VRAM preset to CMOS; the
# new size activates after the next reboot, exactly like the desktop control).
# Protocol 17 adds "gpu-service" (enable+start or disable+stop the installed
# GPU governor service; never a caller-supplied unit) and the gpu_service_*
# status fields the panel's service buttons read.
# Protocol 18 adds the voltage laboratory ("gpu-voltage-level",
# "gpu-voltage-custom") and the gpu_voltage_* status fields.
#
# Kept as integer literals: the desktop AST-reads HELPER_PROTOCOL out of this
# installed file, without importing it, to notice when the plugin and the root
# helper came from different builds. REQUIRED_CONTRACT_REVISION says which
# shape of the shared contract this file was written against.
# Protocol 19 adds fan_profiles/system_fan_* to the status and "fan-resume",
# which per-game profiles use to hand the fans back after a game.
# Protocol 21 adds "ttm-status"/"ttm-apply" (the GPU memory limit, kept by the
# desktop's own system-setup helper) and vram active_mb/reboot_pending.
HELPER_PROTOCOL = 21
REQUIRED_CONTRACT_REVISION = 1
GPU_PROFILES = (
    "balanced", "gaming", "benchmark",
    "oberon-1500", "oberon-1850", "oberon-2000",
)
CU_MODES = tuple(str(value) for value in range(24, 41, 2))
FAN_PRESETS = ("quiet", "balanced", "boost", "automatic")
FAN_CHANNELS = (1, 2, 3, 4, 5)
FAN_MIN_PERCENT = 20
FAN_MAX_PERCENT = 100
# 3100 MHz, the same floor as canon, the desktop and the root helper — not the
# 3500 this used to declare. With that floor, 3100-3450 MHz was unreachable in
# Game Mode, and a profile the user had saved at 3200 on the desktop was
# rounded *up* to 3500 before being re-applied: an overclock nobody asked for.
CPU_FREQUENCIES = tuple(range(3100, 4201, 50))
CPU_VIDS = tuple(range(950, 1326, 5))
CPU_SCALES = tuple(range(-50, 1))
#: The thermal cap of a desktop CPU card; 90 is also what every run used
#: before the cap travelled with the exported profile.
CPU_TEMPERATURES = tuple(range(70, 91))
CPU_DEFAULT_TEMPERATURE = 90
# The shared contract's ladder. Cross-checked against it in
# _contract_disagreement() before it is ever shown, so a stale plugin cannot
# offer a size the root helper would reject. 2048 stays listed so the tuple
# matches the one every release since 1.21.0 installed; it is never offered
# (the panel shows the helper's choices) and never accepted.
VRAM_SIZE_PRESETS_MB = (256, 512, 1024, 2048, 3072, 4096, 5120, 6144, 7168, 8192, 12288)
VRAM_SIZE_BLOCKED_MB = (2048,)
# GPU memory limit (TTM) choices: the helper validates them again, and the
# desktop's system-setup helper a third time before anything is written.
TTM_CHOICES = ("8", "10", "12", "14", "default")
MAX_RECENT_ACTIONS = 10
#: Compatibility read for older installs using only onlinermm/BC250-Telemetry.
#: The staged SDK reader first uses bc250d's shared bc250_vrm kernel sample;
#: this file is used only when that kernel source is absent. This plugin never
#: starts, stops or configures the external daemon.
VRM_TELEMETRY_PATH = pathlib.Path("/run/apu_telemetry.json")
VRM_TELEMETRY_MAX_AGE_SECONDS = 5.0
VRM_RAIL_MEASUREMENTS = (
    ("temperature_c", "temp"), ("voltage_v", "vout"), ("current_a", "iout"), ("power_w", "pout"),
)


def _vrm_number(value: object) -> float | None:
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return None if not math.isfinite(number) or number < 0 else number


def _read_vrm_telemetry(path: pathlib.Path = VRM_TELEMETRY_PATH) -> dict[str, object]:
    empty: dict[str, object] = {"vrm_available": False, "vrm_input_voltage_v": None, "vrm_total_power_w": None}
    for rail in ("cpu", "gpu"):
        for field, _source in VRM_RAIL_MEASUREMENTS:
            empty[f"vrm_{rail}_{field}"] = None
    try:
        mtime = path.stat().st_mtime
        if time.time() - mtime > VRM_TELEMETRY_MAX_AGE_SECONDS:
            return empty
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return empty
    hardware = payload.get("hardware") if isinstance(payload, dict) else None
    sources = payload.get("sources") if isinstance(payload, dict) else None
    if isinstance(sources, dict) and sources.get("vrm") == "hwmon":
        # Older telemetry versions can substitute zero for a failed current.
        # Only the coordinated SDK reader can validate that kernel source.
        return empty
    if not isinstance(hardware, dict):
        return empty
    result = dict(empty)
    input_voltages: list[float] = []
    for rail in ("cpu", "gpu"):
        data = hardware.get(rail)
        if not isinstance(data, dict) or not data.get("valid"):
            continue
        for field, source in VRM_RAIL_MEASUREMENTS:
            result[f"vrm_{rail}_{field}"] = _vrm_number(data.get(source))
        inbound = _vrm_number(data.get("vin"))
        if inbound is not None:
            input_voltages.append(inbound)
    result["vrm_input_voltage_v"] = max(input_voltages) if input_voltages else None
    if hardware.get("total_power_valid"):
        result["vrm_total_power_w"] = _vrm_number(hardware.get("total_power"))
    result["vrm_available"] = any(
        result[f"vrm_{rail}_temperature_c"] is not None for rail in ("cpu", "gpu")
    )
    return result


@functools.lru_cache(maxsize=1)
def _shared_vrm_reader():
    """Load the protected standalone SDK reader staged with this plugin."""
    source = PLUGIN_ROOT / "vrm_telemetry_reader.py"
    if not source.is_file() or source.is_symlink():
        return None
    try:
        spec = importlib.util.spec_from_file_location("bc250_decky_vrm_reader", source)
        if spec is None or spec.loader is None:
            return None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.leer_telemetria_vrm
    except (OSError, ImportError, AttributeError):
        return None


def _validated_vrm_telemetry() -> dict[str, object]:
    reader = _shared_vrm_reader()
    return reader() if reader is not None else _read_vrm_telemetry()


def _apply_custom_profile_names(
    profiles: list[dict[str, object]],
    custom: object,
    allowed_min: int,
    allowed_max: int,
) -> list[dict[str, object]]:
    """Overlay the Desktop's renamed/re-ranged profile cards onto the ladder.

    ``custom`` is the helper's own already-validated ``gpu_custom_profiles``
    (see ``_load_gpu_profile_overrides`` there).  Never clamp an override for
    display: the root helper applies the stored range, so showing a different
    one would promise an action that cannot succeed.
    """
    if not isinstance(custom, list) or not custom:
        return profiles
    overrides: dict[str, dict[str, object]] = {}
    for entry in custom:
        if not isinstance(entry, dict):
            continue
        key = entry.get("key")
        name, minimum, maximum = entry.get("name"), entry.get("min"), entry.get("max")
        if (
            not isinstance(key, str)
            or not isinstance(name, str)
            or isinstance(minimum, bool) or not isinstance(minimum, int)
            or isinstance(maximum, bool) or not isinstance(maximum, int)
        ):
            continue
        overrides[key] = {"name": name, "min": minimum, "max": maximum}
    if not overrides:
        return profiles
    updated: list[dict[str, object]] = []
    for profile in profiles:
        override = overrides.get(profile.get("key"))
        if override is None:
            updated.append(profile)
            continue
        minimum, maximum = int(override["min"]), int(override["max"])
        updated_profile = {
            "key": profile["key"], "name": override["name"],
            "min": minimum, "max": maximum,
        }
        if minimum < allowed_min or maximum > allowed_max:
            updated_profile["unavailable_reason"] = "QUICK_ACCESS_GPU_ALLOWED"
        updated.append(updated_profile)
    return updated


#: Per-core CPU usage needs two samples spaced in time. The privileged helper
#: is a fresh process on every call and cannot hold that state, but this
#: plugin's own Plugin object is long-lived across polls, so it keeps the
#: previous /proc/stat snapshot itself and reports usage as a delta since the
#: last status() call — the same 5 s cadence the panel already polls at.
CPU_STAT_PATH = pathlib.Path("/proc/stat")
CPUFREQ_ROOT = pathlib.Path("/sys/devices/system/cpu")


def _read_cpu_times(path: pathlib.Path = CPU_STAT_PATH) -> dict[int, tuple[int, int]]:
    times: dict[int, tuple[int, int]] = {}
    try:
        lines = path.read_text(encoding="ascii", errors="strict").splitlines()
    except OSError:
        return times
    for line in lines:
        if not line.startswith("cpu") or len(line) <= 3 or line[3] == " ":
            continue
        parts = line.split()
        try:
            index = int(parts[0][3:])
            fields = [int(value) for value in parts[1:11]]
        except (ValueError, IndexError):
            continue
        if len(fields) < 4:
            continue
        idle = fields[3] + (fields[4] if len(fields) > 4 else 0)
        times[index] = (idle, sum(fields))
    return times


CPUINFO_PATH = pathlib.Path("/proc/cpuinfo")


def _read_core_frequencies_from_cpuinfo(path: pathlib.Path = CPUINFO_PATH) -> dict[int, int]:
    """Fallback used when the board has no cpufreq scaling directory at all.

    A stock BC-250 runs without a cpufreq governor, so
    /sys/devices/system/cpu/cpuN/cpufreq never exists — this is the same
    /proc/cpuinfo "cpu MHz" fallback psutil.cpu_freq() uses on Linux when the
    sysfs path is absent, kept dependency-free since Decky's embedded Python
    is not guaranteed to ship psutil.
    """
    frequencies: dict[int, int] = {}
    try:
        text = path.read_text(encoding="ascii", errors="ignore")
    except OSError:
        return frequencies
    index: int | None = None
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip().lower()
        value = value.strip()
        if key == "processor":
            try:
                index = int(value)
            except ValueError:
                index = None
        elif key == "cpu mhz" and index is not None:
            try:
                frequencies[index] = round(float(value))
            except ValueError:
                continue
    return frequencies


def _read_core_frequencies_mhz(root: pathlib.Path = CPUFREQ_ROOT) -> dict[int, int]:
    frequencies: dict[int, int] = {}
    try:
        cpu_dirs = sorted(root.glob("cpu[0-9]*"))
    except OSError:
        cpu_dirs = []
    for cpu_dir in cpu_dirs:
        try:
            index = int(cpu_dir.name[3:])
            raw = (cpu_dir / "cpufreq" / "scaling_cur_freq").read_text(encoding="ascii").strip()
            frequencies[index] = round(int(raw) / 1000)
        except (OSError, ValueError):
            continue
    if not frequencies:
        frequencies = _read_core_frequencies_from_cpuinfo()
    return frequencies


#: The BC-250's Zen 2 die has eight cores; the factory enables six. A core's
#: id stays its die position, so an id the system does not list is a locked
#: core (bc250-core-unlock turns those two on).
BC250_PHYSICAL_CORES = 8


def _read_core_ids(root: pathlib.Path = CPUFREQ_ROOT) -> dict[int, int]:
    """Logical CPU -> physical core id; two SMT threads share one id."""
    core_ids: dict[int, int] = {}
    try:
        cpu_dirs = sorted(root.glob("cpu[0-9]*"))
    except OSError:
        return core_ids
    for cpu_dir in cpu_dirs:
        try:
            index = int(cpu_dir.name[3:])
            core_ids[index] = int((cpu_dir / "topology" / "core_id").read_text(encoding="ascii").strip())
        except (OSError, ValueError):
            continue
    return core_ids


CPU_PROFILE_KEYS = ("board_average", "mid_point", "safe_maximum")


#: The desktop's DEFAULT_CPU_PROFILES (apps/desktop/pages/cpu_control_view.py).
#: Shown until the player exports their own from the desktop; an exported card
#: replaces the default with the same key.  ``default`` lets the panel show the
#: name in its own language.
DEFAULT_CPU_PROFILES = (
    {"key": "board_average", "name": "Average board", "frequency": 3550, "vid": 1050, "temperature": 90, "default": True},
    {"key": "mid_point", "name": "Mid point", "frequency": 3850, "vid": 1150, "temperature": 90, "default": True},
    {"key": "safe_maximum", "name": "Safe maximum", "frequency": 4000, "vid": 1275, "temperature": 90, "default": True},
)


def _validated_cpu_profiles(custom: object) -> list[dict[str, object]]:
    """Defensively re-check the helper's own already-validated CPU presets.

    Membership in CPU_FREQUENCIES/CPU_VIDS enforces the exact same ladder
    apply_cpu_tuning() requires, so a preset built from this list can never
    be rejected by that check — but it also means a stale export naming a
    value outside the current ladder is silently dropped here rather than
    shown as a button that would fail when pressed.
    """
    if not isinstance(custom, list):
        custom = []
    profiles: list[dict[str, object]] = []
    for entry in custom:
        if not isinstance(entry, dict):
            continue
        key, name = entry.get("key"), entry.get("name")
        frequency, vid = entry.get("frequency"), entry.get("vid")
        temperature = entry.get("temperature", CPU_DEFAULT_TEMPERATURE)
        if (
            key not in CPU_PROFILE_KEYS
            or not isinstance(name, str) or not name
            or isinstance(frequency, bool) or frequency not in CPU_FREQUENCIES
            or isinstance(vid, bool) or vid not in CPU_VIDS
            or isinstance(temperature, bool) or not isinstance(temperature, int) or temperature not in CPU_TEMPERATURES
        ):
            continue
        profiles.append({
            "key": key, "name": name, "frequency": frequency, "vid": vid, "temperature": temperature,
        })
    exported = {profile["key"]: profile for profile in profiles}
    return [dict(exported.get(default["key"], default)) for default in DEFAULT_CPU_PROFILES]



# ---------------------------------------------------------------- per game
#: The player's per-game choices: which GPU profile and which fan preset a
#: game runs with. Only names that already exist on the panel are stored —
#: never a frequency, a duty or a voltage — so the root helper validates each
#: one again exactly as if the player had pressed the button. The CPU is not
#: part of it on purpose: its overclock is only trusted after a stress test
#: of up to fifteen minutes, which cannot run every time a game starts.
#: Failed operations, read by the desktop's Settings › Diagnostics.
DIAGNOSTICS_FILENAME = "diagnostics.jsonl"
MAX_DIAGNOSTICS = 200
MAX_DIAGNOSTIC_DETAIL = 1500
GAME_PROFILES_FILENAME = "game-profiles.json"
GAME_PROFILES_SCHEMA = 1
MAX_GAME_PROFILES = 200
MAX_GAME_NAME = 80
GAME_FAN_PRESETS = FAN_PRESETS
MAX_APP_ID = 2 ** 64 - 1


def _read_desktop_fan_config(home: pathlib.Path, filename: str) -> str:
    """Read one bounded preference file owned by the Steam desktop user."""
    path = home / ".config/bc250-control-center" / filename
    owner = home.stat().st_uid
    if owner == 0 or pathlib.Path(pwd.getpwuid(owner).pw_dir).resolve() != home.resolve():
        return ""
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    with os.fdopen(fd, "r", encoding="utf-8") as stream:
        metadata = os.fstat(stream.fileno())
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_uid != owner or metadata.st_size > 262144:
            return ""
        contents = stream.read(262145)
        return contents if len(contents) <= 262144 else ""


def _desktop_fan_board(home: pathlib.Path) -> dict:
    try:
        config = json.loads(_read_desktop_fan_config(home, "config.json"))
    except (OSError, KeyError, ValueError):
        return {}
    if not isinstance(config, dict):
        return {}
    labels = config.get("fan_channel_labels")
    mode = config.get("fan_active_mode")
    return {
        "fan_desktop_mode": mode.strip()[:48] if isinstance(mode, str) else "",
        "fan_channel_labels": {
            key: labels[key].strip()[:40]
            for key in map(str, FAN_CHANNELS)
            if isinstance(labels, dict) and isinstance(labels.get(key), str)
        },
    }


# QSettings stores slash-separated keys as backslashes inside [fans].
def _desktop_fan_profiles(home: pathlib.Path) -> dict[str, dict[str, object]]:
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        parser.read_string(_read_desktop_fan_config(home, "ui.conf"))
    except (OSError, KeyError, ValueError, configparser.Error):
        return {}
    if not parser.has_section("fans"):
        return {}
    profiles = {}
    slots = (("quiet", "quiet"), ("balanced", "balanced"), ("maximum", "boost"))
    for index, (desktop, decky_key) in enumerate(slots):
        prefix = f"profile_{index}\\"
        if parser.get("fans", prefix + "key", fallback="") != desktop:
            continue
        name = parser.get("fans", prefix + "name", fallback="").strip()[:40]
        # QSettings may quote strings containing punctuation.
        if len(name) > 1 and name[0] == name[-1] == '"':
            name = name[1:-1]
        try:
            percent = parser.getint("fans", prefix + "percent")
        except (ValueError, configparser.Error):
            continue
        if name and 0 <= percent <= 100:
            profiles[decky_key] = {
                "key": decky_key, "name": name, "percent": max(FAN_MIN_PERCENT, percent),
                "desktop_percent": percent, "shared": True,
            }
    return profiles


def _inventory_sample(snapshot: dict) -> dict:
    """Translate the current Decky sample into the shared sensor inventory model."""
    def used(total: str, available: str) -> int | None:
        capacity, free = snapshot.get(total), snapshot.get(available)
        return max(0, capacity - free) if type(capacity) is int and type(free) is int else None

    def share(amount: int | None, total: str) -> float | None:
        capacity = snapshot.get(total)
        return 100.0 * amount / capacity if amount is not None and type(capacity) is int and capacity > 0 else None

    def mib(key: str) -> int | None:
        value = snapshot.get(key)
        return value * 1048576 if type(value) is int else None

    ram = used("memory_ram_total_bytes", "memory_ram_available_bytes")
    swap = used("memory_swap_total_bytes", "memory_swap_free_bytes")
    storage = snapshot.get("storage_used_bytes")
    return {
        "cpu": {"usage_percent": snapshot.get("cpu_usage_percent")},
        "gpu": {
            "usage_percent": snapshot.get("gpu_busy_percent"),
            "compute_busy_percent": snapshot.get("ace_busy_percent"),
            "memory_frequency_mhz": snapshot.get("gpu_memory_clock_mhz"),
            "soc_frequency_mhz": snapshot.get("gpu_soc_clock_mhz"),
            "fabric_frequency_mhz": snapshot.get("gpu_fabric_clock_mhz"),
            "vram_used": mib("gpu_vram_used_mib"), "vram_total": mib("gpu_vram_total_mib"),
            "gtt_used": mib("gpu_gtt_used_mib"), "gtt_total": mib("gpu_gtt_total_mib"),
        },
        "sensors": {**snapshot, "vrm_source": "pmbus" if snapshot.get("vrm_available") else None},
        "memory": {
            "used": ram, "available": snapshot.get("memory_ram_available_bytes"),
            "usage_percent": share(ram, "memory_ram_total_bytes"),
            "swap_used": swap, "swap_percent": share(swap, "memory_swap_total_bytes"),
        },
        "disk": {"usage_percent": share(storage, "storage_total_bytes")},
    }


def _app_id(value: object) -> str | None:
    """A Steam app id (or a non-Steam shortcut's) as a canonical string."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        number = value
    elif isinstance(value, str) and value.isdigit() and len(value) <= 20:
        number = int(value)
    else:
        return None
    return str(number) if 0 < number <= MAX_APP_ID else None


def _game_name(value: object) -> str:
    text = " ".join(str(value or "").split())
    return text[:MAX_GAME_NAME]


def _game_entry(value: object) -> dict[str, object] | None:
    if not isinstance(value, dict):
        return None
    gpu = value.get("gpu")
    fan = value.get("fan")
    gpu = gpu if gpu in GPU_PROFILES else None
    fan = fan if fan in GAME_FAN_PRESETS else None
    if gpu is None and fan is None:
        return None
    return {"name": _game_name(value.get("name")), "gpu": gpu, "fan": fan}


def _game_snapshot(value: object) -> dict[str, object]:
    source = value if isinstance(value, dict) else {}
    gpu = source.get("gpu")
    safe_point = source.get("gpu_safe_point")
    fan = source.get("fan")
    return {
        "gpu": gpu if gpu in GPU_PROFILES else None,
        "gpu_safe_point": safe_point if type(safe_point) is int and 100 <= safe_point <= 3000 else None,
        "fan": fan if fan in GAME_FAN_PRESETS else None,
        "fan_service": source.get("fan_service") is True,
        **({"fan_percent": source["fan_percent"]}
           if type(source.get("fan_percent")) is int and FAN_MIN_PERCENT <= source["fan_percent"] <= FAN_MAX_PERCENT else {}),
    }


def _empty_game_store() -> dict[str, object]:
    return {"schema": GAME_PROFILES_SCHEMA, "enabled": True, "games": {}, "session": None}


def _load_game_store(path: pathlib.Path) -> dict[str, object]:
    """Everything on disk re-checked; a damaged file becomes an empty store."""
    store = _empty_game_store()
    try:
        if path.stat().st_size > 256 * 1024:
            return store
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        return store
    if not isinstance(document, dict) or document.get("schema") != GAME_PROFILES_SCHEMA:
        return store
    store["enabled"] = document.get("enabled") is not False
    games = document.get("games")
    if isinstance(games, dict):
        for raw_id, raw_entry in list(games.items())[:MAX_GAME_PROFILES]:
            app_id = _app_id(raw_id)
            entry = _game_entry(raw_entry)
            if app_id and entry:
                store["games"][app_id] = entry
    session = document.get("session")
    if isinstance(session, dict) and _app_id(session.get("app_id")):
        applied = session.get("applied") if isinstance(session.get("applied"), dict) else {}
        store["session"] = {
            "app_id": _app_id(session.get("app_id")),
            "name": _game_name(session.get("name")),
            "snapshot": _game_snapshot(session.get("snapshot")),
            "applied": {
                "gpu": applied.get("gpu") if applied.get("gpu") in GPU_PROFILES else None,
                "fan": applied.get("fan") if applied.get("fan") in GAME_FAN_PRESETS else None,
            },
        }
    return store


def _save_game_store(path: pathlib.Path, store: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temporary.write_text(json.dumps(store, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.chmod(temporary, 0o644)
    os.replace(temporary, path)


def _current_gpu_choice(status: dict) -> tuple[str | None, int | None]:
    """The panel profile (or TOML safe point) the live GPU range matches."""
    live = status.get("gpu_range")
    if not isinstance(live, (list, tuple)) or len(live) != 2:
        return None, None
    for profile in status.get("gpu_profiles") or []:
        if isinstance(profile, dict) and [profile.get("min"), profile.get("max")] == list(live):
            key = profile.get("key")
            if key in GPU_PROFILES:
                return str(key), None
    ceilings = {
        point.get("frequency") for point in status.get("gpu_safe_point_ceilings") or []
        if isinstance(point, dict)
    }
    if live[0] == 1000 and live[1] in ceilings and type(live[1]) is int:
        return None, int(live[1])
    return None, None


# ---------------------------------------------------------------- ACE usage
#: How often /proc is searched for processes that opened the GPU since, and
#: how often everything is searched again. Between searches only the few
#: DRM fdinfo files already found are read: a Proton game holds tens of
#: thousands of descriptors, and walking them all every poll is the cost the
#: desktop's Performance page learned to avoid.
ACE_REDISCOVER_SECONDS = 15.0
ACE_YOUNG_PROCESS_SECONDS = 120.0
ACE_FULL_RESCAN_SECONDS = 300.0


def _engine_counters(text: str) -> tuple[str | None, int, int] | None:
    """(client id, compute-engine ns, every-engine ns) from one amdgpu fdinfo."""
    client: str | None = None
    amdgpu = False
    compute = 0
    total = 0
    for line in text.splitlines():
        if line.startswith("drm-driver:"):
            amdgpu = line.partition(":")[2].strip() == "amdgpu"
        elif line.startswith("drm-client-id:"):
            client = line.partition(":")[2].strip() or None
        elif line.startswith("drm-engine-") and not line.startswith("drm-engine-capacity-"):
            name, _, rest = line.partition(":")
            fields = rest.split()
            if len(fields) >= 2 and fields[1] == "ns" and fields[0].isdigit():
                total += int(fields[0])
                if name == "drm-engine-compute":
                    compute = int(fields[0])
    return (client, compute, total) if amdgpu else None


class AceSampler:
    """How busy the compute (ACE) queues were between two polls, and for whom.

    ``drm-engine-compute`` in amdgpu's per-client fdinfo only advances while
    work runs on the compute rings: a game's client moving it is the proof it
    really uses async compute, not merely that the driver exposes it.
    """

    def __init__(self, proc: str = "/proc", clock=time.monotonic) -> None:
        self._proc = proc
        self._clock = clock
        self._paths: list[str] = []
        self._by_pid: dict[str, tuple[float | None, list[str]]] = {}
        self._discovered_at: float | None = None
        self._full_scan_at: float | None = None
        self._previous: tuple[float, dict[str, int], dict[str, int]] | None = None
        self._owners: dict[str, str] = {}
        self._lock = threading.Lock()

    def _read(self, path: str) -> str | None:
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                return handle.read()
        except OSError:
            return None

    def _uptime(self) -> float | None:
        text = self._read(f"{self._proc}/uptime")
        try:
            return float(text.split()[0]) if text else None
        except (IndexError, ValueError):
            return None

    def _started(self, pid: str) -> float | None:
        text = self._read(f"{self._proc}/{pid}/stat")
        fields = text.rpartition(")")[2].split() if text else []
        try:
            return int(fields[19]) / os.sysconf("SC_CLK_TCK")
        except (IndexError, ValueError, OSError):
            return None

    def _scan_pid(self, pid: str) -> list[str]:
        paths: list[str] = []
        fd_dir = f"{self._proc}/{pid}/fd"
        try:
            descriptors = os.listdir(fd_dir)
        except OSError:
            return paths
        for descriptor in descriptors:
            try:
                target = os.readlink(f"{fd_dir}/{descriptor}")
            except OSError:
                continue
            if target.startswith("/dev/dri/"):
                paths.append(f"{self._proc}/{pid}/fdinfo/{descriptor}")
        return paths

    def _discover(self, now: float) -> list[str]:
        try:
            pids = [name for name in os.listdir(self._proc) if name.isdigit()]
        except OSError:
            return []
        if self._full_scan_at is None or now - self._full_scan_at >= ACE_FULL_RESCAN_SECONDS:
            self._full_scan_at = now
            self._by_pid = {}
        uptime = self._uptime()
        by_pid: dict[str, tuple[float | None, list[str]]] = {}
        for pid in pids:
            known = self._by_pid.get(pid)
            if known is None:
                by_pid[pid] = (self._started(pid), self._scan_pid(pid))
                continue
            started, paths = known
            young = started is not None and uptime is not None and uptime - started < ACE_YOUNG_PROCESS_SECONDS
            by_pid[pid] = (started, self._scan_pid(pid)) if not paths and young else known
        self._by_pid = by_pid
        return [path for _started, paths in by_pid.values() for path in paths]

    def sample(self) -> dict[str, object]:
        with self._lock:
            return self._sample_locked()

    def _sample_locked(self) -> dict[str, object]:
        now = self._clock()
        if self._discovered_at is None or now - self._discovered_at >= ACE_REDISCOVER_SECONDS:
            self._paths = self._discover(now)
            self._discovered_at = now
        counters: dict[str, int] = {}
        totals: dict[str, int] = {}
        owners: dict[str, str] = {}
        alive: list[str] = []
        amdgpu_seen = False
        for path in self._paths:
            text = self._read(path)
            if text is None:
                continue
            alive.append(path)
            parsed = _engine_counters(text)
            if parsed is None:
                continue
            amdgpu_seen = True
            client, compute, total = parsed
            key = client or path
            totals[key] = max(totals.get(key, 0), total)
            if compute >= counters.get(key, 0):
                counters[key] = compute
                owners[key] = path[len(self._proc) + 1:].partition("/")[0]
        self._paths = alive
        result: dict[str, object] = {
            "ace_available": amdgpu_seen,
            "ace_busy_percent": None,
            # GPU load summed from every client's engine time, the way the
            # desktop does it: this kernel does not export gpu_busy_percent.
            "gpu_busy_fdinfo_percent": None,
            "ace_process": "",
        }
        previous = self._previous
        self._previous = (now, counters, totals)
        if previous is None:
            self._owners = owners
            return result
        elapsed_ns = (now - previous[0]) * 1_000_000_000
        moved = {
            client: counters[client] - before
            for client, before in previous[1].items()
            if client in counters and counters[client] > before
        }
        if elapsed_ns > 0:
            busy = sum(moved.values()) / elapsed_ns * 100
            result["ace_busy_percent"] = int(max(0, min(100, round(busy))))
            if amdgpu_seen:
                # Only clients present in both samples: one that appears or
                # goes away between two reads is neither a spike nor a drop.
                gpu = sum(max(0, totals[client] - before) for client, before in previous[2].items() if client in totals)
                result["gpu_busy_fdinfo_percent"] = int(max(0, min(100, round(gpu / elapsed_ns * 100))))
        if moved:
            busiest = max(moved, key=moved.__getitem__)
            pid = owners.get(busiest) or self._owners.get(busiest, "")
            comm = self._read(f"{self._proc}/{pid}/comm") if pid.isdigit() else None
            result["ace_process"] = (comm or "").strip()
        self._owners = owners
        return result


# GPU hangs from the kernel log. The patterns mirror
# ``bc250cc.domain.gpu.reset_log`` (this plugin cannot import the application's
# package); ``tests/quick_access`` checks both give the same answer.
GPU_RESET_REFRESH_SECONDS = 30.0
_RESET_TIMEOUT = re.compile(r"\bring (\S+) timeout\b")
_RESET_RING_FAILED = re.compile(r"\bring (\S+) reset failed\b", re.IGNORECASE)
_RESET_FULL = re.compile(r"\bGPU reset begin\b|\bGPU reset\(\d+\) begin\b")
_RESET_PROCESS = re.compile(r"\bprocess (\S+) pid (\d+)", re.IGNORECASE)
_RESET_VRAM_LOST = re.compile(r"\bVRAM is lost\b", re.IGNORECASE)
_RESET_STAMP = re.compile(r"^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}:\d{2})")


def summarize_gpu_resets(lines) -> dict:
    """Count the amdgpu hangs in a kernel log; same keys as ``GpuResetSummary.to_dict()``."""
    full = timeouts = failed = 0
    vram_lost = False
    last_at = last_process = last_ring = ""
    for raw in lines:
        line = str(raw)
        if "amdgpu" not in line:
            continue
        stamp = _RESET_STAMP.match(line)
        when = f"{stamp.group(1)} {stamp.group(2)}" if stamp else ""
        matched = False
        match = _RESET_TIMEOUT.search(line)
        if match:
            timeouts += 1
            last_ring = match.group(1)
            matched = True
        match = _RESET_RING_FAILED.search(line)
        if match:
            failed += 1
            last_ring = match.group(1)
            matched = True
        if _RESET_FULL.search(line):
            full += 1
            matched = True
        if _RESET_VRAM_LOST.search(line):
            vram_lost = True
            matched = True
        match = _RESET_PROCESS.search(line)
        if match:
            last_process = match.group(1)
        if matched and when:
            last_at = when
    parts = []
    if full:
        parts.append(f"{full} full reset{'s' if full != 1 else ''}")
    if timeouts:
        parts.append(f"{timeouts} ring timeout{'s' if timeouts != 1 else ''}")
    if failed:
        parts.append(f"{failed} ring reset{'s' if failed != 1 else ''} failed")
    if vram_lost:
        parts.append("VRAM lost")
    last = " ".join(part for part in (last_at, last_ring, last_process) if part)
    label = "None this boot" if not (full or timeouts or failed) else (
        " \u00b7 ".join(parts) + (f" \u00b7 last {last}" if last else "")
    )
    return {
        "full_resets": full, "ring_timeouts": timeouts, "ring_resets_failed": failed,
        "vram_lost": vram_lost, "last_at": last_at, "last_process": last_process,
        "last_ring": last_ring, "label": label,
    }


def read_gpu_resets() -> dict | None:
    """This boot's GPU hangs (the plugin runs as root), or ``None`` when the log is unreadable."""
    fast = Plugin._try_bc250d("gpu-resets", timeout=2.0)
    if isinstance(fast, dict) and fast.get("ok") is True and fast.get("gpu_resets") == 0:
        return {
            "full_resets": 0, "ring_timeouts": 0, "ring_resets_failed": 0,
            "vram_lost": False, "last_at": None, "last_process": None,
            "last_ring": None, "label": "None this boot",
        }
    for argv in (
        ["journalctl", "-k", "-b", "0", "-o", "short-iso", "--no-pager", "-q"],
        ["dmesg", "--time-format", "iso"],
    ):
        try:
            done = subprocess.run(
                argv, capture_output=True, text=True, errors="replace", timeout=4, check=False,
                env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C"},
            )
        except (OSError, subprocess.SubprocessError):
            continue
        if done.returncode == 0 and done.stdout:
            return summarize_gpu_resets(done.stdout[: 8 * 1024 * 1024].splitlines())
    return None


# ---------------------------------------------------------------- failures
#: Every failure the panel can show, by the stable code it carries:
#: code -> (title key, next-step key, desktop code). The keys name strings in
#: locales/*.json, so one fault reads the same in a toast, the notice and the
#: CPU card; the desktop code is what BC250 Control Center's own catalogue
#: (sdk/bc250cc/shared/error_catalog.py) calls the same fault, shown under
#: Details so support can match a Game Mode report to a Desktop one.
#: The codes are the helper's own ``CODE:`` prefixes plus the few only this
#: backend or the panel can see. Players quote them: never rename one.
ERROR_CODES: dict[str, tuple[str, str, str]] = {
    # Installation, versions and host.
    "QUICK_ACCESS_COMPONENT_MISSING": ("helperFailed", "helperAction", "BC250-HELPER-001"),
    "QUICK_ACCESS_PROTOCOL_MISMATCH": ("protocolFailed", "protocolAction", "BC250-PROTOCOL-001"),
    "QUICK_ACCESS_PRIVILEGE": ("privilegeFailed", "privilegeAction", "BC250-PERM-001"),
    "QUICK_ACCESS_CONTEXT": ("contextFailed", "contextAction", "BC250-HW-001"),
    "QUICK_ACCESS_PYTHON": ("contextFailed", "pythonAction", "BC250-PLATFORM-001"),
    "HARDWARE_CONTEXT": ("hardwareFailed", "hardwareAction", "BC250-HW-001"),
    # Any operation.
    "QUICK_ACCESS_BUSY": ("busyFailed", "busyAction", "BC250-BUSY-001"),
    "QUICK_ACCESS_TIMEOUT": ("timeoutFailed", "timeoutAction", "BC250-TIMEOUT-001"),
    "QUICK_ACCESS_INVALID_REQUEST": ("requestFailed", "requestAction", "BC250-RANGE-001"),
    "QUICK_ACCESS_OPERATION_FAILED": ("error", "retryGuidance", "BC250-GENERAL-001"),
    "QUICK_ACCESS_INTERNAL": ("internalFailed", "internalAction", "BC250-INTERNAL-001"),
    "QUICK_ACCESS_BACKEND": ("backendFailed", "internalAction", "BC250-INTERNAL-001"),
    # Raised by the panel itself when a call never comes back; listed here so
    # the one table still names every code.
    "QUICK_ACCESS_NO_RESPONSE": ("noResponseFailed", "noResponseAction", "BC250-GENERAL-001"),
    # GPU governor.
    "QUICK_ACCESS_GPU_CONFIG": ("gpuOperationFailed", "gpuAction", "BC250-CONFIG-001"),
    "QUICK_ACCESS_GPU_HELPER": ("helperFailed", "helperAction", "BC250-HELPER-001"),
    "QUICK_ACCESS_GPU_SERVICE": ("gpuServiceFailed", "gpuServiceAction", "BC250-SERVICE-003"),
    "QUICK_ACCESS_GPU_CONFLICT": ("gpuConflictFailed", "gpuServiceAction", "BC250-SERVICE-003"),
    "QUICK_ACCESS_GPU_DBUS": ("gpuDbusFailed", "gpuDbusAction", "BC250-DBUS-001"),
    "QUICK_ACCESS_GPU_ALLOWED": ("gpuRangeFailed", "gpuRangeAction", "BC250-RANGE-001"),
    "QUICK_ACCESS_GPU_PROFILE": ("gpuRangeFailed", "gpuRangeAction", "BC250-RANGE-001"),
    "QUICK_ACCESS_GPU_SAFE_POINT": ("gpuRangeFailed", "gpuRangeAction", "BC250-RANGE-001"),
    "QUICK_ACCESS_GPU_HIGH_POINTS": ("gpuOperationFailed", "gpuAction", "BC250-RANGE-001"),
    "QUICK_ACCESS_GPU_VERIFY": ("gpuVerifyFailed", "gpuAction", "BC250-RANGE-001"),
    "QUICK_ACCESS_GPU_VOLTAGE": ("gpuVoltageFailed", "gpuAction", "BC250-RANGE-001"),
    "QUICK_ACCESS_GPU_BUSY": ("gpuBusyFailed", "gpuBusyGuidance", "BC250-GPU-001"),
    # Compute Units.
    "QUICK_ACCESS_CU_TABLE": ("cuOperationFailed", "cuGuidance", "BC250-CU-001"),
    "QUICK_ACCESS_CU_MODE": ("cuOperationFailed", "cuGuidance", "BC250-CU-001"),
    "QUICK_ACCESS_CU_STATE": ("cuOperationFailed", "cuGuidance", "BC250-CU-001"),
    "QUICK_ACCESS_CU_VERIFY": ("cuOperationFailed", "cuGuidance", "BC250-CU-001"),
    "QUICK_ACCESS_CU_SAVE_VERIFY": ("cuOperationFailed", "cuGuidance", "BC250-CU-001"),
    "QUICK_ACCESS_CU_SERVICE_PROFILE": ("cuOperationFailed", "cuGuidance", "BC250-CU-001"),
    "QUICK_ACCESS_CU_SERVICE_VERIFY": ("cuOperationFailed", "cuGuidance", "BC250-CU-001"),
    "QUICK_ACCESS_CU_SERVICE_REMOVE": ("cuOperationFailed", "cuGuidance", "BC250-CU-001"),
    "QUICK_ACCESS_CU_BACKEND": ("cuBackendFailed", "cuBackendAction", "BC250-CU-001"),
    "QUICK_ACCESS_CU_KERNEL": ("cuKernelFailed", "cuKernelAction", "BC250-CU-001"),
    # Only an argument the helper does not know, i.e. mismatched builds.
    "QUICK_ACCESS_CU_SERVICE": ("protocolFailed", "protocolAction", "BC250-PROTOCOL-001"),
    # Fans.
    "QUICK_ACCESS_FAN": ("fanOperationFailed", "fanGuidance", "BC250-FAN-001"),
    "QUICK_ACCESS_FAN_EXTERNAL": ("fanExternalFailed", "fanExternalAction", "BC250-FAN-002"),
    # CPU.
    "QUICK_ACCESS_CPU": ("cpuOperationFailed", "cpuGuidance", "BC250-CPU-001"),
    "QUICK_ACCESS_CPU_VERIFY": ("cpuVerifyFailed", "cpuVerifyAction", "BC250-CPU-001"),
    "QUICK_ACCESS_CPU_SCALE": ("cpuVerifyFailed", "cpuVerifyAction", "BC250-RANGE-001"),
    "QUICK_ACCESS_CPU_SCALE_VERIFY": ("cpuVerifyFailed", "cpuVerifyAction", "BC250-CPU-001"),
    # The desktop catalogue files every "QUICK_ACCESS_CPU_SERVICE:" under
    # PROTOCOL-001, but the helper also uses it for real service failures.
    "QUICK_ACCESS_CPU_SERVICE": ("cpuServiceFailed", "cpuServiceAction", "BC250-CPU-001"),
    # Memory.
    "QUICK_ACCESS_VRAM": ("vramFailed", "vramAction", "BC250-VRAM-001"),
    "QUICK_ACCESS_TTM": ("ttmFailed", "ttmAction", "BC250-TTM-001"),
    "QUICK_ACCESS_BOOT": ("bootParameters", "bootRecheck", "BC250-BOOT-001"),
    "QUICK_ACCESS_GDDR6": ("gddr6Failed", "gddr6Action", "BC250-WORKFLOW-001"),
    # Per-game profiles.
    "QUICK_ACCESS_GAME_PROFILES": ("gameProfilesFailed", "gameProfilesAction", "BC250-DECKY-900"),
}
_CODE_TOKEN = re.compile(r"\b(QUICK_ACCESS_[A-Z0-9_]+|HARDWARE_CONTEXT)(?=:)")
#: Wrappers the helper puts around another message, which may name the real
#: code itself (``QUICK_ACCESS_OPERATION_FAILED: QUICK_ACCESS_VRAM: ...``).
_WRAPPER_CODES = frozenset({"QUICK_ACCESS_OPERATION_FAILED", "QUICK_ACCESS_INTERNAL"})
#: The helper's own operation locks raise "Another fan operation is still in
#: progress." with no code of its own.
_BUSY_TEXT = re.compile(r"still in progress|still running|already applying", re.IGNORECASE)
#: Helper actions whose uncoded failures (a sub-helper's raw stderr) belong to
#: one area. The GPU ones differ by exit status: 23 is Cyan's SetRange, 24 a
#: Cyan restart, anything else the governor configuration helper.
_AREA_CODES = {
    "cu": "QUICK_ACCESS_CU_BACKEND", "cpu": "QUICK_ACCESS_CPU", "fan": "QUICK_ACCESS_FAN",
    "vram": "QUICK_ACCESS_VRAM", "ttm": "QUICK_ACCESS_TTM", "gddr6": "QUICK_ACCESS_GDDR6",
}
_GPU_EXIT_CODES = {23: "QUICK_ACCESS_GPU_DBUS", 24: "QUICK_ACCESS_GPU_VERIFY"}


def classify_error(text: str, exit_code: int | None = None, action: str = "") -> str:
    """The stable code for one failure message.

    A code the message names wins, the first specific one before a wrapper.
    Without one, the helper's exit status and the action decide: 2 is a usage
    error, which here only happens when panel and helper are different builds.
    """
    found = [code for code in _CODE_TOKEN.findall(text) if code in ERROR_CODES]
    specific = [code for code in found if code not in _WRAPPER_CODES]
    if specific:
        return specific[0]
    if _BUSY_TEXT.search(text):
        return "QUICK_ACCESS_BUSY"
    if found:
        return found[0]
    if exit_code == 2:
        return "QUICK_ACCESS_PROTOCOL_MISMATCH"
    if exit_code == 124:
        return "QUICK_ACCESS_TIMEOUT"
    area = action.split("-", 1)[0]
    if area == "gpu":
        return _GPU_EXIT_CODES.get(exit_code or 0, "QUICK_ACCESS_GPU_CONFIG")
    return _AREA_CODES.get(area, "QUICK_ACCESS_OPERATION_FAILED")


def _failure(code: str, message: str, **extra: object) -> dict:
    return {"ok": False, "error": message, "error_code": code, **extra}


def diagnose(result: dict) -> dict:
    """What the panel renders for a failed result: title, code, next step."""
    code = result.get("error_code")
    if code not in ERROR_CODES:
        code = classify_error(str(result.get("error") or ""))
    title, hint, desktop = ERROR_CODES[code]
    diagnosis: dict[str, object] = {"code": code, "title": title, "hint": hint, "desktop_code": desktop}
    if type(result.get("exit_code")) is int:
        diagnosis["exit_code"] = result["exit_code"]
    return diagnosis


def _diagnosed(method):
    """Give every failed RPC result its diagnosis, and turn a backend
    exception into one instead of a rejected call with Python's text."""

    @functools.wraps(method)
    async def wrapper(self, *args, **kwargs):
        try:
            result = await method(self, *args, **kwargs)
        except Exception as error:  # the RPC boundary: nothing may escape raw
            message = f"{type(error).__name__}: {error}"
            decky.logger.info("BC250 backend error in %s: %s", method.__name__, message[-300:])
            self._record_diagnostic("backend", method.__name__, message, "QUICK_ACCESS_BACKEND")
            result = _failure("QUICK_ACCESS_BACKEND", message)
        if isinstance(result, dict) and result.get("ok") is False:
            diagnosis = diagnose(result)
            result = {**result, "error_code": diagnosis["code"], "diagnosis": diagnosis}
        return result

    return wrapper


class Plugin:
    def __init__(self) -> None:
        self._sensor_inventory = None
        self._sensor_inventory_lock = asyncio.Lock()
        self._diagnostic_lock = threading.Lock()
        self._fallback_cache: dict[str, tuple[float, dict]] = {}
        self._fallback_inflight: set[str] = set()
        self._operation_lock = asyncio.Lock()
        # Serialize every helper subprocess, including passive status reads.
        # Polling therefore waits behind a write instead of racing UMR/hwmon,
        # while the operation lock still rejects duplicate action clicks.
        self._helper_lock = asyncio.Lock()
        # Session-only feedback for the player.  It is intentionally bounded
        # and in-memory: QAM must not create a second persistent tuning store.
        self._recent_actions: list[dict[str, object]] = []
        # GPU range writes are one Cyan/Oberon D-Bus call; they do not touch
        # UMR or hwmon, so they skip the helper lock instead of waiting
        # several seconds behind a passive status() scan.  A status scan that
        # overlapped such a write may have read the old range, so the last
        # verified write is overlaid on that scan's result.
        self._gpu_write_seq = 0
        # Decky unmounts the panel whenever Quick Access closes -- opening a
        # confirmation modal does it -- and the remounted panel asks for
        # status() while a CPU run may hold the helper lock for minutes.  It
        # gets the last good scan plus what is running instead of waiting.
        self._last_status: dict | None = None
        self._last_monitor: dict = {}
        self._running_operation: dict[str, object] | None = None
        self._gpu_write_result: dict[str, object] = {}
        self._last_cpu_times: dict[int, tuple[int, int]] = {}
        self._ace = AceSampler()
        self._gpu_resets: dict | None = None
        self._gpu_resets_at: float | None = None
        # One game start or stop at a time; they may wait behind a running
        # board operation, never interleave with each other.
        self._game_lock = asyncio.Lock()
        # Decky keeps each plugin's settings beside the plugins directory.
        settings = getattr(decky, "DECKY_PLUGIN_SETTINGS_DIR", "") or ""
        self._settings_dir = (
            pathlib.Path(settings) if settings
            else PLUGIN_ROOT.parent.parent / "settings" / PLUGIN_ROOT.name
        )

    def _cpu_usage_snapshot(self) -> dict[str, object]:
        times = _read_cpu_times()
        previous = self._last_cpu_times
        self._last_cpu_times = times
        per_core_percent: dict[int, float] = {}
        for index, (idle, total) in times.items():
            before = previous.get(index)
            if before is None:
                continue
            idle_delta = idle - before[0]
            total_delta = total - before[1]
            if total_delta <= 0:
                continue
            busy = max(0.0, min(100.0, 100.0 * (1 - idle_delta / total_delta)))
            per_core_percent[index] = round(busy, 1)
        frequencies = _read_core_frequencies_mhz()
        core_ids = _read_core_ids()
        cores = sorted(set(times) | set(frequencies))
        aggregate = (
            round(sum(per_core_percent.values()) / len(per_core_percent), 1)
            if per_core_percent else None
        )
        return {
            "cpu_usage_percent": aggregate,
            "cpu_cores": [
                {
                    "core": index,
                    "core_id": core_ids.get(index),
                    "percent": per_core_percent.get(index),
                    "frequency_mhz": frequencies.get(index),
                }
                for index in cores
            ],
            "cpu_physical_slots": max(
                [BC250_PHYSICAL_CORES, *(core_id + 1 for core_id in core_ids.values())]
            ),
        }

    def _record_action(self, module: str, target: str, result: dict) -> dict:
        succeeded = result.get("ok") is not False
        self._recent_actions.append({
            "module": module,
            "target": target,
            "ok": succeeded,
            # Frontend dates use Date.now(), so publish Unix milliseconds.
            # The UI also accepts legacy seconds during a hot reload.
            "at": int(time.time() * 1000),
        })
        del self._recent_actions[:-MAX_RECENT_ACTIONS]
        # Keep an evidence trail in plugin_loader.service without logging raw
        # helper output, register dumps, or user-provided strings.
        decky.logger.info(
            "BC250 operation module=%s target=%s result=%s",
            module,
            target,
            "verified" if succeeded else "failed",
        )
        if not succeeded:
            # The helper's own one-line diagnosis (never a register dump or a
            # player string), so a failure can be explained after the toast.
            error = " ".join(str(result.get("error") or "").split())[-300:]
            code = diagnose(result)["code"]
            decky.logger.info("BC250 operation module=%s code=%s error=%s", module, code, error)
            self._record_diagnostic(module, target, str(result.get("error") or ""), code)
        return result

    def _record_diagnostic(self, module: str, target: str, error: str, code: str = "") -> None:
        """Append one failure for the desktop's Settings › Diagnostics.

        A file of its own beside the plugin settings: the desktop journal lives
        in the player's home and this process is root, so writing there would
        leave it root-owned.  The desktop only reads this one.  Bounded, and
        never raises: losing a history line must not break the failed action.
        """
        path = self._settings_dir / DIAGNOSTICS_FILENAME
        entry = {
            "at": round(time.time(), 3),
            "module": module,
            "target": target,
            "error": error.strip()[-MAX_DIAGNOSTIC_DETAIL:],
        }
        if code:
            entry["code"] = code
        with self._diagnostic_lock:
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                try:
                    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
                except FileNotFoundError:
                    lines = []
                lines = (lines + [json.dumps(entry, ensure_ascii=False)])[-MAX_DIAGNOSTICS:]
                fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".diagnostics.", suffix=".tmp")
                try:
                    with os.fdopen(fd, "w", encoding="utf-8") as handle:
                        handle.write("\n".join(lines) + "\n")
                    os.chmod(temporary, 0o644)
                    os.replace(temporary, path)
                except OSError:
                    try:
                        os.unlink(temporary)
                    except OSError:
                        pass
                    raise
            except OSError:
                decky.logger.info("BC250 diagnostic history could not be written")

    async def _main(self):
        decky.logger.info("BC250 Quick Access plugin ready")

    async def _unload(self):
        with self._bc250d_lock:
            for handle in (self._bc250d_rfile, self._bc250d_sock):
                if handle is not None:
                    try:
                        handle.close()
                    except OSError:
                        pass
            type(self)._bc250d_rfile = None
            type(self)._bc250d_sock = None
        mm = getattr(type(self), "_shm_mm", None)
        if mm is not None:
            try:
                mm.close()
            except (OSError, ValueError):
                pass
            type(self)._shm_mm = None
            type(self)._shm_inode = None
        decky.logger.info("BC250 Quick Access plugin unloaded")

    @staticmethod
    def _trusted_helper() -> bool:
        """Do not execute a replaced Decky helper, even from a root plugin."""
        try:
            metadata = HELPER.lstat()
        except OSError:
            return False
        return (
            stat.S_ISREG(metadata.st_mode)
            and not stat.S_ISLNK(metadata.st_mode)
            and metadata.st_uid == 0
            and not metadata.st_mode & 0o022
            and bool(metadata.st_mode & stat.S_IXUSR)
        )

    _CONTRACT_CACHE: tuple[tuple[int, int, int, int], tuple[str, str]] | None = None
    _HELPER_PROTOCOL_CACHE: tuple[tuple[int, int, int, int], tuple[str, str]] | None = None
    _BC250D_SOCK_PATH = "/run/bc250d.sock"
    _bc250d_lock = threading.Lock()
    _bc250d_sock: socket.socket | None = None
    _bc250d_rfile = None

    @classmethod
    def _try_bc250d(cls, *args: str, timeout: float = 10.0) -> dict | None:
        """Fast persistent Unix-socket RPC to `bc250d`; returns None if unavailable."""
        if not args or args[0] not in {
            "ping", "gpu-range", "gpu-fixed", "gpu-resets",
            "qam-sensors", "cpu-telemetry",
        }:
            return None
        line = " ".join(args) + "\n"
        encoded = line.encode("utf-8")
        read_only = args[0] in {"ping", "gpu-resets", "qam-sensors", "cpu-telemetry"}
        with cls._bc250d_lock:
            for attempt in range(2):
                if cls._bc250d_sock is None:
                    try:
                        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                        s.settimeout(timeout)
                        s.connect(cls._BC250D_SOCK_PATH)
                        cls._bc250d_sock = s
                        cls._bc250d_rfile = s.makefile("r", encoding="utf-8")
                    except OSError:
                        cls._bc250d_sock = None
                        cls._bc250d_rfile = None
                        return None
                try:
                    cls._bc250d_sock.settimeout(timeout)
                    cls._bc250d_sock.sendall(encoded)
                    reply = cls._bc250d_rfile.readline()
                    if not reply:
                        raise OSError("EOF")
                    data = json.loads(reply)
                    if isinstance(data, dict):
                        return data
                    if not read_only:
                        return _failure("QUICK_ACCESS_TIMEOUT", "The daemon returned an invalid response; check the current state before retrying.")
                    return None
                except (OSError, ValueError):
                    try:
                        if cls._bc250d_rfile is not None:
                            cls._bc250d_rfile.close()
                    except OSError:
                        pass
                    try:
                        if cls._bc250d_sock is not None:
                            cls._bc250d_sock.close()
                    except OSError:
                        pass
                    cls._bc250d_rfile = None
                    cls._bc250d_sock = None
                    if not read_only:
                        return _failure("QUICK_ACCESS_TIMEOUT", "The daemon connection was lost; check the current state before retrying.")
                    if attempt == 1:
                        return None
        return None

    @staticmethod
    def _contract_disagreement() -> str:
        """The contract problem's sentence; empty when everything agrees."""
        return Plugin._contract_problem()[1]

    @staticmethod
    def _helper_protocol_problem() -> tuple[str, str]:
        """Check the protected helper before writes, without executing it.

        A prior helper may predate its own shared-contract check. Cache by
        file identity, so an upgrade or replacement invalidates the result.
        """
        try:
            metadata = HELPER.lstat()
            signature = (metadata.st_dev, metadata.st_ino, metadata.st_mtime_ns, metadata.st_size)
            cached = Plugin._HELPER_PROTOCOL_CACHE
            if cached is not None and cached[0] == signature:
                return cached[1]
            if metadata.st_size > 2 * 1024 * 1024:
                raise ValueError("helper is too large")
            tree = ast.parse(HELPER.read_bytes(), filename=str(HELPER))
            versions = [
                node.value.value for node in tree.body
                if isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == "HELPER_PROTOCOL" for target in node.targets)
                and isinstance(node.value, ast.Constant) and type(node.value.value) is int
            ]
            if len(versions) != 1:
                raise ValueError("helper protocol literal missing or ambiguous")
            problem = ("", "") if versions[0] == HELPER_PROTOCOL else (
                "QUICK_ACCESS_PROTOCOL_MISMATCH",
                "BC250 Quick Access and the installed helper are different versions. Reinstall both from Desktop Mode.",
            )
        except (OSError, SyntaxError, ValueError):
            return ("QUICK_ACCESS_COMPONENT_MISSING", "The protected helper protocol could not be verified.")
        Plugin._HELPER_PROTOCOL_CACHE = (signature, problem)
        return problem

    @staticmethod
    def _contract_problem() -> tuple[str, str]:
        """Read the shared contract and check this file was built against it.

        Called from ``_run``, not at import time, and that matters: Decky
        Loader imports this module, so an exception here at module scope means
        the BC250 panel never appears at all, with nothing on screen to say
        why. From inside ``_run`` the same problem reaches the panel as one
        sentence with one recovery action.

        Returns (error code, sentence); both empty when everything agrees.
        """
        try:
            metadata = CONTRACT_PATH.lstat()
        except OSError:
            return ("QUICK_ACCESS_COMPONENT_MISSING",
                    "BC250 shared contract is not installed. "
                    "Reinstall BC250 Control Center from Desktop Mode.")
        if (
            not stat.S_ISREG(metadata.st_mode)
            or stat.S_ISLNK(metadata.st_mode)
            or metadata.st_uid != 0
            or metadata.st_mode & 0o022
        ):
            return ("QUICK_ACCESS_COMPONENT_MISSING",
                    "BC250 shared contract is not a protected root-owned file. "
                    "Reinstall BC250 Control Center from Desktop Mode.")
        sig = (metadata.st_dev, metadata.st_ino, metadata.st_mtime_ns, metadata.st_size)
        cached = Plugin._CONTRACT_CACHE
        if cached is not None and cached[0] == sig:
            return cached[1]
        try:
            # ``-B`` is not implied here; avoid leaving a root-owned cache in
            # /usr/libexec.
            sys.dont_write_bytecode = True
            spec = importlib.util.spec_from_file_location("bc250_contract", CONTRACT_PATH)
            if spec is None or spec.loader is None:
                raise ImportError(CONTRACT_PATH)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except (OSError, ImportError, SyntaxError, ValueError):
            return ("QUICK_ACCESS_COMPONENT_MISSING",
                    "BC250 shared contract could not be read. "
                    "Reinstall BC250 Control Center from Desktop Mode.")
        if module.CONTRACT_REVISION != REQUIRED_CONTRACT_REVISION:
            return ("QUICK_ACCESS_PROTOCOL_MISMATCH",
                    f"BC250 Quick Access was built for contract revision "
                    f"{REQUIRED_CONTRACT_REVISION} and this system has "
                    f"{module.CONTRACT_REVISION}. Reinstall both from Desktop Mode.")
        if module.QUICK_ACCESS_PROTOCOL != HELPER_PROTOCOL:
            return ("QUICK_ACCESS_PROTOCOL_MISMATCH",
                    "BC250 Quick Access and the installed helper are different "
                    "versions. Reinstall both from Desktop Mode.")
        if tuple(CPU_FREQUENCIES) != module.cpu_frequency_ladder():
            return ("QUICK_ACCESS_PROTOCOL_MISMATCH",
                    "BC250 Quick Access disagrees with this system about the CPU "
                    "frequency range. Reinstall both from Desktop Mode.")
        if tuple(CU_MODES) != tuple(str(value) for value in module.cu_targets()):
            return ("QUICK_ACCESS_PROTOCOL_MISMATCH",
                    "BC250 Quick Access disagrees with this system about the "
                    "Compute Units range. Reinstall both from Desktop Mode.")
        if VRAM_SIZE_PRESETS_MB != tuple(module.VRAM_SIZE_PRESETS_MB):
            return ("QUICK_ACCESS_PROTOCOL_MISMATCH",
                    "BC250 Quick Access disagrees with this system about the "
                    "VRAM presets. Reinstall both from Desktop Mode.")
        Plugin._CONTRACT_CACHE = (sig, ("", ""))
        return "", ""

    def _run(self, *args: str, timeout: int = 190) -> dict:
        action = args[0] if args else ""
        fast = self._try_bc250d(*args, timeout=min(float(timeout), 10.0))
        if fast is not None and not (
            action in {"qam-sensors", "cpu-telemetry"}
            and fast.get("error_code") == "BC250-TELEMETRY-STALE"
        ):
            return fast
        if not self._trusted_helper():
            return _failure(
                "QUICK_ACCESS_COMPONENT_MISSING",
                "BC250 helper is missing or not protected. Reinstall BC250 Quick Access from Desktop Mode.",
            )
        code, disagreement = self._contract_problem()
        if disagreement:
            return _failure(code, disagreement)
        if action != "status":
            code, disagreement = self._helper_protocol_problem()
            if disagreement:
                return _failure(code, disagreement)
        try:
            result = subprocess.run(
                [str(HELPER), *args], text=True, capture_output=True,
                timeout=timeout, check=False,
                env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"},
            )
        except subprocess.TimeoutExpired:
            return _failure(
                "QUICK_ACCESS_TIMEOUT",
                f"BC250 {action} did not finish within {timeout} s; verify state in the full application.",
            )
        except OSError as error:
            # Passed _trusted_helper() and still cannot start: a broken
            # interpreter line or a file replaced between the check and here.
            return _failure(
                "QUICK_ACCESS_COMPONENT_MISSING",
                f"BC250 helper could not start ({type(error).__name__}: {error}). "
                "Reinstall BC250 Quick Access from Desktop Mode.",
            )
        output = (result.stdout or "").strip()
        if result.returncode:
            error = (result.stderr or output or "BC250 helper failed.").strip()[-4000:]
            return _failure(
                classify_error(error, result.returncode, action), error, exit_code=result.returncode,
            )
        try:
            payload = json.loads(output)
        except json.JSONDecodeError:
            payload = {"ok": True, "message": output[-4000:]}
        return payload if isinstance(payload, dict) else {"ok": True, "value": payload}

    def _verified_status(self) -> dict:
        result = self._run("status", timeout=20)
        if result.get("ok") is False:
            return result
        if type(result.get("protocol")) is not int or result["protocol"] != HELPER_PROTOCOL:
            return _failure(
                "QUICK_ACCESS_PROTOCOL_MISMATCH",
                "BC250 Quick Access helper protocol is incompatible. "
                "Reinstall BC250 Control Center from Desktop Mode.",
            )
        return result

    def _run_verified(self, *args: str, timeout: int = 190) -> dict:
        """Run one protected action without a second, unrelated full status scan.

        ``_run`` checks the root-owned helper and its shared contract before
        executing every write. The helper then validates and reads back the
        specific operation. A separate ``status`` call here used to rescan CU
        topology (including UMR) before every fan/CU action without adding a
        safety check that the action path did not already perform.
        """
        result = self._run(*args, timeout=timeout)
        if result.get("ok") is False:
            return result
        if "protocol" in result and (
            type(result.get("protocol")) is not int
            or result["protocol"] != HELPER_PROTOCOL
        ):
            return _failure(
                "QUICK_ACCESS_PROTOCOL_MISMATCH",
                "BC250 Quick Access helper response protocol is incompatible. "
                "Reinstall BC250 Control Center from Desktop Mode.",
            )
        return result

    def _note_gpu_write(self, result: dict) -> dict:
        if result.get("ok") is not False and isinstance(result.get("gpu_range"), list):
            self._gpu_write_seq += 1
            self._gpu_write_result = {
                key: result[key]
                for key in ("gpu_range", "gpu_performance_enabled")
                if key in result
            }
        return result

    async def _run_gpu_range_write(self, *args: str) -> dict:
        """Run a gpu-profile / gpu-safe-point without the helper lock."""
        result = await asyncio.to_thread(self._run, *args, timeout=30)
        return self._note_gpu_write(result)

    def _shared_fan_profiles(self, status: dict) -> None:
        if not status.get("system_fan_shared_profiles"):
            return
        home = self._community_home()
        desktop = _desktop_fan_profiles(home)
        status.update(_desktop_fan_board(home))
        # Match Desktop's shipped fixed tiers when there is no saved export.
        defaults = {"quiet": 45, "balanced": 60, "boost": 100}
        profiles = status.get("fan_profiles") or []
        status["fan_profiles"] = [
            desktop.get(profile["key"]) or (
                {**profile, "percent": defaults[profile["key"]], "shared": True}
                if not profile.get("exported") else profile
            )
            for profile in profiles
            if isinstance(profile, dict) and profile.get("key") in defaults
        ]

    def _fan_preset_args(
        self, preset: str, status: dict, percent: int | None = None,
    ) -> tuple[str, ...]:
        if preset == "automatic" or not status.get("system_fan_shared_profiles"):
            return ("fan-system", preset)
        if percent is None:
            profile = next((row for row in status.get("fan_profiles", []) if row.get("key") == preset), None)
            percent = profile.get("percent") if profile else None
        return ("fan-system", preset, str(percent)) if percent is not None else ("fan-system", preset)

    async def status(self) -> dict:
        if self._helper_lock.locked() and self._running_operation and self._last_status:
            cached = dict(self._last_status)
            cached["recent_actions"] = list(reversed(self._recent_actions))
            cached["operation_in_progress"] = dict(self._running_operation)
            cached["status_cached"] = True
            return cached
        async with self._helper_lock:
            seq = self._gpu_write_seq
            result = await asyncio.to_thread(self._verified_status)
            if result.get("ok") is not False and seq != self._gpu_write_seq:
                result.update(self._gpu_write_result)
        if result.get("ok") is not False:
            self._decorate_status(result)
            await asyncio.to_thread(self._shared_fan_profiles, result)
            result["gpu_resets"] = await self._gpu_reset_state()
            result["recent_actions"] = list(reversed(self._recent_actions))
            result["helper_protected"] = True
            result["operation_in_progress"] = (
                dict(self._running_operation) if self._running_operation else None
            )
            self._last_status = dict(result)
        return result

    async def _gpu_reset_state(self) -> dict | None:
        """The kernel log's GPU hangs, re-read at most every GPU_RESET_REFRESH_SECONDS."""
        now = time.monotonic()
        if self._gpu_resets_at is None or now - self._gpu_resets_at >= GPU_RESET_REFRESH_SECONDS:
            self._gpu_resets = await asyncio.to_thread(read_gpu_resets)
            self._gpu_resets_at = now
        return self._gpu_resets

    @staticmethod
    def _decorate_status(result: dict) -> dict:
        """The panel's profile ladders, from the helper's raw state."""
        if result.get("ok") is not False:
            allowed = result.get("gpu_allowed_range")
            governor = result.get("gpu_governor", "cyan")
            if isinstance(allowed, (list, tuple)) and len(allowed) == 2:
                try:
                    profiles = profiles_payload(
                        int(allowed[0]), int(allowed[1]), governor=governor,
                    )
                    result["gpu_profiles"] = _apply_custom_profile_names(
                        profiles, result.get("gpu_custom_profiles"), int(allowed[0]), int(allowed[1]),
                    )
                except (TypeError, ValueError, OverflowError):
                    result.pop("gpu_profiles", None)
            result.pop("gpu_custom_profiles", None)
            result["cpu_profiles"] = _validated_cpu_profiles(result.get("cpu_custom_profiles"))
            result.pop("cpu_custom_profiles", None)
            # States, not failed calls, but the panel names them the same way.
            if result.get("cpu_tuning_error"):
                result["cpu_tuning_diagnosis"] = diagnose({"error": str(result["cpu_tuning_error"])})
            if result.get("gpu_dbus_responsive") is False:
                result["gpu_dbus_diagnosis"] = diagnose({"error_code": "QUICK_ACCESS_GPU_DBUS"})
        return result

    _SHM_PATH = "/run/bc250d/telemetry.shm"
    _CPU_CORE_ID_CACHE: dict[int, int | None] = {}

    @classmethod
    def _cpu_core_id(cls, cpu_index: int) -> int | None:
        if cpu_index in cls._CPU_CORE_ID_CACHE:
            return cls._CPU_CORE_ID_CACHE[cpu_index]
        core_id: int | None = None
        try:
            raw = pathlib.Path(f"/sys/devices/system/cpu/cpu{cpu_index}/topology/core_id").read_text(encoding="utf-8").strip()
            core_id = int(raw)
        except (OSError, ValueError):
            core_id = None
        cls._CPU_CORE_ID_CACHE[cpu_index] = core_id
        return core_id
    _SHM_HDR_STRUCT = struct.Struct("<IIQQII")
    _SHM_SEQ_STRUCT = struct.Struct("<Q")
    _SHM_PAY_STRUCT = struct.Struct("<16i4iI16i16i4i10i15i2i4Ii4I8i")
    _shm_mm: mmap.mmap | None = None
    _shm_inode: tuple[int, int] | None = None

    @classmethod
    def _read_shm_fresh(cls, max_age_ms: float = 2500.0) -> tuple | None:
        """Zero-copy Seqlock read from /run/bc250d/telemetry.shm (~5 us)."""
        try:
            st = os.stat(cls._SHM_PATH)
        except OSError:
            return None
        inode = (st.st_dev, st.st_ino)
        mm = cls._shm_mm
        if mm is None or cls._shm_inode != inode:
            if mm is not None:
                try:
                    mm.close()
                except (OSError, ValueError):
                    pass
                cls._shm_mm = None
                cls._shm_inode = None
            if st.st_size < 4096:
                return None
            try:
                fd = os.open(cls._SHM_PATH, os.O_RDONLY | os.O_CLOEXEC)
                try:
                    mm = mmap.mmap(fd, 4096, mmap.MAP_SHARED, mmap.PROT_READ)
                finally:
                    os.close(fd)
            except (OSError, ValueError):
                return None
            cls._shm_mm = mm
            cls._shm_inode = inode
        try:
            for _ in range(16):
                magic, version, seq1, updated_ms, _dur, flags = cls._SHM_HDR_STRUCT.unpack_from(mm, 0)
                if magic != 0x4243_5431 or version != 1:
                    return None
                if seq1 & 1:
                    continue
                raw = cls._SHM_PAY_STRUCT.unpack_from(mm, cls._SHM_HDR_STRUCT.size)
                (seq2,) = cls._SHM_SEQ_STRUCT.unpack_from(mm, 8)
                if seq1 == seq2:
                    if abs(time.time() * 1000.0 - float(updated_ms)) > max_age_ms:
                        return None
                    return (raw, flags)
        except (OSError, ValueError, struct.error):
            return None
        return None

    async def _run_fallback_cached(self, action: str, *, timeout: int, min_interval: float) -> dict:
        """Coalesce concurrent non-SHM fallback subprocesses so 500 ms polling cannot pile up."""
        cached = self._fallback_cache.get(action)
        if action in self._fallback_inflight and cached is not None:
            return cached[1]
        self._fallback_inflight.add(action)
        try:
            result = await asyncio.to_thread(self._run, action, timeout=timeout)
            if result.get("ok") is not False:
                self._fallback_cache[action] = (time.monotonic(), result)
            return result
        finally:
            self._fallback_inflight.discard(action)

    async def cpu_telemetry(self) -> dict:
        """Read CPU clocks during a long tuning action without queuing.

        The normal status route intentionally shares the helper lock with
        writes.  This endpoint is a separate read-only helper action and must
        remain outside both operation locks so the Decky panel stays alive
        while bc250-detect is running.
        """
        shm = self._read_shm_fresh()
        if shm is not None:
            raw, _flags = shm
            unavail = -2147483648
            freq, temp_mc, volt = raw[16], raw[17], raw[18]
            return {
                "ok": True,
                "protocol": HELPER_PROTOCOL,
                "source": "bc250d-shm",
                "cpu_frequency_mhz": None if freq == unavail else freq,
                "cpu_temperature_c": None if temp_mc == unavail else round(temp_mc / 1000.0, 1),
                "cpu_voltage_mv": None if volt == unavail else volt,
            }
        result = await self._run_fallback_cached("cpu-telemetry", timeout=5, min_interval=0.4)
        if result.get("ok") is False:
            return result
        if type(result.get("protocol")) is not int or result["protocol"] != HELPER_PROTOCOL:
            return _failure(
                "QUICK_ACCESS_PROTOCOL_MISMATCH",
                "BC250 CPU telemetry protocol is incompatible. Reinstall BC250 Control Center from Desktop Mode.",
            )
        return result

    async def gddr6_sensors(self) -> dict:
        """Read fresh kernel samples from shared memory, with the legacy reader as fallback."""
        shm = self._read_shm_fresh()
        if shm is not None:
            raw, _flags = shm
            values = raw[-8:]  # Last eight signed fields in telemetry ABI v1.
            if all(-40_000 <= value <= 120_000 and value % 2000 == 0 for value in values):
                temperatures = [round(value / 1000, 1) for value in values]
                hottest = max(range(8), key=values.__getitem__)
                return {
                    "ok": True,
                    "protocol": HELPER_PROTOCOL,
                    "source": "bc250d-shm",
                    "gddr6_available": True,
                    "gddr6_reason": "",
                    "gddr6_chips": [
                        {"chip": chip, "temperature_c": value} for chip, value in enumerate(temperatures)
                    ],
                    "gddr6_average_c": round(sum(values) / 8000, 1),
                    "gddr6_hotspot_c": temperatures[hottest],
                    "gddr6_hotspot_chip": hottest,
                }
        result = await self._run_fallback_cached("gddr6-sensors", timeout=20, min_interval=2.5)
        if result.get("ok") is False:
            return result
        if type(result.get("protocol")) is not int or result["protocol"] != HELPER_PROTOCOL:
            return _failure(
                "QUICK_ACCESS_PROTOCOL_MISMATCH",
                "BC250 GDDR6 sensor protocol is incompatible. Reinstall BC250 Control Center from Desktop Mode.",
            )
        return result

    async def apply_gddr6_patch(self) -> dict:
        """Apply the GDDR6 temperature patch for this boot, on the player's request.

        One board operation like any other (it holds the SMU while it writes),
        so it never runs beside a CPU run or a second click.
        """
        result = await self._run_single_operation("gddr6-patch", timeout=200)
        if result.get("ok") is not False and result.get("protocol") not in (None, HELPER_PROTOCOL):
            return _failure(
                "QUICK_ACCESS_PROTOCOL_MISMATCH",
                "BC250 GDDR6 protocol is incompatible. Reinstall BC250 Control Center from Desktop Mode.",
            )
        return self._record_action("gddr6", "patch", result)

    async def monitor_snapshot(self) -> dict:
        """Read the passive GPU/board/fan/memory bundle without the write lock.

        The Monitorización and Memoria y Video tabs poll this instead of
        status(): a CU or GPU write can hold the helper lock for status()'s
        own UMR/D-Bus pass for a long time (cpu-detect up to ~920s), and
        before this endpoint existed those tabs simply froze on stale data
        for the whole duration — this is the fix for that, mirroring the
        same reasoning cpu_telemetry() already uses for CPU clocks.
        """
        shm = self._read_shm_fresh()
        if shm is not None:
            raw, flags = shm
            unavail = -2147483648
            def oi(value):
                return None if value == unavail else value

            def ot(value):
                return None if value == unavail else round(value / 1000.0, 1)

            def ot10(value):
                return None if value == unavail else round(value / 10.0, 1)
            core_count = raw[20]
            core_mhz = [oi(v) for v in raw[21:21 + min(core_count, 16)]]
            core_usage = [ot10(v) for v in raw[37:37 + min(core_count, 16)]]
            snap = {
                "ok": True,
                "protocol": HELPER_PROTOCOL,
                "source": "bc250d-shm",
                "gpu_core_mhz": oi(raw[0]),
                "gpu_memory_clock_mhz": oi(raw[1]),
                "gpu_soc_clock_mhz": oi(raw[2]),
                "gpu_fabric_clock_mhz": oi(raw[3]),
                "gpu_voltage_mv": oi(raw[4]),
                "gpu_busy_percent": oi(raw[5]),
                "gpu_temperature_c": ot(raw[6]),
                "gpu_vram_used_mib": oi(raw[11]),
                "gpu_vram_total_mib": oi(raw[12]),
                "gpu_gtt_used_mib": oi(raw[13]),
                "gpu_gtt_total_mib": oi(raw[14]),
                "cpu_frequency_mhz": oi(raw[16]),
                "cpu_temperature_c": ot(raw[17]),
                "cpu_voltage_mv": oi(raw[18]),
                "cpu_usage_percent": ot10(raw[19]),
                "cpu_core_mhz": core_mhz,
                "cpu_core_usage_percent": core_usage,
                "cpu_cores": [
                    {
                        "core": index,
                        "core_id": self._cpu_core_id(index),
                        "frequency_mhz": core_mhz[index] if index < len(core_mhz) else None,
                        "percent": core_usage[index] if index < len(core_usage) else None,
                    }
                    for index in range(max(len(core_mhz), len(core_usage)))
                ],
                "board_temperature_c": ot(raw[53]),
                "vrm_mos_temperature_c": ot(raw[54]),
                "nvme_temperature_c": ot(raw[55]),
                "nvme_hotspot_temperature_c": ot(raw[56]),
                "vrm_driver_present": bool(flags & (1 << 6)),
                "vrm_available": bool(flags & (1 << 4)),
                "vrm_source": "kernel" if (flags & (1 << 6)) else None,
                "vrm_input_voltage_v": None if raw[57] == unavail else round(raw[57] / 1000.0, 3),
                "vrm_total_power_w": None if raw[58] == unavail else round(raw[58] / 1000.0, 2),
                "vrm_cpu_temperature_c": ot(raw[59]),
                "vrm_cpu_voltage_v": None if raw[60] == unavail else round(raw[60] / 1000.0, 3),
                "vrm_cpu_current_a": None if raw[61] == unavail else round(raw[61] / 1000.0, 2),
                "vrm_cpu_power_w": None if raw[62] == unavail else round(raw[62] / 1000.0, 2),
                "vrm_gpu_temperature_c": ot(raw[63]),
                "vrm_gpu_voltage_v": None if raw[64] == unavail else round(raw[64] / 1000.0, 3),
                "vrm_gpu_current_a": None if raw[65] == unavail else round(raw[65] / 1000.0, 2),
                "vrm_gpu_power_w": None if raw[66] == unavail else round(raw[66] / 1000.0, 2),
                "ace_busy_percent": ot10(raw[88]),
                **{key: value * 1048576 for key, value in zip(
                    ("memory_ram_total_bytes", "memory_ram_available_bytes",
                     "memory_swap_total_bytes", "memory_swap_free_bytes"), raw[89:93],
                ) if value != 0xFFFFFFFF},
                "fan_samples": [
                    {"channel": index + 1, "duty": oi(raw[67 + index]),
                     "rpm": oi(raw[77 + index]), "mode": (
                         "automatic" if raw[72 + index] == 2 else
                         "manual" if raw[72 + index] == 1 else None)}
                    for index in range(5)
                ],
            }
            if not snap.get("vrm_driver_present"):
                # Older daemon snapshots reserve no VRM source bit; retain
                # the validated SDK/daemon fallback for those installations.
                vrm = await asyncio.to_thread(_validated_vrm_telemetry)
                snap.update(vrm)
                snap["vrm_source"] = "validated" if vrm.get("vrm_available") else None
            self._last_monitor = snap
            return snap
        result = await self._run_fallback_cached("qam-sensors", timeout=10, min_interval=0.4)
        if result.get("ok") is False:
            return result
        if type(result.get("protocol")) is not int or result["protocol"] != HELPER_PROTOCOL:
            return _failure(
                "QUICK_ACCESS_PROTOCOL_MISMATCH",
                "BC250 Quick Access sensor protocol is incompatible. Reinstall BC250 Control Center from Desktop Mode.",
            )
        # Both are plain /run and /proc reads with no helper subprocess at
        # all, so they belong beside qam-sensors rather than inside status():
        # a status() call cannot even acquire the helper lock while a write
        # holds it, so anything computed after that lock was previously
        # frozen for the same ~920s a cpu-detect can take.
        if not result.get("vrm_driver_present"):
            result.update(await asyncio.to_thread(_validated_vrm_telemetry))
        result.update(await asyncio.to_thread(self._cpu_usage_snapshot))
        # The same amdgpu counter the desktop's Performance › Async compute
        # view reads: busy share of the compute queues since the last poll.
        sampled = await asyncio.to_thread(self._ace.sample)
        fdinfo_busy = sampled.pop("gpu_busy_fdinfo_percent", None)
        result.update(sampled)
        # The helper reads amdgpu's gpu_busy_percent, which this kernel (and
        # any without the BC-250 patches) does not export: the same load, from
        # the clients' engine time, fills in, as on the desktop.
        if result.get("gpu_busy_percent") is None and fdinfo_busy is not None:
            result["gpu_busy_percent"] = fdinfo_busy
        self._last_monitor = result
        return result

    async def sensor_inventory(self) -> dict:
        async with self._sensor_inventory_lock:
            try:
                if self._sensor_inventory is None:
                    from bc250cc.infrastructure.telemetry.sensor_inventory import (
                        SensorInventory,
                    )
                    self._sensor_inventory = SensorInventory()
                current = {**(self._last_status or {}), **self._last_monitor}
                rows = await asyncio.to_thread(
                    self._sensor_inventory.read, _inventory_sample(current), include_gddr6=False,
                )
            except (ImportError, OSError) as error:
                return {"ok": False, "error": str(error)}
            return {"ok": True, "sensors": [asdict(row) for row in rows]}

    async def _run_single_operation(self, *args: str, timeout: int = 190) -> dict:
        """Run one protected helper operation at a time, never queue clicks."""
        if self._operation_lock.locked():
            return _failure(
                "QUICK_ACCESS_BUSY",
                "BC250 Quick Access is already applying an operation. Wait for its verified result before choosing another control.",
            )
        async with self._operation_lock:
            self._running_operation = {
                "action": args[0],
                "arguments": [str(value) for value in args[1:3]],
                "started_at": int(time.time() * 1000),
            }
            try:
                async with self._helper_lock:
                    return await asyncio.to_thread(self._run_verified, *args, timeout=timeout)
            finally:
                self._running_operation = None

    async def apply_gpu_profile(self, profile: str) -> dict:
        if profile not in GPU_PROFILES:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU Quick Access profile.")
        if self._operation_lock.locked():
            return _failure(
                "QUICK_ACCESS_BUSY",
                "A BC250 operation is still running. Wait for the verified result before changing the GPU range.",
            )
        async with self._operation_lock:
            # The root helper accepts only a named profile and performs its
            # own active-governor validation and backend-specific read-back.
            # Neither a status preflight nor the helper lock is taken: both
            # made every GPU press wait 5-10 s behind CU/fan/CMOS reads that
            # this D-Bus-only transition never touches.
            result = await self._run_gpu_range_write("gpu-profile", profile)
            return self._record_action("gpu", profile, result)

    async def apply_gpu_safe_point(self, frequency: int) -> dict:
        """Apply one ceiling advertised by the selected protected governor.

        The helper validates Cyan TOML or Oberon's reviewed curve immediately
        before the backend-specific operation.
        This outer boundary keeps arbitrary numeric ranges out of the Decky
        RPC contract without performing an extra, slow whole-panel status scan.
        """
        if isinstance(frequency, bool) or type(frequency) not in {int, str}:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU safe-point.")
        try:
            normalized = int(frequency)
        except (TypeError, ValueError, OverflowError):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU safe-point.")
        if str(normalized) != str(frequency):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU safe-point.")
        if self._operation_lock.locked():
            return _failure(
                "QUICK_ACCESS_BUSY",
                "A BC250 operation is still running. Wait for its verified result before changing the GPU range.",
            )
        async with self._operation_lock:
            result = await self._run_gpu_range_write("gpu-safe-point", str(normalized))
            return self._record_action("gpu", f"toml-{normalized}", result)

    async def set_gpu_high_frequency_points(self, enabled: bool) -> dict:
        """Comment/uncomment the Cyan TOML safe-points above 2000 MHz.

        Mirrors the Desktop's "Enable/Disable +2000 MHz TOML points" button.
        Cyan is restarted so it loads the new points, and the live range is
        put back afterwards.
        """
        if type(enabled) is not bool:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU high-frequency request.")
        if self._operation_lock.locked():
            return _failure(
                "QUICK_ACCESS_BUSY",
                "A BC250 operation is still running. Wait for its verified result before changing the GPU TOML.",
            )
        async with self._operation_lock:
            async with self._helper_lock:
                result = await asyncio.to_thread(
                    self._run, "gpu-high-points", "1" if enabled else "0", timeout=90,
                )
            return self._record_action("gpu", f"toml-high-points-{'on' if enabled else 'off'}", result)

    async def set_gpu_governor_service(self, enabled: bool) -> dict:
        """Enable and start, or disable and stop, the installed GPU governor.

        The helper chooses the unit itself — the running governor, else the
        one enabled for boot, else the only one installed — refuses while both
        governors run, and reads systemd back before it reports success.
        """
        if type(enabled) is not bool:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU governor service request.")
        if self._operation_lock.locked():
            return _failure(
                "QUICK_ACCESS_BUSY",
                "A BC250 operation is still running. Wait for its verified result before changing the GPU governor service.",
            )
        async with self._operation_lock:
            async with self._helper_lock:
                result = await asyncio.to_thread(
                    self._run, "gpu-service", "enable" if enabled else "disable", timeout=120,
                )
            return self._record_action("gpu", f"service-{'on' if enabled else 'off'}", result)

    async def restart_gpu_governor_service(self) -> dict:
        """Restart the installed GPU governor without changing boot-enable state."""
        if self._operation_lock.locked():
            return _failure(
                "QUICK_ACCESS_BUSY",
                "A BC250 operation is still running. Wait for its verified result before restarting the GPU governor service.",
            )
        async with self._operation_lock:
            async with self._helper_lock:
                result = await asyncio.to_thread(
                    self._run, "gpu-service", "restart", timeout=120,
                )
            return self._record_action("gpu", "service-restart", result)

    async def apply_gpu_voltage_level(self, level: int) -> dict:
        """Governor curve (0) or +10/+20/+30 mV above 2000 MHz (1-3).

        The helper restarts Cyan so it reads the new curve and puts the live
        range back afterwards, which is why the timeout is longer than a
        plain range change.
        """
        if isinstance(level, bool) or type(level) is not int or level not in (0, 1, 2, 3):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU voltage level.")
        if self._operation_lock.locked():
            return _failure(
                "QUICK_ACCESS_BUSY",
                "A BC250 operation is still running. Wait for its verified result before changing the GPU voltage curve.",
            )
        async with self._operation_lock:
            async with self._helper_lock:
                result = await asyncio.to_thread(
                    self._run, "gpu-voltage-level", str(level), timeout=90,
                )
            return self._record_action("gpu", f"voltage-level-{level}", result)

    async def apply_gpu_compatibility(
        self, set_method: str, usage_method: str, fix_metrics: bool, fix_frequency: bool, temp_read: str = "drm",
    ) -> dict:
        """Cyan kernel compatibility: write the four settings, restart Cyan.

        Reachable even while Cyan is not answering, on purpose: the "process"
        usage reading stops it answering with a game open, and switching to
        busy-flag is how it starts answering again. The helper validates every
        value again and does the restart.
        """
        if (
            set_method not in ("smu", "kernel")
            or usage_method not in ("busy-flag", "process", "kernel")
            or type(fix_metrics) is not bool or type(fix_frequency) is not bool
            or temp_read not in ("drm", "sysfs")
        ):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported Cyan compatibility request.")
        if self._operation_lock.locked():
            return _failure(
                "QUICK_ACCESS_BUSY",
                "A BC250 operation is still running. Wait for its verified result before changing the Cyan compatibility.",
            )
        async with self._operation_lock:
            async with self._helper_lock:
                result = await asyncio.to_thread(
                    self._run, "gpu-compat", set_method, usage_method,
                    "1" if fix_metrics else "0", "1" if fix_frequency else "0",
                    temp_read,
                    timeout=150,
                )
            return self._record_action("gpu", f"compat-{set_method}-{usage_method}", result)

    async def apply_gpu_voltage_points(self, points: list[dict]) -> dict:
        """Set a few TOML points; the helper bounds each one again."""
        if not isinstance(points, list) or not 1 <= len(points) <= 17:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU voltage request.")
        arguments: list[str] = []
        for point in points:
            if not isinstance(point, dict):
                return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU voltage request.")
            frequency, voltage = point.get("frequency"), point.get("voltage")
            if (
                isinstance(frequency, bool) or isinstance(voltage, bool)
                or type(frequency) is not int or type(voltage) is not int
                or not 100 <= frequency <= 3000 or not 600 <= voltage <= 1210
            ):
                return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU voltage request.")
            arguments.append(f"{frequency}={voltage}")
        if self._operation_lock.locked():
            return _failure(
                "QUICK_ACCESS_BUSY",
                "A BC250 operation is still running. Wait for its verified result before changing the GPU voltage curve.",
            )
        async with self._operation_lock:
            async with self._helper_lock:
                result = await asyncio.to_thread(
                    self._run, "gpu-voltage-custom", *arguments, timeout=90,
                )
            return self._record_action("gpu", "voltage-custom", result)

    async def apply_cu_mode(self, mode: str) -> dict:
        aliases = {"stock": "24", "full": "40"}
        mode = aliases.get(str(mode), str(mode))
        if mode not in CU_MODES:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported CU Quick Access mode.")
        result = await self._run_single_operation("cu-mode", mode, timeout=480)
        return self._record_action("cu", mode, result)

    async def apply_cu_table(self, masks: list[int] | tuple[int, ...]) -> dict:
        """Apply exactly four bounded WGP row masks through the closed helper."""
        if not isinstance(masks, (list, tuple)) or len(masks) != 4:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "A CU table must contain exactly four row masks.")
        if any(type(mask) is not int or not 0 <= mask <= 0x1F for mask in masks):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Every CU row mask must be an integer from 0 through 31.")
        active_cus = sum(mask.bit_count() * 2 for mask in masks)
        if active_cus not in range(24, 41, 2):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Quick Access CU tables must route 24 through 40 CUs in WGP pairs.")
        normalized = tuple(str(mask) for mask in masks)
        result = await self._run_single_operation("cu-table", *normalized, timeout=480)
        target = f"{active_cus}cu:{'-'.join(f'{mask:02x}' for mask in masks)}"
        return self._record_action("cu", target, result)

    async def save_cu_table(self, masks: list[int] | tuple[int, ...]) -> dict:
        """Apply and persist exactly one bounded four-row WGP table."""
        if not isinstance(masks, (list, tuple)) or len(masks) != 4:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "A CU table must contain exactly four row masks.")
        if any(type(mask) is not int or not 0 <= mask <= 0x1F for mask in masks):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Every CU row mask must be an integer from 0 through 31.")
        active_cus = sum(mask.bit_count() * 2 for mask in masks)
        if active_cus not in range(24, 41, 2):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Quick Access CU tables must route 24 through 40 CUs in WGP pairs.")
        result = await self._run_single_operation(
            "cu-save", *(str(mask) for mask in masks), timeout=660,
        )
        target = f"saved-{active_cus}cu:{'-'.join(f'{mask:02x}' for mask in masks)}"
        return self._record_action("cu", target, result)

    async def install_cu_service(self) -> dict:
        result = await self._run_single_operation("cu-service", "install", timeout=240)
        return self._record_action("cu", "service-install", result)

    async def remove_cu_service(self) -> dict:
        result = await self._run_single_operation("cu-service", "remove", timeout=90)
        return self._record_action("cu", "service-remove", result)

    async def apply_system_fan_preset(self, preset: str) -> dict:
        if preset not in FAN_PRESETS:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported system-fan preset.")
        args = self._fan_preset_args(preset, self._last_status or {})
        result = await self._run_single_operation(*args, timeout=30)
        return self._record_action("fan", preset, result)

    async def resume_fan_service(self) -> dict:
        """Hand the headers this panel took back to the desktop's fan service
        (protocol 19's "fan-resume"; a change made on the desktop stays)."""
        result = await self._run_single_operation("fan-resume", timeout=30)
        return self._record_action("fan", "resume", result)

    async def apply_fan_channel(self, channel: int, target: int | str) -> dict:
        """Apply one temporary setting without exposing a generic root argv."""
        if isinstance(channel, bool) or type(channel) not in {int, str}:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported Quick Access fan channel.")
        try:
            normalized_channel = int(channel)
        except (TypeError, ValueError, OverflowError):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported Quick Access fan channel.")
        if str(normalized_channel) != str(channel) or normalized_channel not in FAN_CHANNELS:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported Quick Access fan channel.")

        if target == "automatic":
            normalized_target = "automatic"
        else:
            if isinstance(target, bool) or type(target) not in {int, str}:
                return _failure("QUICK_ACCESS_INVALID_REQUEST", "Fan speed must be Automatic or 20–100%.")
            try:
                percent = int(target)
            except (TypeError, ValueError, OverflowError):
                return _failure("QUICK_ACCESS_INVALID_REQUEST", "Fan speed must be Automatic or 20–100%.")
            if str(percent) != str(target) or not FAN_MIN_PERCENT <= percent <= FAN_MAX_PERCENT:
                return _failure("QUICK_ACCESS_INVALID_REQUEST", "Fan speed must be Automatic or 20–100%.")
            normalized_target = str(percent)

        result = await self._run_single_operation(
            "fan-channel", str(normalized_channel), normalized_target, timeout=30,
        )
        return self._record_action("fan", f"pwm{normalized_channel}:{normalized_target}", result)

    @staticmethod
    def _cpu_value(value: int, allowed: tuple[int, ...], label: str) -> int:
        if isinstance(value, bool) or type(value) not in {int, str}:
            raise ValueError(f"Unsupported CPU {label}.")
        try:
            normalized = int(value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"Unsupported CPU {label}.") from exc
        if str(normalized) != str(value) or normalized not in allowed:
            raise ValueError(f"Unsupported CPU {label}.")
        return normalized

    async def apply_cpu_tuning(
        self, frequency: int, vid: int, temperature: int = CPU_DEFAULT_TEMPERATURE
    ) -> dict:
        try:
            frequency = self._cpu_value(frequency, CPU_FREQUENCIES, "frequency")
            vid = self._cpu_value(vid, CPU_VIDS, "maximum VID")
            temperature = self._cpu_value(temperature, CPU_TEMPERATURES, "thermal limit")
        except ValueError as exc:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", str(exc))
        # The default cap keeps the two-argument call an older helper accepts.
        cap = () if temperature == CPU_DEFAULT_TEMPERATURE else (str(temperature),)
        result = await self._run_single_operation(
            "cpu-detect", str(frequency), str(vid), *cap, timeout=920,
        )
        return self._record_action("cpu", f"detect-{frequency}:{vid}:{temperature}", result)

    async def apply_cpu_scale(self, frequency: int, scale: int) -> dict:
        try:
            frequency = self._cpu_value(frequency, CPU_FREQUENCIES, "frequency")
            scale = self._cpu_value(scale, CPU_SCALES, "scale")
        except ValueError as exc:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", str(exc))
        result = await self._run_single_operation(
            "cpu-scale", str(frequency), str(scale), timeout=620,
        )
        return self._record_action("cpu", f"manual-{frequency}:{scale}", result)

    async def install_cpu_service(self) -> dict:
        # The root CPU helper, not Decky's process memory, validates that the
        # detector result is protected, exact, applied live and from this boot.
        result = await self._run_single_operation(
            "cpu-service", "install", timeout=180,
        )
        return self._record_action("cpu", "service-install-detected", result)

    async def remove_cpu_service(self) -> dict:
        result = await self._run_single_operation(
            "cpu-service", "remove", timeout=90,
        )
        return self._record_action("cpu", "service-remove", result)

    async def apply_vram_size(self, size_mb: int) -> dict:
        """Write one VRAM (UMA_SIZE) preset to CMOS. Activates on next reboot."""
        if isinstance(size_mb, bool) or type(size_mb) not in {int, str}:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported VRAM size.")
        try:
            normalized = int(size_mb)
        except (TypeError, ValueError, OverflowError):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported VRAM size.")
        if (
            str(normalized) != str(size_mb)
            or normalized not in VRAM_SIZE_PRESETS_MB
            or normalized in VRAM_SIZE_BLOCKED_MB
        ):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported VRAM size.")
        result = await self._run_single_operation("vram-apply", str(normalized), timeout=30)
        return self._record_action("vram", str(normalized), result)

    async def ttm_state(self) -> dict:
        """The GPU memory limit, as the desktop's system-setup helper reports it.

        Read-only and outside both write locks, like gddr6_sensors(): on
        Bazzite it asks rpm-ostree for the next deployment's arguments, which
        takes a moment and must not hold up the status poll. Desktop and panel
        read the same state, so a limit set from either shows up in both.
        """
        return await asyncio.to_thread(self._run, "ttm-status", timeout=70)

    async def apply_ttm_limit(self, value: int | str) -> dict:
        """Set the GPU memory limit for the next boot (8/10/12/14 GiB) or remove it."""
        if isinstance(value, bool) or type(value) not in {int, str}:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU memory limit.")
        normalized = str(value).strip().lower()
        if normalized not in TTM_CHOICES:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU memory limit.")
        # rpm-ostree writes a whole new deployment on Bazzite.
        result = await self._run_single_operation("ttm-apply", normalized, timeout=260)
        return self._record_action("ttm", normalized, result)

    async def boot_parameters(self) -> dict:
        return await asyncio.to_thread(self._run, "boot-status", timeout=55)

    async def set_boot_parameter(self, kind: str, option: str, value: str) -> dict:
        if (
            not isinstance(kind, str) or kind not in {"switch", "value", "smt-live"}
            or not isinstance(option, str) or not re.fullmatch(r"[a-zA-Z0-9_.=-]{1,80}", option)
            and not (kind == "switch" and option == "lsm=landlock,lockdown,yama,integrity,apparmor,bpf")
            or not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9,]{0,64}", value)
            or (kind in {"switch", "smt-live"} and value not in {"on", "off"})
            or (kind == "smt-live" and option != "smt")
        ):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Invalid boot parameter.")
        action = "boot-smt-live" if kind == "smt-live" else ("boot-option" if kind == "switch" else "boot-value")
        result = await self._run_single_operation(action, option, value, timeout=400)
        return self._record_action("boot-parameters", option, result)

    # ------------------------------------------------------------ per game
    def _game_store_path(self) -> pathlib.Path:
        return self._settings_dir / GAME_PROFILES_FILENAME

    def _public_games(self, store: dict) -> dict:
        session = store.get("session")
        games = sorted(
            ({"app_id": app_id, **entry} for app_id, entry in store["games"].items()),
            key=lambda entry: str(entry.get("name") or "").lower(),
        )
        return {
            "ok": True,
            "enabled": bool(store.get("enabled")),
            "games": games,
            "session": (
                {"app_id": session["app_id"], "name": session["name"], "applied": session["applied"]}
                if session else None
            ),
        }

    async def game_profiles(self) -> dict:
        store = await asyncio.to_thread(_load_game_store, self._game_store_path())
        return self._public_games(store)

    async def save_game_profile(self, app_id: int | str, name: str, gpu: str | None, fan: str | None) -> dict:
        key = _app_id(app_id)
        if key is None:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported game id.")
        gpu = gpu or None
        fan = fan or None
        if gpu is not None and gpu not in GPU_PROFILES:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported GPU Quick Access profile.")
        if fan is not None and fan not in GAME_FAN_PRESETS:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported system-fan preset.")
        entry = _game_entry({"name": name, "gpu": gpu, "fan": fan})
        if entry is None:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Choose a GPU profile or a fan preset for this game.")
        async with self._game_lock:
            path = self._game_store_path()
            store = await asyncio.to_thread(_load_game_store, path)
            if key not in store["games"] and len(store["games"]) >= MAX_GAME_PROFILES:
                return _failure("QUICK_ACCESS_GAME_PROFILES", "The per-game profile list is full. Remove a game first.")
            store["games"][key] = entry
            await asyncio.to_thread(_save_game_store, path, store)
        decky.logger.info("BC250 game profile saved app=%s gpu=%s fan=%s", key, gpu, fan)
        return self._public_games(store)

    async def remove_game_profile(self, app_id: int | str) -> dict:
        key = _app_id(app_id)
        if key is None:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported game id.")
        async with self._game_lock:
            path = self._game_store_path()
            store = await asyncio.to_thread(_load_game_store, path)
            store["games"].pop(key, None)
            await asyncio.to_thread(_save_game_store, path, store)
        return self._public_games(store)

    async def set_game_profiles_enabled(self, enabled: bool) -> dict:
        if type(enabled) is not bool:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported per-game profile request.")
        async with self._game_lock:
            path = self._game_store_path()
            store = await asyncio.to_thread(_load_game_store, path)
            store["enabled"] = enabled
            await asyncio.to_thread(_save_game_store, path, store)
        return self._public_games(store)

    async def game_started(self, app_id: int | str, name: str = "", refresh: bool = False) -> dict:
        """Apply the game's saved GPU profile and fan preset, remembering what
        they replaced so ``game_stopped`` can put it back.

        ``refresh`` re-applies a profile the player just edited while that
        game runs: the board goes back to what it was first, then takes the
        new choice, so the remembered state stays the pre-game one.
        """
        key = _app_id(app_id)
        if key is None or type(refresh) is not bool:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported game id.", applied=False)
        async with self._game_lock:
            path = self._game_store_path()
            store = await asyncio.to_thread(_load_game_store, path)
            session = store.get("session")
            if session and session["app_id"] == key and not refresh:
                # Decky reloaded mid-game, or the notice came twice.
                return {"ok": True, "applied": False, "reason": "already-applied"}
            if session:
                # The previous game never reported its end: put the board
                # back before this one takes it.
                await self._restore_game_session(store)
            entry = store["games"].get(key)
            if not store.get("enabled") or entry is None:
                return {"ok": True, "applied": False, "reason": "no-profile"}
            if self._operation_lock.locked():
                return _failure(
                    "QUICK_ACCESS_BUSY",
                    "A BC250 operation is still running; this game's profile was not applied.", applied=False,
                )
            async with self._operation_lock, self._helper_lock:
                result = await asyncio.to_thread(
                    self._apply_game_profile, key, _game_name(name) or str(entry["name"]), entry,
                )
            store["session"] = result.pop("session")
            await asyncio.to_thread(_save_game_store, path, store)
            return result

    async def game_stopped(self, app_id: int | str) -> dict:
        key = _app_id(app_id)
        if key is None:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported game id.", restored=False)
        async with self._game_lock:
            store = await asyncio.to_thread(_load_game_store, self._game_store_path())
            session = store.get("session")
            if not session or session["app_id"] != key:
                return {"ok": True, "restored": False}
            return await self._restore_game_session(store)

    async def _restore_game_session(self, store: dict) -> dict:
        session = store["session"]
        # Waits behind a board operation already running rather than skip:
        # leaving the game's profile on after the game is the worse outcome.
        async with self._operation_lock, self._helper_lock:
            result = await asyncio.to_thread(self._restore_game_state, session)
        if result.get("ok") is not False:
            store["session"] = None
            await asyncio.to_thread(_save_game_store, self._game_store_path(), store)
        return result

    def _apply_game_profile(self, app_id: str, name: str, entry: dict) -> dict:
        status = self._verified_status()
        if status.get("ok") is False:
            return {
                "ok": False, "applied": False, "error": status.get("error"),
                "error_code": status.get("error_code"), "session": None,
            }
        self._decorate_status(status)
        self._shared_fan_profiles(status)
        gpu_key, safe_point = _current_gpu_choice(status)
        live_fan = status.get("system_fan_preset")
        snapshot = {
            "gpu": gpu_key,
            "gpu_safe_point": safe_point,
            "fan": live_fan if live_fan in GAME_FAN_PRESETS else None,
            "fan_service": status.get("system_fan_policy") is True,
            "fan_percent": round(status["system_fan_duty"] * 100 / 255)
            if type(status.get("system_fan_duty")) is int else None,
        }
        applied: dict[str, str | None] = {"gpu": None, "fan": None}
        errors: list[str] = []
        codes: list[str] = []
        if entry.get("gpu") and entry["gpu"] != gpu_key:
            result = self._record_action("gpu", f"game-{entry['gpu']}", self._note_gpu_write(self._run("gpu-profile", str(entry["gpu"]), timeout=30)))
            if result.get("ok") is False:
                errors.append(str(result.get("error") or "GPU profile failed."))
                codes.append(str(result.get("error_code") or ""))
            else:
                applied["gpu"] = str(entry["gpu"])
        fan = entry.get("fan")
        fan_args = self._fan_preset_args(fan, status) if fan else ()
        needs_fan_change = fan != snapshot["fan"] or (len(fan_args) == 3 and int(fan_args[2]) != snapshot["fan_percent"])
        if fan and needs_fan_change:
            result = self._record_action("fan", f"game-{fan}", self._run(*fan_args, timeout=30))
            if result.get("ok") is False:
                errors.append(str(result.get("error") or "Fan preset failed."))
                codes.append(str(result.get("error_code") or ""))
            else:
                applied["fan"] = str(entry["fan"])
        session = (
            {"app_id": app_id, "name": name, "snapshot": snapshot, "applied": applied}
            if applied["gpu"] or applied["fan"] else None
        )
        return {
            "ok": not errors, "applied": session is not None, "name": name,
            "gpu": applied["gpu"], "fan": applied["fan"],
            "error": " ".join(errors), "error_code": codes[0] if codes else "", "session": session,
        }

    def _restore_game_state(self, session: dict) -> dict:
        snapshot = _game_snapshot(session.get("snapshot"))
        applied = session.get("applied") or {}
        errors: list[str] = []
        codes: list[str] = []
        status = self._verified_status()
        if status.get("ok") is False:
            return {
                "ok": False, "restored": False, "name": session.get("name", ""),
                "error": status.get("error"), "error_code": status.get("error_code"),
            }
        operations: list[tuple[str, tuple[str, ...]]] = []
        if applied.get("gpu"):
            if snapshot["gpu"]:
                operations.append(("gpu", ("gpu-profile", str(snapshot["gpu"]))))
            elif snapshot["gpu_safe_point"]:
                operations.append(("gpu", ("gpu-safe-point", str(snapshot["gpu_safe_point"]))))
        if applied.get("fan"):
            if snapshot["fan_service"]:
                # The desktop's fan service follows its curve or preset again.
                operations.append(("fan", ("fan-resume",)))
            elif snapshot["fan"]:
                operations.append(("fan", self._fan_preset_args(str(snapshot["fan"]), status, snapshot.get("fan_percent"))))
            else:
                # The fans ran on a custom duty set elsewhere: the safe
                # return is the board's own automatic control.
                operations.append(("fan", ("fan-system", "automatic")))
        for module, arguments in operations:
            result = self._run(*arguments, timeout=30)
            if module == "gpu":
                self._note_gpu_write(result)
            result = self._record_action(module, f"restore-{arguments[-1]}", result)
            if result.get("ok") is False:
                errors.append(str(result.get("error") or "Restore failed."))
                codes.append(str(result.get("error_code") or ""))
        return {
            "ok": not errors, "restored": True, "name": session.get("name", ""),
            "error": " ".join(errors), "error_code": codes[0] if codes else "",
        }

    async def apply_saved_cpu_profile(self) -> dict:
        result = await self._run_single_operation("cpu-apply-saved", timeout=920)
        return self._record_action("cpu", "saved", result)

    # ---- BC-250 Native Sleep (movacx/bc250-native-sleep) ----
    _NATIVE_SLEEP_BIN = "/usr/local/bin/bc250-native-sleep"

    def _sleep_env(self) -> dict[str, str]:
        env = dict(os.environ)
        orig = env.pop("LD_LIBRARY_PATH_ORIG", None)
        if orig:
            env["LD_LIBRARY_PATH"] = orig
        else:
            env.pop("LD_LIBRARY_PATH", None)
        return env

    def _run_native_sleep(self, *args: str, timeout: int = 30) -> tuple[int, str]:
        binary = self._NATIVE_SLEEP_BIN
        if _superkeka_active():
            if args not in {("mode", "s3"), ("mode", "hibernate"), ("shutdown", "default"), ("shutdown", "wake")}:
                return 1, "Unsupported bc250-sleep action"
            if args == ("mode", "hibernate") and not pathlib.Path("/run/bc250-sleep/hib").is_file():
                return 1, "Hibernation is not ready"
            if args == ("mode", "s3") and _decky_firmware_info().get("version", "").lower() not in {"p3.0", "p3.00"}:
                return 1, "S3 requires BIOS P3.00"
            binary = "/etc/bc250-sleep/bc250-sleep"
        try:
            proc = subprocess.run(
                [binary, *args],
                capture_output=True,
                text=True,
                timeout=timeout,
                env=self._sleep_env(),
            )
            return proc.returncode, (proc.stdout + proc.stderr).strip()
        except (OSError, subprocess.TimeoutExpired) as exc:
            return 1, str(exc)

    async def sleep_status(self) -> dict:
        if _superkeka_active():
            if pathlib.Path("/etc/systemd/system/systemd-suspend.service.d/bc250-native-sleep.conf").exists():
                return {"ok": False, "error": "bc250-native-sleep / bc250-sleep conflict"}
            if not os.access("/etc/bc250-sleep/bc250-sleep", os.X_OK):
                return {"ok": False, "error": "bc250-sleep: missing executable"}
            return {
                "ok": True, "available": True, "installed": True, "provider": "superkeka",
                "mode": "hibernate" if _decky_read_text("/etc/bc250-sleep/mode") == "hibernate" else "s3",
                "shutdown_mode": "wake" if pathlib.Path(
                    "/etc/systemd/system/systemd-poweroff.service.d/bc250-sleep.conf"
                ).exists() else "default",
                "s3_ready": pathlib.Path("/run/bc250-sleep/ready").is_file(),
                "hibernate_ready": pathlib.Path("/run/bc250-sleep/hib").is_file(),
            }
        if not os.access(self._NATIVE_SLEEP_BIN, os.X_OK):
            return {
                "ok": True,
                "available": False,
                "installed": False,
                "problems": [],
            }
        code, out = await asyncio.to_thread(self._run_native_sleep, "status", "--json", timeout=20)
        if code != 0:
            return {
                "ok": False,
                "available": False,
                "installed": False,
                "error": out or "bc250-native-sleep status failed",
                "problems": [out] if out else [],
            }
        try:
            data = json.loads(out)
        except ValueError as exc:
            return {
                "ok": False,
                "available": False,
                "installed": False,
                "error": f"Invalid status JSON: {exc}",
                "problems": [],
            }
        data["ok"] = True
        data["available"] = True
        data["provider"] = "movacx"
        return data

    async def set_sleep_mode(self, mode: str) -> dict:
        mode = str(mode or "").strip().lower()
        if mode not in {"s3", "hibernate", "pause"}:
            return {"ok": False, "error": f"Unsupported sleep mode: {mode}"}
        code, out = await asyncio.to_thread(self._run_native_sleep, "mode", mode, timeout=20)
        return {"ok": code == 0, "mode": mode, "error": "" if code == 0 else (out or "Failed to set sleep mode")}

    async def set_sleep_shutdown_mode(self, mode: str) -> dict:
        mode = str(mode or "").strip().lower()
        if mode not in {"default", "wake"}:
            return {"ok": False, "error": f"Unsupported shutdown mode: {mode}"}
        code, out = await asyncio.to_thread(self._run_native_sleep, "shutdown", mode, timeout=30)
        return {"ok": code == 0, "shutdown_mode": mode, "error": "" if code == 0 else (out or "Failed to set shutdown mode")}

    async def set_sleep_hibernate_mode(self, mode: str) -> dict:
        mode = str(mode or "").strip().lower()
        if mode not in {"platform", "shutdown"}:
            return {"ok": False, "error": f"Unsupported hibernate disk mode: {mode}"}
        code, out = await asyncio.to_thread(self._run_native_sleep, "hibernate-mode", mode, timeout=20)
        return {"ok": code == 0, "hibernate_disk_mode": mode, "error": "" if code == 0 else (out or "Failed to set hibernate disk mode")}

    async def trigger_sleep(self) -> dict:
        def _do():
            try:
                proc = subprocess.run(["systemctl", "suspend"], capture_output=True, text=True, timeout=30, env=self._sleep_env())
                return proc.returncode, (proc.stdout + proc.stderr).strip()
            except (OSError, subprocess.TimeoutExpired) as exc:
                return 1, str(exc)
        code, out = await asyncio.to_thread(_do)
        return {"ok": True} if code == 0 else _failure("QUICK_ACCESS_OPERATION_FAILED", out or "Suspend failed")

    async def trigger_hibernate(self) -> dict:
        def _do():
            try:
                proc = subprocess.run(["systemctl", "hibernate"], capture_output=True, text=True, timeout=30, env=self._sleep_env())
                return proc.returncode, (proc.stdout + proc.stderr).strip()
            except (OSError, subprocess.TimeoutExpired) as exc:
                return 1, str(exc)
        code, out = await asyncio.to_thread(_do)
        return {"ok": True} if code == 0 else _failure("QUICK_ACCESS_OPERATION_FAILED", out or "Hibernate failed")

    async def trigger_pause(self) -> dict:
        if _superkeka_active():
            return _failure("QUICK_ACCESS_COMPONENT_MISSING", "Quick Pause requires bc250-native-sleep")
        if not os.access(self._NATIVE_SLEEP_BIN, os.X_OK):
            return _failure("QUICK_ACCESS_COMPONENT_MISSING", "bc250-native-sleep is not installed")
        try:
            subprocess.Popen(
                [self._NATIVE_SLEEP_BIN, "pause"],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
                close_fds=True,
                env=self._sleep_env(),
            )
            return {"ok": True}
        except OSError as exc:
            return _failure("QUICK_ACCESS_OPERATION_FAILED", str(exc) or "Quick Pause failed")

    async def trigger_wake(self) -> dict:
        code, out = await asyncio.to_thread(self._run_native_sleep, "wake", timeout=15)
        return {"ok": code == 0, "error": "" if code == 0 else (out or "Wake failed")}

    def _community_home(self) -> pathlib.Path:
        home = getattr(decky, "DECKY_USER_HOME", "") or os.environ.get("HOME") or str(pathlib.Path.home())
        return pathlib.Path(home)

    async def couch_memory(self, action: str = "status", profile: str = "") -> dict:
        result = await asyncio.to_thread(_couch_memory, self._community_home(), action, profile)
        return {"ok": True, **result}

    async def game_community_presets(
        self,
        app_id: int | str = "",
        name: str = "",
        refresh: bool = False,
    ) -> dict:
        key = _app_id(app_id) if str(app_id or "").strip() else ""
        if str(app_id or "").strip() and key is None:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported game id.")
        home = self._community_home()
        refresh_failed: list[str] = []
        if refresh:
            refresh_failed = await asyncio.to_thread(_refresh_community_catalogs, home)
        result = await asyncio.to_thread(_lookup_community_presets, key or "", _game_name(name), home)
        return {"ok": True, **result, "refresh_failed": refresh_failed}

    async def community_preset_transaction(
        self, app_id: int | str, account: str, action: str, data: dict | None = None,
    ) -> dict:
        key = _app_id(app_id)
        if key is None or action not in {"status", "begin", "commit", "abort"}:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "Unsupported preset transaction.")
        data = data or {}
        choice = data.get("choice")
        request = {k: data[k] for k in ("before", "after", "id", "restore") if k in data}
        if isinstance(choice, dict):
            value = {
                k: choice[k] for k in ("mastag_mode", "variant_index", "applied_variant", "scaler", "frame_generation") if k in choice
            }
            if "radv" in choice:
                value["radv"] = _sanitize_decky_radv(choice["radv"])
            request["choice"] = value
        request.update(action=action, account=account, appid=key)
        result = await asyncio.to_thread(_run_community_transaction, self._community_home(), request)
        if not result.get("ok"):
            return _failure("QUICK_ACCESS_INVALID_REQUEST", str(result.get("error") or "Preset transaction failed."))
        return result

    def _read_diagnostics(self) -> list[dict]:
        path = self._settings_dir / DIAGNOSTICS_FILENAME
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return []
        entries: list[dict] = []
        for line in lines:
            try:
                item = json.loads(line)
            except ValueError:
                continue
            if isinstance(item, dict):
                entries.append(item)
        entries.reverse()
        return entries

    async def diagnostics_list(self) -> dict:
        items = await asyncio.to_thread(self._read_diagnostics)
        return {"ok": True, "items": items}

    async def diagnostics_clear(self) -> dict:
        path = self._settings_dir / DIAGNOSTICS_FILENAME
        def _clear():
            with self._diagnostic_lock:
                try:
                    path.unlink(missing_ok=True)
                except OSError as exc:
                    return _failure("QUICK_ACCESS_OPERATION_FAILED", str(exc))
            return {"ok": True}
        return await asyncio.to_thread(_clear)

    async def send_diagnostic_report(self, index: int = -1, at: float = -1.0) -> dict:
        items = await asyncio.to_thread(self._read_diagnostics)
        if not items:
            return _failure("QUICK_ACCESS_INVALID_REQUEST", "No diagnostic errors recorded.")
        send_all = index < 0 and at < 0
        selected = items[0]
        if at >= 0:
            match = next((entry for entry in items if entry.get("at") == at), None)
            if match is not None:
                selected = match
            elif 0 <= index < len(items):
                selected = items[index]
        elif 0 <= index < len(items):
            selected = items[index]

        def _send():
            import gzip
            import secrets
            import urllib.error
            import urllib.request
            from datetime import datetime

            report_id = f"R-{secrets.token_hex(4)}"
            code = str(selected.get("code") or "BC250-GENERAL-001")
            module = str(selected.get("module") or "decky")
            target = str(selected.get("target") or "")
            if send_all and len(items) > 1:
                error_text = "\n\n---\n\n".join(
                    f"[{idx + 1}/{len(items)}] {entry.get('module') or 'decky'} · "
                    f"{entry.get('code') or 'BC250-GENERAL-001'} ({entry.get('target') or '-'}):\n"
                    f"{entry.get('error') or ''}"
                    for idx, entry in enumerate(items[:20])
                )
                summary = f"Decky Quick Access · {len(items)} errors ({module}: {code})"
            else:
                error_text = str(selected.get("error") or "")
                summary = f"Decky Quick Access · {module} ({code})"
            where = f"{module}:{target}".strip(":")
            history = [
                {
                    "at": str(entry.get("at") or ""),
                    "code": str(entry.get("code") or ""),
                    "source": str(entry.get("module") or "decky"),
                    "title": str(entry.get("target") or ""),
                    "detail": str(entry.get("error") or "")[:400],
                }
                for entry in items[:40]
            ]
            os_rel = _decky_os_release()
            fw_info = _decky_firmware_info()
            sys_info = _decky_system_snapshot(os_rel, fw_info)
            try:
                plugin_version = str(json.loads((PLUGIN_ROOT / "package.json").read_text(encoding="utf-8")).get("version") or "2.0.3")
            except (OSError, ValueError):
                plugin_version = "2.0.3"
            try:
                from bc250cc.infrastructure.reports.problem_report import (
                    ErrorEvidence,
                    Report,
                    ReportError,
                    payload,
                    post_report,
                )

                document = payload(
                    Report(
                        id=report_id,
                        kind="problem",
                        summary=summary,
                        version=plugin_version,
                        opened_from="decky-quick-access",
                        area=module,
                        error=ErrorEvidence(
                            code=code,
                            title=summary,
                            what=error_text[:280],
                            where=where,
                            raw=error_text,
                        ),
                        history=history,
                        system=sys_info,
                        os_release=os_rel,
                        firmware=fw_info,
                    )
                )
                try:
                    post_report(document)
                    return {"ok": True, "id": report_id}
                except ReportError:
                    # Fall through to CA-aware / curl transport below (Decky Loader's
                    # bundled PyInstaller OpenSSL often lacks default CA bundle paths).
                    pass
            except ImportError:
                document = {
                    "schema": 2,
                    "id": report_id,
                    "kind": "problem",
                    "sent_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                    "summary": summary,
                    "app": {
                        "version": plugin_version,
                        "opened_from": "decky-quick-access",
                    },
                    "problem": {"area": module},
                    "error": {
                        "code": code,
                        "title": summary,
                        "what": error_text[:280],
                        "where": where,
                        "raw": error_text,
                    },
                    "history": history,
                    "system": sys_info,
                    "os_release": os_rel,
                    "firmware": fw_info,
                }
            url = "https://bc250-reports.report-endpoint.workers.dev/v1/reports"
            body = gzip.compress(json.dumps(document, ensure_ascii=False).encode("utf-8"))
            req = urllib.request.Request(url, data=body, method="POST")
            req.add_header("Content-Type", "application/json")
            req.add_header("User-Agent", "BC250-Control-Center")
            raw_answer = ""
            try:
                with urllib.request.urlopen(req, timeout=20, context=_https_ssl_context()) as resp:  # nosec B310
                    raw_answer = resp.read(65536).decode("utf-8", "replace")
            except urllib.error.HTTPError as exc:
                msg = "The report service is busy. Wait a minute and try again." if exc.code == 429 else f"The report service refused the report (HTTP {exc.code})."
                return _failure("QUICK_ACCESS_OPERATION_FAILED", msg)
            except (urllib.error.URLError, TimeoutError, OSError):
                curl_ok, curl_out = _curl_post_gzip(url, body, timeout=20)
                if not curl_ok:
                    return _failure("QUICK_ACCESS_OPERATION_FAILED", "The report service could not be reached. Check your network connection.")
                raw_answer = curl_out
            try:
                answer = json.loads(raw_answer)
            except ValueError:
                return _failure("QUICK_ACCESS_OPERATION_FAILED", "The report service returned an unreadable response.")
            if not (isinstance(answer, dict) and answer.get("ok") and answer.get("id") == report_id):
                return _failure("QUICK_ACCESS_OPERATION_FAILED", "The report service did not confirm the report.")
            return {"ok": True, "id": report_id}
        return await asyncio.to_thread(_send)


_CA_BUNDLE_CANDIDATES = (
    "/etc/ssl/certs/ca-certificates.crt",
    "/etc/pki/tls/certs/ca-bundle.crt",
    "/etc/ssl/ca-bundle.pem",
    "/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem",
    "/etc/ssl/cert.pem",
)


def _https_ssl_context():
    """Return an SSLContext backed by the host OS CA bundle (fixes Decky PyInstaller OpenSSL)."""
    import ssl

    for cafile in _CA_BUNDLE_CANDIDATES:
        if os.path.isfile(cafile):
            try:
                return ssl.create_default_context(cafile=cafile)
            except (OSError, ssl.SSLError):
                continue
    return ssl.create_default_context()


def _curl_post_gzip(url: str, body: bytes, *, timeout: int = 20) -> tuple[bool, str]:
    """Fallback HTTPS POST via system curl when Decky's bundled Python SSL cannot connect."""
    curl_bin = "/usr/bin/curl" if os.path.isfile("/usr/bin/curl") else "curl"
    try:
        completed = subprocess.run(
            [
                curl_bin, "-fsS", "--max-time", str(timeout),
                "-X", "POST",
                "-H", "Content-Type: application/json",
                "-H", "User-Agent: BC250-Control-Center",
                "--data-binary", "@-",
                url,
            ],
            input=body,
            capture_output=True,
            timeout=timeout + 5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return False, ""
    if completed.returncode != 0:
        return False, ""
    return True, completed.stdout[:65536].decode("utf-8", "replace")


def _decky_read_text(path: str, limit: int = 16384) -> str:
    try:
        with open(path, encoding="utf-8", errors="replace") as stream:
            return stream.read(limit).strip()
    except OSError:
        return ""


def _decky_os_release() -> dict[str, str]:
    info: dict[str, str] = {}
    raw = _decky_read_text("/etc/os-release") or _decky_read_text("/usr/lib/os-release")
    for line in raw.splitlines():
        key, sep, val = line.partition("=")
        if sep and key.strip() in {"ID", "ID_LIKE", "NAME", "PRETTY_NAME", "VERSION_ID", "VARIANT", "VARIANT_ID", "BUILD_ID"}:
            info[key.strip()] = val.strip().strip('"').strip("'")
    return info


def _decky_firmware_info() -> dict[str, str]:
    fw: dict[str, str] = {}
    for key, path in (
        ("board", "/sys/class/dmi/id/board_name"),
        ("vendor", "/sys/class/dmi/id/bios_vendor"),
        ("version", "/sys/class/dmi/id/bios_version"),
        ("date", "/sys/class/dmi/id/bios_date"),
    ):
        val = _decky_read_text(path, 256)
        if val:
            fw[key] = val
    return fw


def _superkeka_active() -> bool:
    return (
        _decky_os_release().get("ID", "").lower() in {"steamos", "bazzite", "cachyos", "cachy"}
        and pathlib.Path("/etc/systemd/system/systemd-suspend.service.d/bc250-sleep.conf").is_file()
    )


def _decky_native_sleep_summary() -> str:
    if _superkeka_active():
        return "superkeka/bc250-sleep · " + (_decky_read_text("/etc/bc250-sleep/mode", 64) or "s3")
    binary = pathlib.Path("/usr/local/bin/bc250-native-sleep")
    boot_unit = pathlib.Path("/etc/systemd/system/bc250-native-sleep-boot.service")
    dropin = pathlib.Path("/etc/systemd/system/systemd-suspend.service.d/bc250-native-sleep.conf")
    footprint = (binary.is_file(), boot_unit.is_file(), dropin.is_file())
    if not any(footprint):
        return "Not installed"
    if not all(footprint):
        return "Incomplete"
    mode = _decky_read_text("/etc/bc250-native-sleep/mode", 64).strip() or "s3"
    pm_loaded = pathlib.Path("/sys/module/bc250_pm").is_dir()
    mem_sleep = _decky_read_text("/sys/power/mem_sleep", 128)
    s3_ready = "[deep]" in mem_sleep or "deep" in mem_sleep.split()
    parts = [
        f"Installed ({mode})",
        f"S3 {'ready' if s3_ready else 'inactive'}",
        f"bc250_pm {'loaded' if pm_loaded else 'not loaded'}",
    ]
    if pathlib.Path("/etc/systemd/system/systemd-poweroff.service.d/bc250-native-sleep.conf").is_file():
        parts.append("S5 wake")
    return " · ".join(parts)


def _decky_system_snapshot(os_rel: dict[str, str], fw_info: dict[str, str]) -> dict[str, str]:
    import platform

    private_opt = re.compile(r"^(?:root|resume|cryptdevice|rd\.luks\.[a-z]+|luks\.[a-z]+|cryptkey|BOOT_IMAGE|initrd)=", re.I)
    cmdline_opts = " ".join(tok for tok in _decky_read_text("/proc/cmdline", 4096).split() if not private_opt.match(tok))
    threads = os.cpu_count() or 0
    return {
        "Operating system": os_rel.get("PRETTY_NAME") or os_rel.get("NAME") or os_rel.get("ID") or sys.platform,
        "Kernel": platform.release(),
        "Kernel options": cmdline_opts or "—",
        "BIOS": " · ".join(filter(None, (fw_info.get("version"), fw_info.get("date"), fw_info.get("board")))) or "—",
        "Processor": f"AMD BC-250 · {threads} threads" if threads else "AMD BC-250",
        "Native sleep": _decky_native_sleep_summary(),
        "Session": "Steam Game Mode (Decky)",
        "Python": platform.python_version(),
    }


_MASTAG_PRESETS_URL = (
    "https://github.com/MastaG/linux-cachyos-bc250/releases/download/bc250-game-presets/game-presets.json.gz"
)
_COMMUNITY_DB_URL = "https://raw.githubusercontent.com/Necrosiak/bc250-toolkit-decky/main/games_db.json"
_COMMUNITY_MAX_BYTES = 4 * 1024 * 1024
_RADV_KEY_RE = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")
_TOOL_PREFIXES = ("proton", "steam linux runtime", "steamworks common")


def _chown_like_home(path: pathlib.Path, home: pathlib.Path | None) -> None:
    if home is None or os.geteuid() != 0:
        return
    try:
        st = home.stat()
        os.chown(path, st.st_uid, st.st_gid)
    except OSError:
        pass


def _community_cache_dir(home: pathlib.Path | None = None) -> pathlib.Path:
    base = home if home is not None else pathlib.Path(os.environ.get("XDG_CACHE_HOME") or pathlib.Path.home() / ".cache")
    return base / ".cache" if home is not None else base


def _community_state_path(home: pathlib.Path | None = None) -> pathlib.Path:
    base = (home / ".config") if home is not None else pathlib.Path(os.environ.get("XDG_CONFIG_HOME") or pathlib.Path.home() / ".config")
    return base / "bc250-control-center" / "community_game_state.json"


def _load_community_state(home: pathlib.Path | None = None) -> dict:
    try:
        data = json.loads(_community_state_path(home).read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("games"), dict):
            return data
    except (OSError, ValueError):
        pass
    return {"version": 1, "games": {}}


def _desktop_credentials(home: pathlib.Path) -> dict:
    if os.geteuid() != 0:
        return {}
    user = pwd.getpwuid(home.stat().st_uid)
    if not user.pw_uid or pathlib.Path(user.pw_dir).resolve() != home.resolve():
        raise ValueError("Could not identify the desktop user.")
    return {"user": user.pw_uid, "group": user.pw_gid,
            "extra_groups": os.getgrouplist(user.pw_name, user.pw_gid)}


def _couch_memory(home: pathlib.Path, action: str, profile: str) -> dict:
    from platform import freedesktop_os_release

    cli = pathlib.Path("/usr/bin/couch250-ctl")
    release = freedesktop_os_release()
    grub = pathlib.Path("/boot/grub/grub.cfg")
    board = pathlib.Path("/sys/class/dmi/id/board_name")
    available = (release.get("ID") in {"cachyos", "cachy"} and grub.is_file() and cli.is_file()
                 and board.is_file() and board.read_text().strip() == "AMD BC-250"
                 and any(arg.startswith("BOOT_IMAGE=") for arg in pathlib.Path("/proc/cmdline").read_text().split()))
    if not available:
        if action == "status":
            return {"available": False}
        raise ValueError("Couch 250 requires CachyOS with GRUB and must be prepared from Desktop Mode.")
    creds = _desktop_credentials(home)
    runtime = f"/run/user/{creds.get('user', os.getuid())}"
    env = {"HOME": str(home), "PATH": os.defpath, "XDG_RUNTIME_DIR": runtime,
           "DBUS_SESSION_BUS_ADDRESS": f"unix:path={runtime}/bus"}

    def run(*args, timeout=8):
        result = subprocess.run((str(cli), *args), capture_output=True, text=True, stdin=subprocess.DEVNULL,
                                timeout=timeout, env=env, **creds)
        if result.returncode:
            raise ValueError(result.stderr.strip()[-500:] or "Couch 250 could not complete the operation.")
        return result.stdout

    if action == "apply" and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,31}", profile):
        run("apply", profile, timeout=120)
    elif action == "restore":
        run("restore", timeout=120)
    elif action != "status":
        raise ValueError("Unsupported Couch 250 operation.")
    return {"available": True, "status": json.loads(run("status", "--json")),
            "profiles": json.loads(run("list-profiles", "--json"))}


def _run_community_transaction(home: pathlib.Path, request: dict) -> dict:
    helper = PLUGIN_ROOT / "preset_files.py"
    if not helper.is_file():
        helper = PLUGIN_ROOT.parent.parent / "sdk/bc250cc/infrastructure/steam/preset_files.py"
    result = subprocess.run(
        ["/usr/bin/python3", "-I", str(helper), str(home)],
        input=json.dumps(request), capture_output=True, text=True, check=True, timeout=8,
        env={"HOME": str(home), "PATH": os.defpath}, **_desktop_credentials(home),
    )
    return json.loads(result.stdout)


def _sanitize_decky_radv(radv: object) -> dict | None:
    if not isinstance(radv, dict):
        return None
    match = str(radv.get("match") or "").strip()
    opts = radv.get("options")
    if not match or len(match) > 160 or any(ord(c) < 32 for c in match) or not isinstance(opts, dict):
        return None
    cleaned: dict[str, bool | int | str] = {}
    for k, v in opts.items():
        key = str(k).strip()
        if not _RADV_KEY_RE.match(key):
            continue
        if isinstance(v, bool) or isinstance(v, int):
            cleaned[key] = v
        elif isinstance(v, str) and len(v) <= 80 and not any(ord(c) < 32 for c in v):
            cleaned[key] = v
    return {"match": match, "options": cleaned} if cleaned else None


def _parse_community_blob(blob: bytes, *, compressed: bool) -> dict:
    import gzip
    import io
    import zlib

    if len(blob) > _COMMUNITY_MAX_BYTES:
        raise ValueError("The preset catalog is too large.")
    if compressed:
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(blob)) as stream:
                blob = stream.read(_COMMUNITY_MAX_BYTES + 1)
        except (OSError, EOFError, zlib.error) as exc:
            raise ValueError(f"Invalid gzip catalog: {exc}") from exc
    if len(blob) > _COMMUNITY_MAX_BYTES:
        raise ValueError("The preset catalog is too large.")
    data = json.loads(blob)
    if not isinstance(data, dict):
        raise ValueError("Invalid preset catalog.")
    if compressed and (data.get("schema") != 1 or not isinstance(data.get("games"), list)):
        raise ValueError("Unsupported MastaG preset catalog.")
    if not compressed and not isinstance(data.get("_meta"), dict):
        raise ValueError("Unsupported community catalog.")
    return data


def _read_community_file(path: pathlib.Path, *, compressed: bool) -> dict:
    try:
        with path.open("rb") as stream:
            return _parse_community_blob(stream.read(_COMMUNITY_MAX_BYTES + 1), compressed=compressed)
    except (OSError, ValueError):
        return {}


def _refresh_community_catalogs(home: pathlib.Path | None = None) -> list[str]:
    import tempfile
    import urllib.request

    cache_root = _community_cache_dir(home)
    folder = cache_root / "bc250-control-center"
    folder.mkdir(parents=True, exist_ok=True)
    _chown_like_home(cache_root, home)
    _chown_like_home(folder, home)
    failures: list[str] = []
    for filename, url, compressed in (
        ("mastag-game-presets.json.gz", _MASTAG_PRESETS_URL, True),
        ("community-game-presets.json", _COMMUNITY_DB_URL, False),
    ):
        temporary: pathlib.Path | None = None
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "BC250-Quick-Access/2.0"})
            with urllib.request.urlopen(req, timeout=8, context=_https_ssl_context()) as response:
                blob = response.read(_COMMUNITY_MAX_BYTES + 1)
            _parse_community_blob(blob, compressed=compressed)
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as stream:
                temporary = pathlib.Path(stream.name)
                stream.write(blob)
            _chown_like_home(temporary, home)
            temporary.replace(folder / filename)
        except (OSError, ValueError):
            failures.append("MastaG" if compressed else "Necrosiak")
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return failures


def _normalize_game_title(name: str) -> str:
    import unicodedata

    cleaned = re.sub(r"[™®©'’`]", "", str(name or "").lower()).replace("&", " and ")
    cleaned = "".join(c for c in unicodedata.normalize("NFKD", cleaned) if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^0-9a-z]+", " ", cleaned).split())


def _decky_applies_to_amd(when: object) -> bool:
    if not isinstance(when, dict):
        return True
    gpu = str(when.get("gpu") or "").strip().lower()
    if not gpu:
        return True
    tokens = {part.strip() for part in gpu.split(",") if part.strip()}
    return not tokens or "amd" in tokens


def _decky_mastag_details(entry: dict) -> dict:
    compat = str(entry.get("compat") or "working").strip().lower()
    raw_proxy = entry.get("proxy")
    proxies = [str(p).strip()[:40] for p in (raw_proxy if isinstance(raw_proxy, list) else []) if isinstance(p, str) and p.strip()][:6]
    fg_advice: list[dict[str, str]] = []
    if isinstance(entry.get("notes"), list):
        for item in entry["notes"]:
            if isinstance(item, dict) and isinstance(item.get("fg_advice"), dict):
                fg = item["fg_advice"]
                if _decky_applies_to_amd(fg.get("when")):
                    when = fg.get("when") if isinstance(fg.get("when"), dict) else {}
                    fg_advice.append({
                        "advice": str(fg.get("advice") or "")[:60],
                        "input": str(fg.get("input") or "")[:40],
                        "upscaler_input": str(when.get("upscaler_input") or "")[:40],
                    })
    settings_detail: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    if isinstance(entry.get("settings"), list):
        for item in entry["settings"]:
            if not isinstance(item, dict) or not isinstance(item.get("key"), str):
                continue
            if not _decky_applies_to_amd(item.get("when")):
                continue
            key = item["key"].strip()[:80]
            val = str(item.get("value") if item.get("value") is not None else "").strip()[:60]
            if key and (key, val) not in seen:
                seen.add((key, val))
                settings_detail.append({"key": key, "value": val})
            if len(settings_detail) >= 12:
                break
    return {
        "compat": compat,
        "proxy": proxies,
        "fg_advice": fg_advice,
        "has_frame_gen": any(x.get("advice") == "works" for x in fg_advice),
        "settings_detail": settings_detail,
        "settings": [x["key"] for x in settings_detail],
    }


def _summarize_community_entry(row: dict, *, index: int = 0, base: dict | None = None) -> dict:
    fields = ("label", "stability", "compat_tool", "proton", "proton_branch", "proton_note", "launch_options", "notes", "tested_on")
    result: dict[str, object] = {"index": index}
    for key in fields:
        val = row.get(key)
        if not isinstance(val, str) and base is not None and key in {"notes", "tested_on", "proton_note", "proton_branch"}:
            val = base.get(key)
        if isinstance(val, str) and val.strip():
            result[key] = val.strip()[:2000]
    if "label" not in result:
        result["label"] = "Recommended" if index == 0 else f"Option {index + 1}"
    req_src = row.get("requires") if isinstance(row.get("requires"), dict) else (base.get("requires") if base else None)
    if isinstance(req_src, dict):
        reqs = {
            key: value
            for key, value in req_src.items()
            if key in {"uma_min_mb", "gttsize", "note"} and type(value) in {str, int}
        }
        if reqs:
            result["requires"] = reqs
    radv = _sanitize_decky_radv(row.get("radv"))
    if radv:
        result["radv"] = radv
    return result


def _steam_libraries(home: pathlib.Path | None) -> list[pathlib.Path]:
    if home is None:
        return []
    candidates = (
        home / ".local/share/Steam",
        home / ".steam/steam",
        home / ".steam/root",
        home / ".var/app/com.valvesoftware.Steam/.local/share/Steam",
    )
    libraries: list[pathlib.Path] = []
    for cand in candidates:
        try:
            root = cand.resolve()
        except OSError:
            continue
        if not (root / "steamapps").is_dir():
            continue
        if root not in libraries:
            libraries.append(root)
        vdf = root / "steamapps" / "libraryfolders.vdf"
        if vdf.is_file():
            try:
                raw = vdf.read_text(encoding="utf-8", errors="replace")
                for p in re.findall(r'"path"\s+"([^"]+)"', raw):
                    lib = pathlib.Path(p.replace("\\\\", "\\"))
                    if (lib / "steamapps").is_dir() and lib not in libraries:
                        libraries.append(lib)
            except OSError:
                pass
    return libraries


def _discover_installed_steam_games(home: pathlib.Path | None) -> list[dict[str, str]]:
    found: dict[str, dict[str, str]] = {}
    for lib in _steam_libraries(home):
        for manifest in sorted((lib / "steamapps").glob("appmanifest_*.acf")):
            try:
                txt = manifest.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            m_id = re.search(r'"appid"\s+"([0-9]+)"', txt, re.IGNORECASE)
            m_name = re.search(r'"name"\s+"([^"]+)"', txt, re.IGNORECASE)
            if not m_id or not m_name:
                continue
            aid, gname = m_id.group(1), m_name.group(1)
            if not gname.lower().startswith(_TOOL_PREFIXES):
                found.setdefault(aid, {"app_id": aid, "name": gname})
    return sorted(found.values(), key=lambda g: g["name"].lower())


_VALVE_PROTON_APPS = {
    "1493710": "proton_experimental",
    "2180100": "proton_hotfix",
    "2805730": "proton_9",
    "3658110": "proton_10",
    "4628710": "proton_11",
}


def _installed_valve_proton(home: pathlib.Path) -> list[str]:
    installed: set[str] = set()
    for library in _steam_libraries(home):
        apps = library / "steamapps"
        for appid, name in _VALVE_PROTON_APPS.items():
            if name in installed:
                continue
            try:
                text = (apps / f"appmanifest_{appid}.acf").read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            flags = re.search(r'"StateFlags"\s+"([0-9]+)"', text, re.IGNORECASE)
            install = re.search(r'"installdir"\s+"([^"/\\]+)"', text, re.IGNORECASE)
            if not flags or not (int(flags[1]) & 4) or not install or install[1] in {".", ".."}:
                continue
            root = apps / "common" / install[1]
            if (root / "toolmanifest.vdf").is_file() and (root / "proton").is_file():
                installed.add(name)
    return [name for name in _VALVE_PROTON_APPS.values() if name in installed]


def _lookup_community_presets(app_id: str, name: str = "", home: pathlib.Path | None = None) -> dict:
    cache = _community_cache_dir(home)
    copies = (
        _read_community_file(cache / "bc250-fsr4/game-presets.json.gz", compressed=True),
        _read_community_file(cache / "bc250-control-center/mastag-game-presets.json.gz", compressed=True),
    )
    mastag = max(copies, key=lambda data: str(data.get("generated", "")))
    community = _read_community_file(cache / "bc250-control-center/community-game-presets.json", compressed=False)
    mastag_games = mastag.get("games") if isinstance(mastag.get("games"), list) else []
    community_count = sum(1 for k, v in community.items() if not str(k).startswith("_") and isinstance(v, dict))
    counts = {"mastag": len(mastag_games), "community": community_count}

    ids_idx: dict[str, dict] = {}
    titles_idx: dict[str, dict] = {}
    for item in mastag_games:
        if not isinstance(item, dict) or not isinstance(item.get("match"), dict):
            continue
        match = item["match"]
        for s_id in (match.get("steam") if isinstance(match.get("steam"), list) else ()):
            if isinstance(s_id, str) and s_id.strip():
                ids_idx.setdefault(s_id.strip(), item)
        for t_val in (match.get("title") if isinstance(match.get("title"), list) else ()):
            if isinstance(t_val, str) and t_val.strip():
                titles_idx.setdefault(_normalize_game_title(t_val), item)

    state = _load_community_state(home)
    saved_games = state.get("games") if isinstance(state.get("games"), dict) else {}

    tool_names = ("proton-cachyos-native-bc250", "proton-cachyos-slr-bc250", "protonge-latest-bc250")
    base = home or pathlib.Path.home()
    directories = (
        pathlib.Path("/usr/share/steam/compatibilitytools.d"),
        base / ".steam/root/compatibilitytools.d",
        base / ".steam/steam/compatibilitytools.d",
        base / ".local/share/Steam/compatibilitytools.d",
        base / ".var/app/com.valvesoftware.Steam/data/Steam/compatibilitytools.d",
        base / ".var/app/com.valvesoftware.Steam/.local/share/Steam/compatibilitytools.d",
    )
    installed_mastag_tools = [tool for tool in tool_names
                              if any((directory / tool / "compatibilitytool.vdf").is_file()
                                     for directory in directories)]
    graphics_available = bool(installed_mastag_tools)
    installed = _discover_installed_steam_games(home)
    installed_matches: list[dict] = []
    for inst in installed:
        aid = inst["app_id"]
        gname = inst["name"]
        m_hit = ids_idx.get(aid) or titles_idx.get(_normalize_game_title(gname))
        c_hit = community.get(aid) if isinstance(community.get(aid), dict) else None
        if not m_hit and not c_hit and not graphics_available:
            continue
        rec = saved_games.get(aid) if isinstance(saved_games.get(aid), dict) else {}
        installed_matches.append({
            "app_id": aid,
            "name": gname,
            "mastag": bool(m_hit),
            "community_count": (1 + len(c_hit.get("configs") or ())) if isinstance(c_hit, dict) else 0,
            "applied_variant": rec.get("applied_variant"),
            "has_radv": bool(rec.get("radv")),
            "mastag_mode": rec.get("mastag_mode", "automatic"),
        })

    if not name and app_id:
        for item in installed_matches:
            if item["app_id"] == app_id:
                name = item["name"]
                break
        if not name and isinstance(community.get(app_id), dict):
            name = str(community[app_id].get("name") or "")

    norm_title = _normalize_game_title(name) if name else ""
    entry = ids_idx.get(app_id) or (titles_idx.get(norm_title) if norm_title else None)
    other = community.get(app_id) if app_id and isinstance(community.get(app_id), dict) else None

    mastag_details = _decky_mastag_details(entry) if isinstance(entry, dict) else None
    settings = mastag_details["settings"] if mastag_details else []

    community_rows: list[dict] = []
    if isinstance(other, dict):
        community_rows.append(_summarize_community_entry(other, index=0))
        configs = other.get("configs")
        if isinstance(configs, list):
            for idx, cfg in enumerate(configs[:8], start=1):
                if isinstance(cfg, dict):
                    community_rows.append(_summarize_community_entry(cfg, index=idx, base=other))

    saved_cur = saved_games.get(app_id) if app_id and isinstance(saved_games.get(app_id), dict) else {}
    suggested_tools = {row["compat_tool"] for row in community_rows if row.get("compat_tool")}
    valve_tools = _installed_valve_proton(base) if app_id else []
    coach_tools = list(dict.fromkeys((*installed_mastag_tools, *valve_tools)))
    for tool in sorted(suggested_tools - set(coach_tools)):
        if re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,119}", tool) and any(
            (directory / tool / "compatibilitytool.vdf").is_file() for directory in directories
        ):
            coach_tools.append(tool)
    return {
        "loaded": bool(mastag or community or graphics_available),
        "found": bool(entry or community_rows or (graphics_available and any(x["app_id"] == app_id for x in installed))),
        "graphics_supported": bool(entry or graphics_available),
        "coach_graphics": graphics_available,
        "coach_proton": coach_tools,
        "coach_mastag": installed_mastag_tools,
        "installed_game": any(row["app_id"] == app_id for row in installed),
        "app_id": app_id,
        "name": name,
        "mastag": bool(entry),
        "mastag_details": mastag_details,
        "settings": settings,
        "community": community_rows,
        "counts": counts,
        "installed_matches": installed_matches[:80],
        "current": {
            "mastag_mode": saved_cur.get("mastag_mode", "automatic"),
            "applied_variant": saved_cur.get("applied_variant"),
            "variant_index": saved_cur.get("variant_index"),
            "radv": saved_cur.get("radv"),
        },
    }


# Every public coroutine is a Decky RPC. Wrapping them here rather than one by
# one means a new RPC cannot forget its diagnosis.
for _name, _method in list(vars(Plugin).items()):
    if not _name.startswith("_") and inspect.iscoroutinefunction(_method):
        setattr(Plugin, _name, _diagnosed(_method))
