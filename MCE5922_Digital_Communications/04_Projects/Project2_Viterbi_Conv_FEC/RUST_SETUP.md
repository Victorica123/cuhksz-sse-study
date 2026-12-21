# Rust setup — course project

**ECE4002 / MCE5922.** Graded stack: **Rust** via [rustup](https://rustup.rs/).
This repo pins **`stable`** in [`rust-toolchain.toml`](rust-toolchain.toml)
(install `rustfmt`, `clippy`, and `rust-analyzer` via that file). MATLAB /
GNU Radio / SDR hardware are **not** required.

## Install

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
# restart shell, then:
cd path/to/your-repo   # picks up rust-toolchain.toml
rustc --version && cargo --version
rustup component add rust-analyzer   # if the editor asks
```

## Get your repo

1. Join org [digital-comm-cuhksz](https://github.com/digital-comm-cuhksz), team **students-2026** (Blackboard survey).
2. Create a **private** repo from [`project-template`](https://github.com/digital-comm-cuhksz/project-template): `ece4002-2026-<sid>` or `mce5922-2026-<sid>`.
3. Clone and run:

```bash
gh auth login   # Cargo needs this for private sim-radio
cd path/to/your-repo
cargo test
cargo run -- ber --ebn0 0:2:10 --bits 100000 --seed 42
```

- **`sim_radio`** — private instructor crate, **pinned by git `rev`** in `Cargo.toml` (do not vendor or edit).
- **`src/`** — your PHY (`ece4002_phy`).

Expect tests to pass and a BER table vs \(Q(\sqrt{2E_b/N_0})\).

Optional skim: [The Rust Book](https://doc.rust-lang.org/book/) Ch. 1–6, [Cargo Book](https://doc.rust-lang.org/cargo/).

## GitHub Actions (CI)

Your private repo’s CI needs a secret **`SIM_RADIO_READ_TOKEN`**: a GitHub PAT
that can read `digital-comm-cuhksz/sim-radio`. Instructors may set this as an
**organization** Actions secret so every student repo inherits it; otherwise
add it under *Settings → Secrets and variables → Actions*.

Locally, `gh auth login` is enough — no token file in the repo.

## Workflow

1. Extend modules as milestones unlock (`modulate`, `fec`, …).
2. Every BER claim: fixed **seed** + one-line `cargo run` command.
3. Document `SampleSource` / `SampleSink` as the future SDR boundary — **do not** implement UHD/Soapy this term.

Milestones: LMS project brief.

## Common issues

| Symptom | Fix |
|---------|-----|
| `cargo` not found | Restart shell; put `~/.cargo/bin` on `PATH` |
| Cannot fetch `sim_radio` | Join **students-2026**; `gh auth login`; confirm you can open the private repo in the browser |
| Slow first build | Normal once |
| BER far from theory | Check \(E_b/N_0\) → \(N_0\) and bit↔symbol map |
| Windows linker errors | MSVC “Desktop C++” workload, or GNU toolchain via rustup |
| CI fails on missing secret | Add **`SIM_RADIO_READ_TOKEN`** (see above) |

Python plotting is optional only; the graded project is the Rust crate.
