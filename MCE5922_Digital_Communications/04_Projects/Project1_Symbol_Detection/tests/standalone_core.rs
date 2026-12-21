//! Run with rustc --test tests/standalone_core.rs; no radio substitute is used.
//! This checks only the mathematical mapper/slicer core, not the graded radio.
#![allow(dead_code)]

#[path = "../src/constellation.rs"]
mod constellation;
#[path = "../src/detect.rs"]
mod detect;
#[path = "../src/modulate.rs"]
mod modulate;
#[path = "../src/project1_plan.rs"]
mod project1_plan;

use constellation::{exhaustive_bits, mean_energy, Constellation, Iq};
use detect::{detect, DecisionRule};
use modulate::modulate;

/// Hand-specified label -> coordinate tables. They do NOT call the mapper,
/// gray_to_rank, append_word or the detector under test.
fn gold(c: Constellation, label: usize) -> Iq {
    let a = c.axis_scale();
    match c {
        Constellation::Bpsk => {
            if label == 0 {
                (1.0, 0.0)
            } else {
                (-1.0, 0.0)
            }
        }
        Constellation::Qpsk => [(a, a), (a, -a), (-a, a), (-a, -a)][label],
        Constellation::Qam16 => {
            let lookup = [-3.0, -1.0, 3.0, 1.0];
            (lookup[label / 4] * a, lookup[label % 4] * a)
        }
        Constellation::Qam64 => {
            let lookup = [-7.0, -5.0, -1.0, -3.0, 7.0, 5.0, 1.0, 3.0];
            (lookup[label / 8] * a, lookup[label % 8] * a)
        }
    }
}

fn label_bits(label: usize, k: usize) -> Vec<u8> {
    format!("{label:0k$b}").bytes().map(|x| x - b'0').collect()
}

#[test]
fn mapper_matches_every_independent_named_point() {
    for c in Constellation::ALL {
        for label in 0..c.order() {
            let mapped = modulate(c, &label_bits(label, c.bits_per_symbol())).unwrap();
            let expected = gold(c, label);
            assert_eq!(mapped.len(), 1);
            assert!((mapped[0].0 - expected.0).abs() < 1e-14);
            assert!((mapped[0].1 - expected.1).abs() < 1e-14);
        }
    }
}

#[test]
fn detector_recovers_every_independently_specified_point() {
    for c in Constellation::ALL {
        for label in 0..c.order() {
            let bits = detect(c, &[gold(c, label)], DecisionRule::Ml).unwrap();
            assert_eq!(bits, label_bits(label, c.bits_per_symbol()));
        }
    }
}

#[test]
fn slicer_matches_independent_full_euclidean_search_off_ties() {
    for c in Constellation::ALL {
        let a = c.axis_scale();
        let mut checked = 0;
        for ix in -40..=40 {
            for iy in -40..=40 {
                let y = (ix as f64 * 0.231 * a, iy as f64 * 0.217 * a);
                let mut distances: Vec<_> = (0..c.order())
                    .map(|label| {
                        let s = gold(c, label);
                        let d = (y.0 - s.0).powi(2) + (y.1 - s.1).powi(2);
                        (d, label)
                    })
                    .collect();
                distances.sort_by(|x, y| x.0.total_cmp(&y.0));
                if (distances[1].0 - distances[0].0).abs() < 1e-12 {
                    continue;
                }
                assert_eq!(
                    detect(c, &[y], DecisionRule::Ml).unwrap(),
                    label_bits(distances[0].1, c.bits_per_symbol())
                );
                checked += 1;
            }
        }
        assert!(checked > 6000);
    }
}

#[test]
fn unit_average_energy_on_the_known_exhaustive_block() {
    for c in Constellation::ALL {
        let tx = modulate(c, &exhaustive_bits(c)).unwrap();
        assert_eq!(tx.len(), c.order());
        assert!((mean_energy(&tx).unwrap() - 1.0).abs() < 2e-14);
    }
}

#[test]
fn gray_labels_differ_by_one_bit_on_every_axis_neighbor() {
    for c in [Constellation::Qam16, Constellation::Qam64] {
        let m = c.axis_order();
        let mut points: Vec<_> = (0..m).map(|label| (gold(c, label * m).0, label)).collect();
        points.sort_by(|x, y| x.0.total_cmp(&y.0));
        for pair in points.windows(2) {
            assert_eq!((pair[0].1 ^ pair[1].1).count_ones(), 1);
        }
    }
}

