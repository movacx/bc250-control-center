"""Passive amdgpu clock readings; configured OD limits are not telemetry."""

import re
from pathlib import Path

from bc250cc.domain.telemetry import BC250_GPU_CLOCK_MAX_MHZ

_ACTIVE_DPM_RE = re.compile(r"(?im)^\s*\d+:\s*(\d+)\s*MHz\s*\*\s*$")


def _dpm_sclk_shifted(device_path: Path) -> bool:
    """True when pp_dpm_sclk exposes a shifted 8-core SmuMetrics_t reading."""
    try:
        text = (device_path / "pp_dpm_sclk").read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    matches = _ACTIVE_DPM_RE.findall(text)
    if len(matches) != 1:
        return False
    try:
        return int(matches[0]) > BC250_GPU_CLOCK_MAX_MHZ
    except ValueError:
        return False


def _is_bind_mounted_overlay(sensor: Path, anchor: Path) -> bool:
    """True when Cyan's fix-freq tmpfs file is bind-mounted over sysfs freq1_input."""
    try:
        return sensor.stat().st_dev != anchor.stat().st_dev
    except OSError:
        return False


def read_hwmon_clock_mhz(device):
    if device is None:
        return None
    device_path = Path(device)
    shifted = _dpm_sclk_shifted(device_path)
    max_hz = BC250_GPU_CLOCK_MAX_MHZ * 1_000_000
    for hwmon in sorted((device_path / "hwmon").glob("hwmon*")):
        try:
            name_file = hwmon / "name"
            if name_file.read_text().strip() != "amdgpu":
                continue
            inputs = []
            for label in sorted(hwmon.glob("freq*_label")):
                if label.read_text().strip().lower() in {"sclk", "gfxclk"}:
                    inputs.append(label.with_name(label.name.replace("_label", "_input")))
            # The amdgpu ABI uses freq1 for SCLK even on kernels without labels.
            if not (hwmon / "freq1_label").exists():
                inputs.append(hwmon / "freq1_input")
            for sensor in inputs:
                if shifted and not _is_bind_mounted_overlay(sensor, name_file):
                    continue
                try:
                    hz = int(sensor.read_text().strip())
                    if 100_000_000 <= hz <= max_hz:
                        return round(hz / 1_000_000)
                except (OSError, ValueError):
                    continue
        except OSError:
            continue
    return None
