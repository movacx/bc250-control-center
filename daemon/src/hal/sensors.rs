// SPDX-License-Identifier: GPL-2.0-only
//! Pure-Rust low-overhead hardware & procfs/sysfs telemetry collector.
//! Replaces Python `/proc/*/fdinfo` scanning (eliminates GIL contention) and
//! multiple redundant file/subprocess probes across Desktop, Web, TUI, and Decky.

use std::collections::HashMap;
use std::fs::{self, OpenOptions};
use std::io::Read;
use std::os::unix::fs::{MetadataExt, OpenOptionsExt};
use std::os::unix::io::AsRawFd;
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

use crate::sys::{flock, LOCK_EX, LOCK_NB, LOCK_UN};
use crate::telemetry::{I32_UNAVAILABLE, TelemetryPayload};

/// Recheck hwmon/PCI device paths every ten seconds. Drivers can appear after
/// daemon startup when the user prepares optional board sensors or reloads a
/// kernel module; keeping only the startup paths made those sensors invisible
/// until the next daemon restart.
const DEVICE_REDISCOVERY_TICKS: u32 = 20; // 20 × 500 ms sampler interval
const HWMON_ROOT: &str = "/sys/class/hwmon";
const VRM_SAMPLE_INTERVAL: Duration = Duration::from_secs(1);
const SMU_RUN_LOCK: &str = "/run/bc250-smu-run.lock";
const O_NOFOLLOW: i32 = 0x20000;
const O_NONBLOCK: i32 = 0o4000;
// Keep these limits aligned with the passive SDK validators.
const BC250_GPU_CLOCK_MAX_MHZ: i32 = 2450;
const BC250_GPU_STOCK_MAX_MHZ: i32 = 2000;
const BC250_VOLTAGE_MV: std::ops::RangeInclusive<i32> = 400..=1400;

#[derive(Clone, Copy)]
struct VrmSample {
    vin_mv: i32,
    total_power_mw: i32,
    cpu_temp_millic: i32,
    cpu_vout_mv: i32,
    cpu_iout_ma: i32,
    cpu_power_mw: i32,
    gpu_temp_millic: i32,
    gpu_vout_mv: i32,
    gpu_iout_ma: i32,
    gpu_power_mw: i32,
}

impl Default for VrmSample {
    fn default() -> Self {
        Self {
            vin_mv: I32_UNAVAILABLE,
            total_power_mw: I32_UNAVAILABLE,
            cpu_temp_millic: I32_UNAVAILABLE,
            cpu_vout_mv: I32_UNAVAILABLE,
            cpu_iout_ma: I32_UNAVAILABLE,
            cpu_power_mw: I32_UNAVAILABLE,
            gpu_temp_millic: I32_UNAVAILABLE,
            gpu_vout_mv: I32_UNAVAILABLE,
            gpu_iout_ma: I32_UNAVAILABLE,
            gpu_power_mw: I32_UNAVAILABLE,
        }
    }
}

pub struct HardwareCollector {
    is_bc250: bool,
    hwmon_root: PathBuf,
    rediscovery_ticks: u32,
    amdgpu_dev: Option<PathBuf>,
    amdgpu_hwmon: Option<PathBuf>,
    cpu_hwmon: Option<PathBuf>,
    nct_hwmon: Option<PathBuf>,
    nct_board_temp_path: Option<PathBuf>,
    nct_vrm_temp_path: Option<PathBuf>,
    nct_pwm_paths: [Option<PathBuf>; 5],
    nct_pwm_enable_paths: [Option<PathBuf>; 5],
    nct_fan_input_paths: [Option<PathBuf>; 5],
    nvme_inputs: Vec<(PathBuf, bool)>,
    bc250_vrm_hwmon: Option<PathBuf>,
    vrm_sample: VrmSample,
    vrm_sample_at: Option<Instant>,
    smu_run_lock: PathBuf,
    cpu_freq_paths: Vec<PathBuf>,
    has_cpufreq: Option<bool>,
    cpufreq_check_ticks: u32,
    prev_cpu_times: HashMap<usize, (u64, u64)>,
    prev_fdinfo_ns: HashMap<String, u64>,
    cur_fdinfo_ns: HashMap<String, u64>,
    prev_compute_ns: HashMap<String, u64>,
    cur_compute_ns: HashMap<String, u64>,
    prev_fdinfo_at: Option<Instant>,
    cached_drm_paths: Vec<(String, PathBuf)>,
    last_drm_scan: Option<Instant>,
}

impl HardwareCollector {
    pub fn new() -> Self {
        let cpu_freq_paths = (0..16usize)
            .map(|idx| PathBuf::from(format!("/sys/devices/system/cpu/cpu{idx}/cpufreq/scaling_cur_freq")))
            .collect();
        let mut collector = Self {
            is_bc250: is_bc250_dmi(),
            hwmon_root: PathBuf::from(HWMON_ROOT),
            rediscovery_ticks: 0,
            amdgpu_dev: None,
            amdgpu_hwmon: None,
            cpu_hwmon: None,
            nct_hwmon: None,
            nct_board_temp_path: None,
            nct_vrm_temp_path: None,
            nct_pwm_paths: [None, None, None, None, None],
            nct_pwm_enable_paths: [None, None, None, None, None],
            nct_fan_input_paths: [None, None, None, None, None],
            nvme_inputs: Vec::new(),
            bc250_vrm_hwmon: None,
            vrm_sample: VrmSample::default(),
            vrm_sample_at: None,
            smu_run_lock: PathBuf::from(SMU_RUN_LOCK),
            cpu_freq_paths,
            has_cpufreq: None,
            cpufreq_check_ticks: 0,
            prev_cpu_times: HashMap::new(),
            prev_fdinfo_ns: HashMap::new(),
            cur_fdinfo_ns: HashMap::new(),
            prev_compute_ns: HashMap::new(),
            cur_compute_ns: HashMap::new(),
            prev_fdinfo_at: None,
            cached_drm_paths: Vec::new(),
            last_drm_scan: None,
        };
        collector.rediscover_hwmon();
        collector
    }

