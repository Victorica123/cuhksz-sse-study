//! Project 1's paired experiment protocol. No AWGN is implemented here.
//! The only missing integration is an adapter to the private course radio API.

use crate::bits::random_bits;
use crate::constellation::{exhaustive_bits, mean_energy, Constellation, Iq};
use crate::detect::{detect, DecisionRule};
use crate::modulate::modulate;
use crate::project1_plan::{self, BOUNDARY_SHIFT, SAMPLE_RATE};
use crate::theory::{predicted_ser, shifted_ser};
use std::{fs, path::Path};

/// The production implementation MUST open SimulatedRadio::awgn_loopback,
/// write tx as a single block and read a block of the same length.
/// No stand-in channel is supplied, so missing radio access cannot silently
/// produce report measurements from a different noise implementation.
pub trait CourseRadio {
    fn transmit(
        &mut self,
        sample_rate: f64,
        n0: f64,
        seed: u64,
        tx: &[Iq],
    ) -> Result<Vec<Iq>, String>;
}

#[derive(Clone, Debug)]
pub struct Measurement {
    pub constellation: Constellation,
    pub shifted: bool,
    pub ebn0_db: f64,
    pub symbols: usize,
    pub errors: usize,
    pub measured_ser: f64,
    pub predicted_ser: f64,
    pub shifted_prediction: f64,
    pub n0: f64,
    pub bit_seed: u64,
    pub noise_seed: u64,
}

impl Measurement {
    pub fn z_from_ml(&self) -> f64 {
        let p = self.predicted_ser;
        (self.errors as f64 - self.symbols as f64 * p)
            / (self.symbols as f64 * p * (1.0 - p)).sqrt()
    }
}

#[derive(Clone, Debug)]
pub struct NoiseOffCheck {
    pub constellation: Constellation,
    pub bit_string: String,
    pub transmitted: Vec<Iq>,
    pub received: Vec<Iq>,
    pub measured_es: f64,
    pub bit_errors: usize,
}

#[derive(Clone, Debug)]
pub struct Evidence {
    pub noise_off: Vec<NoiseOffCheck>,
    pub measurements: Vec<Measurement>,
}

pub fn count_symbol_errors(tx: &[u8], rx: &[u8], k: usize) -> Result<usize, String> {
    if k == 0 || tx.len() != rx.len() || !tx.len().is_multiple_of(k) {
        return Err("symbol error comparison needs equal complete bit blocks".into());
    }
    Ok(tx
        .chunks_exact(k)
        .zip(rx.chunks_exact(k))
        .filter(|(a, b)| a != b)
        .count())
}

/// Run all radio calls before writing any results. Table 1 and Table 2 use the
/// same transmitted and received blocks, so ONLY the decision boundary changes.
pub fn collect<R: CourseRadio>(radio: &mut R) -> Result<Evidence, String> {
    let mut evidence = Evidence {
        noise_off: Vec::new(),
        measurements: Vec::new(),
    };
    for (ci, c) in Constellation::ALL.into_iter().enumerate() {
        let known = exhaustive_bits(c);
        let tx = modulate(c, &known)?;
        let rx = radio.transmit(SAMPLE_RATE, 0.0, project1_plan::NOISE_SEED + ci as u64, &tx)?;
        if tx.len() != rx.len() {
            return Err(format!(
                "{} noise-off radio returned the wrong block length",
                c.name()
            ));
        }
        let decoded = detect(c, &rx, DecisionRule::Ml)?;
        let bit_errors = known.iter().zip(&decoded).filter(|(a, b)| a != b).count();
        let measured_es = mean_energy(&tx)?;
        if bit_errors != 0
            || (measured_es - c.symbol_energy()).abs() > 1e-12
            || tx
                .iter()
                .zip(&rx)
                .any(|(s, r)| (s.0 - r.0).abs() > 1e-12 || (s.1 - r.1).abs() > 1e-12)
        {
            return Err(format!(
                "{} failed the actual-radio noise-off check",
                c.name()
            ));
        }
        evidence.noise_off.push(NoiseOffCheck {
            constellation: c,
            bit_string: known.iter().map(|&b| char::from(b'0' + b)).collect(),
            transmitted: tx,
            received: rx,
            measured_es,
            bit_errors,
        });

        let snrs = project1_plan::snr_values(c);
        let n = project1_plan::symbol_count(c, predicted_ser(c, *snrs.last().unwrap())?)?;
        for (row, &db) in snrs.iter().enumerate() {
            let (bit_seed, noise_seed) = project1_plan::seeds(ci, row);
            let bits = random_bits(n * c.bits_per_symbol(), bit_seed);
            let tx = modulate(c, &bits)?;
            let n0 = c.noise_density(db)?;
            let rx = radio.transmit(SAMPLE_RATE, n0, noise_seed, &tx)?;
            if rx.len() != n {
                return Err(format!(
                    "{} at {db} dB returned {} samples, expected {n}",
                    c.name(),
                    rx.len()
                ));
            }
            let prediction = predicted_ser(c, db)?;
            let shifted_prediction = shifted_ser(c, db, BOUNDARY_SHIFT)?;
            for (shifted, rule) in [
                (false, DecisionRule::Ml),
                (true, DecisionRule::ShiftCentralI(BOUNDARY_SHIFT)),
            ] {
                let decoded = detect(c, &rx, rule)?;
                let errors = count_symbol_errors(&bits, &decoded, c.bits_per_symbol())?;
                evidence.measurements.push(Measurement {
                    constellation: c,
                    shifted,
                    ebn0_db: db,
                    symbols: n,
                    errors,
                    measured_ser: errors as f64 / n as f64,
                    predicted_ser: prediction,
                    shifted_prediction,
                    n0,
                    bit_seed,
                    noise_seed,
                });
            }
        }
    }
    Ok(evidence)
}

