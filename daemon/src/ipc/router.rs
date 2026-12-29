// SPDX-License-Identifier: GPL-2.0-only
//! Finite, typed IPC command router for `bc250d`.
//! Enforces `SO_PEERCRED` + Polkit authorization (non-root) and executes
//! Hardware actions use the protected helper where native parity is incomplete.

use std::fs;
use std::os::unix::fs::MetadataExt;
use std::path::Path;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

use crate::protocol::{json_err, json_escape, parse_request_line, Request};
use crate::telemetry::I32_UNAVAILABLE;
use crate::hardware::dbus_cyan::SystemBusClient;
use crate::hardware::sensors::{is_bc250_dmi, now_unix_ms};
use crate::hardware::smu::SmuBroker;
use crate::shm::TelemetryShm;
use crate::sys::UCred;

const POLKIT_ACTION_GPU: &str = "io.github.movacx.bc250-control-center.governor-config";
#[cfg(test)]
const POLKIT_ACTION_FAN: &str = "io.github.movacx.bc250-control-center.fan-pwm";
#[cfg(test)]
const POLKIT_ACTION_CU: &str = "io.github.movacx.bc250-control-center.compute-units";
const POLKIT_ACTION_SERVICE: &str = "io.github.movacx.bc250-control-center.service-control";
const POLKIT_ACTION_MAINTENANCE: &str = "io.github.movacx.bc250-control-center.maintenance";

pub struct CommandRouter {
    bus: SystemBusClient,
    smu: SmuBroker,
    shm: Arc<TelemetryShm>,
    gpu_write_lock: Mutex<()>,
    resets_cache: Mutex<Option<(Instant, u32)>>,
}

impl CommandRouter {
    pub fn new(shm: Arc<TelemetryShm>) -> Self {
        Self {
            bus: SystemBusClient::new(),
            smu: SmuBroker::new(),
            shm,
            gpu_write_lock: Mutex::new(()),
            resets_cache: Mutex::new(None),
        }
    }

    pub fn handle_line(&self, line: &str, peer: UCred, peer_start_time: Option<u64>) -> String {
        let req = match parse_request_line(line) {
            Ok(r) => r,
            Err(e) => return json_err("BC250-CMD-001", &e),
        };
        match req.op.as_str() {
            "ping" => "{\"ok\":true,\"daemon\":\"bc250d\",\"version\":\"0.1.0\"}".to_string(),
            "qam-sensors" => self.handle_qam_sensors(),
            "cpu-telemetry" => self.handle_cpu_telemetry(),
            "cu-status" => self.handle_cu_status(),
            "gddr6-sensors" | "gpu-profile" | "gpu-safe-point" | "fan-channel" | "fan-system" | "fan-resume" | "cu-mode" | "cu-table" => {
                // The old Decky plugin runs as root and sends these over the
                // socket. Preserve upgrades without bypassing the helper's
                // pump, policy ownership, governor and SMU checks.
                if peer.uid == 0 {
                    if matches!(req.op.as_str(), "gpu-profile" | "gpu-safe-point") {
                        let _guard = self.gpu_write_lock.lock();
                        run_legacy_helper(&req)
                    } else {
                        run_legacy_helper(&req)
                    }
                } else {
                    json_err("QUICK_ACCESS_USE_HELPER", "Use the protected helper for this operation.")
                }
            },
            "gpu-range" => self.with_auth(peer, peer_start_time, POLKIT_ACTION_GPU, || self.handle_gpu_range(&req)),
            "gpu-fixed" => self.with_auth(peer, peer_start_time, POLKIT_ACTION_GPU, || self.handle_gpu_fixed(&req)),
            "gpu-resets" => self.handle_gpu_resets(),
            "service" => self.with_auth(peer, peer_start_time, POLKIT_ACTION_SERVICE, || self.handle_service(&req)),
            "drop-caches" => self.with_auth(peer, peer_start_time, POLKIT_ACTION_MAINTENANCE, || self.handle_drop_caches()),
            "smu-read" => self.with_auth(peer, peer_start_time, POLKIT_ACTION_GPU, || self.handle_smu_read(&req)),
            other => json_err("QUICK_ACCESS_INVALID_REQUEST", &format!("Unsupported operation: {other}")),
        }
    }