    pub fn rediscover_hwmon(&mut self) {
        let previous_vrm_hwmon = self.bc250_vrm_hwmon.clone();
        self.amdgpu_dev = find_bc250_pci_device();
        self.amdgpu_hwmon = None;
        self.cpu_hwmon = None;
        self.nct_hwmon = None;
        self.nct_board_temp_path = None;
        self.nct_vrm_temp_path = None;
        self.nct_pwm_paths = [None, None, None, None, None];
        self.nct_pwm_enable_paths = [None, None, None, None, None];
        self.nct_fan_input_paths = [None, None, None, None, None];
        self.nvme_inputs.clear();
        self.bc250_vrm_hwmon = None;

        if let Ok(entries) = fs::read_dir(&self.hwmon_root) {
            let mut dirs: Vec<PathBuf> = entries.flatten().map(|e| e.path()).collect();
            dirs.sort();
            for dir in dirs {
                let name = read_trimmed(&dir.join("name")).to_ascii_lowercase();
                if name == "bc250_vrm" && self.bc250_vrm_hwmon.is_none() {
                    self.bc250_vrm_hwmon = Some(dir.clone());
                }
                match name.as_str() {
                    "amdgpu" if self.amdgpu_hwmon.is_none() => self.amdgpu_hwmon = Some(dir),
                    "k10temp" | "zenpower" if self.cpu_hwmon.is_none() => self.cpu_hwmon = Some(dir),
                    n if n.starts_with("nvme") => {
                        if let Ok(inputs) = fs::read_dir(dir) {
                            for input in inputs.flatten() {
                                let name = input.file_name();
                                let name = name.to_string_lossy();
                                if let Some(channel) = name.strip_prefix("temp").and_then(|v| v.strip_suffix("_input")) {
                                    if channel.parse::<u32>().is_ok() {
                                        self.nvme_inputs.push((input.path(), channel == "1"));
                                    }
                                }
                            }
                        }
                    }
                    n if (n.starts_with("nct668") || n.starts_with("nct67") || n.starts_with("nct"))
                        && self.nct_hwmon.is_none() =>
                    {
                        for idx in 1..=12 {
                            let lbl = read_trimmed(&dir.join(format!("temp{idx}_label")));
                            if lbl.is_empty() {
                                continue;
                            }
                            let lower = lbl.to_ascii_lowercase();
                            let input_path = dir.join(format!("temp{idx}_input"));
                            if (lower.contains("system") || lower.contains("board") || lower == "temp1")
                                && self.nct_board_temp_path.is_none()
                            {
                                self.nct_board_temp_path = Some(input_path);
                            } else if lower.contains("vrm") && self.nct_vrm_temp_path.is_none() {
                                self.nct_vrm_temp_path = Some(input_path);
                            }
                        }
                        for ch in 1..=5usize {
                            self.nct_pwm_paths[ch - 1] = Some(dir.join(format!("pwm{ch}")));
                            self.nct_pwm_enable_paths[ch - 1] = Some(dir.join(format!("pwm{ch}_enable")));
                            self.nct_fan_input_paths[ch - 1] = Some(dir.join(format!("fan{ch}_input")));
                        }
                        self.nct_hwmon = Some(dir);
                    }
                    _ => {}
                }
            }
        }
        if previous_vrm_hwmon != self.bc250_vrm_hwmon {
            self.vrm_sample = VrmSample::default();
            self.vrm_sample_at = None;
        }
    }

