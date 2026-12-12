// SPDX-License-Identifier: GPL-2.0-only
//! Finite, typed IPC command router for `bc250d`.
//! Enforces `SO_PEERCRED` + Polkit authorization (non-root) and executes
//! GPU/Fan/CU/Telemetry actions without spawning Python or busctl/umr.

use std::collections::HashMap;
use std::fs;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

use crate::protocol::{json_err, json_escape, parse_request_line, Request};
use crate::telemetry::I32_UNAVAILABLE;
use crate::hardware::cu::{apply_cu_masks, canonical_cu_masks, read_cu_live_state_json};
use crate::hardware::dbus_cyan::SystemBusClient;
use crate::hardware::sensors::is_bc250_dmi;
use crate::hardware::smu::{apply_pwm_channel, SmuBroker};
use crate::shm::TelemetryShm;
use crate::sys::UCred;

const POLKIT_ACTION_GPU: &str = "io.github.movacx.bc250-control-center.governor-config";
const POLKIT_ACTION_FAN: &str = "io.github.movacx.bc250-control-center.fan-pwm";
const POLKIT_ACTION_CU: &str = "io.github.movacx.bc250-control-center.cu-control";

pub struct CommandRouter {
    bus: SystemBusClient,
    smu: SmuBroker,
    shm: Arc<TelemetryShm>,
    auth_cache: Mutex<HashMap<(u32, String), Instant>>,
    gpu_write_lock: Mutex<()>,
    fan_write_lock: Mutex<()>,
    cu_write_lock: Mutex<()>,
    resets_cache: Mutex<Option<(Instant, u32)>>,
}

impl CommandRouter {
    pub fn new(shm: Arc<TelemetryShm>) -> Self {
        Self {
            bus: SystemBusClient::new(),
            smu: SmuBroker::new(),
            shm,
            auth_cache: Mutex::new(HashMap::new()),
            gpu_write_lock: Mutex::new(()),
            fan_write_lock: Mutex::new(()),
            cu_write_lock: Mutex::new(()),
            resets_cache: Mutex::new(None),
        }
    }

    pub fn handle_line(&self, line: &str, peer: UCred) -> String {
        let req = match parse_request_line(line) {
            Ok(r) => r,
            Err(e) => return json_err("BC250-CMD-001", &e),
        };
        match req.op.as_str() {
            "ping" => "{\"ok\":true,\"daemon\":\"bc250d\",\"version\":\"0.1.0\"}".to_string(),
            "qam-sensors" => self.handle_qam_sensors(),
            "cpu-telemetry" => self.handle_cpu_telemetry(),
            "cu-status" => self.handle_cu_status(),
            "gddr6-sensors" => self.handle_gddr6_sensors(),
            "gpu-profile" => self.with_auth(peer, POLKIT_ACTION_GPU, || self.handle_gpu_profile(&req)),
            "gpu-safe-point" => self.with_auth(peer, POLKIT_ACTION_GPU, || self.handle_gpu_safe_point(&req)),
            "gpu-range" => self.with_auth(peer, POLKIT_ACTION_GPU, || self.handle_gpu_range(&req)),
            "gpu-fixed" => self.with_auth(peer, POLKIT_ACTION_GPU, || self.handle_gpu_fixed(&req)),
            "gpu-resets" => self.handle_gpu_resets(),
            "fan-channel" => self.with_auth(peer, POLKIT_ACTION_FAN, || self.handle_fan_channel(&req)),
            "fan-system" => self.with_auth(peer, POLKIT_ACTION_FAN, || self.handle_fan_system(&req)),
            "fan-resume" => self.with_auth(peer, POLKIT_ACTION_FAN, || self.handle_fan_resume()),
            "cu-mode" => self.with_auth(peer, POLKIT_ACTION_CU, || self.handle_cu_mode(&req)),
            "cu-table" => self.with_auth(peer, POLKIT_ACTION_CU, || self.handle_cu_table(&req)),
            "service" => self.with_auth(peer, POLKIT_ACTION_GPU, || self.handle_service(&req)),
            "drop-caches" => self.with_auth(peer, POLKIT_ACTION_GPU, || self.handle_drop_caches()),
            "smu-read" => self.with_auth(peer, POLKIT_ACTION_GPU, || self.handle_smu_read(&req)),
            other => json_err("QUICK_ACCESS_INVALID_REQUEST", &format!("Unsupported operation: {other}")),
        }
    }

