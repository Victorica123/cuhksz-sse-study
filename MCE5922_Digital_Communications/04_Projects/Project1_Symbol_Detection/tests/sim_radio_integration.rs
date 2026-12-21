use ece4002_phy::bits::random_bits;
use ece4002_phy::constellation::{exhaustive_bits, mean_energy, Constellation};
use ece4002_phy::detect::{detect, DecisionRule};
use ece4002_phy::experiments::{count_symbol_errors, CourseRadio};
use ece4002_phy::modulate::modulate;
use ece4002_phy::project1_plan::{BOUNDARY_SHIFT, SAMPLE_RATE};
use ece4002_phy::sim_adapter::SimRadioAdapter;

#[test]
fn sim_radio_noise_off_roundtrip_all_constellations() {
    let mut radio = SimRadioAdapter;
    for (ci, c) in Constellation::ALL.into_iter().enumerate() {
        let bits = exhaustive_bits(c);
        let tx = modulate(c, &bits).unwrap();
        let rx = radio
            .transmit(SAMPLE_RATE, 0.0, 59_220_001 + ci as u64, &tx)
            .unwrap();
        assert_eq!(tx.len(), rx.len());
        for (&(ti, tq), &(ri, rq)) in tx.iter().zip(&rx) {
            assert!((ti - ri).abs() < 1e-12);
            assert!((tq - rq).abs() < 1e-12);
        }
        assert!((mean_energy(&tx).unwrap() - 1.0).abs() < 1e-12);
        let decoded = detect(c, &rx, DecisionRule::Ml).unwrap();
        assert_eq!(decoded, bits);
    }
}

#[test]
fn sim_radio_same_seed_reproduces_identical_rx_block() {
    let mut radio = SimRadioAdapter;
    let bits = random_bits(400, 20_261_019);
    let tx = modulate(Constellation::Qam16, &bits).unwrap();
    let n0 = Constellation::Qam16.noise_density(8.0).unwrap();
    let rx1 = radio.transmit(SAMPLE_RATE, n0, 59_220_201, &tx).unwrap();
    let rx2 = radio.transmit(SAMPLE_RATE, n0, 59_220_201, &tx).unwrap();
    assert_eq!(rx1, rx2);
}

#[test]
fn sim_radio_shifted_boundary_increases_qpsk_ser_on_same_block() {
    let mut radio = SimRadioAdapter;
    let c = Constellation::Qpsk;
    let n = 10_000;
    let bits = random_bits(n * c.bits_per_symbol(), 20_261_103);
    let tx = modulate(c, &bits).unwrap();
    let n0 = c.noise_density(4.0).unwrap();
    let rx = radio.transmit(SAMPLE_RATE, n0, 59_220_103, &tx).unwrap();
    let ml_dec = detect(c, &rx, DecisionRule::Ml).unwrap();
    let sh_dec = detect(c, &rx, DecisionRule::ShiftCentralI(BOUNDARY_SHIFT)).unwrap();
    let ml_err = count_symbol_errors(&bits, &ml_dec, c.bits_per_symbol()).unwrap();
    let sh_err = count_symbol_errors(&bits, &sh_dec, c.bits_per_symbol()).unwrap();
    assert!(
        sh_err > ml_err * 2,
        "expected shifted boundary errors ({sh_err}) to clearly exceed ML errors ({ml_err})"
    );
}