    pub fn sample(&mut self, flags: &mut u32) -> TelemetryPayload {
        self.refresh_device_paths_if_due();
        let mut p = TelemetryPayload::default();
        if self.amdgpu_dev.is_some() || self.is_bc250 {
            *flags |= 1 << 0; // bc250_present
        }

        let raw_sclk = self
            .amdgpu_dev
            .as_ref()
            .and_then(|dev| parse_dpm_active(&dev.join("pp_dpm_sclk")));
        let smu_metrics_shifted = self.is_bc250
            && raw_sclk.is_some_and(|v| v > BC250_GPU_CLOCK_MAX_MHZ);

        // GPU sysfs clocks & memory
        // When an 8-core / BIOS SMU patch shifts amdgpu's SmuMetrics_t layout,
        // pp_dpm_sclk reads GPU temperature in centi-degrees (e.g. 5050-5500 MHz)
        // and un-overlaid hwmon/amdgpu/freq1_input reads shifted struct bytes
        // (e.g. 2230-2550 MHz), whereas freq1_input overlaid on tmpfs by
        // cyan-skillfish-governor-smu's fix-freq=true carries the real GPU clock.
        if let Some(hw) = &self.amdgpu_hwmon {
            if let Some(t) = read_i32(&hw.join("temp1_input")) {
                p.gpu_temp_millic = t;
            }
            if let Some(v) = read_i32(&hw.join("in0_input")) {
                if !self.is_bc250 || BC250_VOLTAGE_MV.contains(&v) {
                    p.gpu_voltage_mv = v;
                }
            }
            let freq1_path = hw.join("freq1_input");
            let freq1_overlaid = is_bind_mounted_overlay(&freq1_path, &hw.join("name"));
            {
                if let Some(hz) = read_u64(&freq1_path) {
                    if let Ok(mhz) = i32::try_from(hz / 1_000_000) {
                        // With a shifted layout, an un-overlaid reading above the
                        // stock 2000 MHz ceiling is struct garbage (2230-2550 MHz).
                        let trusted = !smu_metrics_shifted
                            || freq1_overlaid
                            || mhz <= BC250_GPU_STOCK_MAX_MHZ;
                        if trusted && (!self.is_bc250 || (100..=BC250_GPU_CLOCK_MAX_MHZ).contains(&mhz)) {
                            p.gpu_core_mhz = mhz;
                        }
                    }
                }
            }
        }

        if let Some(dev) = &self.amdgpu_dev {
            if p.gpu_core_mhz == I32_UNAVAILABLE || !self.is_bc250 {
                if let Some(mhz) = raw_sclk {
                    if !self.is_bc250 || (100..=BC250_GPU_CLOCK_MAX_MHZ).contains(&mhz) {
                        p.gpu_core_mhz = mhz;
                    }
                }
            }
            if !smu_metrics_shifted {
                p.gpu_mem_mhz = parse_dpm_active(&dev.join("pp_dpm_mclk")).unwrap_or(I32_UNAVAILABLE);
                p.gpu_soc_mhz = parse_dpm_active(&dev.join("pp_dpm_socclk")).unwrap_or(I32_UNAVAILABLE);
                p.gpu_fabric_mhz = parse_dpm_active(&dev.join("pp_dpm_fclk")).unwrap_or(I32_UNAVAILABLE);
            }
            if let Some(busy) = read_i32(&dev.join("gpu_busy_percent")) {
                p.gpu_busy_percent = busy;
            }
            if let (Some(used), Some(total)) = (
                read_u64(&dev.join("mem_info_vram_used")),
                read_u64(&dev.join("mem_info_vram_total")),
            ) {
                p.gpu_vram_used_mib = (used / (1024 * 1024)) as i32;
                p.gpu_vram_total_mib = (total / (1024 * 1024)) as i32;
            }
            if let (Some(used), Some(total)) = (
                read_u64(&dev.join("mem_info_gtt_used")),
                read_u64(&dev.join("mem_info_gtt_total")),
            ) {
                p.gpu_gtt_used_mib = (used / (1024 * 1024)) as i32;
                p.gpu_gtt_total_mib = (total / (1024 * 1024)) as i32;
            }
        }

        // CPU temperature, voltage, per-core usage & frequency
        if let Some(hw) = &self.cpu_hwmon {
            if let Some(t) = read_i32(&hw.join("temp1_input")) {
                p.cpu_temp_millic = t;
            }
            if let Some(v) = read_i32(&hw.join("in0_input")) {
                if !self.is_bc250 || BC250_VOLTAGE_MV.contains(&v) {
                    p.cpu_voltage_mv = v;
                }
            }
        }
        self.sample_cpu_stat_and_freqs(&mut p);

        // NCT6687 board/VRM MOS + Fans 1..5 (cached paths from rediscover_hwmon)
        if let Some(path) = &self.nct_board_temp_path {
            if let Some(t) = read_i32(path) {
                p.board_temp_millic = t;
            }
        }
        if let Some(path) = &self.nct_vrm_temp_path {
            if let Some(t) = read_i32(path) {
                p.vrm_mos_temp_millic = t;
            }
        }
        if self.nct_hwmon.is_some() {
            for ch in 0..5usize {
                p.fan_pwm_duty[ch] = self.nct_pwm_paths[ch].as_ref().and_then(|x| read_i32(x)).unwrap_or(I32_UNAVAILABLE);
                p.fan_pwm_enable[ch] = self.nct_pwm_enable_paths[ch].as_ref().and_then(|x| read_i32(x)).unwrap_or(I32_UNAVAILABLE);
                p.fan_rpm[ch] = self.nct_fan_input_paths[ch].as_ref().and_then(|x| read_i32(x)).unwrap_or(I32_UNAVAILABLE);
            }
        }

        // Same live maxima as the Python fallback, across all NVMe devices.
        for (path, composite) in &self.nvme_inputs {
            let field = if *composite { &mut p.nvme_temp_millic } else { &mut p.nvme_hotspot_millic };
            *field = (*field).max(read_bounded_i32(path, 1, 130_000));
        }

        self.sample_vrm(&mut p, flags);
        // Fallback to PMBus VRM rail voltages when amdgpu/k10temp report 0 or
        // invalid values due to a BIOS/8-core SMU metrics table shift.
        if self.is_bc250 && p.gpu_voltage_mv == I32_UNAVAILABLE
            && BC250_VOLTAGE_MV.contains(&p.vrm_gpu_vout_mv)
        {
            p.gpu_voltage_mv = p.vrm_gpu_vout_mv;
        }
        if self.is_bc250 && p.cpu_voltage_mv == I32_UNAVAILABLE
            && BC250_VOLTAGE_MV.contains(&p.vrm_cpu_vout_mv)
        {
            p.cpu_voltage_mv = p.vrm_cpu_vout_mv;
        }
        if self.is_bc250 {
            p.gddr6_chip_millic = read_gddr6_relay(Path::new("/run/bc250d/gddr6-sample"), now_unix_ms())
                .unwrap_or([I32_UNAVAILABLE; 8]);
        }

        // Memory (/proc/meminfo)
        sample_meminfo(&mut p);

        // CU snapshots require validation by the protected helper/SDK.

        // DRM fdinfo GPU/ACE busy (fallback when kernel omits gpu_busy_percent)
        self.sample_fdinfo(&mut p);

        p
    }

