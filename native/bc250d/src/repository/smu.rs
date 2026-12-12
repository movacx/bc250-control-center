// SPDX-License-Identifier: GPL-2.0-only
//! Direct in-memory broker for the AMD BC-250 SMN/SMU PCI mailbox (`0000:00:00.0`
//! config `0xB8`/`0xBC`) and Nuvoton NCT6687 fan PWM sysfs control.

use std::fs::{self, File, OpenOptions};
use std::os::unix::io::AsRawFd;
use std::path::{Path, PathBuf};
use std::sync::Mutex;
use std::time::{Duration, Instant};

use crate::sys::linux::{pread_u32, pwrite_u32};

const SMN_PCI_CONFIG: &str = "/sys/bus/pci/devices/0000:00:00.0/config";
const SMN_INDEX_OFF: i64 = 0xB8;
const SMN_DATA_OFF: i64 = 0xBC;

pub struct SmuBroker {
    file: Mutex<Option<File>>,
}

impl SmuBroker {
    pub const fn new() -> Self {
        Self {
            file: Mutex::new(None),
        }
    }

    pub fn read_smu_reg(&self, reg: u32) -> Result<u32, String> {
        let mut guard = self.file.lock().map_err(|_| "smu lock poisoned".to_string())?;
        if guard.is_none() {
            let f = OpenOptions::new()
                .read(true)
                .write(true)
                .open(SMN_PCI_CONFIG)
                .map_err(|e| format!("Cannot open {SMN_PCI_CONFIG}: {e}"))?;
            *guard = Some(f);
        }
        let fd = guard.as_ref().unwrap().as_raw_fd();
        pwrite_u32(fd, SMN_INDEX_OFF, reg).map_err(|e| format!("SMN index write: {e}"))?;
        pread_u32(fd, SMN_DATA_OFF).map_err(|e| format!("SMN data read: {e}"))
    }

    pub fn write_smu_reg(&self, reg: u32, value: u32) -> Result<(), String> {
        let mut guard = self.file.lock().map_err(|_| "smu lock poisoned".to_string())?;
        if guard.is_none() {
            let f = OpenOptions::new()
                .read(true)
                .write(true)
                .open(SMN_PCI_CONFIG)
                .map_err(|e| format!("Cannot open {SMN_PCI_CONFIG}: {e}"))?;
            *guard = Some(f);
        }
        let fd = guard.as_ref().unwrap().as_raw_fd();
        pwrite_u32(fd, SMN_INDEX_OFF, reg).map_err(|e| format!("SMN index write: {e}"))?;
        pwrite_u32(fd, SMN_DATA_OFF, value).map_err(|e| format!("SMN data write: {e}"))
    }
}

pub fn find_nct_hwmon() -> Option<PathBuf> {
    let entries = fs::read_dir("/sys/class/hwmon").ok()?;
    let mut dirs: Vec<PathBuf> = entries.flatten().map(|e| e.path()).collect();
    dirs.sort();
    for dir in dirs {
        let Ok(name) = fs::read_to_string(dir.join("name")) else {
            continue;
        };
        let lower = name.trim().to_ascii_lowercase();
        if lower.starts_with("nct668") || lower.starts_with("nct67") || lower.starts_with("nct") {
            return Some(dir);
        }
    }
    None
}

/// Fast direct NCT6687 PWM writer (mode 1 = manual, mode 2/5 = auto), verifying
/// the hardware readback without spawning `bc250-fan-pwm-helper`.
pub fn apply_pwm_channel(channel: u8, duty: Option<u8>) -> Result<(u8, u8), String> {
    if !(1..=5).contains(&channel) {
        return Err("Unsupported fan channel (must be 1..5)".into());
    }
    if Path::new("/var/lib/bc250-control-center/fan-external.json").exists() {
        return Err("FAN_EXTERNAL: the fan is handed to another program.".into());
    }
    let sensor = find_nct_hwmon().ok_or("No Nuvoton NCT hwmon device found")?;
    let enable_path = sensor.join(format!("pwm{channel}_enable"));
    let pwm_path = sensor.join(format!("pwm{channel}"));

    match duty {
        None => {
            // Automatic firmware control: try 2 (thermal cruise) or 5 (SmartFan IV)
            let target_mode = if fs::write(&enable_path, "2\n").is_ok() {
                2u8
            } else {
                fs::write(&enable_path, "5\n")
                    .map_err(|e| format!("Failed to restore automatic PWM{channel}: {e}"))?;
                5u8
            };
            let current = fs::read_to_string(&pwm_path)
                .ok()
                .and_then(|s| s.trim().parse::<u8>().ok())
                .unwrap_or(0);
            Ok((target_mode, current))
        }
        Some(val) => {
            let cur_mode = fs::read_to_string(&enable_path)
                .ok()
                .and_then(|s| s.trim().parse::<u8>().ok())
                .unwrap_or(0);
            if cur_mode != 1 {
                fs::write(&enable_path, "1\n")
                    .map_err(|e| format!("Failed to set manual mode on PWM{channel}: {e}"))?;
                let deadline = Instant::now() + Duration::from_millis(500);
                while Instant::now() < deadline {
                    if fs::read_to_string(&enable_path)
                        .ok()
                        .and_then(|s| s.trim().parse::<u8>().ok())
                        == Some(1)
                    {
                        break;
                    }
                    std::thread::sleep(Duration::from_millis(20));
                }
                std::thread::sleep(Duration::from_millis(50));
            }
            fs::write(&pwm_path, format!("{val}\n"))
                .map_err(|e| format!("Failed to write PWM{channel}={val}: {e}"))?;
            let deadline = Instant::now() + Duration::from_millis(800);
            loop {
                if let Ok(raw) = fs::read_to_string(&pwm_path) {
                    if let Ok(readback) = raw.trim().parse::<u8>() {
                        if readback == val {
                            return Ok((1, readback));
                        }
                    }
                }
                if Instant::now() >= deadline {
                    // One bounded re-write in case NCT6687 dropped first write right after auto->manual
                    let _ = fs::write(&pwm_path, format!("{val}\n"));
                    std::thread::sleep(Duration::from_millis(40));
                    let readback = fs::read_to_string(&pwm_path)
                        .ok()
                        .and_then(|s| s.trim().parse::<u8>().ok())
                        .unwrap_or(0);
                    if readback == val {
                        return Ok((1, readback));
                    }
                    return Err(format!("PWM{channel} readback mismatch (got {readback}, expected {val})"));
                }
                std::thread::sleep(Duration::from_millis(25));
            }
        }
    }
}
