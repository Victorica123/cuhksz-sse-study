//! Course-radio adapter connecting [`crate::experiments::CourseRadio`] to
//! [`sim_radio::SimulatedRadio::awgn_loopback`].

use crate::constellation::Iq;
use crate::experiments::CourseRadio;
use sim_radio::{ComplexSample, RateConfig, SampleSink, SampleSource, SimulatedRadio};

/// Adapter that transmits each symbol block through `SimulatedRadio::awgn_loopback`
/// with one complex baseband sample per channel use (`RateConfig::symbol_spaced`).
#[derive(Clone, Copy, Debug, Default)]
pub struct SimRadioAdapter;

impl CourseRadio for SimRadioAdapter {
    fn transmit(
        &mut self,
        sample_rate: f64,
        n0: f64,
        seed: u64,
        tx: &[Iq],
    ) -> Result<Vec<Iq>, String> {
        if tx.is_empty() {
            return Ok(Vec::new());
        }
        let mut radio =
            SimulatedRadio::awgn_loopback(RateConfig::symbol_spaced(sample_rate), n0, seed);
        let tx_samples: Vec<ComplexSample> =
            tx.iter().map(|&(i, q)| ComplexSample::new(i, q)).collect();
        let written = radio
            .write(&tx_samples)
            .map_err(|e| format!("sim_radio write failed: {e}"))?;
        if written != tx_samples.len() {
            return Err(format!(
                "sim_radio wrote {written} samples, expected {}",
                tx_samples.len()
            ));
        }
        let mut rx_samples = vec![ComplexSample::default(); tx_samples.len()];
        let read = radio
            .read(&mut rx_samples)
            .map_err(|e| format!("sim_radio read failed: {e}"))?;
        if read != tx_samples.len() {
            return Err(format!(
                "sim_radio read {read} samples, expected {}",
                tx_samples.len()
            ));
        }
        Ok(rx_samples.into_iter().map(|s| (s.i, s.q)).collect())
    }
}