#[test]
fn qam_decisions_on_both_sides_of_every_midpoint() {
    for c in [Constellation::Qam16, Constellation::Qam64] {
        let m = c.axis_order();
        let a = c.axis_scale();
        let mut axis: Vec<_> = (0..m).map(|l| (gold(c, l * m).0, l)).collect();
        axis.sort_by(|x, y| x.0.total_cmp(&y.0));
        let fixed_q = gold(c, 0).1;
        for pair in axis.windows(2) {
            let boundary = (pair[0].0 + pair[1].0) / 2.0;
            let below = detect(c, &[(boundary - 1e-7 * a, fixed_q)], DecisionRule::Ml).unwrap();
            let above = detect(c, &[(boundary + 1e-7 * a, fixed_q)], DecisionRule::Ml).unwrap();
            assert_eq!(below, label_bits(pair[0].1 * m, c.bits_per_symbol()));
            assert_eq!(above, label_bits(pair[1].1 * m, c.bits_per_symbol()));
        }
    }
}

#[test]
fn only_the_central_i_boundary_changes() {
    for c in Constellation::ALL {
        let a = c.axis_scale();
        for ix in -160..160 {
            for iy in -24..24 {
                let y = (ix as f64 * 0.053 * a, iy as f64 * 0.219 * a);
                let normal = detect(c, &[y], DecisionRule::Ml).unwrap();
                let moved = detect(c, &[y], DecisionRule::ShiftCentralI(0.6)).unwrap();
                let in_strip = y.0 >= 0.0 && y.0 < 0.6 * a;
                assert_eq!(normal != moved, in_strip);
                if c != Constellation::Bpsk {
                    let half = c.bits_per_symbol() / 2;
                    assert_eq!(normal[half..], moved[half..]);
                }
            }
        }
    }
}

#[test]
fn shifted_rule_still_decodes_all_noiseless_points() {
    for c in Constellation::ALL {
        let bits = exhaustive_bits(c);
        let tx = modulate(c, &bits).unwrap();
        assert_eq!(
            detect(c, &tx, DecisionRule::ShiftCentralI(0.6)).unwrap(),
            bits
        );
    }
}

#[test]
fn bpsk_leaves_q_zero_and_ignores_quadrature_noise() {
    assert_eq!(
        modulate(Constellation::Bpsk, &[0, 1]).unwrap(),
        vec![(1.0, 0.0), (-1.0, 0.0)]
    );
    assert_eq!(
        detect(
            Constellation::Bpsk,
            &[(0.2, 1e6), (-0.2, -1e6)],
            DecisionRule::Ml
        )
        .unwrap(),
        vec![0, 1]
    );
}

#[test]
fn ebn0_conversion_uses_bits_per_symbol() {
    for c in Constellation::ALL {
        assert!((c.noise_density(0.0).unwrap() - 1.0 / c.bits_per_symbol() as f64).abs() < 1e-14);
        assert!((c.noise_density(10.0).unwrap() - 0.1 / c.bits_per_symbol() as f64).abs() < 1e-14);
    }
}

#[test]
fn invalid_input_and_incomplete_labels_are_rejected() {
    for c in Constellation::ALL {
        assert!(modulate(c, &[2; 6]).is_err());
        assert!(detect(c, &[(f64::NAN, 0.0)], DecisionRule::Ml).is_err());
        assert!(detect(c, &[(0.0, f64::INFINITY)], DecisionRule::Ml).is_err());
        assert!(detect(c, &[(0.0, 0.0)], DecisionRule::ShiftCentralI(1.0)).is_err());
        assert!(c.noise_density(f64::NAN).is_err());
        assert!(c.noise_density(1e6).is_err());
        if c.bits_per_symbol() > 1 {
            assert!(modulate(c, &[0]).is_err());
        }
    }
    assert!(mean_energy(&[]).is_err());
}

#[test]
fn empty_blocks_preserve_empty_blocks() {
    for c in Constellation::ALL {
        assert_eq!(modulate(c, &[]).unwrap(), Vec::<Iq>::new());
        assert_eq!(detect(c, &[], DecisionRule::Ml).unwrap(), Vec::<u8>::new());
    }
}

#[test]
fn experiment_design_is_paired_and_deterministic() {
    use project1_plan::*;
    assert_eq!(seeds(2, 3), (BIT_SEED + 203, NOISE_SEED + 203));
    assert_eq!(symbol_count(Constellation::Qam64, 0.001).unwrap(), 100032);
    assert!(symbol_count(Constellation::Bpsk, 0.0).is_err());
    assert_eq!(snr_values(Constellation::Qam16), &[6.0, 8.0, 10.0, 12.0]);
    assert_eq!(BOUNDARY_SHIFT, 0.6);
    assert_eq!(SAMPLE_RATE, 1_000_000.0);
}
