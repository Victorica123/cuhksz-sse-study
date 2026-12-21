//! CLI for Monte Carlo BER experiments (M0: uncoded BPSK).

use clap::{Parser, Subcommand};
use ece4002_phy::experiments::{collect, write_tables};
use ece4002_phy::sim_adapter::SimRadioAdapter;
use ece4002_phy::{ber_monte_carlo_bpsk, theoretical_bpsk_ber};
use std::path::PathBuf;

#[derive(Parser, Debug)]
#[command(name = "ece4002_phy")]
#[command(about = "ECE4002 / MCE5922 staged PHY scaffold (AWGN simulation)")]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

#[derive(Subcommand, Debug)]
enum Commands {
    /// Estimate uncoded BPSK BER vs Eb/N0 (dB).
    Ber {
        /// Eb/N0 range as start:step:stop in dB (inclusive), e.g. 0:2:10
        #[arg(long, default_value = "0:2:10")]
        ebn0: String,
        /// Bits per SNR point
        #[arg(long, default_value_t = 100_000)]
        bits: usize,
        /// RNG seed
        #[arg(long, default_value_t = 42)]
        seed: u64,
    },
    /// Run Project 1 noise-off checks and paired ML / shifted-boundary SER tables via sim_radio.
    Project1 {
        /// Output directory for CSV tables and run metadata
        #[arg(long, default_value = "results")]
        out: PathBuf,
    },
}

fn parse_ebn0_range(spec: &str) -> Result<Vec<f64>, String> {
    let parts: Vec<_> = spec.split(':').collect();
    if parts.len() != 3 {
        return Err(format!(
            "expected start:step:stop, got '{spec}' (example: 0:2:10)"
        ));
    }
    let start: f64 = parts[0].parse().map_err(|e| format!("start: {e}"))?;
    let step: f64 = parts[1].parse().map_err(|e| format!("step: {e}"))?;
    let stop: f64 = parts[2].parse().map_err(|e| format!("stop: {e}"))?;
    if step <= 0.0 {
        return Err("step must be positive".into());
    }
    let mut vals = Vec::new();
    let mut x = start;
    // Inclusive stop with float-safe tolerance.
    while x <= stop + 1e-9 {
        vals.push(x);
        x += step;
    }
    Ok(vals)
}

fn main() {
    let cli = Cli::parse();
    match cli.command {
        Commands::Ber { ebn0, bits, seed } => {
            let points = parse_ebn0_range(&ebn0).unwrap_or_else(|e| {
                eprintln!("error: {e}");
                std::process::exit(2);
            });
            println!("# ece4002_phy ber (uncoded BPSK)");
            println!("# bits={bits} seed={seed}");
            println!("ebn0_db\tsim_ber\ttheory_ber");
            for db in points {
                let sim = ber_monte_carlo_bpsk(bits, db, seed);
                let theory = theoretical_bpsk_ber(db);
                println!("{db:.2}\t{sim:.6e}\t{theory:.6e}");
            }
        }
        Commands::Project1 { out } => {
            let mut radio = SimRadioAdapter;
            let evidence = collect(&mut radio).unwrap_or_else(|e| {
                eprintln!("project1 collection failed: {e}");
                std::process::exit(1);
            });
            write_tables(&evidence, &out).unwrap_or_else(|e| {
                eprintln!("project1 table export failed: {e}");
                std::process::exit(1);
            });
            println!(
                "Wrote Project 1 noise-off checks and 8 SER tables to {}",
                out.display()
            );
            for row in &evidence.measurements {
                let rule = if row.shifted { "shifted" } else { "ml" };
                println!(
                    "{}\t{}\t{:.1} dB\tN={}\terr={}\tSER={:.6e}\tpred={:.6e}",
                    row.constellation.name(),
                    rule,
                    row.ebn0_db,
                    row.symbols,
                    row.errors,
                    row.measured_ser,
                    row.predicted_ser
                );
            }
        }
    }
}