    fn refresh_device_paths_if_due(&mut self) {
        self.rediscovery_ticks += 1;
        if self.rediscovery_ticks >= DEVICE_REDISCOVERY_TICKS {
            self.rediscovery_ticks = 0;
            self.rediscover_hwmon();
        }
    }

    fn sample_vrm(&mut self, p: &mut TelemetryPayload, flags: &mut u32) {
        let Some(device) = self.bc250_vrm_hwmon.as_ref() else { return };
        *flags |= 1 << 6; // bc250_vrm device registered; the driver owns the PMIC address

        let now = Instant::now();
        let fresh = self.vrm_sample_at.is_some_and(|at| now.duration_since(at) < VRM_SAMPLE_INTERVAL);
        if !fresh {
            match read_vrm_hwmon_coordinated(device, &self.smu_run_lock) {
                Some(sample) => {
                    self.vrm_sample = sample;
                    self.vrm_sample_at = Some(now);
                }
                None => {
                    // Do not keep displaying an old rail sample while a
                    // tuning run owns the shared SMU coordination lock.
                    self.vrm_sample = VrmSample::default();
                    self.vrm_sample_at = None;
                }
            }
        }

        let sample = self.vrm_sample;
        p.vrm_vin_mv = sample.vin_mv;
        p.vrm_total_power_mw = sample.total_power_mw;
        p.vrm_cpu_temp_millic = sample.cpu_temp_millic;
        p.vrm_cpu_vout_mv = sample.cpu_vout_mv;
        p.vrm_cpu_iout_ma = sample.cpu_iout_ma;
        p.vrm_cpu_power_mw = sample.cpu_power_mw;
        p.vrm_gpu_temp_millic = sample.gpu_temp_millic;
        p.vrm_gpu_vout_mv = sample.gpu_vout_mv;
        p.vrm_gpu_iout_ma = sample.gpu_iout_ma;
        p.vrm_gpu_power_mw = sample.gpu_power_mw;

        let has_reading = [
            sample.vin_mv,
            sample.total_power_mw,
            sample.cpu_temp_millic,
            sample.cpu_vout_mv,
            sample.cpu_iout_ma,
            sample.cpu_power_mw,
            sample.gpu_temp_millic,
            sample.gpu_vout_mv,
            sample.gpu_iout_ma,
            sample.gpu_power_mw,
        ]
        .iter()
        .any(|value| *value != I32_UNAVAILABLE);
        if has_reading {
            *flags |= 1 << 4; // vrm_ok
        }
    }

    fn sample_cpu_stat_and_freqs(&mut self, p: &mut TelemetryPayload) {
        if let Ok(stat) = fs::read_to_string("/proc/stat") {
            let mut sum_busy = 0i64;
            let mut count_busy = 0i64;
            let mut max_core = 0u32;
            for line in stat.lines() {
                if !line.starts_with("cpu") || line.starts_with("cpu ") {
                    continue;
                }
                let mut parts = line.split_whitespace();
                let Some(tag) = parts.next() else { continue };
                let Ok(idx) = tag[3..].parse::<usize>() else { continue };
                let mut fields = [0u64; 10];
                let mut fcount = 0usize;
                for s in parts.take(10) {
                    if let Ok(v) = s.parse::<u64>() {
                        fields[fcount] = v;
                        fcount += 1;
                    }
                }
                if fcount < 4 {
                    continue;
                }
                let idle = fields[3] + if fcount > 4 { fields[4] } else { 0 };
                let total: u64 = fields[..fcount].iter().sum();
                if let Some(&(prev_idle, prev_total)) = self.prev_cpu_times.get(&idx) {
                    let dt = total.saturating_sub(prev_total);
                    let di = idle.saturating_sub(prev_idle);
                    if dt > 0 {
                        let busy_x10 = (((dt.saturating_sub(di)) as f64 / dt as f64) * 1000.0)
                            .round()
                            .clamp(0.0, 1000.0) as i32;
                        if idx < 16 {
                            p.cpu_core_usage_x10[idx] = busy_x10;
                        }
                        sum_busy += busy_x10 as i64;
                        count_busy += 1;
                    }
                }
                self.prev_cpu_times.insert(idx, (idle, total));
                max_core = max_core.max((idx + 1) as u32);
            }
            p.cpu_logical_count = max_core;
            if count_busy > 0 {
                p.cpu_usage_x10 = (sum_busy / count_busy) as i32;
            }
        }

        // Core frequencies: cpufreq first (cached presence check every 60 ticks), else /proc/cpuinfo
        let mut freq_sum = 0i64;
        let mut freq_cnt = 0i64;
        self.cpufreq_check_ticks = self.cpufreq_check_ticks.wrapping_add(1);
        if self.has_cpufreq.is_none() || self.cpufreq_check_ticks % 60 == 0 {
            self.has_cpufreq = Some(self.cpu_freq_paths.first().map(|p| p.exists()).unwrap_or(false));
        }
        if self.has_cpufreq == Some(true) {
            for (idx, path) in self.cpu_freq_paths.iter().enumerate() {
                if let Some(khz) = read_i32(path) {
                    let mhz = khz / 1000;
                    p.cpu_core_mhz[idx] = mhz;
                    freq_sum += mhz as i64;
                    freq_cnt += 1;
                }
            }
        }
        if freq_cnt == 0 {
            if let Ok(cpuinfo) = fs::read_to_string("/proc/cpuinfo") {
                let mut cur_idx: Option<usize> = None;
                for line in cpuinfo.lines() {
                    if let Some((k, v)) = line.split_once(':') {
                        let key = k.trim();
                        if key == "processor" {
                            cur_idx = v.trim().parse::<usize>().ok();
                        } else if key == "cpu MHz" {
                            if let (Some(idx), Ok(mhz)) = (cur_idx, v.trim().parse::<f64>()) {
                                let rounded = mhz.round() as i32;
                                if idx < 16 {
                                    p.cpu_core_mhz[idx] = rounded;
                                }
                                freq_sum += rounded as i64;
                                freq_cnt += 1;
                            }
                        }
                    }
                }
            }
        }
        if freq_cnt > 0 {
            p.cpu_avg_freq_mhz = (freq_sum / freq_cnt) as i32;
        }
    }

