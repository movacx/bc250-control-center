// SPDX-License-Identifier: GPL-2.0-only
//! Persistent root hardware broker & zero-copy telemetry daemon for AMD BC-250.

use std::fs;
use std::io::{BufRead, BufReader, Read, Write};
use std::os::unix::io::AsRawFd;
use std::os::unix::fs::{FileTypeExt, OpenOptionsExt};
use std::os::unix::net::{UnixListener, UnixStream};
use std::path::Path;
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::sync::Arc;
use std::time::{Duration, Instant};

use bc250d::telemetry::{SHM_PATH, SOCKET_PATH};
use bc250d::hardware::dbus_cyan::SystemBusClient;
use bc250d::hardware::sensors::{now_unix_ms, HardwareCollector};
use bc250d::router::{read_pid_start_time, CommandRouter};
use bc250d::shm::TelemetryShm;
use bc250d::sys::{flock, geteuid, peer_credentials, poll, set_mode, PollFd, LOCK_EX, LOCK_NB, POLLIN};

static RUNNING: AtomicBool = AtomicBool::new(true);
const MAX_REQUEST_BYTES: u64 = 64 * 1024;
const O_NOFOLLOW: i32 = 0x20000;

fn ensure_smu_run_lock(path: &Path) -> std::io::Result<()> {
    fs::OpenOptions::new()
        .read(true).write(true).create(true).mode(0o644)
        .custom_flags(O_NOFOLLOW)
        .open(path)
        .map(|_| ())
}

fn acquire_daemon_lock(path: &Path) -> std::io::Result<fs::File> {
    let file = fs::OpenOptions::new().read(true).write(true).create(true)
        .mode(0o644).custom_flags(O_NOFOLLOW).open(path)?;
    if unsafe { flock(file.as_raw_fd(), LOCK_EX | LOCK_NB) } != 0 {
        return Err(std::io::Error::last_os_error());
    }
    Ok(file)
}

fn bind_daemon_socket(path: &Path) -> std::io::Result<UnixListener> {
    match fs::symlink_metadata(path) {
        Ok(metadata) => {
            if !metadata.file_type().is_socket() {
                return Err(std::io::Error::new(std::io::ErrorKind::AlreadyExists, "socket path is not a socket"));
            }
            match UnixStream::connect(path) {
                Ok(_) => return Err(std::io::Error::new(std::io::ErrorKind::AddrInUse, "another daemon is listening")),
                Err(error) if matches!(error.kind(), std::io::ErrorKind::ConnectionRefused | std::io::ErrorKind::NotFound) => {
                    match fs::remove_file(path) {
                        Ok(()) => {},
                        Err(error) if error.kind() == std::io::ErrorKind::NotFound => {},
                        Err(error) => return Err(error),
                    }
                }
                Err(error) => return Err(error),
            }
        }
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => {},
        Err(error) => return Err(error),
    }
    UnixListener::bind(path)
}

extern "C" fn handle_sig(_sig: i32) {
    RUNNING.store(false, Ordering::SeqCst);
}

extern "C" {
    fn signal(sig: i32, handler: extern "C" fn(i32)) -> usize;
}

fn read_request(reader: &mut impl BufRead) -> std::io::Result<Option<String>> {
    let mut request = String::new();
    let bytes = reader.take(MAX_REQUEST_BYTES + 1).read_line(&mut request)?;
    if bytes == 0 || bytes as u64 > MAX_REQUEST_BYTES {
        return Ok(None);
    }
    Ok(Some(request))
}

