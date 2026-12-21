//! Bit generation helpers.

use rand::rngs::StdRng;
use rand::Rng;
use rand::SeedableRng;

/// Draw `n` i.i.d. fair bits `{0,1}` from a seeded RNG.
pub fn random_bits(n: usize, seed: u64) -> Vec<u8> {
    let mut rng = StdRng::seed_from_u64(seed);
    (0..n).map(|_| rng.gen_range(0u8..=1)).collect()
}

/// Count bit disagreements (lengths must match).
pub fn bit_errors(tx: &[u8], rx: &[u8]) -> usize {
    assert_eq!(tx.len(), rx.len());
    tx.iter().zip(rx.iter()).filter(|(a, b)| a != b).count()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn seeded_bits_are_reproducible() {
        assert_eq!(random_bits(16, 7), random_bits(16, 7));
        assert_ne!(random_bits(16, 7), random_bits(16, 8));
    }
}
