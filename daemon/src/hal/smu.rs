// SPDX-License-Identifier: GPL-2.0-only
//! Direct in-memory broker for the AMD BC-250 SMN/SMU PCI mailbox (`0000:00:00.0`
//! config `0xB8`/`0xBC`) and Nuvoton NCT6687 fan PWM sysfs control.

use std::fs::{self, OpenOptions};
use std::os::unix::io::AsRawFd;
use std::os::unix::fs::OpenOptionsExt;
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant};

use crate::sys::{flock, pread_u32, pwrite_u32, LOCK_EX, LOCK_NB, LOCK_UN};

const SMN_PCI_CONFIG: &str = "/sys/bus/pci/devices/0000:00:00.0/config";
const SMN_INDEX_OFF: i64 = 0xB8;
const SMN_DATA_OFF: i64 = 0xBC;
const SMU_RUN_LOCK: &str = "/run/bc250-smu-run.lock";
const O_NOFOLLOW: i32 = 0x20000;

struct HeldFlock(i32);

impl HeldFlock {
    fn exclusive(fd: i32, description: &str) -> Result<Self, String> {
        if unsafe { flock(fd, LOCK_EX | LOCK_NB) } != 0 {
            return Err(format!("{description} is busy or unavailable."));
        }
        Ok(Self(fd))
    }
}

impl Drop for HeldFlock {
    fn drop(&mut self) {
        unsafe { flock(self.0, LOCK_UN); }
    }
}

fn coordinated_smn_read(run_lock: &Path, window: &Path, reg: u32) -> Result<u32, String> {
    // Both locks are held for the complete index/data pair. Restoring the
    // previous index avoids redirecting another client's in-flight access.
    let run = OpenOptions::new().read(true).write(true).create(true)
        .mode(0o644).custom_flags(O_NOFOLLOW).open(run_lock)
        .map_err(|e| format!("Cannot open SMU coordination lock: {e}"))?;
    let _run_lock = HeldFlock::exclusive(run.as_raw_fd(), "SMU")?;
    let pci = OpenOptions::new().read(true).write(true).open(window)
        .map_err(|e| format!("Cannot open SMN PCI window: {e}"))?;
    let fd = pci.as_raw_fd();
    let _window_lock = HeldFlock::exclusive(fd, "SMN PCI window")?;
    let saved = pread_u32(fd, SMN_INDEX_OFF).map_err(|e| format!("Cannot save SMN index: {e}"))?;
    let result = pwrite_u32(fd, SMN_INDEX_OFF, reg)
        .map_err(|e| format!("SMN index write: {e}"))
        .and_then(|()| pread_u32(fd, SMN_DATA_OFF).map_err(|e| format!("SMN data read: {e}")));
    pwrite_u32(fd, SMN_INDEX_OFF, saved).map_err(|e| format!("Cannot restore SMN index: {e}"))?;
    result
}

pub struct SmuBroker;

impl SmuBroker {
    pub const fn new() -> Self {
        Self
    }

    pub fn read_smu_reg_coordinated(&self, reg: u32) -> Result<u32, String> {
        coordinated_smn_read(Path::new(SMU_RUN_LOCK), Path::new(SMN_PCI_CONFIG), reg)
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

#[cfg(test)]
mod tests {
    use super::{coordinated_smn_read, SMN_DATA_OFF, SMN_INDEX_OFF};
    use crate::sys::{flock, LOCK_EX, LOCK_NB};
    use std::os::unix::fs::FileExt;
    use std::os::unix::io::AsRawFd;

    #[test]
    fn smn_read_coordinates_and_restores_the_previous_index() {
        let dir = std::env::temp_dir().join(format!("bc250-smn-test-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let run_path = dir.join("run.lock");
        let window_path = dir.join("pci-config");
        let window = std::fs::OpenOptions::new().read(true).write(true).create(true).open(&window_path).unwrap();
        window.set_len(256).unwrap();
        window.write_all_at(&0x12345678u32.to_le_bytes(), SMN_INDEX_OFF as u64).unwrap();
        window.write_all_at(&0xabcdef12u32.to_le_bytes(), SMN_DATA_OFF as u64).unwrap();

        let value = coordinated_smn_read(&run_path, &window_path, 0x98765432).unwrap();
        assert_eq!(value, 0xabcdef12);
        let mut original = [0; 4];
        window.read_exact_at(&mut original, SMN_INDEX_OFF as u64).unwrap();
        assert_eq!(u32::from_le_bytes(original), 0x12345678);

        let run = std::fs::OpenOptions::new().read(true).write(true).open(&run_path).unwrap();
        assert_eq!(unsafe { flock(run.as_raw_fd(), LOCK_EX | LOCK_NB) }, 0);
        assert!(coordinated_smn_read(&run_path, &window_path, 1).is_err());
        window.read_exact_at(&mut original, SMN_INDEX_OFF as u64).unwrap();
        assert_eq!(u32::from_le_bytes(original), 0x12345678);
        drop(run);
        drop(window);
        std::fs::remove_file(run_path).unwrap();
        std::fs::remove_file(window_path).unwrap();
        std::fs::remove_dir(dir).unwrap();
    }
}