fn handle_client(stream: UnixStream, router: Arc<CommandRouter>) {
    let peer = match peer_credentials(stream.as_raw_fd()) {
        Ok(c) => c,
        Err(_) => return,
    };
    let peer_start_time = read_pid_start_time(peer.pid);
    let _ = stream.set_read_timeout(Some(Duration::from_secs(120)));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(15)));
    let mut writer = match stream.try_clone() {
        Ok(s) => s,
        Err(_) => return,
    };
    let mut reader = BufReader::new(stream);
    loop {
        let Ok(Some(req)) = read_request(&mut reader) else { break };
        if req.trim().is_empty() {
            continue;
        }
        let resp = router.handle_line(&req, peer, peer_start_time);
        if writer.write_all(resp.as_bytes()).is_err()
            || writer.write_all(b"\n").is_err()
            || writer.flush().is_err()
        {
            break;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::{acquire_daemon_lock, bind_daemon_socket, ensure_smu_run_lock, read_request, MAX_REQUEST_BYTES};
    use std::io::Cursor;
    use std::os::unix::fs::symlink;

    #[test]
    fn bounds_each_request_without_losing_following_lines() {
        let mut input = Cursor::new(b"ping\nping\n".as_slice());
        assert_eq!(read_request(&mut input).unwrap().as_deref(), Some("ping\n"));
        assert_eq!(read_request(&mut input).unwrap().as_deref(), Some("ping\n"));
        assert!(read_request(&mut input).unwrap().is_none());
        let mut oversized = Cursor::new(vec![b'x'; MAX_REQUEST_BYTES as usize + 1]);
        assert!(read_request(&mut oversized).unwrap().is_none());
    }

    #[test]
    fn creates_lock_without_truncating_or_following_symlinks() {
        let dir = std::env::temp_dir().join(format!("bc250-startup-lock-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let lock = dir.join("run.lock");
        ensure_smu_run_lock(&lock).unwrap();
        std::fs::write(&lock, b"existing").unwrap();
        ensure_smu_run_lock(&lock).unwrap();
        assert_eq!(std::fs::read(&lock).unwrap(), b"existing");
        let link = dir.join("link");
        symlink(&lock, &link).unwrap();
        assert!(ensure_smu_run_lock(&link).is_err());
        std::fs::remove_file(link).unwrap();
        std::fs::remove_file(lock).unwrap();
        std::fs::remove_dir(dir).unwrap();
    }

    #[test]
    fn duplicate_daemon_does_not_remove_live_socket_or_lock() {
        let dir = std::env::temp_dir().join(format!("bc250-singleton-test-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let lock_path = dir.join("daemon.lock");
        let socket_path = dir.join("daemon.sock");
        let lock = acquire_daemon_lock(&lock_path).unwrap();
        assert!(acquire_daemon_lock(&lock_path).is_err());
        let listener = bind_daemon_socket(&socket_path).unwrap();
        assert!(bind_daemon_socket(&socket_path).is_err());
        assert!(std::os::unix::net::UnixStream::connect(&socket_path).is_ok());
        drop(listener);
        // A stale socket from a crashed older daemon may be replaced.
        let replacement = bind_daemon_socket(&socket_path).unwrap();
        drop(replacement);
        drop(lock);
        assert!(acquire_daemon_lock(&lock_path).is_ok());
        std::fs::remove_file(socket_path).unwrap();
        std::fs::remove_file(lock_path).unwrap();
        std::fs::remove_dir(dir).unwrap();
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

    // Take ownership before opening shared telemetry. Otherwise two daemons
    // can concurrently publish to the same page even if only one binds IPC.
    let _daemon_lock = acquire_daemon_lock(Path::new("/run/bc250d.lock"))
        .unwrap_or_else(|error| {
            eprintln!("ERR: another bc250d may already be running: {error}");
            std::process::exit(1);
        });
    let sock_path = Path::new(SOCKET_PATH);
    let listener = bind_daemon_socket(sock_path).unwrap_or_else(|error| {
        eprintln!("ERR: cannot bind {SOCKET_PATH}: {error}");
        std::process::exit(1);
    });
    let _ = set_mode(sock_path, 0o666);

    // Create the coordination inode before any unprivileged sensor client
    // samples hwmon, so its shared lock and CPU tuning's exclusive lock use
    // the same file even before the first tuning run of this boot.
    if let Err(error) = ensure_smu_run_lock(Path::new("/run/bc250-smu-run.lock")) {
        eprintln!("WARN: cannot prepare SMU coordination lock: {error}");
    }

    let shm = Arc::new(
        TelemetryShm::open_or_create(Path::new(SHM_PATH)).unwrap_or_else(|e| {
            eprintln!("ERR: failed to initialize {SHM_PATH}: {e}");
            std::process::exit(1);
        }),
    );
    let router = Arc::new(CommandRouter::new(Arc::clone(&shm)));

    // The established fan service is the sole policy owner. The experimental
    // runner does not yet implement the complete policy or its fail-safes.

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
                    cached_range = None;
                    cached_allowed = None;
                    cached_perf = -1;
                }
                if cyan_active {
                    if !was_active || cached_allowed.is_none() || tick % 60 == 0 {
                        cached_allowed = bus.cyan_allowed_range().ok().map(|(min, max)| (min as i32, max as i32));
                    }
                    cached_perf = bus.cyan_performance_enabled().map_or(-1, i32::from);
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

    // SO_PEERCRED + Polkit gate write requests on this shared socket.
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
