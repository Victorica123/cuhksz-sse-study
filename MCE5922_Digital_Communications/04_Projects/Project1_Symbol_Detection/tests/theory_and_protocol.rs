use ece4002_phy::constellation::{Constellation, Iq};
use ece4002_phy::experiments::{collect, count_symbol_errors, CourseRadio};
use ece4002_phy::project1_plan::{seeds, snr_values, symbol_count, BOUNDARY_SHIFT, SAMPLE_RATE};
use ece4002_phy::theory::{predicted_ser, q_function, shifted_ser};

#[test]
fn tail_and_error_formulas_match_independent_reference_values() {
    assert!((q_function(0.0) - 0.5).abs() < 1e-15);
    assert!((q_function(1.0) - 0.158655253931457).abs() < 1e-14);
    for (c, db, expected) in [
        (Constellation::Bpsk, 0.0, 0.0786496035251426),
        (Constellation::Bpsk, 6.0, 0.00238829078093281),
        (Constellation::Qpsk, 0.0, 0.151113446915623),
        (Constellation::Qam16, 12.0, 0.000554557850322543),
        (Constellation::Qam64, 16.0, 0.00130261927419969),
    ] {
        assert!((predicted_ser(c, db).unwrap() - expected).abs() < 1e-14);
    }
}

/// Integrate each decision cell separately over a Gaussian centered at its
/// transmitted point. This does not use the compact square-QAM error formula.
fn integrated_ser(c: Constellation, db: f64, shift: f64) -> f64 {
    let sigma = (c.noise_density(db).unwrap() / 2.0).sqrt();
    let a = c.axis_scale();
    let m = c.axis_order();
    let axis_success = |is_i: bool| {
        let mut sum = 0.0;
        for rank in 0..m {
            let center = (2.0 * rank as f64 - (m - 1) as f64) * a;
            let boundary = |index: usize| {
                let mut x = (2.0 * index as f64 - m as f64) * a;
                if is_i && index == m / 2 {
                    x += shift * a;
                }
                x
            };
            let left = if rank == 0 {
                f64::NEG_INFINITY
            } else {
                boundary(rank)
            };
            let right = if rank == m - 1 {
                f64::INFINITY
            } else {
                boundary(rank + 1)
            };
            let cdf = |x: f64| 0.5 * libm::erfc(-x / std::f64::consts::SQRT_2);
            sum += cdf((right - center) / sigma) - cdf((left - center) / sigma);
        }
        sum / m as f64
    };
    let correct_i = axis_success(true);
    if c == Constellation::Bpsk {
        1.0 - correct_i
    } else {
        1.0 - correct_i * axis_success(false)
    }
}

#[test]
fn theory_matches_full_gaussian_decision_cell_integration() {
    for c in Constellation::ALL {
        for &db in snr_values(c) {
            assert!((predicted_ser(c, db).unwrap() - integrated_ser(c, db, 0.0)).abs() < 3e-15);
            assert!(
                (shifted_ser(c, db, BOUNDARY_SHIFT).unwrap()
                    - integrated_ser(c, db, BOUNDARY_SHIFT))
                .abs()
                    < 3e-15
            );
            assert!(shifted_ser(c, db, BOUNDARY_SHIFT).unwrap() > predicted_ser(c, db).unwrap());
        }
    }
}

#[test]
fn highest_snr_has_one_hundred_expected_errors_with_fixed_n() {
    for (c, expected_n) in [
        (Constellation::Bpsk, 41872),
        (Constellation::Qpsk, 20964),
        (Constellation::Qam16, 180336),
        (Constellation::Qam64, 76800),
    ] {
        let db = *snr_values(c).last().unwrap();
        let p = predicted_ser(c, db).unwrap();
        let n = symbol_count(c, p).unwrap();
        assert_eq!(n, expected_n);
        assert!((100.0..100.1).contains(&(n as f64 * p)));
    }
}

#[test]
fn denominator_counts_one_symbol_even_if_many_bits_change() {
    assert_eq!(
        count_symbol_errors(&[0, 0, 0, 0, 1, 1, 1, 1], &[1, 1, 1, 1, 1, 1, 1, 1], 4).unwrap(),
        1
    );
    assert!(count_symbol_errors(&[0], &[], 1).is_err());
    assert!(count_symbol_errors(&[0, 1], &[0, 1], 0).is_err());
    assert!(count_symbol_errors(&[0, 1], &[0, 1], 4).is_err());
}

/// Deterministic wire used ONLY to test control flow, never to make evidence
/// files or to assert an AWGN error rate. There is no substitute noise generator.
#[derive(Default)]
struct RecordingWire {
    calls: Vec<(f64, f64, u64, usize)>,
}
impl CourseRadio for RecordingWire {
    fn transmit(&mut self, fs: f64, n0: f64, seed: u64, tx: &[Iq]) -> Result<Vec<Iq>, String> {
        self.calls.push((fs, n0, seed, tx.len()));
        Ok(tx.to_vec())
    }
}

#[test]
fn protocol_reuses_the_exact_receive_block_for_the_two_rules() {
    let mut wire = RecordingWire::default();
    let evidence = collect(&mut wire).unwrap();
    assert_eq!(wire.calls.len(), 20); // four noise-off + sixteen noisy blocks
    assert_eq!(evidence.noise_off.len(), 4);
    assert_eq!(evidence.measurements.len(), 32);
    for pair in evidence.measurements.as_chunks::<2>().0 {
        assert!(!pair[0].shifted);
        assert!(pair[1].shifted);
        assert_eq!(pair[0].n0, pair[1].n0);
        assert_eq!(pair[0].symbols, pair[1].symbols);
        assert_eq!(pair[0].bit_seed, pair[1].bit_seed);
        assert_eq!(pair[0].noise_seed, pair[1].noise_seed);
        assert_eq!(pair[0].predicted_ser, pair[1].predicted_ser);
    }
    for (index, c) in Constellation::ALL.into_iter().enumerate() {
        let calls = &wire.calls[index * 5..index * 5 + 5];
        assert_eq!(calls[0].1, 0.0);
        for (row, call) in calls[1..].iter().enumerate() {
            assert_eq!(call.0, SAMPLE_RATE);
            assert_eq!(call.1, c.noise_density(snr_values(c)[row]).unwrap());
            assert_eq!(call.2, seeds(index, row).1);
        }
    }
}

#[test]
fn wrong_radio_block_length_is_rejected() {
    struct BadWire;
    impl CourseRadio for BadWire {
        fn transmit(&mut self, _: f64, _: f64, _: u64, _: &[Iq]) -> Result<Vec<Iq>, String> {
            Ok(Vec::new())
        }
    }
    assert!(collect(&mut BadWire)
        .unwrap_err()
        .contains("wrong block length"));
}
