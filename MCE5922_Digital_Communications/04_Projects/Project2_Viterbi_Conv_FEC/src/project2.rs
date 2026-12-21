//! Project 2 reproducible experiment runner (E1-E4 + E5 option 3) using
//! [`sim_radio::SimulatedRadio::awgn_loopback`] for all real-AWGN channels.

use crate::fec::{
    feedforward_encode, rsc_bcjr, rsc_encode, turbo_decode, viterbi_hard, viterbi_soft,
    viterbi_soft_scaled,
};
use sim_radio::{ComplexSample, RateConfig, SampleSink, SampleSource, SimulatedRadio};
use std::fs;
use std::path::Path;

pub const K: usize = 400;
pub const E1_BITS: usize = 200_000;
pub const E2_BITS: usize = 1_200_000;
pub const E3_BITS: usize = 600_000;
pub const E4A_BLOCKS: usize = 300;
pub const E4B_BLOCKS: usize = 1_600;
pub const E5_BLOCKS: usize = 500;
pub const PI_SEED: u64 = 59_224_015;
pub const SAMPLE_RATE: f64 = 1_000_000.0;

#[derive(Clone)]
struct BitRng {
    state: u64,
}

impl BitRng {
    fn new(seed: u64) -> Self {
        Self { state: seed }
    }

    fn next(&mut self) -> u64 {
        self.state = self.state.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.state;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }

    fn uniform(&mut self) -> f64 {
        ((self.next() >> 11) as f64 + 0.5) / 9_007_199_254_740_992.0
    }

    fn bit(&mut self) -> u8 {
        (self.next() & 1) as u8
    }

    fn shuffle(&mut self, values: &mut [usize]) {
        for i in (1..values.len()).rev() {
            let j = (self.next() % (i as u64 + 1)) as usize;
            values.swap(i, j);
        }
    }
}

pub fn open_awgn_radio(ebn0_lin: f64, seed: u64) -> SimulatedRadio {
    let n0 = 1.0 / ebn0_lin;
    SimulatedRadio::awgn_loopback(RateConfig::symbol_spaced(SAMPLE_RATE), n0, seed)
}

/// Transmit real BPSK bits (+/- amplitude on I, Q = 0) through `SimulatedRadio::awgn_loopback`
/// using equal-length `write` and `read` blocks and return the real received samples.
pub fn transmit_real_bits(
    radio: &mut SimulatedRadio,
    bits: &[u8],
    amplitude: f64,
) -> Result<Vec<f64>, Box<dyn std::error::Error>> {
    if bits.is_empty() {
        return Ok(Vec::new());
    }
    let tx: Vec<ComplexSample> = bits
        .iter()
        .map(|&b| ComplexSample::real(if b == 0 { amplitude } else { -amplitude }))
        .collect();
    let written = radio.write(&tx)?;
    if written != tx.len() {
        return Err(format!("sim_radio wrote {written} samples, expected {}", tx.len()).into());
    }
    let mut rx = vec![ComplexSample::default(); tx.len()];
    let read = radio.read(&mut rx)?;
    if read != tx.len() {
        return Err(format!("sim_radio read {read} samples, expected {}", tx.len()).into());
    }
    Ok(rx.into_iter().map(|s| s.i).collect())
}

fn gamma(db: f64) -> f64 {
    10f64.powf(db / 10.0)
}

fn h2(p: f64) -> f64 {
    if p == 0.0 || p == 1.0 {
        0.0
    } else {
        -p * p.log2() - (1.0 - p) * (1.0 - p).log2()
    }
}

fn cap_awgn(db: f64, rate: f64) -> f64 {
    0.5 * (1.0 + 2.0 * rate * gamma(db)).log2()
}

fn qfunc(x: f64) -> f64 {
    0.5 * libm::erfc(x / std::f64::consts::SQRT_2)
}

fn count_errors(a: &[u8], b: &[u8]) -> u64 {
    a.iter().zip(b).filter(|(x, y)| x != y).count() as u64
}

fn bit_string(v: &[u8]) -> String {
    v.iter().map(|b| char::from(b'0' + *b)).collect()
}

fn write_text(path: &Path, contents: &str) -> Result<(), Box<dyn std::error::Error>> {
    fs::write(path, contents)?;
    Ok(())
}

fn ratio(errors: u64, n: usize) -> f64 {
    errors as f64 / n as f64
}

#[derive(Clone)]
struct TurboObs {
    info: Vec<u8>,
    sys: Vec<f64>,
    s_tail1: [f64; 2],
    p1: Vec<f64>,
    p_tail1: [f64; 2],
    s_tail2: [f64; 2],
    p2: Vec<f64>,
    p_tail2: [f64; 2],
}

