"""Read-only VRM availability for support and presentation."""

from bc250cc.infrastructure.telemetry.vrm_telemetry_reader import (
    kernel_vrm_driver_present,
    sondear_telemetria_vrm,
)

__all__ = ["kernel_vrm_driver_present", "sondear_telemetria_vrm"]