    fn sample_fdinfo(&mut self, p: &mut TelemetryPayload) {
        let now = Instant::now();
        let rescan = self
            .last_drm_scan
            .map(|t| now.duration_since(t).as_secs() >= 15)
            .unwrap_or(true);
        if rescan {
            self.cached_drm_paths = discover_drm_fdinfo_paths();
            self.last_drm_scan = Some(now);
        }
        self.cur_fdinfo_ns.clear();
        self.cur_compute_ns.clear();
        for (client_key, path) in &self.cached_drm_paths {
            let Ok(text) = fs::read_to_string(path) else { continue };
            let mut driver_ok = false;
            let mut cid: &str = client_key.as_str();
            let mut eng_ns = 0u64;
            let mut comp_ns = 0u64;
            for line in text.lines() {
                if let Some(v) = line.strip_prefix("drm-driver:") {
                    driver_ok = v.trim() == "amdgpu";
                } else if let Some(v) = line.strip_prefix("drm-client-id:") {
                    let s = v.trim();
                    if !s.is_empty() {
                        cid = s;
                    }
                } else if line.starts_with("drm-engine-") && !line.starts_with("drm-engine-capacity-") {
                    if let Some((name, rest)) = line.split_once(':') {
                        if let Some(ns_str) = rest.split_whitespace().next() {
                            if let Ok(ns) = ns_str.parse::<u64>() {
                                eng_ns += ns;
                                if name == "drm-engine-compute" {
                                    comp_ns += ns;
                                }
                            }
                        }
                    }
                }
            }
            if driver_ok {
                let prev = self.cur_fdinfo_ns.get(cid).copied().unwrap_or(0);
                if eng_ns > prev {
                    self.cur_fdinfo_ns.insert(cid.to_string(), eng_ns);
                }
                if comp_ns > 0 {
                    let cprev = self.cur_compute_ns.get(cid).copied().unwrap_or(0);
                    if comp_ns > cprev {
                        self.cur_compute_ns.insert(cid.to_string(), comp_ns);
                    }
                }
            }
        }
        if let Some(prev_at) = self.prev_fdinfo_at {
            let dt_ns = now.duration_since(prev_at).as_nanos() as f64;
            if dt_ns > 0.0 {
                let mut total_delta = 0u64;
                for (k, v) in &self.cur_fdinfo_ns {
                    if let Some(old) = self.prev_fdinfo_ns.get(k) {
                        if *v > *old {
                            total_delta += *v - *old;
                        }
                    }
                }
                if p.gpu_busy_percent == I32_UNAVAILABLE && !self.cur_fdinfo_ns.is_empty() {
                    let pct = ((total_delta as f64 / dt_ns) * 100.0).round().clamp(0.0, 100.0) as i32;
                    p.gpu_busy_percent = pct;
                }
                let mut comp_delta = 0u64;
                for (k, v) in &self.cur_compute_ns {
                    if let Some(old) = self.prev_compute_ns.get(k) {
                        if *v > *old {
                            comp_delta += *v - *old;
                        }
                    }
                }
                if !self.cur_compute_ns.is_empty() {
                    let ace_x10 = ((comp_delta as f64 / dt_ns) * 1000.0).round().clamp(0.0, 1000.0) as i32;
                    p.ace_busy_x10 = ace_x10;
                }
            }
        }
        std::mem::swap(&mut self.prev_fdinfo_ns, &mut self.cur_fdinfo_ns);
        std::mem::swap(&mut self.prev_compute_ns, &mut self.cur_compute_ns);
        self.prev_fdinfo_at = Some(now);
    }
}