    fn with_auth(&self, peer: UCred, action_id: &str, f: impl FnOnce() -> String) -> String {
        if peer.uid == 0 {
            return f();
        }
        if let Ok(cache) = self.auth_cache.lock() {
            if let Some(&exp) = cache.get(&(peer.uid, action_id.to_string())) {
                if Instant::now() < exp {
                    return f();
                }
            }
        }
        let start_time = read_pid_start_time(peer.pid).unwrap_or(0);
        match self.bus.polkit_check_pid(peer.pid as u32, start_time, peer.uid, action_id) {
            Ok(true) => {
                if let Ok(mut cache) = self.auth_cache.lock() {
                    cache.insert((peer.uid, action_id.to_string()), Instant::now() + Duration::from_secs(300));
                }
                f()
            }
            Ok(false) => json_err("BC250-AUTH-002", "Authorization denied by Polkit."),
            Err(e) => json_err("BC250-AUTH-002", &format!("Polkit check failed: {e}")),
        }
    }

    fn handle_qam_sensors(&self) -> String {
        let (p, _flags, _ts) = self.shm.cached();
        let opt_i32 = |v: i32| if v == I32_UNAVAILABLE { "null".to_string() } else { v.to_string() };
        let opt_temp = |v: i32| {
            if v == I32_UNAVAILABLE {
                "null".to_string()
            } else {
                format!("{:.1}", v as f64 / 1000.0)
            }
        };
        format!(
            concat!(
                "{{\"ok\":true,\"protocol\":21,\"source\":\"bc250d-shm\",",
                "\"gpu_core_mhz\":{},\"gpu_memory_clock_mhz\":{},\"gpu_soc_clock_mhz\":{},",
                "\"gpu_fabric_clock_mhz\":{},\"gpu_voltage_mv\":{},\"gpu_busy_percent\":{},",
                "\"gpu_temperature_c\":{},\"gpu_vram_used_mib\":{},\"gpu_vram_total_mib\":{},",
                "\"gpu_gtt_used_mib\":{},\"gpu_gtt_total_mib\":{},",
                "\"board_temperature_c\":{},\"vrm_mos_temperature_c\":{},",
                "\"nvme_temperature_c\":{},\"nvme_hotspot_temperature_c\":{},",
                "\"cpu_frequency_mhz\":{},\"cpu_temperature_c\":{},\"cpu_voltage_mv\":{}}}"
            ),
            opt_i32(p.gpu_core_mhz),
            opt_i32(p.gpu_mem_mhz),
            opt_i32(p.gpu_soc_mhz),
            opt_i32(p.gpu_fabric_mhz),
            opt_i32(p.gpu_voltage_mv),
            opt_i32(p.gpu_busy_percent),
            opt_temp(p.gpu_temp_millic),
            opt_i32(p.gpu_vram_used_mib),
            opt_i32(p.gpu_vram_total_mib),
            opt_i32(p.gpu_gtt_used_mib),
            opt_i32(p.gpu_gtt_total_mib),
            opt_temp(p.board_temp_millic),
            opt_temp(p.vrm_mos_temp_millic),
            opt_temp(p.nvme_temp_millic),
            opt_temp(p.nvme_hotspot_millic),
            opt_i32(p.cpu_avg_freq_mhz),
            opt_temp(p.cpu_temp_millic),
            opt_i32(p.cpu_voltage_mv),
        )
    }

