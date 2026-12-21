//! Constellation mapping (M0: BPSK; M1+: extend here).

/// Map bits `{0,1}` to real BPSK symbols `{+1, -1}` with `0 → +1`, `1 → -1`.
///
/// Energy per symbol \(E_s = 1\) under this normalization.
pub fn bpsk_modulate(bits: &[u8]) -> Vec<f64> {
    bits.iter()
        .map(|&b| {
            assert!(b == 0 || b == 1, "bit must be 0 or 1");
            if b == 0 {
                1.0
            } else {
                -1.0
            }
        })
        .collect()
}

/// Placeholder for M1: QPSK Gray mapping to complex baseband.
/// Students replace this stub when reaching milestone M1.
pub fn qpsk_modulate(_bits: &[u8]) -> Vec<(f64, f64)> {
    unimplemented!("M1: implement Gray-mapped QPSK (I,Q) with unit Es");
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn bpsk_symbols() {
        assert_eq!(bpsk_modulate(&[0, 1, 0]), vec![1.0, -1.0, 1.0]);
    }
}