pub fn find_bc250_pci_device() -> Option<PathBuf> {
    let entries = fs::read_dir("/sys/bus/pci/devices").ok()?;
    let mut paths: Vec<PathBuf> = entries.flatten().map(|e| e.path()).collect();
    paths.sort();
    for dev in paths {
        let v = read_trimmed(&dev.join("vendor")).to_ascii_lowercase();
        let d = read_trimmed(&dev.join("device")).to_ascii_lowercase();
        if (v == "0x1002" || v == "1002") && (d == "0x13fe" || d == "13fe") {
            return Some(dev);
        }
    }
    None
}

pub fn is_bc250_dmi() -> bool {
    let board = read_trimmed(Path::new("/sys/class/dmi/id/board_name"));
    board == "AMD BC-250"
}

fn read_trimmed(path: &Path) -> String {
    fs::read_to_string(path).map(|s| s.trim().to_string()).unwrap_or_default()
}

fn read_i32(path: &Path) -> Option<i32> {
    fs::read_to_string(path).ok()?.trim().parse::<i32>().ok()
}

fn read_u64(path: &Path) -> Option<u64> {
    fs::read_to_string(path).ok()?.trim().parse::<u64>().ok()
}

fn is_bind_mounted_overlay(path: &Path, anchor: &Path) -> bool {
    match (fs::metadata(path), fs::metadata(anchor)) {
        (Ok(a), Ok(b)) => a.dev() != b.dev(),
        _ => false,
    }
}

fn parse_dpm_active(path: &Path) -> Option<i32> {
    let text = fs::read_to_string(path).ok()?;
    for line in text.lines() {
        let t = line.trim();
        if t.ends_with('*') {
            if let Some((_, rest)) = t.split_once(':') {
                let mhz = rest.split_whitespace().next()?.trim_end_matches("Mhz").trim_end_matches("MHz");
                if let Ok(val) = mhz.parse::<i32>() {
                    return Some(val);
                }
            }
        }
    }
    None
}

fn sample_meminfo(p: &mut TelemetryPayload) {
    let Ok(text) = fs::read_to_string("/proc/meminfo") else { return };
    for line in text.lines() {
        let mut parts = line.split_whitespace();
        let Some(k) = parts.next() else { continue };
        let Some(v_str) = parts.next() else { continue };
        let Ok(kb) = v_str.parse::<u64>() else { continue };
        let mib = (kb / 1024) as u32;
        match k {
            "MemTotal:" => p.ram_total_mib = mib,
            "MemAvailable:" => p.ram_avail_mib = mib,
            "SwapTotal:" => p.swap_total_mib = mib,
            "SwapFree:" => p.swap_free_mib = mib,
            _ => {}
        }
    }
}

fn discover_drm_fdinfo_paths() -> Vec<(String, PathBuf)> {
    let mut found = Vec::new();
    let Ok(proc_entries) = fs::read_dir("/proc") else { return found };
    for entry in proc_entries.flatten() {
        let fname = entry.file_name();
        let pid_str = fname.to_string_lossy();
        if !pid_str.bytes().all(|b| b.is_ascii_digit()) {
            continue;
        }
        let fd_dir = entry.path().join("fd");
        let Ok(fds) = fs::read_dir(&fd_dir) else { continue };
        for fd in fds.flatten() {
            let Ok(target) = fs::read_link(fd.path()) else { continue };
            if target.to_string_lossy().starts_with("/dev/dri/") {
                let fd_name = fd.file_name();
                let info_path = entry.path().join("fdinfo").join(&fd_name);
                found.push((format!("{pid_str}:{}", fd_name.to_string_lossy()), info_path));
            }
        }
    }
    found
}

// The protected reader owns the SMU transaction and the governor checks.
// The sampler only consumes its atomic, root-written result.
fn read_gddr6_relay(path: &Path, now_ms: u64) -> Option<[i32; 8]> {
    let file = OpenOptions::new().read(true).custom_flags(O_NOFOLLOW | O_NONBLOCK).open(path).ok()?;
    let metadata = file.metadata().ok()?;
    if !metadata.is_file() || metadata.uid() != 0 || metadata.mode() & 0o022 != 0 || metadata.len() > 160 {
        return None;
    }
    let mut content = String::new();
    file.take(161).read_to_string(&mut content).ok()?;
    parse_gddr6_relay(&content, now_ms)
}

fn parse_gddr6_relay(content: &str, now_ms: u64) -> Option<[i32; 8]> {
    let mut fields = content.split_whitespace();
    let timestamp: u64 = fields.next()?.parse().ok()?;
    if timestamp == 0 || now_ms.abs_diff(timestamp) > 5_000 {
        return None;
    }
    let mut chips = [I32_UNAVAILABLE; 8];
    for chip in &mut chips {
        let value: i32 = fields.next()?.parse().ok()?;
        if !(-40_000..=120_000).contains(&value) || value % 2_000 != 0 {
            return None;
        }
        *chip = value;
    }
    fields.next().is_none().then_some(chips)
}

fn read_vrm_hwmon_coordinated(device: &Path, run_lock: &Path) -> Option<VrmSample> {
    with_sensor_lock(run_lock, || read_vrm_hwmon(device))
}

fn with_sensor_lock<T>(run_lock: &Path, read: impl FnOnce() -> T) -> Option<T> {
    let lock = OpenOptions::new()
        .read(true)
        .write(true)
        .custom_flags(O_NOFOLLOW)
        .open(run_lock)
        .ok()?;
    // VRM PMBus reads share the board's sensor/mailbox path with the SMU
    // temperature reader. The exclusive lock serializes both samplers and
    // excludes CPU tuning's whole-run lock.
    if unsafe { flock(lock.as_raw_fd(), LOCK_EX | LOCK_NB) } != 0 {
        return None;
    }
    let sample = read();
    unsafe { flock(lock.as_raw_fd(), LOCK_UN); }
    Some(sample)
}