    fn handle_cpu_telemetry(&self) -> String {
        let (p, _flags, _ts) = self.shm.cached();
        let freq = if p.cpu_avg_freq_mhz == I32_UNAVAILABLE { "null".to_string() } else { p.cpu_avg_freq_mhz.to_string() };
        let temp = if p.cpu_temp_millic == I32_UNAVAILABLE { "null".to_string() } else { format!("{:.1}", p.cpu_temp_millic as f64 / 1000.0) };
        let volt = if p.cpu_voltage_mv == I32_UNAVAILABLE { "null".to_string() } else { p.cpu_voltage_mv.to_string() };
        format!(
            "{{\"ok\":true,\"protocol\":21,\"source\":\"bc250d-shm\",\"cpu_frequency_mhz\":{freq},\"cpu_temperature_c\":{temp},\"cpu_voltage_mv\":{volt}}}"
        )
    }

    fn handle_gpu_profile(&self, req: &Request) -> String {
        let profile = req.args.get("profile").or_else(|| req.args.get("arg0")).map(String::as_str).unwrap_or("");
        let (min_mhz, max_mhz) = match profile {
            "balanced" => (500u32, 1500u32),
            "gaming" => (1000u32, 1850u32),
            "benchmark" => (1000u32, 2000u32),
            _ => return json_err("QUICK_ACCESS_GPU_PROFILE", "Unknown or unsupported GPU profile."),
        };
        // Check desktop custom profile overrides if present
        let (min_mhz, max_mhz) = load_gpu_override(profile).unwrap_or((min_mhz, max_mhz));
        self.apply_cyan_range(min_mhz, max_mhz)
    }

    fn handle_gpu_safe_point(&self, req: &Request) -> String {
        let raw = req.args.get("frequency").or_else(|| req.args.get("arg0")).map(String::as_str).unwrap_or("");
        let Ok(freq) = raw.parse::<u32>() else {
            return json_err("QUICK_ACCESS_GPU_SAFE_POINT", "Invalid frequency value.");
        };
        if !(1000..=3000).contains(&freq) {
            return json_err("QUICK_ACCESS_GPU_SAFE_POINT", "Frequency out of safe range.");
        }
        self.apply_cyan_range(1000, freq)
    }

    fn handle_gpu_range(&self, req: &Request) -> String {
        let min_s = req.args.get("min").or_else(|| req.args.get("arg0")).map(String::as_str).unwrap_or("");
        let max_s = req.args.get("max").or_else(|| req.args.get("arg1")).map(String::as_str).unwrap_or("");
        let (Ok(min_mhz), Ok(max_mhz)) = (min_s.parse::<u32>(), max_s.parse::<u32>()) else {
            return json_err("QUICK_ACCESS_INVALID_REQUEST", "Invalid min/max GPU frequency.");
        };
        self.apply_cyan_range(min_mhz, max_mhz)
    }

    fn handle_gpu_fixed(&self, req: &Request) -> String {
        let raw = req.args.get("freq").or_else(|| req.args.get("frequency")).or_else(|| req.args.get("arg0")).map(String::as_str).unwrap_or("");
        let Ok(freq) = raw.parse::<u32>() else {
            return json_err("QUICK_ACCESS_INVALID_REQUEST", "Invalid fixed GPU frequency.");
        };
        let _guard = self.gpu_write_lock.lock();
        let allowed = match self.bus.cyan_allowed_range() {
            Ok(r) => r,
            Err(e) => return json_err("QUICK_ACCESS_GPU_DBUS", &format!("Cyan D-Bus not ready: {e}")),
        };
        if !(allowed.0..=allowed.1).contains(&freq) {
            return json_err(
                "QUICK_ACCESS_GPU_ALLOWED",
                &format!("Requested {freq} MHz outside Cyan allowed {}-{} MHz.", allowed.0, allowed.1),
            );
        }
        if let Err(e) = self.bus.cyan_set_fixed(freq) {
            return json_err("QUICK_ACCESS_GPU_DBUS", &format!("Cyan SetFixedFrequency failed: {e}"));
        }
        let deadline = Instant::now() + Duration::from_secs(3);
        let mut observed = (0u32, 0u32);
        while Instant::now() < deadline {
            if let Ok(cur) = self.bus.cyan_current_range() {
                observed = cur;
                if cur.1 == freq {
                    let perf = self.bus.cyan_performance_enabled().unwrap_or(true);
                    return format!(
                        "{{\"ok\":true,\"protocol\":21,\"gpu_range\":[{},{}],\"gpu_performance_enabled\":{perf}}}",
                        cur.0, cur.1
                    );
                }
            }
            std::thread::sleep(Duration::from_millis(20));
        }
        json_err(
            "QUICK_ACCESS_GPU_VERIFY",
            &format!("Cyan reported {observed:?}, expected fixed {freq} MHz."),
        )
    }

