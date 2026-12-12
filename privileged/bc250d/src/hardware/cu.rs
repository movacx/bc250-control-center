// SPDX-License-Identifier: GPL-2.0-only
//! Compute Units (CU/WGP) state & execution repository.
//! Fast cached read from `/run/bc250-control-center/cu-live-state.json`,
//! and bounded execution via the installed CU backend when modifying WGP masks.

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

const CU_LIVE_STATE: &str = "/run/bc250-control-center/cu-live-state.json";
const CU_BACKENDS: &[&str] = &[
    "/usr/libexec/bc250-control-center/bc250-cu-live-manager",
    "/var/lib/bc250-control-center/bc250-cu-live-manager",
    "/usr/local/bin/bc250-cu-live-manager",
];

pub fn find_cu_backend() -> Option<PathBuf> {
    CU_BACKENDS.iter().map(PathBuf::from).find(|p| p.is_file())
}

pub fn read_cu_live_state_json() -> Option<String> {
    fs::read_to_string(CU_LIVE_STATE).ok()
}

pub fn canonical_cu_masks(target_cus: u32) -> Result<[u32; 4], String> {
    if !(24..=40).contains(&target_cus) || target_cus % 2 != 0 {
        return Err("CU target must be an even integer from 24 through 40.".into());
    }
    let mut masks = [0x07u32; 4]; // 12 WGPs = 24 CUs always active
    let mut extra_wgps = (target_cus - 24) / 2;
    for wgp in 3..5u32 {
        for row in 0..4usize {
            if extra_wgps == 0 {
                break;
            }
            masks[row] |= 1 << wgp;
            extra_wgps -= 1;
        }
    }
    Ok(masks)
}

pub fn apply_cu_masks(masks: [u32; 4]) -> Result<u32, String> {
    if masks.iter().any(|&m| m > 0x1F) {
        return Err("Each WGP row mask must be 0..=31.".into());
    }
    let active_cus: u32 = masks.iter().map(|m| m.count_ones() * 2).sum();
    if !(24..=40).contains(&active_cus) || active_cus % 2 != 0 {
        return Err("CU masks must enable 24..=40 CUs in WGP pairs.".into());
    }
    let backend = find_cu_backend().ok_or("No CU backend binary/script found.")?;

    // Build enable-wgp / disable-wgp list in a single invocation
    let mut enable_list = Vec::new();
    let mut disable_list = Vec::new();
    for (row, &mask) in masks.iter().enumerate() {
        let se = row / 2;
        let sh = row % 2;
        for wgp in 0..5u32 {
            let token = format!("{se}.{sh}.{wgp}");
            if (mask & (1 << wgp)) != 0 {
                enable_list.push(token);
            } else {
                disable_list.push(token);
            }
        }
    }

    if !enable_list.is_empty() {
        let mut cmd = Command::new(&backend);
        cmd.arg("--yes").arg("enable-wgp");
        for t in &enable_list {
            cmd.arg(t);
        }
        let out = cmd.output().map_err(|e| format!("CU backend exec: {e}"))?;
        if !out.status.success() {
            return Err(String::from_utf8_lossy(&out.stderr).trim().to_string());
        }
    }
    if !disable_list.is_empty() {
        let mut cmd = Command::new(&backend);
        cmd.arg("--yes").arg("disable-wgp");
        for t in &disable_list {
            cmd.arg(t);
        }
        let out = cmd.output().map_err(|e| format!("CU backend exec: {e}"))?;
        if !out.status.success() {
            return Err(String::from_utf8_lossy(&out.stderr).trim().to_string());
        }
    }
    let _ = Path::new(CU_LIVE_STATE);
    Ok(active_cus)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn canonical_masks_cover_24_to_40() {
        assert_eq!(canonical_cu_masks(24).unwrap(), [0x07, 0x07, 0x07, 0x07]);
        assert_eq!(canonical_cu_masks(40).unwrap(), [0x1F, 0x1F, 0x1F, 0x1F]);
        assert!(canonical_cu_masks(25).is_err());
    }
}
