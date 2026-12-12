// SPDX-License-Identifier: GPL-2.0-only
//! Zero-copy Seqlock telemetry layout shared via `/run/bc250d/telemetry.shm`.
//! Layout is fixed `#[repr(C)]` (4096 bytes) so Python (`mmap` + `struct`),
//! Rust (`bc250ctl`), and any future native frontend read snapshots in ~5 us
//! without syscalls or locks.

use std::sync::atomic::AtomicU64;

pub const TELEMETRY_MAGIC: u32 = 0x4243_5431; // "BCT1"
pub const TELEMETRY_VERSION: u32 = 1;
pub const TELEMETRY_SHM_SIZE: usize = 4096;
pub const SHM_PATH: &str = "/run/bc250d/telemetry.shm";
pub const SOCKET_PATH: &str = "/run/bc250d.sock";

/// Sentinel for unavailable signed/unsigned metrics.
pub const I32_UNAVAILABLE: i32 = i32::MIN;
pub const U32_UNAVAILABLE: u32 = u32::MAX;

#[repr(C)]
pub struct TelemetryHeader {
    pub magic: u32,
    pub version: u32,
    pub seq: AtomicU64,          // Even = stable, Odd = writer active
    pub updated_unix_ms: u64,
    pub sample_duration_us: u32,
    pub flags: u32,              // bit 0: bc250_present, bit 1: cyan_active, bit 2: oberon_active, bit 3: dbus_ok, bit 4: vrm_ok, bit 5: gddr6_ok
}

#[repr(C)]
#[derive(Clone, Copy)]
pub struct TelemetryPayload {
    // GPU metrics
    pub gpu_core_mhz: i32,
    pub gpu_mem_mhz: i32,
    pub gpu_soc_mhz: i32,
    pub gpu_fabric_mhz: i32,
    pub gpu_voltage_mv: i32,
    pub gpu_busy_percent: i32,
    pub gpu_temp_millic: i32,
    pub gpu_range_min_mhz: i32,
    pub gpu_range_max_mhz: i32,
    pub gpu_allowed_min_mhz: i32,
    pub gpu_allowed_max_mhz: i32,
    pub gpu_vram_used_mib: i32,
    pub gpu_vram_total_mib: i32,
    pub gpu_gtt_used_mib: i32,
    pub gpu_gtt_total_mib: i32,
    pub gpu_perf_enabled: i32, // -1 unknown, 0 false, 1 true

    // CPU metrics
    pub cpu_avg_freq_mhz: i32,
    pub cpu_temp_millic: i32,
    pub cpu_voltage_mv: i32,
    pub cpu_usage_x10: i32, // tenths of a percent (0..1000)
    pub cpu_logical_count: u32,
    pub cpu_core_mhz: [i32; 16],
    pub cpu_core_usage_x10: [i32; 16],

    // Board & NVMe
    pub board_temp_millic: i32,
    pub vrm_mos_temp_millic: i32,
    pub nvme_temp_millic: i32,
    pub nvme_hotspot_millic: i32,

    // VRM PMBus (from /run/apu_telemetry.json or bc250_vrm)
    pub vrm_vin_mv: i32,
    pub vrm_total_power_mw: i32,
    pub vrm_cpu_temp_millic: i32,
    pub vrm_cpu_vout_mv: i32,
    pub vrm_cpu_iout_ma: i32,
    pub vrm_cpu_power_mw: i32,
    pub vrm_gpu_temp_millic: i32,
    pub vrm_gpu_vout_mv: i32,
    pub vrm_gpu_iout_ma: i32,
    pub vrm_gpu_power_mw: i32,

    // Fans (PWM 1..5)
    pub fan_pwm_duty: [i32; 5],
    pub fan_pwm_enable: [i32; 5],
    pub fan_rpm: [i32; 5],

    // CU & Memory
    pub cu_active: i32,
    pub cu_total: i32,
    pub cu_masks: [u32; 4],
    pub ace_busy_x10: i32,
    pub ram_total_mib: u32,
    pub ram_avail_mib: u32,
    pub swap_total_mib: u32,
    pub swap_free_mib: u32,

    // GDDR6 8 chips (millidegrees C)
    pub gddr6_chip_millic: [i32; 8],
}

impl Default for TelemetryPayload {
    fn default() -> Self {
        Self {
            gpu_core_mhz: I32_UNAVAILABLE,
            gpu_mem_mhz: I32_UNAVAILABLE,
            gpu_soc_mhz: I32_UNAVAILABLE,
            gpu_fabric_mhz: I32_UNAVAILABLE,
            gpu_voltage_mv: I32_UNAVAILABLE,
            gpu_busy_percent: I32_UNAVAILABLE,
            gpu_temp_millic: I32_UNAVAILABLE,
            gpu_range_min_mhz: I32_UNAVAILABLE,
            gpu_range_max_mhz: I32_UNAVAILABLE,
            gpu_allowed_min_mhz: I32_UNAVAILABLE,
            gpu_allowed_max_mhz: I32_UNAVAILABLE,
            gpu_vram_used_mib: I32_UNAVAILABLE,
            gpu_vram_total_mib: I32_UNAVAILABLE,
            gpu_gtt_used_mib: I32_UNAVAILABLE,
            gpu_gtt_total_mib: I32_UNAVAILABLE,
            gpu_perf_enabled: -1,
            cpu_avg_freq_mhz: I32_UNAVAILABLE,
            cpu_temp_millic: I32_UNAVAILABLE,
            cpu_voltage_mv: I32_UNAVAILABLE,
            cpu_usage_x10: I32_UNAVAILABLE,
            cpu_logical_count: 0,
            cpu_core_mhz: [I32_UNAVAILABLE; 16],
            cpu_core_usage_x10: [I32_UNAVAILABLE; 16],
            board_temp_millic: I32_UNAVAILABLE,
            vrm_mos_temp_millic: I32_UNAVAILABLE,
            nvme_temp_millic: I32_UNAVAILABLE,
            nvme_hotspot_millic: I32_UNAVAILABLE,
            vrm_vin_mv: I32_UNAVAILABLE,
            vrm_total_power_mw: I32_UNAVAILABLE,
            vrm_cpu_temp_millic: I32_UNAVAILABLE,
            vrm_cpu_vout_mv: I32_UNAVAILABLE,
            vrm_cpu_iout_ma: I32_UNAVAILABLE,
            vrm_cpu_power_mw: I32_UNAVAILABLE,
            vrm_gpu_temp_millic: I32_UNAVAILABLE,
            vrm_gpu_vout_mv: I32_UNAVAILABLE,
            vrm_gpu_iout_ma: I32_UNAVAILABLE,
            vrm_gpu_power_mw: I32_UNAVAILABLE,
            fan_pwm_duty: [I32_UNAVAILABLE; 5],
            fan_pwm_enable: [I32_UNAVAILABLE; 5],
            fan_rpm: [I32_UNAVAILABLE; 5],
            cu_active: I32_UNAVAILABLE,
            cu_total: I32_UNAVAILABLE,
            cu_masks: [U32_UNAVAILABLE; 4],
            ace_busy_x10: I32_UNAVAILABLE,
            ram_total_mib: 0,
            ram_avail_mib: 0,
            swap_total_mib: 0,
            swap_free_mib: 0,
            gddr6_chip_millic: [I32_UNAVAILABLE; 8],
        }
    }
}

#[repr(C)]
pub struct TelemetryPage {
    pub header: TelemetryHeader,
    pub payload: TelemetryPayload,
}

const _: () = assert!(std::mem::size_of::<TelemetryPage>() <= TELEMETRY_SHM_SIZE);
