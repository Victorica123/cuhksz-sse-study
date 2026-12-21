//! Symbol detection (hard decisions).

/// Hard ML detector for real BPSK on AWGN: decide `0` if `y ≥ 0`, else `1`.
pub fn bpsk_hard_detect(samples: &[f64]) -> Vec<u8> {
    samples
        .iter()
        .map(|&y| if y >= 0.0 { 0 } else { 1 })
        .collect()
}

/// M1 placeholder: QPSK hard demapper.
pub fn qpsk_hard_detect(_samples: &[(f64, f64)]) -> Vec<u8> {
    unimplemented!("M1: nearest-neighbor / quadrant demapper for Gray QPSK");
}