fn make_turbo_obs(
    info: Vec<u8>,
    pi: &[usize],
    snr: f64,
    radio: &mut SimulatedRadio,
) -> Result<TurboObs, Box<dyn std::error::Error>> {
    let k = info.len();
    let u2: Vec<u8> = pi.iter().map(|&i| info[i]).collect();
    let a = rsc_encode(&info);
    let b = rsc_encode(&u2);

    // Transmission order: common sys (k), p1 (k), p2 (k), tail1 sys/par (2+2), tail2 sys/par (2+2).
    let mut tx_bits = Vec::with_capacity(3 * k + 8);
    tx_bits.extend_from_slice(&info);
    tx_bits.extend_from_slice(&a.parity[..k]);
    tx_bits.extend_from_slice(&b.parity[..k]);
    tx_bits.extend_from_slice(&a.systematic[k..]);
    tx_bits.extend_from_slice(&a.parity[k..]);
    tx_bits.extend_from_slice(&b.systematic[k..]);
    tx_bits.extend_from_slice(&b.parity[k..]);

    let rate: f64 = 1.0 / 3.0;
    let amp = rate.sqrt();
    let llr_scale = 4.0 * amp * snr;
    let rx = transmit_real_bits(radio, &tx_bits, amp)?;
    let llrs: Vec<f64> = rx.into_iter().map(|y| llr_scale * y).collect();

    let sys = llrs[0..k].to_vec();
    let p1 = llrs[k..2 * k].to_vec();
    let p2 = llrs[2 * k..3 * k].to_vec();
    let base = 3 * k;
    let s_tail1 = [llrs[base], llrs[base + 1]];
    let p_tail1 = [llrs[base + 2], llrs[base + 3]];
    let s_tail2 = [llrs[base + 4], llrs[base + 5]];
    let p_tail2 = [llrs[base + 6], llrs[base + 7]];

    Ok(TurboObs {
        info,
        sys,
        s_tail1,
        p1,
        p_tail1,
        s_tail2,
        p2,
        p_tail2,
    })
}

fn decode_turbo(obs: &TurboObs, pi: &[usize], iters: usize) -> (Vec<u8>, Vec<Vec<f64>>) {
    turbo_decode(
        &obs.sys,
        &obs.s_tail1,
        &obs.p1,
        &obs.p_tail1,
        &obs.p2,
        &obs.s_tail2,
        &obs.p_tail2,
        pi,
        iters,
        false,
    )
}