    fn with_auth(&self, peer: UCred, peer_start_time: Option<u64>, action_id: &str, f: impl FnOnce() -> String) -> String {
        if peer.uid == 0 {
            return f();
        }
        // Authorization belongs to the process, not every process sharing its UID.
        // Fail closed if the original peer has exited or cannot be identified.
        let Some(start_time) = verified_start_time(peer.pid, peer_start_time) else {
            return json_err("BC250-AUTH-002", "Cannot identify the requesting process.");
        };
        match self.bus.polkit_check_pid(peer.pid as u32, start_time, peer.uid, action_id) {
            Ok(true) => f(),
            Ok(false) => json_err("BC250-AUTH-002", "Authorization denied by Polkit."),
            Err(e) => json_err("BC250-AUTH-002", &format!("Polkit check failed: {e}")),
        }
    }

    fn handle_qam_sensors(&self) -> String {
        let (p, flags, ts) = self.shm.cached();
        if ts == 0 || now_unix_ms().abs_diff(ts) > 2_500 {
            return json_err("BC250-TELEMETRY-STALE", "The telemetry sampler has no fresh reading.");
        }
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
                "\"cpu_frequency_mhz\":{},\"cpu_temperature_c\":{},\"cpu_voltage_mv\":{},",
                "\"vrm_available\":{},\"vrm_driver_present\":{},\"vrm_source\":{},",
                "\"vrm_input_voltage_v\":{},\"vrm_total_power_w\":{},",
                "\"vrm_cpu_temperature_c\":{},\"vrm_cpu_voltage_v\":{},\"vrm_cpu_current_a\":{},\"vrm_cpu_power_w\":{},",
                "\"vrm_gpu_temperature_c\":{},\"vrm_gpu_voltage_v\":{},\"vrm_gpu_current_a\":{},\"vrm_gpu_power_w\":{}}}"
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
            if flags & (1 << 4) != 0 { "true" } else { "false" },
            if flags & (1 << 6) != 0 { "true" } else { "false" },
            if flags & (1 << 6) != 0 { "\"kernel\"" } else { "null" },
            opt_scaled_i32(p.vrm_vin_mv, 1_000, 3),
            opt_scaled_i32(p.vrm_total_power_mw, 1_000, 2),
            opt_temp(p.vrm_cpu_temp_millic),
            opt_scaled_i32(p.vrm_cpu_vout_mv, 1_000, 3),
            opt_scaled_i32(p.vrm_cpu_iout_ma, 1_000, 2),
            opt_scaled_i32(p.vrm_cpu_power_mw, 1_000, 2),
            opt_temp(p.vrm_gpu_temp_millic),
            opt_scaled_i32(p.vrm_gpu_vout_mv, 1_000, 3),
            opt_scaled_i32(p.vrm_gpu_iout_ma, 1_000, 2),
            opt_scaled_i32(p.vrm_gpu_power_mw, 1_000, 2),
        )
    }

    fn handle_cpu_telemetry(&self) -> String {
        let (p, _flags, ts) = self.shm.cached();
        if ts == 0 || now_unix_ms().abs_diff(ts) > 2_500 {
            return json_err("BC250-TELEMETRY-STALE", "The telemetry sampler has no fresh reading.");
        }
        let freq = if p.cpu_avg_freq_mhz == I32_UNAVAILABLE { "null".to_string() } else { p.cpu_avg_freq_mhz.to_string() };
        let temp = if p.cpu_temp_millic == I32_UNAVAILABLE { "null".to_string() } else { format!("{:.1}", p.cpu_temp_millic as f64 / 1000.0) };
        let volt = if p.cpu_voltage_mv == I32_UNAVAILABLE { "null".to_string() } else { p.cpu_voltage_mv.to_string() };
        format!(
            "{{\"ok\":true,\"protocol\":21,\"source\":\"bc250d-shm\",\"cpu_frequency_mhz\":{freq},\"cpu_temperature_c\":{temp},\"cpu_voltage_mv\":{volt}}}"
        )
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

    fn handle_cu_status(&self) -> String {
        // The helper snapshot requires ownership, boot ID and topology checks
        // that this daemon does not implement yet. Do not present it as live.
        json_err("QUICK_ACCESS_USE_HELPER", "Use the protected helper for verified CU status.")
    }

    fn handle_service(&self, req: &Request) -> String {
        const ALLOWED_UNITS: &[&str] = &[
            "cyan-skillfish-governor-smu.service",
            "oberon-governor.service",
        ];
        let action = req.args.get("action").or_else(|| req.args.get("arg0")).map(String::as_str).unwrap_or("");
        let unit = req.args.get("unit").or_else(|| req.args.get("arg1")).map(String::as_str).unwrap_or("");
        if action != "restart" || !ALLOWED_UNITS.contains(&unit) {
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
        match self.smu.read_smu_reg_coordinated(reg_u32) {
            Ok(val) => format!("{{\"ok\":true,\"reg\":\"0x{reg_u32:08x}\",\"value\":\"0x{val:08x}\"}}"),
            Err(e) => json_err("BC250-HW-001", &e),
        }
    }
}

fn opt_scaled_i32(value: i32, divisor: i32, decimals: usize) -> String {
    if value == I32_UNAVAILABLE {
        "null".to_string()
    } else {
        format!("{:.*}", decimals, value as f64 / divisor as f64)
    }
}

fn legacy_helper_args(req: &Request) -> Result<Vec<&str>, &'static str> {
    let arg = |name: &str, position: &str| {
        req.args.get(name).or_else(|| req.args.get(position)).map(String::as_str)
    };
    let args = match req.op.as_str() {
        "gddr6-sensors" | "fan-resume" => vec![],
        "gpu-profile" => vec![arg("profile", "arg0").ok_or("Missing GPU profile.")?],
        "gpu-safe-point" => vec![arg("frequency", "arg0").ok_or("Missing GPU frequency.")?],
        "cu-mode" => vec![arg("mode", "arg0").ok_or("Missing CU mode.")?],
        "cu-table" => vec![
            arg("arg0", "arg0").ok_or("Missing CU mask.")?,
            arg("arg1", "arg1").ok_or("Missing CU mask.")?,
            arg("arg2", "arg2").ok_or("Missing CU mask.")?,
            arg("arg3", "arg3").ok_or("Missing CU mask.")?,
        ],
        "fan-system" => vec![arg("preset", "arg0").ok_or("Missing fan preset.")?],
        "fan-channel" => vec![
            arg("channel", "arg0").ok_or("Missing fan channel.")?,
            arg("target", "arg1").ok_or("Missing fan target.")?,
        ],
        _ => return Err("Unsupported helper operation."),
    };
    if args.iter().any(|value| value.len() > 64 || value.contains('\0')) {
        return Err("Invalid helper argument.");
    }
    Ok(args)
}