    fn handle_gpu_resets(&self) -> String {
        if let Ok(guard) = self.resets_cache.lock() {
            if let Some((at, count)) = *guard {
                if at.elapsed() < Duration::from_secs(15) {
                    return format!("{{\"ok\":true,\"gpu_resets\":{count}}}");
                }
            }
        }
        let mut count = 0u32;
        if let Ok(out) = std::process::Command::new("/usr/bin/journalctl")
            .args(["-k", "-b", "0", "--no-pager", "-q", "-g", "GPU reset|ring .* timeout"])
            .output()
        {
            if out.status.success() {
                let text = String::from_utf8_lossy(&out.stdout);
                count = text.lines().filter(|l| l.contains("amdgpu")).count() as u32;
            }
        }
        if let Ok(mut guard) = self.resets_cache.lock() {
            *guard = Some((Instant::now(), count));
        }
        format!("{{\"ok\":true,\"gpu_resets\":{count}}}")
    }

    fn apply_cyan_range(&self, min_mhz: u32, max_mhz: u32) -> String {
        let _guard = self.gpu_write_lock.lock();
        let allowed = match self.bus.cyan_allowed_range() {
            Ok(r) => r,
            Err(e) => return json_err("QUICK_ACCESS_GPU_DBUS", &format!("Cyan D-Bus not ready: {e}")),
        };
        if !(allowed.0 <= min_mhz && min_mhz <= max_mhz && max_mhz <= allowed.1) {
            return json_err(
                "QUICK_ACCESS_GPU_ALLOWED",
                &format!("Requested {min_mhz}-{max_mhz} MHz outside Cyan allowed {}-{} MHz.", allowed.0, allowed.1),
            );
        }
        if let Err(e) = self.bus.cyan_set_range(min_mhz, max_mhz) {
            return json_err("QUICK_ACCESS_GPU_DBUS", &format!("Cyan SetRange failed: {e}"));
        }
        let deadline = Instant::now() + Duration::from_secs(3);
        let mut observed = (0u32, 0u32);
        while Instant::now() < deadline {
            if let Ok(cur) = self.bus.cyan_current_range() {
                observed = cur;
                if cur == (min_mhz, max_mhz) {
                    let perf = self.bus.cyan_performance_enabled().unwrap_or(false);
                    return format!(
                        "{{\"ok\":true,\"protocol\":21,\"gpu_range\":[{min_mhz},{max_mhz}],\"gpu_performance_enabled\":{perf}}}"
                    );
                }
            }
            std::thread::sleep(Duration::from_millis(20));
        }
        json_err(
            "QUICK_ACCESS_GPU_VERIFY",
            &format!("Cyan reported {observed:?}, expected ({min_mhz}, {max_mhz})."),
        )
    }

