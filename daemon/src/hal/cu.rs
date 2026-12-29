// SPDX-License-Identifier: GPL-2.0-only
//! Compute Units (CU/WGP) state & execution repository.
//! Writes and verified state use the protected helper until native parity is complete.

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