fn run_legacy_helper(req: &Request) -> String {
    run_legacy_helper_at(req, Path::new("/usr/libexec/bc250-control-center/bc250-quick-access-helper"), 0)
}

fn run_legacy_helper_at(req: &Request, helper: &Path, expected_uid: u32) -> String {
    let args = match legacy_helper_args(req) {
        Ok(args) => args,
        Err(message) => return json_err("QUICK_ACCESS_INVALID_REQUEST", message),
    };
    let Ok(metadata) = fs::symlink_metadata(helper) else {
        return json_err("QUICK_ACCESS_COMPONENT_MISSING", "Protected Quick Access helper is missing.");
    };
    if !metadata.file_type().is_file() || metadata.uid() != expected_uid || metadata.mode() & 0o022 != 0 || metadata.mode() & 0o100 == 0 {
        return json_err("QUICK_ACCESS_COMPONENT_MISSING", "Quick Access helper is not protected.");
    }
    let result = std::process::Command::new(helper)
        .arg(&req.op).args(args)
        .env_clear()
        .env("PATH", "/usr/sbin:/usr/bin:/sbin:/bin")
        .env("LANG", "C.UTF-8").env("LC_ALL", "C.UTF-8")
        .output();
    let Ok(output) = result else {
        return json_err("QUICK_ACCESS_COMPONENT_MISSING", "Protected Quick Access helper could not start.");
    };
    if !output.status.success() {
        let stderr = String::from_utf8_lossy(&output.stderr);
        let message = stderr.trim().strip_prefix("ERR ").unwrap_or(stderr.trim());
        let code = message.split_once(':').map(|(code, _)| code)
            .filter(|code| code.starts_with("QUICK_ACCESS_") && code.chars().all(|c| c.is_ascii_uppercase() || c.is_ascii_digit() || c == '_'))
            .unwrap_or("QUICK_ACCESS_COMPONENT_MISSING");
        return json_err(code, if message.is_empty() { "Quick Access helper failed." } else { message });
    }
    let stdout = String::from_utf8_lossy(&output.stdout);
    let reply = stdout.trim();
    if !reply.starts_with('{') || !reply.ends_with('}') || reply.contains('\n') {
        return json_err("QUICK_ACCESS_PROTOCOL_MISMATCH", "Quick Access helper returned an invalid response.");
    }
    reply.to_string()
}

