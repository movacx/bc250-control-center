// SPDX-License-Identifier: GPL-2.0-only
//! Lightweight fan-policy curve evaluator for `bc250d` when `bc250-fan-control.service`
//! is not active. Respects `fan-external.json` and `fan-override.json`.

use std::fs;
use std::path::Path;
use std::time::SystemTime;

use crate::hardware::smu::apply_pwm_channel;
use crate::model_temp_from_telemetry;

const POLICY_PATH: &str = "/var/lib/bc250-control-center/fan-policy.json";
const EXTERNAL_PATH: &str = "/var/lib/bc250-control-center/fan-external.json";
const OVERRIDE_PATH: &str = "/run/bc250-control-center/fan-override.json";
const LEGACY_STATUS_PATH: &str = "/run/bc250-control-center/fan-control.json";

pub fn interpolate_curve(points: &[(i32, i32)], temp_c: f64) -> Option<u8> {
    if points.is_empty() {
        return None;
    }
    if temp_c <= points[0].0 as f64 {
        return Some(points[0].1.clamp(0, 100) as u8);
    }
    for win in points.windows(2) {
        let (t0, s0) = win[0];
        let (t1, s1) = win[1];
        if temp_c <= t1 as f64 {
            if t1 == t0 {
                return Some(s1.clamp(0, 100) as u8);
            }
            let frac = (temp_c - t0 as f64) / (t1 - t0) as f64;
            let pct = (s0 as f64 + frac * (s1 - s0) as f64).round().clamp(0.0, 100.0);
            return Some(pct as u8);
        }
    }
    Some(points.last().unwrap().1.clamp(0, 100) as u8)
}

pub fn legacy_fan_service_active() -> bool {
    let Ok(meta) = fs::metadata(LEGACY_STATUS_PATH) else {
        return false;
    };
    let Ok(mtime) = meta.modified() else {
        return false;
    };
    SystemTime::now()
        .duration_since(mtime)
        .map(|d| d.as_secs() < 10)
        .unwrap_or(false)
}

#[derive(Default)]
pub struct FanPolicyRunner {
    last_mtime: Option<SystemTime>,
    cached_rules: [Option<ChannelRule>; 5],
    last_duties: [Option<u8>; 5],
}

#[derive(Clone)]
enum ChannelRule {
    Fixed(u8),
    Curve(Vec<(i32, i32)>),
}

impl FanPolicyRunner {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn tick(&mut self, cpu_c: Option<f64>, gpu_c: Option<f64>, board_c: Option<f64>) {
        if Path::new(EXTERNAL_PATH).exists()
            || Path::new(OVERRIDE_PATH).exists()
            || legacy_fan_service_active()
        {
            return;
        }
        let Ok(meta) = fs::metadata(POLICY_PATH) else {
            self.last_mtime = None;
            return;
        };
        let mtime = meta.modified().ok();
        if mtime != self.last_mtime || mtime.is_none() {
            if let Ok(text) = fs::read_to_string(POLICY_PATH) {
                self.cached_rules = [None, None, None, None, None];
                for ch in 1..=5usize {
                    let key = format!("\"{ch}\":");
                    let Some(pos) = text.find(&key) else { continue };
                    let slice = &text[pos..text.len().min(pos + 600)];
                    let end = slice.find('}').unwrap_or(slice.len());
                    let obj = &slice[..end];
                    if obj.contains("\"fixed\"") {
                        if let Some(pct) = extract_int(obj, "\"percent\":") {
                            let duty = ((pct.clamp(20, 100) * 255 + 50) / 100) as u8;
                            self.cached_rules[ch - 1] = Some(ChannelRule::Fixed(duty));
                        }
                    } else if obj.contains("\"curve\"") {
                        let pts = parse_points(obj);
                        if !pts.is_empty() {
                            self.cached_rules[ch - 1] = Some(ChannelRule::Curve(pts));
                        }
                    }
                }
                self.last_mtime = mtime;
            }
        }
        let Some(temp) = model_temp_from_telemetry(cpu_c, gpu_c, board_c) else {
            return;
        };
        for ch in 1..=5usize {
            let duty_opt = match &self.cached_rules[ch - 1] {
                Some(ChannelRule::Fixed(d)) => Some(*d),
                Some(ChannelRule::Curve(pts)) => interpolate_curve(pts, temp)
                    .map(|pct| ((pct.max(20) as i32 * 255 + 50) / 100) as u8),
                None => None,
            };
            if let Some(duty) = duty_opt {
                if self.last_duties[ch - 1] != Some(duty) && apply_pwm_channel(ch as u8, Some(duty)).is_ok() {
                    self.last_duties[ch - 1] = Some(duty);
                }
            }
        }
    }
}

pub fn maybe_tick_fan_policy(cpu_c: Option<f64>, gpu_c: Option<f64>, board_c: Option<f64>, last_duties: &mut [Option<u8>; 5]) {
    let mut runner = FanPolicyRunner {
        last_mtime: None,
        cached_rules: [None, None, None, None, None],
        last_duties: *last_duties,
    };
    runner.tick(cpu_c, gpu_c, board_c);
    *last_duties = runner.last_duties;
}

fn extract_int(text: &str, key: &str) -> Option<i32> {
    let idx = text.find(key)?;
    let rest = text[idx + key.len()..].trim_start();
    let end = rest.find(|c: char| !c.is_ascii_digit()).unwrap_or(rest.len());
    rest[..end].parse::<i32>().ok()
}

fn parse_points(obj: &str) -> Vec<(i32, i32)> {
    let Some(idx) = obj.find("\"points\":") else {
        return Vec::new();
    };
    let rest = &obj[idx + 9..];
    let Some(start) = rest.find('[') else { return Vec::new() };
    let mut depth = 0i32;
    let mut end = rest.len();
    for (i, ch) in rest[start..].char_indices() {
        match ch {
            '[' => depth += 1,
            ']' => {
                depth -= 1;
                if depth == 0 {
                    end = start + i + 1;
                    break;
                }
            }
            _ => {}
        }
    }
    let arr = &rest[start..end];
    let mut pts = Vec::new();
    let mut nums = Vec::new();
    let mut cur = String::new();
    for ch in arr.chars() {
        if ch.is_ascii_digit() {
            cur.push(ch);
        } else if !cur.is_empty() {
            if let Ok(v) = cur.parse::<i32>() {
                nums.push(v);
            }
            cur.clear();
        }
    }
    for pair in nums.chunks_exact(2) {
        pts.push((pair[0], pair[1]));
    }
    pts
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn interpolates_curve_linearly() {
        let pts = [(40, 30), (70, 90)];
        assert_eq!(interpolate_curve(&pts, 35.0), Some(30));
        assert_eq!(interpolate_curve(&pts, 55.0), Some(60));
        assert_eq!(interpolate_curve(&pts, 85.0), Some(90));
    }
}