pub fn run(out: &Path) -> Result<(), Box<dyn std::error::Error>> {
    fs::create_dir_all(out)?;
    let mut metadata = String::from(
        "experiment,point,seed_bits,seed_channel,seed_interleaver,info_bits,block_len,blocks,rate,parameter,capacity\n",
    );

    // Hand-worked mini-examples for Parts A, B, and C.
    let mut examples = String::from(
        "part,input,interleaver,encoder_1_code,encoder_2_code,hand_check,hard_viterbi,soft_viterbi,BCJR_Lapp,BCJR_Le,turbo_1_iteration_APP\n",
    );
    let a_info = [1, 0];
    let a_code = feedforward_encode(&a_info);
    let a_code_text = a_code
        .iter()
        .map(|(x, y)| format!("{x}{y}"))
        .collect::<String>();
    let mut a_rx = a_code.clone();
    a_rx[1] = (1, 1);
    let (a_hard, a_hm) = viterbi_hard(&a_rx, 2);
    let a_soft_rx: Vec<(f64, f64)> = a_rx
        .iter()
        .map(|&(x, y)| {
            (
                if x == 0 { 1.0 } else { -1.0 },
                if y == 0 { 1.0 } else { -1.0 },
            )
        })
        .collect();
    let (a_soft, a_sm) = viterbi_soft(&a_soft_rx, 2);
    examples.push_str(&format!(
        "A,{},,{},,one hard-bit error; true terminated path remains nearest,,{},,,\n",
        bit_string(&a_info),
        a_code_text,
        bit_string(&a_hard)
    ));
    examples.push_str(&format!(
        "A-soft,{},,{},,same received signs; Euclidean ML,,{},,,\n",
        bit_string(&a_info),
        a_code_text,
        bit_string(&a_soft)
    ));

    let b_info = [1];
    let b_code = rsc_encode(&b_info);
    let b_sys = [-2.0, -2.0, -2.0];
    let b_par = [-2.0, 2.0, -2.0];
    let b_prior = [0.0; 3];
    let b_bcjr = rsc_bcjr(&b_sys, &b_par, &b_prior, 1, false);
    let b_word = format!(
        "sys{}|par{}",
        bit_string(&b_code.systematic),
        bit_string(&b_code.parity)
    );
    examples.push_str(&format!(
        "B,{},,{},,candidate u=1 path log-weight 6; u=0 path -4; Lapp=logP0/P1=-10; Le=-10-(-2)=-8,,,,{:.6},{:.6},\n",
        bit_string(&b_info),
        b_word,
        b_bcjr.app[0],
        b_bcjr.extrinsic[0]
    ));

    let c_info = [1, 0];
    let c_pi = [1usize, 0];
    let c_u2: Vec<u8> = c_pi.iter().map(|&i| c_info[i]).collect();
    let c1 = rsc_encode(&c_info);
    let c2 = rsc_encode(&c_u2);
    let to_llr = |v: &[u8]| {
        v.iter()
            .map(|&x| if x == 0 { 8.0 } else { -8.0 })
            .collect::<Vec<_>>()
    };
    let sys_c = to_llr(&c_info);
    let s1 = [
        to_llr(&c1.systematic[2..])[0],
        to_llr(&c1.systematic[2..])[1],
    ];
    let s2 = [
        to_llr(&c2.systematic[2..])[0],
        to_llr(&c2.systematic[2..])[1],
    ];
    let p1 = to_llr(&c1.parity[..2]);
    let pt1 = [to_llr(&c1.parity[2..])[0], to_llr(&c1.parity[2..])[1]];
    let p2 = to_llr(&c2.parity[..2]);
    let pt2 = [to_llr(&c2.parity[2..])[0], to_llr(&c2.parity[2..])[1]];
    let (c_dec, c_hist) = turbo_decode(&sys_c, &s1, &p1, &pt1, &p2, &s2, &pt2, &c_pi, 1, false);
    let c1_word = format!(
        "sys{}|par{}",
        bit_string(&c1.systematic),
        bit_string(&c1.parity)
    );
    let c2_word = format!(
        "sys{}|par{}",
        bit_string(&c2.systematic),
        bit_string(&c2.parity)
    );
    examples.push_str(&format!(
        "C,{},1-0,{},{} ,pi[j]=original index; decoder-2 sys LLR uses same common samples in permuted order,,,,,,{} APP={:.4}/{:.4}\n",
        bit_string(&c_info),
        c1_word,
        c2_word,
        bit_string(&c_dec),
        c_hist[0][0],
        c_hist[0][1]
    ));
    write_text(&out.join("verification_examples.csv"), &examples)?;
    write_text(
        &out.join("mini_metrics.txt"),
        &format!(
            "Part A hard path metric={a_hm}; soft squared-distance metric={a_sm:.4}\nPart B Lapp={:.8}; Le={:.8}\nPart C one-iteration APP original order={:.8},{:.8}\n",
            b_bcjr.app[0], b_bcjr.extrinsic[0], c_hist[0][0], c_hist[0][1]
        ),
    )?;

    // E1: terminated blocks and hard-decision Viterbi on the BSC.
    let mut e1 = String::from("p,C,info_bits,errors,BER,seed_bits,seed_flips\n");
    let mut e1_plot = Vec::new();
    for (idx, p) in [0.02, 0.04, 0.06, 0.08, 0.10].into_iter().enumerate() {
        let sb = 59_221_001 + idx as u64;
        let sn = 59_221_101 + idx as u64;
        let mut bits_rng = BitRng::new(sb);
        let mut flip_rng = BitRng::new(sn);
        let mut errors = 0u64;
        for _ in 0..(E1_BITS / K) {
            let info: Vec<u8> = (0..K).map(|_| bits_rng.bit()).collect();
            let code = feedforward_encode(&info);
            let received: Vec<(u8, u8)> = code
                .into_iter()
                .map(|(a, b)| {
                    (
                        a ^ (flip_rng.uniform() < p) as u8,
                        b ^ (flip_rng.uniform() < p) as u8,
                    )
                })
                .collect();
            let (dec, _) = viterbi_hard(&received, K);
            errors += count_errors(&info, &dec);
        }
        let cap = 1.0 - h2(p);
        let ber = ratio(errors, E1_BITS);
        e1.push_str(&format!(
            "{p:.4},{cap:.8},{E1_BITS},{errors},{ber:.10},{sb},{sn}\n"
        ));
        e1_plot.push((p, ber));
        metadata.push_str(&format!(
            "E1_BSC,{p:.3},{sb},{sn},,{E1_BITS},{K},{},0.5,{p:.4},{cap:.8}\n",
            E1_BITS / K
        ));
    }
    write_text(&out.join("e1_bsc.csv"), &e1)?;

    // E2: same sim_radio AWGN samples feed hard and Euclidean soft Viterbi.
    let mut e2 = String::from(
        "EbN0_dB,C,info_bits,uncoded_errors,uncoded_BER,hard_errors,hard_BER,soft_errors,soft_BER,seed_bits,seed_coded_noise,seed_uncoded_noise\n",
    );
    let mut uncoded = Vec::new();
    let mut hard = Vec::new();
    let mut soft = Vec::new();
    let amp_half = 0.5f64.sqrt();
    for (idx, db) in [1.0, 2.0, 3.0, 4.0, 5.0].into_iter().enumerate() {
        let sb = 59_222_001;
        let sc = 59_222_101 + idx as u64;
        let su = 59_222_201 + idx as u64;
        let snr = gamma(db);
        let mut br = BitRng::new(sb);
        let mut coded_radio = open_awgn_radio(snr, sc);
        let mut uncoded_radio = open_awgn_radio(snr, su);
        let (mut eu, mut eh, mut es) = (0u64, 0u64, 0u64);
        for _ in 0..(E2_BITS / K) {
            let info: Vec<u8> = (0..K).map(|_| br.bit()).collect();
            let code = feedforward_encode(&info);
            let mut tx_bits = Vec::with_capacity(code.len() * 2);
            for &(a, b) in &code {
                tx_bits.push(a);
                tx_bits.push(b);
            }
            let rx_coded = transmit_real_bits(&mut coded_radio, &tx_bits, amp_half)?;
            let mut recv = Vec::with_capacity(code.len());
            let mut hard_recv = Vec::with_capacity(code.len());
            for &[y0, y1] in rx_coded.as_chunks::<2>().0 {
                recv.push((y0, y1));
                hard_recv.push(((y0 < 0.0) as u8, (y1 < 0.0) as u8));
            }
            let (dh, _) = viterbi_hard(&hard_recv, K);
            let (ds, _) = viterbi_soft_scaled(&recv, K, amp_half);
            eh += count_errors(&info, &dh);
            es += count_errors(&info, &ds);

            let rx_unc = transmit_real_bits(&mut uncoded_radio, &info, 1.0)?;
            for (&u, &y) in info.iter().zip(&rx_unc) {
                eu += ((y < 0.0) as u8 != u) as u64;
            }
        }
        let c = cap_awgn(db, 0.5);
        let pu = qfunc((2.0 * snr).sqrt());
        let bh = ratio(eh, E2_BITS);
        let bs = ratio(es, E2_BITS);
        e2.push_str(&format!(
            "{db:.2},{c:.8},{E2_BITS},{eu},{:.10},{eh},{bh:.10},{es},{bs:.10},{sb},{sc},{su}\n",
            ratio(eu, E2_BITS)
        ));
        uncoded.push((db, pu));
        hard.push((db, bh));
        soft.push((db, bs));
        metadata.push_str(&format!(
            "E2_AWGN,{db:.2},{sb},{sc},,{E2_BITS},{K},{},0.5,,{c:.8}\n",
            E2_BITS / K
        ));
    }
    write_text(&out.join("e2_awgn.csv"), &e2)?;

    // E3: BCJR on RSC; Part-A soft Viterbi uses the same information frames over sim_radio AWGN.
    let mut e3 = String::from(
        "EbN0_dB,C,info_bits,bcjr_errors,bcjr_BER,soft_viterbi_errors,soft_viterbi_BER,seed_bits,seed_rsc_noise,seed_57_noise\n",
    );
    let mut bcjr_curve = Vec::new();
    let mut v57_curve = Vec::new();
    for (idx, db) in [1.0, 2.0, 3.0, 4.0, 5.0].into_iter().enumerate() {
        let sb = 59_223_001;
        let sr = 59_223_101 + idx as u64;
        let sv = 59_223_201 + idx as u64;
        let snr = gamma(db);
        let llr_scale = 4.0 * amp_half * snr;
        let mut br = BitRng::new(sb);
        let mut rsc_radio = open_awgn_radio(snr, sr);
        let mut va_radio = open_awgn_radio(snr, sv);
        let (mut eb, mut ev) = (0u64, 0u64);
        for _ in 0..(E3_BITS / K) {
            let info: Vec<u8> = (0..K).map(|_| br.bit()).collect();
            let rsc = rsc_encode(&info);
            let n_steps = rsc.systematic.len();
            let mut rsc_bits = Vec::with_capacity(n_steps * 2);
            rsc_bits.extend_from_slice(&rsc.systematic);
            rsc_bits.extend_from_slice(&rsc.parity);
            let rx_rsc = transmit_real_bits(&mut rsc_radio, &rsc_bits, amp_half)?;
            let sys: Vec<f64> = rx_rsc[..n_steps].iter().map(|&y| llr_scale * y).collect();
            let par: Vec<f64> = rx_rsc[n_steps..].iter().map(|&y| llr_scale * y).collect();
            let prior = vec![0.0; n_steps];
            let dec = rsc_bcjr(&sys, &par, &prior, K, false);
            let out_bits: Vec<u8> = dec.app.iter().map(|&l| (l < 0.0) as u8).collect();
            eb += count_errors(&info, &out_bits);

            let enc = feedforward_encode(&info);
            let mut va_bits = Vec::with_capacity(enc.len() * 2);
            for &(a, b) in &enc {
                va_bits.push(a);
                va_bits.push(b);
            }
            let rx_va = transmit_real_bits(&mut va_radio, &va_bits, amp_half)?;
            let recv: Vec<(f64, f64)> = rx_va
                .as_chunks::<2>()
                .0
                .iter()
                .map(|&[y0, y1]| (y0, y1))
                .collect();
            let (out2, _) = viterbi_soft_scaled(&recv, K, amp_half);
            ev += count_errors(&info, &out2);
        }
        let c = cap_awgn(db, 0.5);
        let bb = ratio(eb, E3_BITS);
        let vv = ratio(ev, E3_BITS);
        e3.push_str(&format!(
            "{db:.2},{c:.8},{E3_BITS},{eb},{bb:.10},{ev},{vv:.10},{sb},{sr},{sv}\n"
        ));
        bcjr_curve.push((db, bb));
        v57_curve.push((db, vv));
        metadata.push_str(&format!(
            "E3_BCJR,{db:.2},{sb},{sr},,{E3_BITS},{K},{},0.5,,{c:.8}\n",
            E3_BITS / K
        ));
    }
    write_text(&out.join("e3_rsc.csv"), &e3)?;

    // E3c: finite-LLR mini-block with zero prior and explicit nonzero synthetic prior.
    let mini = [1, 0, 1, 1];
    let enc = rsc_encode(&mini);
    let mag = 2.6;
    let sys: Vec<f64> = enc
        .systematic
        .iter()
        .map(|&b| if b == 0 { mag } else { -mag })
        .collect();
    let par: Vec<f64> = enc
        .parity
        .iter()
        .map(|&b| if b == 0 { mag } else { -mag })
        .collect();
    let mut prior = vec![0.0; sys.len()];
    let z = rsc_bcjr(&sys, &par, &prior, mini.len(), false);
    let prior_values = [1.4, -1.1, 0.8, 1.7];
    prior[..mini.len()].copy_from_slice(&prior_values);
    let a = rsc_bcjr(&sys, &par, &prior, mini.len(), false);
    let mut e3c = String::from(
        "t,input,systematic_bit,parity_bit,Lsys,Lpar,La_zero,Lapp_zero,La_nonzero,Lapp_nonzero,Le_nonzero\n",
    );
    for t in 0..mini.len() {
        e3c.push_str(&format!(
            "{t},{},{},{},{:.6},{:.6},{:.6},{:.8},{:.6},{:.8},{:.8}\n",
            mini[t],
            enc.systematic[t],
            enc.parity[t],
            sys[t],
            par[t],
            0.0,
            z.app[t],
            prior_values[t],
            a.app[t],
            a.extrinsic[t]
        ));
    }
    write_text(&out.join("e3c_prior.csv"), &e3c)?;

    // Fixed nontrivial pseudo-random interleaver for every turbo run.
    let mut pi: Vec<usize> = (0..K).collect();
    BitRng::new(PI_SEED).shuffle(&mut pi);
    write_text(
        &out.join("interleaver_pi.csv"),
        &format!(
            "position,original_index\n{}",
            pi.iter()
                .enumerate()
                .map(|(j, i)| format!("{j},{i}\n"))
                .collect::<String>()
        ),
    )?;

    // E4a: exact same sim_radio AWGN blocks decoded at iterations 1, 2, 4, 8.
    let db_a = 1.0;
    let snr_a = gamma(db_a);
    let mut rng_bits = BitRng::new(59_224_101);
    let mut ch_radio_a = open_awgn_radio(snr_a, 59_224_201);
    let mut obs_a = Vec::with_capacity(E4A_BLOCKS);
    for _ in 0..E4A_BLOCKS {
        let info: Vec<u8> = (0..K).map(|_| rng_bits.bit()).collect();
        obs_a.push(make_turbo_obs(info, &pi, snr_a, &mut ch_radio_a)?);
    }
    let mut e4a = String::from(
        "EbN0_dB,capacity,iterations,blocks,info_bits,errors,BER,seed_bits,seed_channel,seed_interleaver\n",
    );
    let mut e4a_plot = Vec::new();
    for it in [1, 2, 4, 8] {
        let mut errors = 0u64;
        for obs in &obs_a {
            let (d, _) = decode_turbo(obs, &pi, it);
            errors += count_errors(&obs.info, &d);
        }
        let ber = ratio(errors, E4A_BLOCKS * K);
        e4a_plot.push((it as f64, ber));
        e4a.push_str(&format!(
            "{db_a:.2},{:.8},{it},{E4A_BLOCKS},{},{errors},{ber:.10},59224101,59224201,{PI_SEED}\n",
            cap_awgn(db_a, 1.0 / 3.0),
            E4A_BLOCKS * K
        ));
    }
    write_text(&out.join("e4a_iterations.csv"), &e4a)?;
    metadata.push_str(&format!(
        "E4a_TURBO,{db_a:.2},59224101,59224201,{PI_SEED},{},{K},{E4A_BLOCKS},1/3,,{:.8}\n",
        E4A_BLOCKS * K,
        cap_awgn(db_a, 1.0 / 3.0)
    ));

    // E4b: rate-1/3 turbo BER curve at 8 iterations via sim_radio AWGN.
    let mut e4b = String::from(
        "EbN0_dB,C,iterations,blocks,info_bits,errors,BER,seed_bits,seed_channel,seed_interleaver\n",
    );
    let mut e4b_curve = Vec::new();
    for (idx, db) in [0.5, 0.7, 0.9, 1.1, 1.3, 1.5].into_iter().enumerate() {
        let sb = 59_224_301 + idx as u64;
        let sc = 59_224_401 + idx as u64;
        let snr = gamma(db);
        let mut br = BitRng::new(sb);
        let mut ch_radio = open_awgn_radio(snr, sc);
        let mut errors = 0u64;
        for _ in 0..E4B_BLOCKS {
            let info: Vec<u8> = (0..K).map(|_| br.bit()).collect();
            let obs = make_turbo_obs(info, &pi, snr, &mut ch_radio)?;
            let (d, _) = decode_turbo(&obs, &pi, 8);
            errors += count_errors(&obs.info, &d);
        }
        let c = cap_awgn(db, 1.0 / 3.0);
        let ber = ratio(errors, E4B_BLOCKS * K);
        e4b_curve.push((db, ber));
        e4b.push_str(&format!(
            "{db:.2},{c:.8},8,{E4B_BLOCKS},{},{errors},{ber:.10},{sb},{sc},{PI_SEED}\n",
            E4B_BLOCKS * K
        ));
        metadata.push_str(&format!(
            "E4b_TURBO,{db:.2},{sb},{sc},{PI_SEED},{},{K},{E4B_BLOCKS},1/3,,{c:.8}\n",
            E4B_BLOCKS * K
        ));
    }
    write_text(&out.join("e4b_turbo.csv"), &e4b)?;

    // E5 option 3: Log-MAP versus max-log on identical sim_radio RSC observations.
    let mut e5 =
        String::from("EbN0_dB,C,algorithm,blocks,info_bits,errors,BER,seed_bits,seed_channel\n");
    let mut e5log = Vec::new();
    let mut e5max = Vec::new();
    for (idx, db) in [1.5, 3.0].into_iter().enumerate() {
        let sb = 59_225_001;
        let sc = 59_225_101 + idx as u64;
        let snr = gamma(db);
        let llr_scale = 4.0 * amp_half * snr;
        let mut br = BitRng::new(sb);
        let mut ch_radio = open_awgn_radio(snr, sc);
        let mut el = 0u64;
        let mut em = 0u64;
        for _ in 0..E5_BLOCKS {
            let info: Vec<u8> = (0..K).map(|_| br.bit()).collect();
            let enc = rsc_encode(&info);
            let n_steps = enc.systematic.len();
            let mut rsc_bits = Vec::with_capacity(n_steps * 2);
            rsc_bits.extend_from_slice(&enc.systematic);
            rsc_bits.extend_from_slice(&enc.parity);
            let rx = transmit_real_bits(&mut ch_radio, &rsc_bits, amp_half)?;
            let sys: Vec<f64> = rx[..n_steps].iter().map(|&y| llr_scale * y).collect();
            let par: Vec<f64> = rx[n_steps..].iter().map(|&y| llr_scale * y).collect();
            let prior = vec![0.0; n_steps];
            let d1 = rsc_bcjr(&sys, &par, &prior, K, false);
            let d2 = rsc_bcjr(&sys, &par, &prior, K, true);
            el += d1
                .app
                .iter()
                .zip(&info)
                .filter(|(l, b)| (**l < 0.0) != (**b != 0))
                .count() as u64;
            em += d2
                .app
                .iter()
                .zip(&info)
                .filter(|(l, b)| (**l < 0.0) != (**b != 0))
                .count() as u64;
        }
        let c = cap_awgn(db, 0.5);
        let bl = ratio(el, E5_BLOCKS * K);
        let bm = ratio(em, E5_BLOCKS * K);
        e5.push_str(&format!(
            "{db:.2},{c:.8},Log-MAP,{E5_BLOCKS},{},{el},{bl:.10},{sb},{sc}\n",
            E5_BLOCKS * K
        ));
        e5.push_str(&format!(
            "{db:.2},{c:.8},max-log,{E5_BLOCKS},{},{em},{bm:.10},{sb},{sc}\n",
            E5_BLOCKS * K
        ));
        e5log.push((db, bl));
        e5max.push((db, bm));
        metadata.push_str(&format!(
            "E5_RSC,{db:.2},{sb},{sc},,{},{K},{E5_BLOCKS},0.5,,{c:.8}\n",
            E5_BLOCKS * K
        ));
    }
    write_text(&out.join("e5_logmap.csv"), &e5)?;

    metadata.push_str("SETTING,block_length,400,,,,400,400,information bits before tails,,\n");
    metadata.push_str(
        "SETTING,interleaver_seed,59224015,,,,400,1,pi[j] is original index for encoder-2 time j,,\n",
    );
    metadata.push_str(
        "SETTING,terminal_policy,known_zero_state,,,,400,2,each RSC appends two state-xor tails; beta_T(00)=0 and other states=-infinity,,\n",
    );
    metadata.push_str(
        "SETTING,awgn_channel,sim_radio_awgn_loopback,,,,1000000,1,SimulatedRadio::awgn_loopback rev 1e037e64ea21835b6b1030dee749327b12564271,,\n",
    );
    write_text(&out.join("run_metadata.csv"), &metadata)?;

    let target = 1e-4;
    let soft_db = interpolate_crossing(&soft, target);
    let unc_db = uncoded_target_db(target);
    let gain = soft_db.map(|x| unc_db - x);
    write_text(
        &out.join("coding_gain.txt"),
        &format!(
            "target_uncoded_BER={target:.1e}\nuncoded_EbN0_dB={unc_db:.4}\nsoft_Viterbi_EbN0_dB={}\ncoding_gain_dB={}\n",
            opt(soft_db),
            opt(gain)
        ),
    )?;

    write_svg(
        &out.join("e1_bsc.svg"),
        "E1 | (5,7) hard Viterbi on BSC",
        "crossover probability p",
        "BER",
        &[("hard Viterbi", e1_plot)],
        0.0,
        0.11,
        true,
    )?;
    write_svg(
        &out.join("e2_awgn.svg"),
        "E2 | (5,7) Viterbi on real AWGN (sim_radio)",
        "Eb/N0 (dB)",
        "BER",
        &[
            ("uncoded BPSK theory", uncoded),
            ("hard Viterbi", hard),
            ("soft Viterbi", soft),
        ],
        0.0,
        5.5,
        true,
    )?;
    write_svg(
        &out.join("e3_bcjr.svg"),
        "E3 | RSC BCJR and (5,7) soft Viterbi (sim_radio)",
        "Eb/N0 (dB)",
        "BER",
        &[("RSC BCJR", bcjr_curve), ("(5,7) soft Viterbi", v57_curve)],
        0.0,
        5.5,
        true,
    )?;
    write_svg(
        &out.join("e4a_iterations.svg"),
        "E4a | Turbo BER versus iterations at 1 dB (sim_radio)",
        "full turbo iterations",
        "BER",
        &[("turbo", e4a_plot)],
        0.0,
        9.0,
        true,
    )?;
    write_svg(
        &out.join("e4b_turbo.svg"),
        "E4b | Rate-1/3 turbo, 8 iterations (sim_radio)",
        "Eb/N0 (dB)",
        "BER",
        &[("turbo, 8 iterations", e4b_curve)],
        0.4,
        1.6,
        true,
    )?;
    write_svg(
        &out.join("e5_logmap.svg"),
        "E5 | Log-MAP versus max-log BCJR (sim_radio)",
        "Eb/N0 (dB)",
        "BER",
        &[("Log-MAP", e5log), ("max-log", e5max)],
        1.0,
        3.5,
        true,
    )?;
    println!(
        "Wrote Project 2 experiments and SVG figures to {}",
        out.display()
    );
    println!("coding gain at BER 1e-4: {} dB", opt(gain));
    Ok(())
}

