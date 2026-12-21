//! Convolutional-code and turbo-code kernels for MCE5922 Project 2.
//! State is (s1,s2), encoded as 2*s1+s2. LLR > 0 favors bit zero.

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Branch {
    pub next: usize,
    pub input: u8,
    pub parity: u8,
}

#[derive(Clone, Debug)]
pub struct RscBlock {
    pub systematic: Vec<u8>,
    pub parity: Vec<u8>,
    pub tail_inputs: [u8; 2],
    pub states: Vec<usize>,
}

#[derive(Clone, Debug)]
pub struct SisoOutput {
    pub app: Vec<f64>,
    pub extrinsic: Vec<f64>,
}

pub fn conv57_step(state: usize, input: u8) -> Branch {
    let s1 = ((state >> 1) & 1) as u8;
    let s2 = (state & 1) as u8;
    let p0 = input ^ s2; // octal 5 = 101
    let p1 = input ^ s1 ^ s2; // octal 7 = 111
    Branch {
        next: ((input as usize) << 1) | s1 as usize,
        input,
        parity: (p0 << 1) | p1,
    }
}

pub fn rsc_step(state: usize, input: u8) -> Branch {
    let s1 = ((state >> 1) & 1) as u8;
    let s2 = (state & 1) as u8;
    let recursive = input ^ s1 ^ s2;
    let parity = recursive ^ s2;
    Branch {
        next: ((recursive as usize) << 1) | s1 as usize,
        input,
        parity,
    }
}

pub fn feedforward_encode(info: &[u8]) -> Vec<(u8, u8)> {
    let mut state = 0;
    let mut coded = Vec::with_capacity(info.len() + 2);
    for &u in info.iter().chain([0, 0].iter()) {
        let b = conv57_step(state, u & 1);
        coded.push((b.parity >> 1, b.parity & 1));
        state = b.next;
    }
    coded
}

/// Feed two state-dependent bits u=s1 xor s2, then the next-state xor.
/// This drives the recursive register to zero in exactly two transitions.
pub fn rsc_encode(info: &[u8]) -> RscBlock {
    let mut state = 0;
    let mut systematic = Vec::with_capacity(info.len() + 2);
    let mut parity = Vec::with_capacity(info.len() + 2);
    let mut states = Vec::with_capacity(info.len() + 3);
    states.push(state);
    for &u in info {
        let b = rsc_step(state, u & 1);
        systematic.push(u & 1);
        parity.push(b.parity);
        state = b.next;
        states.push(state);
    }
    let mut tail_inputs = [0, 0];
    for slot in &mut tail_inputs {
        let s1 = ((state >> 1) & 1) as u8;
        let s2 = (state & 1) as u8;
        let u = s1 ^ s2;
        *slot = u;
        let b = rsc_step(state, u);
        systematic.push(u);
        parity.push(b.parity);
        state = b.next;
        states.push(state);
    }
    debug_assert_eq!(state, 0);
    RscBlock {
        systematic,
        parity,
        tail_inputs,
        states,
    }
}

pub fn viterbi_hard(received: &[(u8, u8)], info_len: usize) -> (Vec<u8>, u32) {
    let t_len = received.len();
    let mut metric = [u32::MAX / 4; 4];
    metric[0] = 0;
    let mut prev_state = vec![[0usize; 4]; t_len];
    let mut prev_input = vec![[0u8; 4]; t_len];
    for (t, &(r0, r1)) in received.iter().enumerate() {
        let mut next_metric = [u32::MAX / 4; 4];
        for (s, &m) in metric.iter().enumerate() {
            if m >= u32::MAX / 8 {
                continue;
            }
            for u in 0..=1 {
                let b = conv57_step(s, u);
                let d = ((r0 & 1) != (b.parity >> 1)) as u32 + ((r1 & 1) != (b.parity & 1)) as u32;
                let cand = m + d;
                if cand < next_metric[b.next] {
                    next_metric[b.next] = cand;
                    prev_state[t][b.next] = s;
                    prev_input[t][b.next] = u;
                }
            }
        }
        metric = next_metric;
    }
    (
        traceback_inputs(&prev_state, &prev_input, 0, info_len),
        metric[0],
    )
}

