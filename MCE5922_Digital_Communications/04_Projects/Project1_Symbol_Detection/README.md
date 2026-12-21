# MCE5922 Project 1 — Symbol-level modulation and detection

Luo Xi / 罗曦, student ID **226010036**, course **MCE5922**.

Modulator, ML detector, shifted-boundary detector, and reproducible verification
suite for binary antipodal signaling (BPSK), QPSK, 16-QAM, and 64-QAM using the
pinned course simulator `sim_radio` (`SimulatedRadio::awgn_loopback`).

## Template and dependency

Based on the official [course template](https://github.com/digital-comm-cuhksz/project-template).
`Cargo.toml` and `Cargo.lock` keep `sim_radio` pinned (never vendored or edited):

```toml
sim_radio = { git = "https://github.com/digital-comm-cuhksz/sim-radio.git", rev = "1e037e64ea21835b6b1030dee749327b12564271" }
```

## Build, test, and reproduce every table

From the repository root on branch `project1`:

```sh
cargo fmt --all -- --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo run --locked --release -- project1 --out results
```

Running `cargo run --locked --release -- project1 --out results` regenerates every
table in the report deterministically in one pass:

- `results/noise_off.csv` and `results/noise_off_samples.csv` (all 86 labeled points through `SimulatedRadio::awgn_loopback` with `N0 = 0`);
- `results/{bpsk,qpsk,16qam,64qam}_{ml,shifted}.csv` (all 8 required SER tables);
- `results/run_metadata.csv` (expanded seeds, `N0`, symbol counts, and ML z-scores);
- `results/run_complete.txt`.

To render the final five-section PDF report from `results/` (requires Python + `reportlab`):

```sh
python scripts/build_report.py
```

Output PDF: `output/pdf/MCE5922_Project1_226010036_Luo_Xi_report.pdf`.

## Fixed experiment design (Eb/N0 values and seeds)

Every noisy row predicts and measures **SER** (`symbol errors / symbols sent`).
All four constellations have average symbol energy `Es = 1`.

| Constellation | k | Eb/N0 values (dB), in order | Symbols per row (`N`) |
|---|---:|---|---:|
| BPSK (`bpsk`) | 1 | `0, 2, 4, 6` | `41,872` |
| QPSK (`qpsk`) | 2 | `0, 2, 4, 6` | `20,964` |
| 16-QAM (`16qam`) | 4 | `6, 8, 10, 12` | `180,336` |
| 64-QAM (`64qam`) | 6 | `10, 12, 14, 16` | `76,800` |

- Noise density: `N0 = 1 / (k * 10^(EbN0_dB / 10))`; each complex noise coordinate has variance `N0 / 2`.
- Channel: `SimulatedRadio::awgn_loopback(RateConfig::symbol_spaced(1_000_000.0), n0, noise_seed)` via `write` / `read` on equal-length complex sample blocks (`src/sim_adapter.rs`).
- Seeds for constellation index `c = 0, 1, 2, 3` (in table order) and row index `r = 0, 1, 2, 3`:
  - Bit seed: `20261019 + 100*c + r`
  - Noise seed: `59220001 + 100*c + r`
  - Noise-off seed: `59220001 + c` (exhaustive binary labels in ascending order)
- Table 1 uses the ML midpoint slicer (`DecisionRule::Ml`).
- Table 2 uses the **same received block** and shifts only the central I threshold from `0` to `0.6*a` (`DecisionRule::ShiftCentralI(0.6)`), keeping Table 1's ML predicted SER column unchanged so separation from the ML prediction is exposed directly.

## Verified summary (highest SNR per constellation)

- **BPSK (`6.0 dB`, `N = 41,872`)**: ML `107` errors (`2.555407e-3`) vs predicted `2.388291e-3`; shifted `2,784` errors (`6.648835e-2`).
- **QPSK (`6.0 dB`, `N = 20,964`)**: ML `85` errors (`4.054570e-3`) vs predicted `4.770878e-3`; shifted `1,382` errors (`6.592253e-2`).
- **16-QAM (`12.0 dB`, `N = 180,336`)**: ML `113` errors (`6.266081e-4`) vs predicted `5.545579e-4`; shifted `3,596` errors (`1.994056e-2`).
- **64-QAM (`16.0 dB`, `N = 76,800`)**: ML `97` errors (`1.263021e-3`) vs predicted `1.302619e-3`; shifted `971` errors (`1.264323e-2`).

All 16/16 ML rows fall within 2.5 binomial standard deviations of exact theoretical SER, all 4 noise-off checks pass with `0` bit errors and `Es = 1.0`, and running the CLI twice produces byte-for-byte identical CSVs.

## AI assistance disclosure

Codex and Antigravity (Gemini) assisted with implementing the mapper, detector, `sim_radio` adapter, tests, CLI, and report formatting.
