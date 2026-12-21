//! Gray-labeled BPSK, QPSK and square QAM mapping.

use crate::constellation::{gray_to_rank, read_word, Constellation, Iq};

/// Map a complete block of valid binary labels, with no implicit padding.
pub fn modulate(c: Constellation, bits: &[u8]) -> Result<Vec<Iq>, String> {
    let k = c.bits_per_symbol();
    if !bits.len().is_multiple_of(k) {
        return Err(format!("{} needs a multiple of {k} bits", c.name()));
    }
    if bits.iter().any(|&b| b > 1) {
        return Err("bits must be 0 or 1".into());
    }
    let a = c.axis_scale();
    Ok(bits
        .chunks_exact(k)
        .map(|word| match c {
            Constellation::Bpsk => ((1.0 - 2.0 * word[0] as f64) * a, 0.0),
            Constellation::Qpsk => (
                (1.0 - 2.0 * word[0] as f64) * a,
                (1.0 - 2.0 * word[1] as f64) * a,
            ),
            Constellation::Qam16 | Constellation::Qam64 => {
                let half = k / 2;
                let axis = |label: &[u8]| {
                    let rank = gray_to_rank(read_word(label));
                    (2.0 * rank as f64 - (c.axis_order() - 1) as f64) * a
                };
                (axis(&word[..half]), axis(&word[half..]))
            }
        })
        .collect())
}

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

/// Unit-energy Gray QPSK: the first bit chooses I, the second chooses Q.
pub fn qpsk_modulate(bits: &[u8]) -> Vec<(f64, f64)> {
    modulate(Constellation::Qpsk, bits).expect("invalid QPSK bit block")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn bpsk_symbols() {
        assert_eq!(bpsk_modulate(&[0, 1, 0]), vec![1.0, -1.0, 1.0]);
    }
}