pub fn viterbi_soft(received: &[(f64, f64)], info_len: usize) -> (Vec<u8>, f64) {
    viterbi_soft_scaled(received, info_len, 1.0)
}

pub fn viterbi_soft_scaled(
    received: &[(f64, f64)],
    info_len: usize,
    amplitude: f64,
) -> (Vec<u8>, f64) {
    let t_len = received.len();
    let mut metric = [f64::INFINITY; 4];
    metric[0] = 0.0;
    let mut prev_state = vec![[0usize; 4]; t_len];
    let mut prev_input = vec![[0u8; 4]; t_len];
    for (t, &(y0, y1)) in received.iter().enumerate() {
        let mut next_metric = [f64::INFINITY; 4];
        for (s, &m) in metric.iter().enumerate() {
            if !m.is_finite() {
                continue;
            }
            for u in 0..=1 {
                let b = conv57_step(s, u);
                let x0 = if (b.parity >> 1) == 0 {
                    amplitude
                } else {
                    -amplitude
                };
                let x1 = if (b.parity & 1) == 0 {
                    amplitude
                } else {
                    -amplitude
                };
                let d = (y0 - x0).powi(2) + (y1 - x1).powi(2);
                let cand = m + d;
                if cand < next_metric[b.next] {
                    next_metric[b.next] = cand;
                    prev_state[t][b.next] = s;
                    prev_input[t][b.next] = u;
                }
            }
        }
        metric = next_metric;
    }
    (
        traceback_inputs(&prev_state, &prev_input, 0, info_len),
        metric[0],
    )
}

fn traceback_inputs(
    prev_state: &[[usize; 4]],
    prev_input: &[[u8; 4]],
    final_state: usize,
    info_len: usize,
) -> Vec<u8> {
    let mut state = final_state;
    let mut all = vec![0u8; prev_state.len()];
    for t in (0..prev_state.len()).rev() {
        all[t] = prev_input[t][state];
        state = prev_state[t][state];
    }
    all.truncate(info_len);
    all
}

#[inline]
fn log_add(a: f64, b: f64) -> f64 {
    if a == f64::NEG_INFINITY {
        return b;
    }
    if b == f64::NEG_INFINITY {
        return a;
    }
    let hi = a.max(b);
    hi + ((a.min(b) - hi).exp()).ln_1p()
}

fn log_sum(values: &[f64], max_log: bool) -> f64 {
    if max_log {
        values.iter().copied().fold(f64::NEG_INFINITY, f64::max)
    } else {
        values.iter().copied().fold(f64::NEG_INFINITY, log_add)
    }
}

