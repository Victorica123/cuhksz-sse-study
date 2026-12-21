//! ECE4002 / MCE5922 **student** digital PHY scaffold with Project 2 FEC/BCJR/Turbo.
//!
//! Import [`sim_radio`] for channel + DAC/ADC (do not reimplement those).

pub mod bits;
pub mod detect;
pub mod fec;
pub mod m3_multipath_example;
pub mod metrics;
pub mod modulate;
pub mod project2;

pub use metrics::{ber_monte_carlo_bpsk, q_function, theoretical_bpsk_ber};

/// Re-export the instructor radio crate so students can `use ece4002_phy::radio::…`
/// or depend on `sim_radio` directly.
pub mod radio {
    pub use sim_radio::*;
}
