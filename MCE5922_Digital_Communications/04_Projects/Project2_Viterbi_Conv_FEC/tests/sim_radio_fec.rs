use ece4002_phy::fec::{
    feedforward_encode, interleave, rsc_bcjr, rsc_encode, turbo_decode, viterbi_soft_scaled,
};
use ece4002_phy::project2::{open_awgn_radio, transmit_real_bits};

#[test]
fn sim_radio_viterbi_high_snr_roundtrip() {
    let info: Vec<u8> = (0..64).map(|i| ((i * 7 + 3) & 1) as u8).collect();
    let code = feedforward_encode(&info);
    let mut tx_bits = Vec::with_capacity(code.len() * 2);
    for &(a, b) in &code {
        tx_bits.push(a);
        tx_bits.push(b);
    }
    let amp = 0.5f64.sqrt();
    let snr = 10f64.powf(8.0 / 10.0);
    let mut radio = open_awgn_radio(snr, 59_220_901);
    let rx = transmit_real_bits(&mut radio, &tx_bits, amp).unwrap();
    let pairs: Vec<(f64, f64)> = rx.as_chunks::<2>().0.iter().map(|&[a, b]| (a, b)).collect();
    let (decoded, _) = viterbi_soft_scaled(&pairs, info.len(), amp);
    assert_eq!(decoded, info);
}

#[test]
fn sim_radio_rsc_bcjr_and_turbo_high_snr_and_deterministic() {
    let info: Vec<u8> = (0..32).map(|i| ((i * 5 + 1) & 1) as u8).collect();
    let pi: Vec<usize> = (0..32).rev().collect();
    let e1 = rsc_encode(&info);
    let e2 = rsc_encode(&interleave(&info, &pi));
    let k = info.len();

    let mut tx_bits = Vec::with_capacity(3 * k + 8);
    tx_bits.extend_from_slice(&info);
    tx_bits.extend_from_slice(&e1.parity[..k]);
    tx_bits.extend_from_slice(&e2.parity[..k]);
    tx_bits.extend_from_slice(&e1.systematic[k..]);
    tx_bits.extend_from_slice(&e1.parity[k..]);
    tx_bits.extend_from_slice(&e2.systematic[k..]);
    tx_bits.extend_from_slice(&e2.parity[k..]);

    let rate: f64 = 1.0 / 3.0;
    let amp = rate.sqrt();
    let snr = 10f64.powf(6.0 / 10.0);
    let scale = 4.0 * amp * snr;

    let mut r1 = open_awgn_radio(snr, 59_220_902);
    let mut r2 = open_awgn_radio(snr, 59_220_902);
    let rx1 = transmit_real_bits(&mut r1, &tx_bits, amp).unwrap();
    let rx2 = transmit_real_bits(&mut r2, &tx_bits, amp).unwrap();
    assert_eq!(rx1, rx2);

    let llrs: Vec<f64> = rx1.into_iter().map(|y| scale * y).collect();
    let base = 3 * k;
    let (decoded, _) = turbo_decode(
        &llrs[0..k],
        &[llrs[base], llrs[base + 1]],
        &llrs[k..2 * k],
        &[llrs[base + 2], llrs[base + 3]],
        &llrs[2 * k..3 * k],
        &[llrs[base + 4], llrs[base + 5]],
        &[llrs[base + 6], llrs[base + 7]],
        &pi,
        4,
        false,
    );
    assert_eq!(decoded, info);

    // Also verify single-RSC BCJR recovers the block at high SNR.
    let mut sys_full = llrs[0..k].to_vec();
    sys_full.extend_from_slice(&llrs[base..base + 2]);
    let mut par_full = llrs[k..2 * k].to_vec();
    par_full.extend_from_slice(&llrs[base + 2..base + 4]);
    let prior = vec![0.0; sys_full.len()];
    let out = rsc_bcjr(&sys_full, &par_full, &prior, k, false);
    let single_dec: Vec<u8> = out.app.iter().map(|&l| (l < 0.0) as u8).collect();
    assert_eq!(single_dec, info);
}
