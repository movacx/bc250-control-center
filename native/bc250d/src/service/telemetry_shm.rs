// SPDX-License-Identifier: GPL-2.0-only
//! Seqlock shared-memory publisher for `/run/bc250d/telemetry.shm`.

use std::fs::{self, File, OpenOptions};
use std::os::unix::io::AsRawFd;
use std::path::Path;
use std::ptr;
use std::sync::atomic::{fence, Ordering};
use std::sync::Mutex;

use crate::model::telemetry::{
    SHM_PATH, TELEMETRY_MAGIC, TELEMETRY_SHM_SIZE, TELEMETRY_VERSION, TelemetryPage,
    TelemetryPayload,
};
use crate::sys::linux::{ftruncate, mmap, munmap, set_mode, MAP_FAILED, MAP_SHARED, PROT_READ, PROT_WRITE};

pub struct TelemetryShm {
    _file: File,
    ptr: *mut TelemetryPage,
    last_snapshot: Mutex<(TelemetryPayload, u32, u64)>,
}

unsafe impl Send for TelemetryShm {}
unsafe impl Sync for TelemetryShm {}

impl TelemetryShm {
    pub fn open_or_create(path: &Path) -> std::io::Result<Self> {
        if let Some(parent) = path.parent() {
            fs::create_dir_all(parent)?;
            let _ = set_mode(parent, 0o755);
        }
        let file = OpenOptions::new()
            .read(true)
            .write(true)
            .create(true)
            .open(path)?;
        let rc = unsafe { ftruncate(file.as_raw_fd(), TELEMETRY_SHM_SIZE as i64) };
        if rc != 0 {
            return Err(std::io::Error::last_os_error());
        }
        let _ = set_mode(path, 0o644);
        let raw = unsafe {
            mmap(
                ptr::null_mut(),
                TELEMETRY_SHM_SIZE,
                PROT_READ | PROT_WRITE,
                MAP_SHARED,
                file.as_raw_fd(),
                0,
            )
        };
        if raw == MAP_FAILED {
            return Err(std::io::Error::last_os_error());
        }
        let page = raw.cast::<TelemetryPage>();
        unsafe {
            ptr::write_bytes(raw, 0, TELEMETRY_SHM_SIZE);
            (*page).header.magic = TELEMETRY_MAGIC;
            (*page).header.version = TELEMETRY_VERSION;
            (*page).header.seq.store(0, Ordering::Release);
        }
        Ok(Self {
            _file: file,
            ptr: page,
            last_snapshot: Mutex::new((TelemetryPayload::default(), 0, 0)),
        })
    }

    pub fn publish(&self, payload: TelemetryPayload, flags: u32, updated_unix_ms: u64, duration_us: u32) {
        if let Ok(mut guard) = self.last_snapshot.lock() {
            *guard = (payload, flags, updated_unix_ms);
        }
        unsafe {
            let page = &mut *self.ptr;
            let seq = page.header.seq.load(Ordering::Relaxed);
            page.header.seq.store(seq.wrapping_add(1), Ordering::Release); // Odd = writing
            fence(Ordering::Release);
            ptr::write_volatile(&mut page.payload, payload);
            page.header.updated_unix_ms = updated_unix_ms;
            page.header.sample_duration_us = duration_us;
            page.header.flags = flags;
            fence(Ordering::Release);
            page.header.seq.store(seq.wrapping_add(2), Ordering::Release); // Even = stable
        }
    }

    pub fn cached(&self) -> (TelemetryPayload, u32, u64) {
        self.last_snapshot
            .lock()
            .map(|g| *g)
            .unwrap_or_else(|_| (TelemetryPayload::default(), 0, 0))
    }
}

impl Drop for TelemetryShm {
    fn drop(&mut self) {
        unsafe {
            let _ = munmap(self.ptr.cast(), TELEMETRY_SHM_SIZE);
        }
    }
}

/// Zero-copy Seqlock reader for `bc250ctl` (or any Rust client).
pub fn read_shm_snapshot(path: &Path) -> Result<(TelemetryPayload, u32, u64, u32), String> {
    let file = File::open(path).map_err(|e| format!("Cannot open {}: {e}", path.display()))?;
    let raw = unsafe {
        mmap(
            ptr::null_mut(),
            TELEMETRY_SHM_SIZE,
            PROT_READ,
            MAP_SHARED,
            file.as_raw_fd(),
            0,
        )
    };
    if raw == MAP_FAILED {
        return Err(format!("mmap failed on {}", path.display()));
    }
    let page = raw.cast::<TelemetryPage>();
    let mut result = Err("Seqlock contention".to_string());
    for _ in 0..16 {
        unsafe {
            if (*page).header.magic != TELEMETRY_MAGIC || (*page).header.version != TELEMETRY_VERSION {
                result = Err("Invalid telemetry SHM header".to_string());
                break;
            }
            let s1 = (*page).header.seq.load(Ordering::Acquire);
            if s1 & 1 != 0 {
                std::hint::spin_loop();
                continue;
            }
            let payload = ptr::read_volatile(&(*page).payload);
            let ts = (*page).header.updated_unix_ms;
            let dur = (*page).header.sample_duration_us;
            let flags = (*page).header.flags;
            fence(Ordering::Acquire);
            let s2 = (*page).header.seq.load(Ordering::Acquire);
            if s1 == s2 {
                result = Ok((payload, flags, ts, dur));
                break;
            }
        }
    }
    unsafe {
        let _ = munmap(raw, TELEMETRY_SHM_SIZE);
    }
    result
}

pub fn default_shm_path() -> &'static Path {
    Path::new(SHM_PATH)
}
