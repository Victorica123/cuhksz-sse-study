//! Symbol detection (hard decisions).

use crate::constellation::{append_word, Constellation, Iq};

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum DecisionRule {
    Ml,
    /// Move only the central I-axis boundary from 0 to shift * axis_scale.
    /// A shift strictly between -1 and 1 preserves every noiseless point.
    ShiftCentralI(f64),
}

/// Independent I/Q slicing equals Euclidean ML on a Cartesian constellation.
/// Exact threshold ties go to the higher coordinate.
pub fn detect(c: Constellation, samples: &[Iq], rule: DecisionRule) -> Result<Vec<u8>, String> {
    let shift = match rule {
        DecisionRule::Ml => 0.0,
        DecisionRule::ShiftCentralI(value) => {
            if !value.is_finite() || value.abs() >= 1.0 || value == 0.0 {
                return Err(
                    "the boundary shift must be finite, nonzero and smaller than one half-spacing"
                        .into(),
                );
            }
            value
        }
    };
    if samples
        .iter()
        .any(|&(i, q)| !i.is_finite() || !q.is_finite())
    {
        return Err("sample coordinates must be finite".into());
    }
    let a = c.axis_scale();
    let k = c.bits_per_symbol();
    let mut bits = Vec::with_capacity(samples.len() * k);
    for &(i, q) in samples {
        match c {
            Constellation::Bpsk => bits.push(u8::from(i < shift * a)),
            Constellation::Qpsk => {
                bits.push(u8::from(i < shift * a));
                bits.push(u8::from(q < 0.0));
            }
            Constellation::Qam16 | Constellation::Qam64 => {
                let m = c.axis_order();
                for (value, is_i) in [(i, true), (q, false)] {
                    let rank = (1..m)
                        .filter(|&j| {
                            let mut threshold = (2.0 * j as f64 - m as f64) * a;
                            if is_i && j == m / 2 {
                                threshold += shift * a;
                            }
                            value >= threshold
                        })
                        .count();
                    append_word(&mut bits, rank ^ (rank >> 1), k / 2);
                }
            }
        }
    }
    Ok(bits)
}

/// Hard ML detector for real BPSK on AWGN: decide `0` if `y ≥ 0`, else `1`.
pub fn bpsk_hard_detect(samples: &[f64]) -> Vec<u8> {
    samples
        .iter()
        .map(|&y| if y >= 0.0 { 0 } else { 1 })
        .collect()
}

/// Unit-energy QPSK hard demapper, with zero thresholds on I and Q.
pub fn qpsk_hard_detect(samples: &[(f64, f64)]) -> Vec<u8> {
    detect(Constellation::Qpsk, samples, DecisionRule::Ml).expect("invalid QPSK samples")
}