/// Write every report table plus the noise-off sample trace and complete seeds.
pub fn write_tables(evidence: &Evidence, out: &Path) -> Result<(), String> {
    if evidence.noise_off.len() != 4 || evidence.measurements.len() != 32 {
        return Err("incomplete evidence: no report tables were written".into());
    }
    fs::create_dir_all(out).map_err(|e| e.to_string())?;
    let mut noise_off =
        String::from("constellation,symbols,bits,measured_es,claimed_es,bit_errors\n");
    let mut trace = String::from("constellation,label,tx_i,tx_q,rx_i,rx_q\n");
    for check in &evidence.noise_off {
        let c = check.constellation;
        noise_off.push_str(&format!(
            "{},{},{},{:.15},1,{}\n",
            c.name(),
            check.transmitted.len(),
            check.bit_string.len(),
            check.measured_es,
            check.bit_errors
        ));
        for (label, (&(i, q), &(ri, rq))) in
            check.transmitted.iter().zip(&check.received).enumerate()
        {
            let k = c.bits_per_symbol();
            let label = format!("{label:0k$b}");
            trace.push_str(&format!(
                "{},{label},{i:.15},{q:.15},{ri:.15},{rq:.15}\n",
                c.name()
            ));
        }
    }
    fs::write(out.join("noise_off.csv"), noise_off).map_err(|e| e.to_string())?;
    fs::write(out.join("noise_off_samples.csv"), trace).map_err(|e| e.to_string())?;
    let mut metadata = String::from(
        "constellation,ebn0_db,n0,symbols,bit_seed,noise_seed,ml_z,shifted_rule_prediction\n",
    );
    for c in Constellation::ALL {
        for shifted in [false, true] {
            let mut csv = String::from("ebn0_db,symbols,errors,measured_ser,predicted_ser\n");
            for row in evidence
                .measurements
                .iter()
                .filter(|r| r.constellation == c && r.shifted == shifted)
            {
                csv.push_str(&format!(
                    "{:.1},{},{},{:.12e},{:.12e}\n",
                    row.ebn0_db, row.symbols, row.errors, row.measured_ser, row.predicted_ser
                ));
                if !shifted {
                    metadata.push_str(&format!(
                        "{},{:.1},{:.15e},{},{},{},{:.6},{:.12e}\n",
                        c.name(),
                        row.ebn0_db,
                        row.n0,
                        row.symbols,
                        row.bit_seed,
                        row.noise_seed,
                        row.z_from_ml(),
                        row.shifted_prediction
                    ));
                }
            }
            let suffix = if shifted { "shifted" } else { "ml" };
            fs::write(out.join(format!("{}_{suffix}.csv", c.name())), csv)
                .map_err(|e| e.to_string())?;
        }
    }
    fs::write(out.join("run_metadata.csv"), metadata).map_err(|e| e.to_string())?;
    fs::write(
        out.join("run_complete.txt"),
        concat!(
            "Project 1 actual-course-radio measurement set\n",
            "sim_radio rev 1e037e64ea21835b6b1030dee749327b12564271\n",
            "All measured error rates are SER (symbol errors / symbols sent).\n",
            "No shifted prediction replaces the ML prediction in Table 2.\n"
        ),
    )
    .map_err(|e| e.to_string())?;
    Ok(())
}