fn opt(x: Option<f64>) -> String {
    x.map(|v| format!("{v:.4}"))
        .unwrap_or_else(|| "not_crossed".into())
}

fn interpolate_crossing(curve: &[(f64, f64)], target: f64) -> Option<f64> {
    for w in curve.windows(2) {
        let (x0, y0) = w[0];
        let (x1, y1) = w[1];
        if y0 >= target && y1 <= target && y0 > 0.0 && y1 > 0.0 {
            let q = (target.log10() - y0.log10()) / (y1.log10() - y0.log10());
            return Some(x0 + q * (x1 - x0));
        }
    }
    None
}

fn uncoded_target_db(target: f64) -> f64 {
    let mut lo = -5.0;
    let mut hi = 20.0;
    for _ in 0..80 {
        let mid = (lo + hi) / 2.0;
        if qfunc((2.0 * gamma(mid)).sqrt()) > target {
            lo = mid;
        } else {
            hi = mid;
        }
    }
    (lo + hi) / 2.0
}

#[allow(clippy::too_many_arguments)]
fn write_svg(
    path: &Path,
    title: &str,
    xlabel: &str,
    ylabel: &str,
    series: &[(&str, Vec<(f64, f64)>)],
    xmin: f64,
    xmax: f64,
    logy: bool,
) -> Result<(), Box<dyn std::error::Error>> {
    let (w, h, l, r, t, b) = (760.0, 470.0, 78.0, 25.0, 64.0, 64.0);
    let pw = w - l - r;
    let ph = h - t - b;
    let ymin: f64 = 1e-5;
    let ymax: f64 = 1.0;
    let sx = |x: f64| l + (x - xmin) / (xmax - xmin) * pw;
    let sy = |y: f64| {
        let v = y.clamp(ymin, ymax);
        if logy {
            t + (ymax.log10() - v.log10()) / (ymax.log10() - ymin.log10()) * ph
        } else {
            t + (ymax - v) / (ymax - ymin) * ph
        }
    };
    let mut s = String::new();
    let center = w / 2.0;
    let bottom = h - b;
    let ycenter = t + ph / 2.0;
    s.push_str(&format!(
        "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"{w}\" height=\"{h}\" viewBox=\"0 0 {w} {h}\"><rect width=\"100%\" height=\"100%\" fill=\"white\"/><style>text{{font-family:Arial,sans-serif;fill:#243247}}.grid{{stroke:#dce3ea;stroke-width:1}}.axis{{stroke:#334155;stroke-width:1.3}}</style><text x=\"{center}\" y=\"25\" text-anchor=\"middle\" font-size=\"18\" font-weight=\"bold\">{title}</text>"
    ));
    for (i, lab) in ["1", "1e-1", "1e-2", "1e-3", "1e-4", "1e-5"]
        .iter()
        .enumerate()
    {
        let yy = sy(10f64.powi(-(i as i32)));
        let label_y = yy + 4.0;
        let right = w - r;
        let label_x = l - 8.0;
        s.push_str(&format!(
            "<line class=\"grid\" x1=\"{l}\" x2=\"{right}\" y1=\"{yy:.1}\" y2=\"{yy:.1}\"/><text x=\"{label_x}\" y=\"{label_y:.1}\" text-anchor=\"end\" font-size=\"11\">{lab}</text>"
        ));
    }
    for i in 0..=6 {
        let x = xmin + (xmax - xmin) * i as f64 / 6.0;
        let xx = sx(x);
        let tick_y = bottom + 19.0;
        s.push_str(&format!(
            "<line class=\"grid\" x1=\"{xx:.1}\" x2=\"{xx:.1}\" y1=\"{t}\" y2=\"{bottom}\"/><text x=\"{xx:.1}\" y=\"{tick_y:.1}\" text-anchor=\"middle\" font-size=\"11\">{x:.1}</text>"
        ));
    }
    let right = w - r;
    let xlabel_y = h - 16.0;
    let ylabel_y = ycenter;
    s.push_str(&format!(
        "<line class=\"axis\" x1=\"{l}\" x2=\"{l}\" y1=\"{t}\" y2=\"{bottom}\"/><line class=\"axis\" x1=\"{l}\" x2=\"{right}\" y1=\"{bottom}\" y2=\"{bottom}\"/><text x=\"{center}\" y=\"{xlabel_y}\" text-anchor=\"middle\" font-size=\"13\">{xlabel}</text><text transform=\"translate(19,{ylabel_y}) rotate(-90)\" text-anchor=\"middle\" font-size=\"13\">{ylabel}</text>"
    ));
    let colors = ["#1769aa", "#d04a35", "#21865b", "#8b55a1"];
    for (j, (name, data)) in series.iter().enumerate() {
        if data.is_empty() {
            continue;
        }
        let color = colors[j % colors.len()];
        let points = data
            .iter()
            .map(|(x, y)| format!("{:.1},{:.1}", sx(*x), sy(y.max(0.5 / 400_000.0))))
            .collect::<Vec<_>>()
            .join(" ");
        s.push_str(&format!(
            "<polyline fill=\"none\" stroke=\"{color}\" stroke-width=\"2.2\" points=\"{points}\"/>"
        ));
        for (x, y) in data {
            let yy = sy(y.max(0.5 / 400_000.0));
            let xx = sx(*x);
            s.push_str(&format!(
                "<circle cx=\"{xx:.1}\" cy=\"{yy:.1}\" r=\"3.5\" fill=\"{color}\"/>"
            ));
        }
        let lx = l + 10.0 + j as f64 * 170.0;
        let lx2 = lx + 20.0;
        let textx = lx + 25.0;
        let ly = t - 20.0;
        let texty = t - 16.0;
        s.push_str(&format!(
            "<line x1=\"{lx}\" x2=\"{lx2}\" y1=\"{ly}\" y2=\"{ly}\" stroke=\"{color}\" stroke-width=\"2.4\"/><text x=\"{textx}\" y=\"{texty}\" font-size=\"11\">{name}</text>"
        ));
    }
    s.push_str("</svg>");
    write_text(path, &s)
}