    fn handle_fan_channel(&self, req: &Request) -> String {
        let _guard = self.fan_write_lock.lock();
        let ch_s = req.args.get("channel").or_else(|| req.args.get("arg0")).map(String::as_str).unwrap_or("");
        let tgt_s = req.args.get("target").or_else(|| req.args.get("arg1")).map(String::as_str).unwrap_or("");
        let Ok(ch) = ch_s.parse::<u8>() else {
            return json_err("QUICK_ACCESS_INVALID_REQUEST", "Invalid fan channel.");
        };
        let duty = if tgt_s == "automatic" {
            None
        } else {
            let Ok(pct) = tgt_s.parse::<u32>() else {
                return json_err("QUICK_ACCESS_INVALID_REQUEST", "Invalid fan target.");
            };
            if !(20..=100).contains(&pct) {
                return json_err("QUICK_ACCESS_INVALID_REQUEST", "Fan percent must be 20..100.");
            }
            Some(((pct * 255 + 50) / 100) as u8)
        };
        match apply_pwm_channel(ch, duty) {
            Ok((mode, readback)) => format!(
                "{{\"ok\":true,\"protocol\":21,\"channel\":{ch},\"pwm_enable\":{mode},\"duty\":{readback}}}"
            ),
            Err(e) => json_err("BC250-FAN-001", &e),
        }
    }

    fn handle_fan_system(&self, req: &Request) -> String {
        let _guard = self.fan_write_lock.lock();
        let preset = req.args.get("preset").or_else(|| req.args.get("arg0")).map(String::as_str).unwrap_or("");
        let duty = match preset {
            "quiet" => Some(102u8),
            "balanced" => Some(153u8),
            "boost" => Some(204u8),
            "automatic" => None,
            _ => return json_err("QUICK_ACCESS_INVALID_REQUEST", "Unsupported fan preset."),
        };
        for ch in [1u8, 3, 4, 5] {
            if let Err(e) = apply_pwm_channel(ch, duty) {
                return json_err("BC250-FAN-001", &format!("PWM{ch}: {e}"));
            }
        }
        format!("{{\"ok\":true,\"protocol\":21,\"system_fan_preset\":{}}}", json_escape(preset))
    }

    fn handle_cu_status(&self) -> String {
        if let Some(raw) = read_cu_live_state_json() {
            return raw.trim().to_string();
        }
        let (p, _flags, _ts) = self.shm.cached();
        if p.cu_active != I32_UNAVAILABLE {
            return format!(
                "{{\"ok\":true,\"active_cus\":{},\"total_cus\":{},\"masks\":[{},{},{},{}]}}",
                p.cu_active, p.cu_total, p.cu_masks[0], p.cu_masks[1], p.cu_masks[2], p.cu_masks[3]
            );
        }
        json_err("BC250-CU-001", "CU live state snapshot unavailable.")
    }

    fn handle_gddr6_sensors(&self) -> String {
        match self.smu.read_gddr6_temps() {
            Ok(chips_mc) => {
                let mut valid_vals = Vec::new();
                let mut chips_json = Vec::with_capacity(8);
                let mut hotspot_c: Option<f64> = None;
                let mut hotspot_chip: Option<usize> = None;
                for (idx, &mc) in chips_mc.iter().enumerate() {
                    if mc != I32_UNAVAILABLE {
                        let c = mc as f64 / 1000.0;
                        valid_vals.push(c);
                        if hotspot_c.map(|h| c > h).unwrap_or(true) {
                            hotspot_c = Some(c);
                            hotspot_chip = Some(idx);
                        }
                        chips_json.push(format!("{{\"chip\":{idx},\"temperature_c\":{c:.1}}}"));
                    }
                }
                let avg = if valid_vals.is_empty() {
                    "null".to_string()
                } else {
                    format!("{:.1}", valid_vals.iter().sum::<f64>() / valid_vals.len() as f64)
                };
                let hot = hotspot_c.map(|v| format!("{v:.1}")).unwrap_or_else(|| "null".to_string());
                let hot_idx = hotspot_chip.map(|i| i.to_string()).unwrap_or_else(|| "null".to_string());
                format!(
                    "{{\"ok\":true,\"protocol\":21,\"gddr6_available\":{},\"gddr6_chips\":[{}],\"gddr6_average_c\":{avg},\"gddr6_hotspot_c\":{hot},\"gddr6_hotspot_chip\":{hot_idx}}}",
                    !valid_vals.is_empty(),
                    chips_json.join(",")
                )
            }
            Err(e) => {
                let reason = if e.starts_with("GDDR6_PATCH_INACTIVE") {
                    "GDDR6_PATCH_INACTIVE"
                } else {
                    "GDDR6_UNAVAILABLE"
                };
                format!(
                    "{{\"ok\":true,\"protocol\":21,\"gddr6_available\":false,\"gddr6_reason\":{},\"error\":{}}}",
                    json_escape(reason),
                    json_escape(&e)
                )
            }
        }
    }

