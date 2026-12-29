"""Read-only telemetry and service state for settings interfaces."""

from bc250cc.infrastructure.accessories import vram_sensor, vrm_sensor
from bc250cc.infrastructure.gpu.governors.governor_conflicts import (
    normalize_governor_preference as normalize_governor_preference,
)
from bc250cc.infrastructure.ipc.init_services import SystemdUserService
from bc250cc.infrastructure.telemetry.apu_telemetry_service import (
    apu_telemetry_state as apu_telemetry_state,
)
from bc250cc.infrastructure.telemetry.gddr6_memory_temp_repository import (
    board_bios_version as board_bios_version,
)
from bc250cc.infrastructure.telemetry.gddr6_memory_temp_repository import (
    gddr6_firmware_supported as gddr6_firmware_supported,
)


def sensor_driver_inventory(family: str) -> dict:
    return {"vrm_sensor": vrm_sensor.inventory(family), "vram_sensor": vram_sensor.inventory(family)}


def user_service_command(*arguments, timeout):
    return SystemdUserService().command(*arguments, timeout=timeout)
