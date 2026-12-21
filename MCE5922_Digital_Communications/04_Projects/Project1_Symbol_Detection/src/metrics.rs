//! BER metrics and analytic references.

use sim_radio::simulate_awgn_link_real;

use crate::bits::{bit_errors, random_bits};
use crate::detect::bpsk_hard_detect;
use crate::modulate::bpsk_modulate;

/// Gaussian Q-function \(Q(x) = \frac{1}{2}\mathrm{erfc}(x/\sqrt{2})\).
pub fn q_function(x: f64) -> f64 {
    0.5 * libm::erfc(x / std::f64::consts::SQRT_2)
}

/// Uncoded coherent BPSK on AWGN: \(P_b = Q(\sqrt{2 E_b/N_0})\).
pub fn theoretical_bpsk_ber(ebn0_db: f64) -> f64 {
    let snr_lin = 10f64.powf(ebn0_db / 10.0);
    q_function((2.0 * snr_lin).sqrt())
}

/// Monte Carlo BER for uncoded BPSK (unit-energy symbols).
///
/// Channel noise comes from [`sim_radio::simulate_awgn_link_real`].
pub fn ber_monte_carlo_bpsk(n_bits: usize, ebn0_db: f64, seed: u64) -> f64 {
    let bits = random_bits(n_bits, seed);
    let tx = bpsk_modulate(&bits);
    let rx = simulate_awgn_link_real(&tx, ebn0_db, seed);
    let hard = bpsk_hard_detect(&rx);
    bit_errors(&bits, &hard) as f64 / n_bits as f64
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn theoretical_ber_decreases_with_snr() {
        assert!(theoretical_bpsk_ber(0.0) > theoretical_bpsk_ber(6.0));
        assert!(theoretical_bpsk_ber(6.0) > theoretical_bpsk_ber(10.0));
    }

    #[test]
    fn bpsk_ber_near_theory_at_6db() {
        let ebn0_db = 6.0;
        let theory = theoretical_bpsk_ber(ebn0_db);
        let sim = ber_monte_carlo_bpsk(500_000, ebn0_db, 42);
        let rel = (sim - theory).abs() / theory;
        assert!(
            rel < 0.25,
            "sim BER {sim:.4e} vs theory {theory:.4e} (rel err {rel:.3})"
        );
    }

    #[test]
    fn bpsk_ber_reproducible() {
        let a = ber_monte_carlo_bpsk(10_000, 4.0, 123);
        let b = ber_monte_carlo_bpsk(10_000, 4.0, 123);
        assert_eq!(a, b);
    }
}