    fn handle_fan_resume(&self) -> String {
        let _guard = self.fan_write_lock.lock();
        let _ = fs::remove_file("/run/bc250-control-center/fan-override.json");
        let _ = std::process::Command::new("/usr/bin/systemctl")
            .args(["restart", "bc250-fan-control.service"])
            .status();
        "{\"ok\":true,\"protocol\":21,\"system_fan_override\":false}".to_string()
    }

    fn handle_cu_table(&self, req: &Request) -> String {
        let _guard = self.cu_write_lock.lock();
        let mut masks = [0u32; 4];
        for i in 0..4 {
            let key = format!("arg{i}");
            let raw = req.args.get(&key).map(String::as_str).unwrap_or("");
            let Ok(v) = raw.parse::<u32>() else {
                return json_err("QUICK_ACCESS_INVALID_REQUEST", "cu-table requires 4 integer row masks (0..31).");
            };
            masks[i] = v;
        }
        match apply_cu_masks(masks) {
            Ok(active) => format!(
                "{{\"ok\":true,\"protocol\":21,\"cu_active_cus\":{active},\"cu_masks\":[{},{},{},{}]}}",
                masks[0], masks[1], masks[2], masks[3]
            ),
            Err(e) => json_err("BC250-CU-001", &e),
        }
    }

    fn handle_cu_mode(&self, req: &Request) -> String {
        let _guard = self.cu_write_lock.lock();
        let mode_s = req.args.get("mode").or_else(|| req.args.get("arg0")).map(String::as_str).unwrap_or("");
        let Ok(target) = mode_s.parse::<u32>() else {
            return json_err("QUICK_ACCESS_INVALID_REQUEST", "Invalid CU target.");
        };
        let masks = match canonical_cu_masks(target) {
            Ok(m) => m,
            Err(e) => return json_err("BC250-CU-001", &e),
        };
        match apply_cu_masks(masks) {
            Ok(active) => format!(
                "{{\"ok\":true,\"protocol\":21,\"cu_active_cus\":{active},\"cu_masks\":[{},{},{},{}]}}",
                masks[0], masks[1], masks[2], masks[3]
            ),
            Err(e) => json_err("BC250-CU-001", &e),
        }
    }

