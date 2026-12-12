// SPDX-License-Identifier: GPL-2.0-only
//! Persistent root hardware broker & zero-copy telemetry daemon for AMD BC-250.

use std::fs;
use std::io::{BufRead, BufReader, Write};
use std::os::unix::io::AsRawFd;
use std::os::unix::net::{UnixListener, UnixStream};
use std::path::Path;
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::sync::Arc;
use std::time::{Duration, Instant};

use bc250d::telemetry::{I32_UNAVAILABLE, SHM_PATH, SOCKET_PATH};
use bc250d::hardware::dbus_cyan::SystemBusClient;
use bc250d::hardware::fan_policy::FanPolicyRunner;
use bc250d::hardware::sensors::{now_unix_ms, HardwareCollector};
use bc250d::router::CommandRouter;
use bc250d::shm::TelemetryShm;
use bc250d::sys::{geteuid, peer_credentials, poll, set_mode, PollFd, POLLIN};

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

    // Dedicated fan-policy thread (never blocks the 500 ms telemetry SHM publisher)
    let shm_fan = Arc::clone(&shm);
    std::thread::spawn(move || {
        let mut runner = FanPolicyRunner::new();
        let opt_c = |mc: i32| if mc == I32_UNAVAILABLE { None } else { Some(mc as f64 / 1000.0) };
        while RUNNING.load(Ordering::Relaxed) {
            let (p, _flags, _ts) = shm_fan.cached();
            runner.tick(
                opt_c(p.cpu_temp_millic),
                opt_c(p.gpu_temp_millic),
                opt_c(p.board_temp_millic),
            );
            std::thread::sleep(Duration::from_secs(2));
        }
    });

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

        while RUNNING.load(Ordering::Relaxed) {
            let t0 = Instant::now();
            let mut flags = 0u32;
            let mut payload = collector.sample(&mut flags);

            // Refresh Cyan D-Bus bounds every 4 ticks (2s) over persistent bus socket;
            // Allowed only on transition or every 60 ticks (30s).
            if tick % 4 == 0 {
                let was_active = cyan_active;
                if let Ok((min_r, max_r)) = bus.cyan_current_range() {
                    cached_range = Some((min_r as i32, max_r as i32));
                    cyan_active = true;
                } else {
                    cyan_active = false;
                }
                if (!was_active && cyan_active) || tick % 60 == 0 {
                    if let Ok((min_a, max_a)) = bus.cyan_allowed_range() {
                        cached_allowed = Some((min_a as i32, max_a as i32));
                    }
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

            let dur_us = t0.elapsed().as_micros().min(u32::MAX as u128) as u32;
            shm_bg.publish(payload, flags, now_unix_ms(), dur_us);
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
    let active_clients = Arc::new(AtomicUsize::new(0));
    let listen_fd = listener.as_raw_fd();

    while RUNNING.load(Ordering::Relaxed) {
        let mut pfd = PollFd {
            fd: listen_fd,
            events: POLLIN,
            revents: 0,
        };
        let ready = unsafe { poll(&mut pfd as *mut PollFd, 1, 250) };
        if ready <= 0 || (pfd.revents & POLLIN) == 0 {
            continue;
        }
        match listener.accept() {
            Ok((stream, _addr)) => {
                if active_clients.load(Ordering::Relaxed) >= 32 {
                    drop(stream);
                    continue;
                }
                let r = Arc::clone(&router);
                let clients = Arc::clone(&active_clients);
                clients.fetch_add(1, Ordering::Relaxed);
                std::thread::spawn(move || {
                    handle_client(stream, r);
                    clients.fetch_sub(1, Ordering::Relaxed);
                });
            }
            Err(_) => break,
        }
    }
    let _ = fs::remove_file(sock_path);
}
