//! Deterministic experiment design; no noise is generated here.

use crate::constellation::Constellation;

pub const BIT_SEED: u64 = 20261019;
pub const NOISE_SEED: u64 = 59220001;
pub const TARGET_ERRORS: usize = 100;
pub const BOUNDARY_SHIFT: f64 = 0.6;
pub const SAMPLE_RATE: f64 = 1_000_000.0;

pub fn snr_values(c: Constellation) -> &'static [f64] {
    match c {
        Constellation::Bpsk | Constellation::Qpsk => &[0.0, 2.0, 4.0, 6.0],
        Constellation::Qam16 => &[6.0, 8.0, 10.0, 12.0],
        Constellation::Qam64 => &[10.0, 12.0, 14.0, 16.0],
    }
}

/// Each row gets independent data and noise seeds; both rules use the SAME read.
pub fn seeds(constellation_index: usize, row_index: usize) -> (u64, u64) {
    let offset = 100 * constellation_index as u64 + row_index as u64;
    (BIT_SEED + offset, NOISE_SEED + offset)
}

/// Choose N before sampling: expected errors ~100 at the highest SNR.
/// Use this same fixed N for every SNR of the constellation (no optional stopping).
pub fn symbol_count(c: Constellation, smallest_predicted_ser: f64) -> Result<usize, String> {
    if !smallest_predicted_ser.is_finite()
        || smallest_predicted_ser <= 0.0
        || smallest_predicted_ser >= 1.0
    {
        return Err("predicted SER must lie strictly between 0 and 1".into());
    }
    let raw = (TARGET_ERRORS as f64 / smallest_predicted_ser).ceil();
    if raw > 10_000_000.0 {
        return Err("this SNR would require over ten million symbols".into());
    }
    let m = c.order();
    Ok((raw as usize).div_ceil(m) * m)
}