fn read_vrm_hwmon(device: &Path) -> VrmSample {
    let mut sample = VrmSample {
        vin_mv: read_bounded_i32(&device.join("in0_input"), 9_000, 14_000),
        ..VrmSample::default()
    };
    sample.cpu_vout_mv = read_bounded_i32(&device.join("in1_input"), 200, 1_800);
    sample.cpu_iout_ma = read_bounded_i32(&device.join("curr1_input"), 0, 120_000);
    sample.cpu_temp_millic = read_bounded_i32(&device.join("temp1_input"), 1_000, 150_000);
    sample.cpu_power_mw = read_power_mw(&device.join("power1_input"));
    sample.gpu_vout_mv = read_bounded_i32(&device.join("in2_input"), 200, 1_800);
    sample.gpu_iout_ma = read_bounded_i32(&device.join("curr2_input"), 0, 120_000);
    sample.gpu_temp_millic = read_bounded_i32(&device.join("temp2_input"), 1_000, 150_000);
    sample.gpu_power_mw = read_power_mw(&device.join("power2_input"));
    if sample.cpu_power_mw != I32_UNAVAILABLE && sample.gpu_power_mw != I32_UNAVAILABLE {
        sample.total_power_mw = sample.cpu_power_mw.checked_add(sample.gpu_power_mw).unwrap_or(I32_UNAVAILABLE);
    }
    sample
}

fn read_bounded_i32(path: &Path, min: i32, max: i32) -> i32 {
    read_i32(path)
        .filter(|value| (min..=max).contains(value))
        .unwrap_or(I32_UNAVAILABLE)
}

fn read_power_mw(path: &Path) -> i32 {
    // hwmon power*_input is in µW. Preserve milliwatt precision in SHM.
    read_i32(path)
        .filter(|value| (0..=250_000_000).contains(value))
        .map(|microwatts| (microwatts + 500) / 1_000)
        .unwrap_or(I32_UNAVAILABLE)
}

pub fn now_unix_ms() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_millis() as u64
}

#[cfg(test)]
mod tests {
    #[test]
    fn gddr6_relay_requires_a_fresh_complete_plausible_sample() {
        let sample = "15000 42000 44000 46000 48000 50000 52000 54000 56000";
        assert_eq!(super::parse_gddr6_relay(sample, 18_000).unwrap()[7], 56_000);
        assert!(super::parse_gddr6_relay(sample, 20_001).is_none());
        assert!(super::parse_gddr6_relay(sample, 9_999).is_none());
        assert!(super::parse_gddr6_relay(sample.trim_end_matches(" 56000"), 18_000).is_none());
        assert!(super::parse_gddr6_relay(&sample.replace("56000", "470000"), 18_000).is_none());
    }
    use super::{read_vrm_hwmon, read_vrm_hwmon_coordinated, HardwareCollector, DEVICE_REDISCOVERY_TICKS};
    use crate::sys::{flock, LOCK_EX, LOCK_NB, LOCK_UN};
    use crate::telemetry::I32_UNAVAILABLE;
    use std::fs::{self, File};
    use std::os::unix::io::AsRawFd;
    use std::path::PathBuf;

