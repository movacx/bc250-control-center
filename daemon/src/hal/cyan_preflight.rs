// SPDX-License-Identifier: GPL-2.0-only
//! Native Rust replacement for `bc250-cyan-overlay-preflight`.
//! Lazily detaches stale Cyan `/patched_freq_metrics` or `/patched_gpu_metrics`
//! bind mounts below `0000:01:00.0` before `cyan-skillfish-governor-smu.service` starts.

use std::ffi::CString;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::Duration;

use crate::sys::{geteuid, umount2, MNT_DETACH};

const DEVICE: &str = "/sys/bus/pci/devices/0000:01:00.0";

fn unescape_mountinfo(field: &str) -> String {
    field
        .replace("\\040", " ")
        .replace("\\011", "\t")
        .replace("\\012", "\n")
        .replace("\\134", "\\")
}

pub fn stale_cyan_mounts(mountinfo: &str, device_root: &str) -> Vec<String> {
    let mut targets = Vec::new();
    let root_prefix = format!("{}/", device_root.trim_end_matches('/'));
    for line in mountinfo.lines() {
        let fields: Vec<&str> = line.split_whitespace().collect();
        if fields.len() < 5 {
            continue;
        }
        let mut root = unescape_mountinfo(fields[3]);
        let target = unescape_mountinfo(fields[4]);
        if let Some(stripped) = root.strip_suffix("//deleted") {
            root = stripped.to_string();
        }
        if root != "/patched_freq_metrics" && root != "/patched_gpu_metrics" {
            continue;
        }
        let Some(rel) = target.strip_prefix(&root_prefix) else {
            continue;
        };
        let parts: Vec<&str> = rel.split('/').filter(|p| !p.is_empty()).collect();
        let is_gpu_metrics = parts.as_slice() == ["gpu_metrics"];
        let is_freq1 = parts.len() == 3
            && parts[0] == "hwmon"
            && parts[1].starts_with("hwmon")
            && parts[2] == "freq1_input";
        if is_gpu_metrics || is_freq1 {
            targets.push(target);
        }
    }
    targets.reverse();
    targets
}

pub fn run_cyan_preflight() -> i32 {
    if unsafe { geteuid() } != 0 {
        eprintln!("ERROR: cyan-preflight must run as root.");
        return 77;
    }
    let device_root = fs::canonicalize(DEVICE)
        .map(|p| p.to_string_lossy().into_owned())
        .unwrap_or_else(|_| DEVICE.to_string());

    for _ in 0..16 {
        let Ok(mountinfo) = fs::read_to_string("/proc/self/mountinfo") else {
            break;
        };
        let targets = stale_cyan_mounts(&mountinfo, &device_root);
        if targets.is_empty() {
            break;
        }
        for target in targets {
            if let Ok(cstr) = CString::new(target.as_bytes()) {
                let rc = unsafe { umount2(cstr.as_ptr(), MNT_DETACH) };
                if rc != 0 {
                    let _ = Command::new("/usr/bin/umount")
                        .args(["-l", "--", &target])
                        .status();
                }
            }
        }
    }

    // Brief wait for hwmon/hwmon*/freq1_input if already appearing
    let hwmon_base = Path::new(DEVICE).join("hwmon");
    for _ in 0..20 {
        if let Ok(entries) = fs::read_dir(&hwmon_base) {
            for entry in entries.flatten() {
                let cand: PathBuf = entry.path().join("freq1_input");
                if cand.is_file() {
                    return 0;
                }
            }
        }
        std::thread::sleep(Duration::from_millis(100));
    }
    0
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn detects_stale_cyan_mounts_only() {
        let sample = "100 20 0:25 /patched_gpu_metrics//deleted /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/gpu_metrics rw - tmpfs tmpfs rw\n\
                      101 20 0:25 /patched_freq_metrics /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/hwmon/hwmon3/freq1_input rw - tmpfs tmpfs rw\n\
                      102 20 0:25 /other /sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0/hwmon/hwmon3/temp1_input rw - tmpfs tmpfs rw\n";
        let found = stale_cyan_mounts(sample, "/sys/devices/pci0000:00/0000:00:08.1/0000:01:00.0");
        assert_eq!(found.len(), 2);
        assert!(found[0].ends_with("freq1_input"));
        assert!(found[1].ends_with("gpu_metrics"));
    }
}