/// Log-MAP (max_log=false) or max-log (max_log=true) SISO BCJR.
/// sys/parity/prior contain one LLR per trellis step, including two tails.
/// Terminal probability is beta_T(00)=1 (log 0), beta_T(s!=00)=0.
pub fn rsc_bcjr(
    sys_llr: &[f64],
    parity_llr: &[f64],
    prior_llr: &[f64],
    info_len: usize,
    max_log: bool,
) -> SisoOutput {
    assert_eq!(sys_llr.len(), parity_llr.len());
    assert_eq!(sys_llr.len(), prior_llr.len());
    let n = sys_llr.len();
    let mut alpha = vec![[f64::NEG_INFINITY; 4]; n + 1];
    let mut beta = vec![[f64::NEG_INFINITY; 4]; n + 1];
    alpha[0][0] = 0.0;
    beta[n][0] = 0.0;
    for t in 0..n {
        for s in 0..4 {
            if alpha[t][s] == f64::NEG_INFINITY {
                continue;
            }
            for u in 0..=1 {
                let b = rsc_step(s, u);
                let branch =
                    branch_log_weight(u, b.parity, sys_llr[t], parity_llr[t], prior_llr[t]);
                let v = alpha[t][s] + branch;
                alpha[t + 1][b.next] = if max_log {
                    alpha[t + 1][b.next].max(v)
                } else {
                    log_add(alpha[t + 1][b.next], v)
                };
            }
        }
        normalize(&mut alpha[t + 1]);
    }
    for t in (0..n).rev() {
        for s in 0..4 {
            let mut candidates = [f64::NEG_INFINITY; 2];
            for u in 0..=1 {
                let b = rsc_step(s, u);
                let branch =
                    branch_log_weight(u, b.parity, sys_llr[t], parity_llr[t], prior_llr[t]);
                candidates[u as usize] = branch + beta[t + 1][b.next];
            }
            beta[t][s] = log_sum(&candidates, max_log);
        }
        normalize(&mut beta[t]);
    }
    let mut app = vec![0.0; info_len];
    let mut extrinsic = vec![0.0; info_len];
    for t in 0..info_len {
        let mut by_u = [Vec::with_capacity(8), Vec::with_capacity(8)];
        for (s, &a_ts) in alpha[t].iter().enumerate() {
            for u in 0..=1 {
                let b = rsc_step(s, u);
                let branch =
                    branch_log_weight(u, b.parity, sys_llr[t], parity_llr[t], prior_llr[t]);
                by_u[u as usize].push(a_ts + branch + beta[t + 1][b.next]);
            }
        }
        app[t] = log_sum(&by_u[0], max_log) - log_sum(&by_u[1], max_log);
        extrinsic[t] = app[t] - prior_llr[t] - sys_llr[t];
    }
    SisoOutput { app, extrinsic }
}

#[inline]
fn branch_log_weight(u: u8, parity: u8, sys: f64, par: f64, prior: f64) -> f64 {
    let sign_u = 1.0 - 2.0 * u as f64;
    let sign_p = 1.0 - 2.0 * parity as f64;
    0.5 * (sign_u * (sys + prior) + sign_p * par)
}

fn normalize(values: &mut [f64; 4]) {
    let max = values.iter().copied().fold(f64::NEG_INFINITY, f64::max);
    if max.is_finite() {
        for v in values {
            if v.is_finite() {
                *v -= max;
            }
        }
    }
}

pub fn interleave<T: Copy>(values: &[T], pi: &[usize]) -> Vec<T> {
    pi.iter().map(|&i| values[i]).collect()
}

