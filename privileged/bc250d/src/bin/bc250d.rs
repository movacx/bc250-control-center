// SPDX-License-Identifier: GPL-2.0-only
//! Persistent root hardware broker & zero-copy telemetry daemon for AMD BC-250.

use std::fs;
use std::io::{BufRead, BufReader, Write};
use std::os::unix::io::AsRawFd;
use std::os::unix::net::{UnixListener, UnixStream};
use std::path::Path;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::time::{Duration, Instant};

use bc250d::telemetry::{I32_UNAVAILABLE, SHM_PATH, SOCKET_PATH};
use bc250d::hardware::dbus_cyan::SystemBusClient;
use bc250d::hardware::fan_policy::maybe_tick_fan_policy;
use bc250d::hardware::sensors::{now_unix_ms, HardwareCollector};
use bc250d::router::CommandRouter;
use bc250d::shm::TelemetryShm;
use bc250d::sys::{geteuid, peer_credentials, set_mode};

static RUNNING: AtomicBool = AtomicBool::new(true);

extern "C" fn handle_sig(_sig: i32) {
    RUNNING.store(false, Ordering::SeqCst);
}

extern "C" {
    fn signal(sig: i32, handler: extern "C" fn(i32)) -> usize;
}

fn handle_client(stream: UnixStream, router: Arc<CommandRouter>) {
    let peer = match peer_credentials(stream.as_raw_fd()) {
        Ok(c) => c,
        Err(_) => return,
    };
    let _ = stream.set_read_timeout(Some(Duration::from_secs(30)));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(10)));
    let mut writer = match stream.try_clone() {
        Ok(s) => s,
        Err(_) => return,
    };
    let reader = BufReader::new(stream);
    for line in reader.lines() {
        let Ok(req) = line else { break };
        if req.trim().is_empty() {
            continue;
        }
        let resp = router.handle_line(&req, peer);
        if writer.write_all(resp.as_bytes()).is_err()
            || writer.write_all(b"\n").is_err()
            || writer.flush().is_err()
        {
            break;
        }
    }
}

fn main() {
    unsafe {
        if geteuid() != 0 {
            eprintln!("ERR: bc250d must run as root (uid=0).");
            std::process::exit(1);
        }
        signal(15, handle_sig); // SIGTERM
        signal(2, handle_sig);  // SIGINT
    }

    let shm = Arc::new(
        TelemetryShm::open_or_create(Path::new(SHM_PATH)).unwrap_or_else(|e| {
            eprintln!("ERR: failed to initialize {SHM_PATH}: {e}");
            std::process::exit(1);
        }),
    );
    let router = Arc::new(CommandRouter::new(Arc::clone(&shm)));

    // Telemetry sampler thread (writes zero-copy SHM every 500 ms)
    let shm_bg = Arc::clone(&shm);
    std::thread::spawn(move || {
        let mut collector = HardwareCollector::new();
        let bus = SystemBusClient::new();
        let mut tick: u64 = 0;
        let mut cached_range: Option<(i32, i32)> = None;
        let mut cached_allowed: Option<(i32, i32)> = None;
        let mut cached_perf: i32 = -1;
        let mut cyan_active = false;
        let mut last_fan_duties: [Option<u8>; 5] = [None; 5];

        while RUNNING.load(Ordering::Relaxed) {
            let t0 = Instant::now();
            let mut flags = 0u32;
            let mut payload = collector.sample(&mut flags);

            // Refresh Cyan D-Bus bounds every 4 ticks (2s) over persistent bus socket
            if tick % 4 == 0 {
                if let Ok((min_r, max_r)) = bus.cyan_current_range() {
                    cached_range = Some((min_r as i32, max_r as i32));
                    cyan_active = true;
                } else {
                    cyan_active = false;
                }
                if let Ok((min_a, max_a)) = bus.cyan_allowed_range() {
                    cached_allowed = Some((min_a as i32, max_a as i32));
                }
                if let Ok(perf) = bus.cyan_performance_enabled() {
                    cached_perf = if perf { 1 } else { 0 };
                }
            }
            if cyan_active {
                flags |= (1 << 1) | (1 << 3); // cyan_active | dbus_ok
            }
            if let Some((mn, mx)) = cached_range {
                payload.gpu_range_min_mhz = mn;
                payload.gpu_range_max_mhz = mx;
            }
            if let Some((mn, mx)) = cached_allowed {
                payload.gpu_allowed_min_mhz = mn;
                payload.gpu_allowed_max_mhz = mx;
            }
            payload.gpu_perf_enabled = cached_perf;
            let _ = I32_UNAVAILABLE;

            let dur_us = t0.elapsed().as_micros().min(u32::MAX as u128) as u32;
            shm_bg.publish(payload, flags, now_unix_ms(), dur_us);
            if tick % 4 == 0 {
                let opt_c = |mc: i32| if mc == I32_UNAVAILABLE { None } else { Some(mc as f64 / 1000.0) };
                maybe_tick_fan_policy(
                    opt_c(payload.cpu_temp_millic),
                    opt_c(payload.gpu_temp_millic),
                    opt_c(payload.board_temp_millic),
                    &mut last_fan_duties,
                );
            }
            tick = tick.wrapping_add(1);
            std::thread::sleep(Duration::from_millis(500));
        }
    });

    let sock_path = Path::new(SOCKET_PATH);
    let _ = fs::remove_file(sock_path);
    let listener = UnixListener::bind(sock_path).unwrap_or_else(|e| {
        eprintln!("ERR: cannot bind {SOCKET_PATH}: {e}");
        std::process::exit(1);
    });
    // Allow unprivileged Desktop/Web/TUI/CLI clients to connect; SO_PEERCRED + Polkit gates writes.
    let _ = set_mode(sock_path, 0o666);
    let _ = listener.set_nonblocking(true);

    while RUNNING.load(Ordering::Relaxed) {
        match listener.accept() {
            Ok((stream, _addr)) => {
                let r = Arc::clone(&router);
                std::thread::spawn(move || handle_client(stream, r));
            }
            Err(ref e) if e.kind() == std::io::ErrorKind::WouldBlock => {
                std::thread::sleep(Duration::from_millis(10));
            }
            Err(_) => break,
        }
    }
    let _ = fs::remove_file(sock_path);
}
