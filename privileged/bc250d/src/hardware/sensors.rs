// SPDX-License-Identifier: GPL-2.0-only
//! Pure-Rust low-overhead hardware & procfs/sysfs telemetry collector.
//! Replaces Python `/proc/*/fdinfo` scanning (eliminates GIL contention) and
//! multiple redundant file/subprocess probes across Desktop, Web, TUI, and Decky.

use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::time::{Instant, SystemTime, UNIX_EPOCH};

use crate::telemetry::{I32_UNAVAILABLE, TelemetryPayload, U32_UNAVAILABLE};

pub struct HardwareCollector {
    is_bc250: bool,
    amdgpu_dev: Option<PathBuf>,
    amdgpu_hwmon: Option<PathBuf>,
    cpu_hwmon: Option<PathBuf>,
    nct_hwmon: Option<PathBuf>,
    nct_board_temp_path: Option<PathBuf>,
    nct_vrm_temp_path: Option<PathBuf>,
    nct_pwm_paths: [Option<PathBuf>; 5],
    nct_pwm_enable_paths: [Option<PathBuf>; 5],
    nct_fan_input_paths: [Option<PathBuf>; 5],
    nvme_hwmon: Option<PathBuf>,
    vrm_hwmon: Option<PathBuf>,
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
            amdgpu_dev: None,
            amdgpu_hwmon: None,
            cpu_hwmon: None,
            nct_hwmon: None,
            nct_board_temp_path: None,
            nct_vrm_temp_path: None,
            nct_pwm_paths: [None, None, None, None, None],
            nct_pwm_enable_paths: [None, None, None, None, None],
            nct_fan_input_paths: [None, None, None, None, None],
            nvme_hwmon: None,
            vrm_hwmon: None,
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
        self.amdgpu_dev = find_bc250_pci_device();
        self.amdgpu_hwmon = None;
        self.cpu_hwmon = None;
        self.nct_hwmon = None;
        self.nct_board_temp_path = None;
        self.nct_vrm_temp_path = None;
        self.nct_pwm_paths = [None, None, None, None, None];
        self.nct_pwm_enable_paths = [None, None, None, None, None];
        self.nct_fan_input_paths = [None, None, None, None, None];
        self.nvme_hwmon = None;
        self.vrm_hwmon = None;