    #[test]
    fn discovers_a_hwmon_device_loaded_after_daemon_start() {
        let root = std::env::temp_dir().join(format!(
            "bc250-hwmon-rediscovery-{}",
            std::process::id()
        ));
        let _ = fs::remove_dir_all(&root);
        fs::create_dir_all(&root).unwrap();

        let mut collector = HardwareCollector::new();
        collector.hwmon_root = PathBuf::from(&root);
        collector.rediscover_hwmon();
        assert!(collector.amdgpu_hwmon.is_none());

        let device = root.join("hwmon7");
        fs::create_dir_all(&device).unwrap();
        fs::write(device.join("name"), "amdgpu\n").unwrap();

        for _ in 1..DEVICE_REDISCOVERY_TICKS {
            collector.refresh_device_paths_if_due();
        }
        assert!(collector.amdgpu_hwmon.is_none());
        collector.refresh_device_paths_if_due();
        assert_eq!(collector.amdgpu_hwmon.as_deref(), Some(device.as_path()));

        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn reads_and_scales_bc250_vrm_hwmon_values_and_rejects_outliers() {
        let root = std::env::temp_dir().join(format!("bc250-vrm-values-{}", std::process::id()));
        let _ = fs::remove_dir_all(&root);
        fs::create_dir_all(&root).unwrap();
        for (name, value) in [
            ("in0_input", "11860"), ("in1_input", "830"), ("curr1_input", "12300"),
            ("temp1_input", "53000"), ("power1_input", "249000"),
            ("in2_input", "794"), ("curr2_input", "17500"), ("temp2_input", "55000"),
            ("power2_input", "13912500"),
        ] {
            fs::write(root.join(name), value).unwrap();
        }
        fs::write(root.join("curr2_input"), "130000").unwrap();

        let sample = read_vrm_hwmon(&root);
        assert_eq!(sample.vin_mv, 11_860);
        assert_eq!(sample.cpu_vout_mv, 830);
        assert_eq!(sample.cpu_iout_ma, 12_300);
        assert_eq!(sample.cpu_temp_millic, 53_000);
        assert_eq!(sample.cpu_power_mw, 249);
        assert_eq!(sample.gpu_vout_mv, 794);
        assert_eq!(sample.gpu_iout_ma, I32_UNAVAILABLE);
        assert_eq!(sample.gpu_temp_millic, 55_000);
        assert_eq!(sample.gpu_power_mw, 13_913);
        assert_eq!(sample.total_power_mw, 14_162);

        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn vrm_sampler_skips_the_bus_when_the_smu_lock_is_held() {
        let root = std::env::temp_dir().join(format!("bc250-vrm-lock-{}", std::process::id()));
        let _ = fs::remove_dir_all(&root);
        fs::create_dir_all(&root).unwrap();
        let device = root.join("hwmon7");
        fs::create_dir_all(&device).unwrap();
        let lock_path = root.join("smu.lock");
        let lock = File::create(&lock_path).unwrap();
        assert_eq!(unsafe { flock(lock.as_raw_fd(), LOCK_EX | LOCK_NB) }, 0);

        assert!(read_vrm_hwmon_coordinated(&device, &lock_path).is_none());

        unsafe { flock(lock.as_raw_fd(), LOCK_UN); }
        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn rejects_shifted_gpu_metrics_and_recovers_from_hwmon_and_vrm() {
        let root = std::env::temp_dir().join(format!("bc250-shifted-metrics-{}", std::process::id()));
        fs::create_dir_all(&root).unwrap();
        for (name, value) in [
            ("pp_dpm_sclk", "1: 5625Mhz *"), ("pp_dpm_mclk", "0: 100Mhz *"),
            ("pp_dpm_socclk", "0: 87Mhz *"), ("pp_dpm_fclk", "0: 18Mhz *"),
            ("freq1_input", "1000000000"), ("temp1_input", "58000"),
            ("in0_input", "4784202"),
        ] {
            fs::write(root.join(name), value).unwrap();
        }
        let vrm = root.join("vrm");
        fs::create_dir(&vrm).unwrap();
        fs::write(vrm.join("in1_input"), "1211").unwrap();
        fs::write(vrm.join("in2_input"), "794").unwrap();
        let lock = root.join("smu.lock");
        File::create(&lock).unwrap();
        let mut collector = HardwareCollector::new();
        collector.is_bc250 = true;
        collector.amdgpu_dev = Some(root.clone());
        collector.amdgpu_hwmon = Some(root.clone());
        collector.cpu_hwmon = None;
        collector.bc250_vrm_hwmon = Some(vrm);
        collector.smu_run_lock = lock;

        let mut flags = 0;
        let shifted = collector.sample(&mut flags);
        assert_eq!(shifted.gpu_core_mhz, 1000);
        assert_eq!(shifted.gpu_temp_millic, 58_000);
        assert_eq!(shifted.gpu_voltage_mv, 794);
        assert_eq!(shifted.cpu_voltage_mv, 1211);
        assert_eq!(shifted.gpu_mem_mhz, I32_UNAVAILABLE);
        assert_eq!(shifted.gpu_soc_mhz, I32_UNAVAILABLE);
        assert_eq!(shifted.gpu_fabric_mhz, I32_UNAVAILABLE);

        fs::write(root.join("pp_dpm_sclk"), "1: 1000Mhz *").unwrap();
        let valid = collector.sample(&mut flags);
        assert_eq!(valid.gpu_mem_mhz, 100);
        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn collector_publishes_the_validated_vrm_sample_and_reuses_it_for_one_second() {
        let root = std::env::temp_dir().join(format!("bc250-vrm-publish-{}", std::process::id()));
        let _ = fs::remove_dir_all(&root);
        fs::create_dir_all(&root).unwrap();
        let device = root.join("hwmon7");
        fs::create_dir_all(&device).unwrap();
        for (name, value) in [
            ("in0_input", "11860"), ("in1_input", "830"), ("curr1_input", "12300"),
            ("temp1_input", "53000"), ("power1_input", "249000"),
            ("in2_input", "794"), ("curr2_input", "17500"), ("temp2_input", "55000"),
            ("power2_input", "13912500"),
        ] {
            fs::write(device.join(name), value).unwrap();
        }
        let lock = root.join("smu.lock");
        File::create(&lock).unwrap();
        let mut collector = HardwareCollector::new();
        collector.bc250_vrm_hwmon = Some(device.clone());
        collector.smu_run_lock = lock;
        let mut payload = crate::telemetry::TelemetryPayload::default();
        let mut flags = 0;

        collector.sample_vrm(&mut payload, &mut flags);
        assert_ne!(flags & (1 << 4), 0);
        assert_ne!(flags & (1 << 6), 0);
        assert_eq!(payload.vrm_vin_mv, 11_860);
        assert_eq!(payload.vrm_cpu_iout_ma, 12_300);
        assert_eq!(payload.vrm_gpu_power_mw, 13_913);

        fs::write(device.join("curr2_input"), "0\n").unwrap();
        let mut cached = crate::telemetry::TelemetryPayload::default();
        let mut cached_flags = 0;
        collector.sample_vrm(&mut cached, &mut cached_flags);
        assert_eq!(cached.vrm_gpu_iout_ma, 17_500);

        fs::remove_dir_all(root).unwrap();
    }
}
