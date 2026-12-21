//! Optional M3-style example: multipath IQ channel via `sim_radio`.
//!
//! Not wired into the CLI yet — students can copy patterns into their project.
#![allow(dead_code)]

use sim_radio::{
    apply_channel_iq, matched_filter_downsample_iq, n0_uncoded_unit_energy, upsample_rect_iq,
    ComplexSample, LinearChannel, MultipathTap, RateConfig,
};

/// Run unit-energy BPSK symbols through a 2-path channel at oversampling `L`.
pub fn bpsk_through_multipath(symbols: &[f64], ebn0_db: f64, seed: u64, l: usize) -> Vec<f64> {
    let _rate = RateConfig::new(1e6, l);
    let tx_iq = upsample_rect_iq(symbols, l);
    let channel = LinearChannel::from_multipath(&[
        MultipathTap {
            delay_samples: 0,
            gain: ComplexSample::real(1.0),
        },
        MultipathTap {
            delay_samples: l / 2, // half-symbol delay on the sample grid
            gain: ComplexSample::real(0.3),
        },
    ]);
    let n0 = n0_uncoded_unit_energy(ebn0_db);
    let rx_iq = apply_channel_iq(&tx_iq, &channel, n0, seed);
    matched_filter_downsample_iq(&rx_iq, l)
}