/// `pi[j]` gives the original input index used at encoder-2 trellis time j.
#[allow(clippy::too_many_arguments)]
pub fn turbo_decode(
    sys_original: &[f64],
    sys_tail1: &[f64; 2],
    par1: &[f64],
    par_tail1: &[f64; 2],
    par2: &[f64],
    sys_tail2: &[f64; 2],
    par_tail2: &[f64; 2],
    pi: &[usize],
    iterations: usize,
    max_log: bool,
) -> (Vec<u8>, Vec<Vec<f64>>) {
    let k = pi.len();
    assert_eq!(sys_original.len(), k);
    assert_eq!(par1.len(), k);
    assert_eq!(par2.len(), k);
    let mut prior1 = vec![0.0; k];
    let mut app_history = Vec::with_capacity(iterations);
    let mut final_app = vec![0.0; k];
    for _ in 0..iterations {
        let mut s1 = sys_original.to_vec();
        s1.extend_from_slice(sys_tail1);
        let mut p1 = par1.to_vec();
        p1.extend_from_slice(par_tail1);
        let mut a1 = prior1.clone();
        a1.extend([0.0, 0.0]);
        let d1 = rsc_bcjr(&s1, &p1, &a1, k, max_log);

        let prior2: Vec<f64> = pi.iter().map(|&original| d1.extrinsic[original]).collect();
        let sys2: Vec<f64> = pi.iter().map(|&original| sys_original[original]).collect();
        let mut s2 = sys2;
        s2.extend_from_slice(sys_tail2);
        let mut p2 = par2.to_vec();
        p2.extend_from_slice(par_tail2);
        let mut a2 = prior2;
        a2.extend([0.0, 0.0]);
        let d2 = rsc_bcjr(&s2, &p2, &a2, k, max_log);
        final_app.fill(0.0);
        for (j, &original) in pi.iter().enumerate() {
            final_app[original] = d2.app[j];
        }
        app_history.push(final_app.clone());
        for (j, &original) in pi.iter().enumerate() {
            prior1[original] = d2.extrinsic[j];
        }
    }
    let decisions = final_app.iter().map(|&l| (l < 0.0) as u8).collect();
    (decisions, app_history)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn feedforward_57_hand_example_and_hard_soft_decode() {
        let code = feedforward_encode(&[1, 0]);
        assert_eq!(code, vec![(1, 1), (0, 1), (1, 1), (0, 0)]);
        let mut hard = code;
        hard[1] = (1, 1); // one parity-bit error
        assert_eq!(viterbi_hard(&hard, 2).0, vec![1, 0]);
        let soft: Vec<_> = hard
            .iter()
            .map(|&(a, b)| {
                (
                    if a == 0 { 1.0 } else { -1.0 },
                    if b == 0 { 1.0 } else { -1.0 },
                )
            })
            .collect();
        assert_eq!(viterbi_soft(&soft, 2).0, vec![1, 0]);
    }

    #[test]
    fn rsc_state_dependent_tails_are_two_bits_and_end_zero() {
        let b = rsc_encode(&[1]);
        assert_eq!(b.tail_inputs, [1, 1]);
        assert_eq!(b.systematic, vec![1, 1, 1]);
        assert_eq!(b.parity, vec![1, 0, 1]);
        assert_eq!(*b.states.last().unwrap(), 0);
    }

    #[test]
    fn bcjr_tiny_hand_example_matches_manual_llr_calculation() {
        let d = rsc_bcjr(&[-2.0, -2.0, -2.0], &[-2.0, 2.0, -2.0], &[0.0; 3], 1, false);
        assert!((d.app[0] + 10.0).abs() < 1e-10, "{:?}", d.app);
        assert!((d.extrinsic[0] + 8.0).abs() < 1e-10, "{:?}", d.extrinsic);
    }

    #[test]
    fn turbo_uses_interleaver_and_app_sign_for_decisions() {
        let info = [1, 0];
        let pi = [1, 0];
        let e1 = rsc_encode(&info);
        let u2 = interleave(&info, &pi);
        let e2 = rsc_encode(&u2);
        assert_eq!(u2, vec![0, 1]);
        assert_eq!(e1.tail_inputs, [0, 1]);
        assert_eq!(e2.tail_inputs, [1, 1]);
        let to_llr = |bits: &[u8]| {
            bits.iter()
                .map(|&b| if b == 0 { 12.0 } else { -12.0 })
                .collect::<Vec<_>>()
        };
        let sys = to_llr(&info);
        let st1 = [
            if e1.systematic[2] == 0 { 12.0 } else { -12.0 },
            if e1.systematic[3] == 0 { 12.0 } else { -12.0 },
        ];
        let st2 = [
            if e2.systematic[2] == 0 { 12.0 } else { -12.0 },
            if e2.systematic[3] == 0 { 12.0 } else { -12.0 },
        ];
        let pt1 = [
            if e1.parity[2] == 0 { 12.0 } else { -12.0 },
            if e1.parity[3] == 0 { 12.0 } else { -12.0 },
        ];
        let pt2 = [
            if e2.parity[2] == 0 { 12.0 } else { -12.0 },
            if e2.parity[3] == 0 { 12.0 } else { -12.0 },
        ];
        let (decoded, _) = turbo_decode(
            &sys,
            &st1,
            &to_llr(&e1.parity[..2]),
            &pt1,
            &to_llr(&e2.parity[..2]),
            &st2,
            &pt2,
            &pi,
            1,
            false,
        );
        assert_eq!(decoded, info);
    }
}