        if let Ok(entries) = fs::read_dir("/sys/class/hwmon") {
            let mut dirs: Vec<PathBuf> = entries.flatten().map(|e| e.path()).collect();
            dirs.sort();
            for dir in dirs {
                let name = read_trimmed(&dir.join("name")).to_ascii_lowercase();
                match name.as_str() {
                    "amdgpu" if self.amdgpu_hwmon.is_none() => self.amdgpu_hwmon = Some(dir),
                    "k10temp" | "zenpower" if self.cpu_hwmon.is_none() => self.cpu_hwmon = Some(dir),
                    "nvme" if self.nvme_hwmon.is_none() => self.nvme_hwmon = Some(dir),
                    "bc250_vrm" if self.vrm_hwmon.is_none() => self.vrm_hwmon = Some(dir),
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
    }

    pub fn sample(&mut self, flags: &mut u32) -> TelemetryPayload {
        let mut p = TelemetryPayload::default();
        if self.amdgpu_dev.is_some() || self.is_bc250 {
            *flags |= 1 << 0; // bc250_present
        }

        // GPU sysfs clocks & memory
        if let Some(dev) = &self.amdgpu_dev {
            p.gpu_core_mhz = parse_dpm_active(&dev.join("pp_dpm_sclk")).unwrap_or(I32_UNAVAILABLE);
            p.gpu_mem_mhz = parse_dpm_active(&dev.join("pp_dpm_mclk")).unwrap_or(I32_UNAVAILABLE);
            p.gpu_soc_mhz = parse_dpm_active(&dev.join("pp_dpm_socclk")).unwrap_or(I32_UNAVAILABLE);
            p.gpu_fabric_mhz = parse_dpm_active(&dev.join("pp_dpm_fclk")).unwrap_or(I32_UNAVAILABLE);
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

        if let Some(hw) = &self.amdgpu_hwmon {
            if let Some(t) = read_i32(&hw.join("temp1_input")) {
                p.gpu_temp_millic = t;
            }
            if let Some(v) = read_i32(&hw.join("in0_input")) {
                p.gpu_voltage_mv = v;
            }
            if p.gpu_core_mhz == I32_UNAVAILABLE {
                if let Some(hz) = read_u64(&hw.join("freq1_input")) {
                    p.gpu_core_mhz = (hz / 1_000_000) as i32;
                }
            }
        }

        // CPU temperature, voltage, per-core usage & frequency
        if let Some(hw) = &self.cpu_hwmon {
            if let Some(t) = read_i32(&hw.join("temp1_input")) {
                p.cpu_temp_millic = t;
            }
            if let Some(v) = read_i32(&hw.join("in0_input")) {
                p.cpu_voltage_mv = v;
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

        // NVMe temperatures
        if let Some(hw) = &self.nvme_hwmon {
            p.nvme_temp_millic = read_i32(&hw.join("temp1_input")).unwrap_or(I32_UNAVAILABLE);
            p.nvme_hotspot_millic = read_i32(&hw.join("temp2_input")).unwrap_or(I32_UNAVAILABLE);
        }

        // Memory (/proc/meminfo)
        sample_meminfo(&mut p);

        // VRM telemetry (/run/apu_telemetry.json or bc250_vrm)
        if sample_vrm_json(&mut p) || self.sample_vrm_hwmon(&mut p) {
            *flags |= 1 << 4;
        }

        // CU cached snapshot (/run/bc250-control-center/cu-live-state.json)
        sample_cu_snapshot(&mut p);

        // DRM fdinfo GPU/ACE busy (fallback when kernel omits gpu_busy_percent)
        self.sample_fdinfo(&mut p);

        p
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

    fn sample_vrm_hwmon(&self, p: &mut TelemetryPayload) -> bool {
        let Some(hw) = &self.vrm_hwmon else {
            return false;
        };
        let mut any = false;
        if let Some(t) = read_i32(&hw.join("temp1_input")) {
            p.vrm_cpu_temp_millic = t;
            any = true;
        }
        if let Some(t) = read_i32(&hw.join("temp2_input")) {
            p.vrm_gpu_temp_millic = t;
            any = true;
        }
        if let Some(v) = read_i32(&hw.join("in0_input")) {
            p.vrm_vin_mv = v;
        }
        if let Some(v) = read_i32(&hw.join("in1_input")) {
            p.vrm_cpu_vout_mv = v;
        }
        if let Some(v) = read_i32(&hw.join("in2_input")) {
            p.vrm_gpu_vout_mv = v;
        }
        any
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

fn sample_vrm_json(p: &mut TelemetryPayload) -> bool {
    let path = Path::new("/run/apu_telemetry.json");
    let Ok(meta) = fs::metadata(path) else { return false };
    let Ok(mtime) = meta.modified() else { return false };
    let age = SystemTime::now().duration_since(mtime).unwrap_or_default().as_secs_f64();
    if age > 5.0 {
        return false;
    }
    let Ok(text) = fs::read_to_string(path) else { return false };
    // Fast scalar extraction without full DOM parser
    let mut ok = false;
    if let Some(v) = extract_json_f64(&text, "\"total_power\":") {
        p.vrm_total_power_mw = (v * 1000.0).round() as i32;
        ok = true;
    }
    if let Some(cpu_sec) = slice_json_section(&text, "\"cpu\":") {
        if let Some(t) = extract_json_f64(cpu_sec, "\"temp\":") {
            p.vrm_cpu_temp_millic = (t * 1000.0).round() as i32;
            ok = true;
        }
        if let Some(v) = extract_json_f64(cpu_sec, "\"vout\":") {
            p.vrm_cpu_vout_mv = (v * 1000.0).round() as i32;
        }
        if let Some(i) = extract_json_f64(cpu_sec, "\"iout\":") {
            p.vrm_cpu_iout_ma = (i * 1000.0).round() as i32;
        }
        if let Some(w) = extract_json_f64(cpu_sec, "\"pout\":") {
            p.vrm_cpu_power_mw = (w * 1000.0).round() as i32;
        }
        if let Some(vin) = extract_json_f64(cpu_sec, "\"vin\":") {
            p.vrm_vin_mv = (vin * 1000.0).round() as i32;
        }
    }
    if let Some(gpu_sec) = slice_json_section(&text, "\"gpu\":") {
        if let Some(t) = extract_json_f64(gpu_sec, "\"temp\":") {
            p.vrm_gpu_temp_millic = (t * 1000.0).round() as i32;
            ok = true;
        }
        if let Some(v) = extract_json_f64(gpu_sec, "\"vout\":") {
            p.vrm_gpu_vout_mv = (v * 1000.0).round() as i32;
        }
        if let Some(i) = extract_json_f64(gpu_sec, "\"iout\":") {
            p.vrm_gpu_iout_ma = (i * 1000.0).round() as i32;
        }
        if let Some(w) = extract_json_f64(gpu_sec, "\"pout\":") {
            p.vrm_gpu_power_mw = (w * 1000.0).round() as i32;
        }
    }
    ok
}

fn slice_json_section<'a>(text: &'a str, key: &str) -> Option<&'a str> {
    let idx = text.find(key)?;
    let rest = &text[idx + key.len()..];
    let end = rest.find('}').unwrap_or(rest.len());
    Some(&rest[..end])
}

fn extract_json_f64(text: &str, key: &str) -> Option<f64> {
    let idx = text.find(key)?;
    let rest = text[idx + key.len()..].trim_start();
    let end = rest
        .find(|c: char| !(c.is_ascii_digit() || c == '.' || c == '-'))
        .unwrap_or(rest.len());
    rest[..end].parse::<f64>().ok().filter(|v| v.is_finite() && *v >= 0.0)
}

fn sample_cu_snapshot(p: &mut TelemetryPayload) {
    let Ok(text) = fs::read_to_string("/run/bc250-control-center/cu-live-state.json") else {
        return;
    };
    if let Some(v) = extract_json_f64(&text, "\"active_cus\":") {
        p.cu_active = v as i32;
    }
    if let Some(v) = extract_json_f64(&text, "\"total_cus\":") {
        p.cu_total = v as i32;
    }
    if let Some(idx) = text.find("\"masks\":") {
        let rest = &text[idx..];
        if let (Some(a), Some(b)) = (rest.find('['), rest.find(']')) {
            let nums: Vec<u32> = rest[a + 1..b]
                .split(',')
                .filter_map(|s| s.trim().parse::<u32>().ok())
                .collect();
            if nums.len() == 4 {
                p.cu_masks = [nums[0], nums[1], nums[2], nums[3]];
            }
        }
    }
    let _ = U32_UNAVAILABLE;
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

pub fn now_unix_ms() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_millis() as u64
}
