// SPDX-License-Identifier: GPL-2.0-only
//! Sub-millisecond CLI client for `bc250d` (Unix socket + zero-copy SHM telemetry).

use std::io::{BufRead, BufReader, Write};
use std::os::unix::net::UnixStream;
use std::path::Path;
use std::time::Duration;

use bc250d::hardware::sensors::now_unix_ms;
use bc250d::shm::read_shm_snapshot;
use bc250d::telemetry::{I32_UNAVAILABLE, SHM_PATH, SOCKET_PATH};

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.is_empty() || args[0] == "--help" || args[0] == "-h" {
        println!(
            "bc250ctl - fast native CLI for bc250d\n\
             Usage:\n\
               bc250ctl telemetry                  (zero-copy mmap SHM read)\n\
               bc250ctl ping\n\
               bc250ctl qam-sensors\n\
               bc250ctl cpu-telemetry\n\
               bc250ctl gpu-profile <balanced|gaming|benchmark>\n\
               bc250ctl gpu-safe-point <MHz>\n\
               bc250ctl gpu-range <min> <max>\n\
               bc250ctl fan-channel <1..5> <20..100|automatic>\n\
               bc250ctl fan-system <quiet|balanced|boost|automatic>\n\
               bc250ctl cu-mode <24..40>"
        );
        return;
    }

    if args[0] == "cyan-preflight" {
        std::process::exit(bc250d::hardware::cyan_preflight::run_cyan_preflight());
    }
    if args[0] == "telemetry" {
        match read_shm_snapshot(Path::new(SHM_PATH)) {
            Ok((_, _, ts, _)) if ts == 0 || now_unix_ms().abs_diff(ts) > 2_500 => {
                eprintln!("{{\"ok\":false,\"error_code\":\"BC250-TELEMETRY-STALE\",\"error\":\"The telemetry sampler has no fresh reading.\"}}");
                std::process::exit(1);
            }
            Ok((p, flags, ts, dur_us)) => {
                let opt = |v: i32| if v == I32_UNAVAILABLE { "null".to_string() } else { v.to_string() };
                println!(
                    "{{\"ok\":true,\"updated_unix_ms\":{ts},\"sample_duration_us\":{dur_us},\"flags\":{flags},\
                     \"gpu_core_mhz\":{},\"gpu_range\":[{},{}],\"gpu_temp_millic\":{},\"gpu_busy_percent\":{},\
                     \"cpu_avg_freq_mhz\":{},\"cpu_temp_millic\":{},\"cu_active\":{},\"ram_avail_mib\":{}}}",
                    opt(p.gpu_core_mhz),
                    opt(p.gpu_range_min_mhz),
                    opt(p.gpu_range_max_mhz),
                    opt(p.gpu_temp_millic),
                    opt(p.gpu_busy_percent),
                    opt(p.cpu_avg_freq_mhz),
                    opt(p.cpu_temp_millic),
                    opt(p.cu_active),
                    p.ram_avail_mib,
                );
                return;
            }
            Err(e) => {
                eprintln!("{{\"ok\":false,\"error\":\"{e}\"}}");
                std::process::exit(1);
            }
        }
    }

    let mut stream = match UnixStream::connect(SOCKET_PATH) {
        Ok(s) => s,
        Err(e) => {
            eprintln!("{{\"ok\":false,\"error\":\"Cannot connect to {SOCKET_PATH}: {e}\"}}");
            std::process::exit(1);
        }
    };
    let _ = stream.set_read_timeout(Some(Duration::from_secs(10)));
    let line = args.join(" ");
    if stream.write_all(line.as_bytes()).is_err()
        || stream.write_all(b"\n").is_err()
        || stream.flush().is_err()
    {
        eprintln!("{{\"ok\":false,\"error\":\"Socket write failed\"}}");
        std::process::exit(1);
    }
    let mut reader = BufReader::new(stream);
    let mut resp = String::new();
    match reader.read_line(&mut resp) {
        Ok(n) if n > 0 => {
            print!("{resp}");
            if resp.contains("\"ok\":false") {
                std::process::exit(1);
            }
        }
        _ => {
            eprintln!("{{\"ok\":false,\"error\":\"No response from bc250d\"}}");
            std::process::exit(1);
        }
    }
}