pub fn read_pid_start_time(pid: i32) -> Option<u64> {
    let text = fs::read_to_string(format!("/proc/{pid}/stat")).ok()?;
    let after = text.rsplit_once(')')?.1;
    let fields: Vec<&str> = after.split_whitespace().collect();
    fields.get(19)?.parse::<u64>().ok()
}

fn verified_start_time(pid: i32, initial: Option<u64>) -> Option<u64> {
    initial.filter(|&start| read_pid_start_time(pid) == Some(start))
}

#[cfg(test)]
mod auth_tests {
    use super::{legacy_helper_args, run_legacy_helper_at, read_pid_start_time, verified_start_time, POLKIT_ACTION_CU, POLKIT_ACTION_FAN,
        POLKIT_ACTION_GPU, POLKIT_ACTION_MAINTENANCE, POLKIT_ACTION_SERVICE};
    use crate::protocol::parse_request_line;
    use std::os::unix::fs::{MetadataExt, PermissionsExt};

    #[test]
    fn qam_sensor_snapshot_includes_native_vrm_fields_when_available() {
        let dir = std::env::temp_dir().join(format!("bc250-qam-vrm-test-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let shm = std::sync::Arc::new(crate::shm::TelemetryShm::open_or_create(&dir.join("telemetry.shm")).unwrap());
        let mut sample = crate::telemetry::TelemetryPayload::default();
        sample.vrm_vin_mv = 11_860;
        sample.vrm_cpu_iout_ma = 12_300;
        sample.vrm_gpu_power_mw = 13_900;
        let router = super::CommandRouter::new(shm.clone());
        assert!(router.handle_qam_sensors().contains("BC250-TELEMETRY-STALE"));
        assert!(router.handle_cpu_telemetry().contains("BC250-TELEMETRY-STALE"));
        shm.publish(sample, (1 << 4) | (1 << 6), super::now_unix_ms(), 0);
        let response = router.handle_qam_sensors();
        assert!(response.contains("\"vrm_available\":true"));
        assert!(response.contains("\"vrm_driver_present\":true"));
        assert!(response.contains("\"vrm_input_voltage_v\":11.860"));
        assert!(response.contains("\"vrm_cpu_current_a\":12.30"));
        assert!(response.contains("\"vrm_gpu_power_w\":13.90"));
        drop(router);
        std::fs::remove_dir_all(dir).unwrap();
    }

    #[test]
    fn cu_status_does_not_publish_an_unverified_shared_snapshot() {
        let dir = std::env::temp_dir().join(format!("bc250-cu-status-test-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let shm = std::sync::Arc::new(crate::shm::TelemetryShm::open_or_create(&dir.join("telemetry.shm")).unwrap());
        let mut sample = crate::telemetry::TelemetryPayload::default();
        sample.cu_active = 40;
        sample.cu_total = 40;
        sample.cu_masks = [31; 4];
        shm.publish(sample, 0, 0, 0);
        let router = super::CommandRouter::new(shm);
        assert!(router.handle_cu_status().contains("QUICK_ACCESS_USE_HELPER"));
        drop(router);
        std::fs::remove_dir_all(dir).unwrap();
    }

    #[test]
    fn older_decky_actions_keep_their_protected_helper_arguments() {
        let fan = parse_request_line("fan-channel 2 35").unwrap();
        assert_eq!(legacy_helper_args(&fan).unwrap(), ["2", "35"]);
        let profile = parse_request_line(r#"{"op":"gpu-profile","profile":"oberon-1850"}"#).unwrap();
        assert_eq!(legacy_helper_args(&profile).unwrap(), ["oberon-1850"]);
        let memory = parse_request_line("gddr6-sensors").unwrap();
        assert!(legacy_helper_args(&memory).unwrap().is_empty());
        let cu = parse_request_line("cu-table 7 7 7 7").unwrap();
        assert_eq!(legacy_helper_args(&cu).unwrap(), ["7", "7", "7", "7"]);
        assert!(legacy_helper_args(&parse_request_line("cu-table 7 7 7").unwrap()).is_err());
        assert!(legacy_helper_args(&parse_request_line("fan-channel 1").unwrap()).is_err());
        assert!(legacy_helper_args(&parse_request_line("service restart").unwrap()).is_err());
    }

    #[test]
    fn legacy_bridge_runs_only_a_protected_helper_and_preserves_reply() {
        let dir = std::env::temp_dir().join(format!("bc250-bridge-test-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let helper = dir.join("helper");
        std::fs::write(&helper, "#!/bin/sh\nprintf '%s\\n' '{\"ok\":true,\"protocol\":21}'\n").unwrap();
        std::fs::set_permissions(&helper, std::fs::Permissions::from_mode(0o700)).unwrap();
        let owner = std::fs::metadata(&helper).unwrap().uid();
        let request = parse_request_line("fan-system quiet").unwrap();
        assert_eq!(run_legacy_helper_at(&request, &helper, owner), r#"{"ok":true,"protocol":21}"#);
        std::fs::set_permissions(&helper, std::fs::Permissions::from_mode(0o722)).unwrap();
        assert!(run_legacy_helper_at(&request, &helper, owner).contains("QUICK_ACCESS_COMPONENT_MISSING"));
        std::fs::remove_file(&helper).unwrap();
        std::fs::remove_dir(&dir).unwrap();
    }

    #[test]
    fn requires_the_same_live_process_identity() {
        let pid = std::process::id() as i32;
        let start = read_pid_start_time(pid).expect("current process must exist");
        assert_eq!(verified_start_time(pid, Some(start)), Some(start));
        assert_eq!(verified_start_time(pid, Some(start.wrapping_add(1))), None);
        assert_eq!(verified_start_time(pid, None), None);
        assert_eq!(verified_start_time(-1, Some(start)), None);
    }

    #[test]
    fn every_daemon_action_exists_in_the_installed_policy() {
        let policy = include_str!("../../../platform/polkit/io.github.movacx.bc250-control-center.policy");
        for action in [POLKIT_ACTION_CU, POLKIT_ACTION_FAN, POLKIT_ACTION_GPU,
            POLKIT_ACTION_MAINTENANCE, POLKIT_ACTION_SERVICE] {
            assert!(policy.contains(&format!("<action id=\"{action}\">")), "missing policy action {action}");
        }
    }
}