    fn handle_service(&self, req: &Request) -> String {
        const ALLOWED_UNITS: &[&str] = &[
            "cyan-skillfish-governor-smu.service",
            "oberon-governor.service",
            "bc250-fan-control.service",
            "bc250-cu-live-manager.service",
            "bc250-smu-oc.service",
            "bc250-memory.service",
            "bc250d.service",
        ];
        const ALLOWED_ACTIONS: &[&str] = &["start", "stop", "restart", "enable", "disable"];
        let action = req.args.get("action").or_else(|| req.args.get("arg0")).map(String::as_str).unwrap_or("");
        let unit = req.args.get("unit").or_else(|| req.args.get("arg1")).map(String::as_str).unwrap_or("");
        if !ALLOWED_ACTIONS.contains(&action) || !ALLOWED_UNITS.contains(&unit) {
            return json_err("BC250-SERVICE-003", "Unsupported service action or unit.");
        }
        if matches!(action, "start" | "restart")
            && matches!(unit, "cyan-skillfish-governor-smu.service" | "oberon-governor.service")
        {
            let _ = std::process::Command::new("/usr/bin/udevadm")
                .args(["trigger", "--subsystem-match=drm", "--action=change"])
                .status();
            let _ = std::process::Command::new("/usr/bin/udevadm")
                .args(["settle", "--timeout=3"])
                .status();
        }
        match std::process::Command::new("/usr/bin/systemctl").args([action, unit]).output() {
            Ok(out) if out.status.success() => format!(
                "{{\"ok\":true,\"action\":{},\"unit\":{}}}",
                json_escape(action),
                json_escape(unit)
            ),
            Ok(out) => json_err("BC250-SERVICE-003", String::from_utf8_lossy(&out.stderr).trim()),
            Err(e) => json_err("BC250-SERVICE-003", &format!("systemctl exec failed: {e}")),
        }
    }

    fn handle_drop_caches(&self) -> String {
        let _ = std::process::Command::new("/usr/bin/sync").status();
        match fs::write("/proc/sys/vm/drop_caches", "3\n") {
            Ok(()) => "{\"ok\":true,\"dropped\":true}".to_string(),
            Err(e) => json_err("BC250-CMD-001", &format!("drop_caches failed: {e}")),
        }
    }

    fn handle_smu_read(&self, req: &Request) -> String {
        if !is_bc250_dmi() {
            return json_err("BC250-HW-001", "Not an AMD BC-250.");
        }
        let raw = req.args.get("reg").or_else(|| req.args.get("arg0")).map(String::as_str).unwrap_or("");
        let reg = if let Some(hex) = raw.strip_prefix("0x").or_else(|| raw.strip_prefix("0X")) {
            u32::from_str_radix(hex, 16)
        } else {
            raw.parse::<u32>()
        };
        let Ok(reg_u32) = reg else {
            return json_err("QUICK_ACCESS_INVALID_REQUEST", "Invalid SMN register address.");
        };
        match self.smu.read_smu_reg(reg_u32) {
            Ok(val) => format!("{{\"ok\":true,\"reg\":\"0x{reg_u32:08x}\",\"value\":\"0x{val:08x}\"}}"),
            Err(e) => json_err("BC250-HW-001", &e),
        }
    }
}

fn read_pid_start_time(pid: i32) -> Option<u64> {
    let text = fs::read_to_string(format!("/proc/{pid}/stat")).ok()?;
    let after = text.rsplit_once(')')?.1;
    let fields: Vec<&str> = after.split_whitespace().collect();
    fields.get(19)?.parse::<u64>().ok()
}

fn load_gpu_override(profile_key: &str) -> Option<(u32, u32)> {
    let text = fs::read_to_string("/etc/bc250-control-center/decky-gpu-profiles.json").ok()?;
    let needle = format!("\"key\":\"{profile_key}\"");
    let needle_sp = format!("\"key\": \"{profile_key}\"");
    let pos = text.find(&needle).or_else(|| text.find(&needle_sp))?;
    let slice = &text[pos..text.len().min(pos + 200)];
    let end = slice.find('}').unwrap_or(slice.len());
    let obj = &slice[..end];
    let min_v = extract_u32(obj, "\"min\":")?;
    let max_v = extract_u32(obj, "\"max\":")?;
    if (100..=max_v).contains(&min_v) && max_v <= 3000 {
        Some((min_v, max_v))
    } else {
        None
    }
}

fn extract_u32(text: &str, key: &str) -> Option<u32> {
    let idx = text.find(key)?;
    let rest = text[idx + key.len()..].trim_start();
    let end = rest.find(|c: char| !c.is_ascii_digit()).unwrap_or(rest.len());
    rest[..end].parse::<u32>().ok()
}
