# MCE5922 Project 2 — Convolutional codes, BCJR on RSC, and parallel turbo decoding

Luo Xi / 罗曦 | Student ID **226010036** | Course **MCE5922**

Complete implementation of Parts A–C, experiments E1–E4 and E5 option 3 (Log-MAP
versus max-log), hand-worked verification checks, fixed-seed result tables/SVG
figures, and PDF report builder on top of the official course template and
pinned `sim_radio` crate (`SimulatedRadio::awgn_loopback`).

## Template and dependency

Based on the official [course template](https://github.com/digital-comm-cuhksz/project-template).
`Cargo.toml` and `Cargo.lock` keep `sim_radio` pinned (never vendored or edited):

```toml
sim_radio = { git = "https://github.com/digital-comm-cuhksz/sim-radio.git", rev = "1e037e64ea21835b6b1030dee749327b12564271" }
```

## Build, test, and reproduce everything

From the repository root on branch `project2`:

```sh
cargo fmt --all -- --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo run --locked --release -- project2 --out results
```

`cargo run --locked --release -- project2 --out results` regenerates every CSV
table, SVG figure, verification summary, coding-gain file, and run metadata in
`results/`. (`experiment` is also accepted as a CLI alias for `project2`.)

To render the five-section PDF report from `results/` (requires Python + `reportlab`):

```sh
python scripts/build_report.py
```

On Windows PowerShell with Ubuntu-24.04 WSL, `.\reproduce.ps1` runs tests,
regenerates `results/`, and rebuilds `output/pdf/MCE5922_Project2_226010036_Luo_Xi_report.pdf`.

## Channel model and Encoder 2 termination

- **Real AWGN (E2, E3, E4a, E4b, E5)**: every real-AWGN experiment opens
  `SimulatedRadio::awgn_loopback(RateConfig::symbol_spaced(1_000_000.0), N0, seed)`
  and transmits real BPSK frames (`ComplexSample::real(±sqrt(R))`) via equal-length
  `write` and `read` calls (`src/project2.rs`).
- With `Eb = 1`, `gamma = 10^(Eb/N0_dB / 10)`, `N0 = 1 / gamma`, coded-bit energy
  `Ec = R * Eb`, and sample noise variance `N0 / 2`, the exact channel LLR is
  `L_ch = 4 * sqrt(R) * gamma * y` (`L > 0` favors bit `0`). Uncoded BPSK uses
  amplitude `1` and theory `Q(sqrt(2 * gamma))`.
- **BSC (E1)**: Bernoulli bit flips on coded bits with `C_BSC = 1 - H2(p) > 1/2`.
- **Capacity**: every Monte Carlo operating point satisfies `C > R`
  (`C_AWGN = 0.5 * log2(1 + 2 * R * gamma)`).
- **Encoder 2 termination**: both constituent RSC `(1, 5/7)_8` encoders are
  terminated to state `00` using two state-dependent tail bits `u_t = s1 ^ s2`
  and transmit their own two systematic + two parity tail symbols (`3k + 8`
  channel symbols per turbo block, with common systematic data sent only once).
  Both BCJR decoders set `beta_T(00) = 0` and `beta_T(s != 00) = -infinity`.

## Fixed experiment parameters and seeds

The index `i` starts at `0` and follows the operating-point order below. All
blocks use `k = 400` information bits before tails (tails are excluded from the
BER denominator), with fixed block counts (no error-triggered stopping).

| Experiment | Points | Information bits / blocks | Seeds |
|---|---|---:|---|
| E1 BSC hard VA | `p = 0.02, 0.04, 0.06, 0.08, 0.10` | `200,000` / `500` | bits `59221001+i`; flips `59221101+i` |
| E2 AWGN `(5,7)_8` | `Eb/N0 = 1, 2, 3, 4, 5 dB` | `1,200,000` / `3,000` | bits `59222001`; coded `sim_radio` `59222101+i`; uncoded `sim_radio` `59222201+i` |
| E3 RSC BCJR & `(5,7)_8` soft VA | `Eb/N0 = 1, 2, 3, 4, 5 dB` | `600,000` / `1,500` | bits `59223001`; RSC `sim_radio` `59223101+i`; VA `sim_radio` `59223201+i` |
| E3c prior example | synthetic LLRs | `4` info bits (`1011`) | `La = [1.4, -1.1, 0.8, 1.7]`; `|L_ch| = 2.6` |
| E4a turbo iterations | `Eb/N0 = 1 dB`; iterations `1, 2, 4, 8` | `120,000` / `300` | bits `59224101`; `sim_radio` `59224201`; `pi` `59224015` |
| E4b turbo curve | `Eb/N0 = 0.5, 0.7, 0.9, 1.1, 1.3, 1.5 dB`; 8 iters | `640,000` / `1,600` | bits `59224301+i`; `sim_radio` `59224401+i`; `pi` `59224015` |
| E5 Log-MAP / max-log | `Eb/N0 = 1.5, 3.0 dB` | `200,000` / `500` | bits `59225001`; `sim_radio` `59225101+i` |

The interleaver `pi` is a fixed Fisher–Yates permutation of `0..399` generated
with seed `59224015` and saved to `results/interleaver_pi.csv` (`pi[j]` is the
original information index read by Encoder 2 at trellis step `j`).

## Generated result files

- `results/e1_bsc.csv`, `e1_bsc.svg`
- `results/e2_awgn.csv`, `e2_awgn.svg`
- `results/e3_rsc.csv`, `e3_bcjr.svg`, `e3c_prior.csv`
- `results/e4a_iterations.csv`, `e4a_iterations.svg`
- `results/e4b_turbo.csv`, `e4b_turbo.svg`
- `results/e5_logmap.csv`, `e5_logmap.svg`
- `results/verification_examples.csv`, `mini_metrics.txt`
- `results/run_metadata.csv`, `results/interleaver_pi.csv`, `results/coding_gain.txt`

## AI assistance disclosure

Codex and Antigravity (Gemini) assisted with implementing the encoders/decoders
and `sim_radio` loopback harness, verifying hand-worked examples, running
fixed-seed simulations, and formatting the report.
