//! Exact SYMBOL error probabilities, not nearest-neighbor BER approximations.

use crate::constellation::Constellation;

pub fn q_function(x: f64) -> f64 {
    0.5 * libm::erfc(x / std::f64::consts::SQRT_2)
}

pub fn predicted_ser(c: Constellation, ebn0_db: f64) -> Result<f64, String> {
    c.noise_density(ebn0_db)?;
    let gamma = 10.0_f64.powf(ebn0_db / 10.0);
    let value = match c {
        Constellation::Bpsk => q_function((2.0 * gamma).sqrt()),
        Constellation::Qpsk => {
            let q = q_function((2.0 * gamma).sqrt());
            2.0 * q - q * q
        }
        Constellation::Qam16 | Constellation::Qam64 => {
            let m = c.order() as f64;
            let k = c.bits_per_symbol() as f64;
            let axis_error =
                2.0 * (1.0 - 1.0 / m.sqrt()) * q_function((3.0 * k * gamma / (m - 1.0)).sqrt());
            2.0 * axis_error - axis_error * axis_error
        }
    };
    Ok(value)
}

/// Exact effect of moving the one central I boundary. This is a verification
/// cross-check; report Table 2 deliberately retains the ORIGINAL ML prediction.
pub fn shifted_ser(c: Constellation, ebn0_db: f64, shift: f64) -> Result<f64, String> {
    if !shift.is_finite() || shift.abs() >= 1.0 {
        return Err("invalid boundary shift".into());
    }
    let n0 = c.noise_density(ebn0_db)?;
    let t = c.axis_scale() / (n0 / 2.0).sqrt();
    let q = q_function(t);
    let excess = q_function((1.0 - shift) * t) + q_function((1.0 + shift) * t) - 2.0 * q;
    let p = predicted_ser(c, ebn0_db)?;
    let delta = match c {
        Constellation::Bpsk => 0.5 * excess,
        Constellation::Qpsk => 0.5 * excess * (1.0 - q),
        Constellation::Qam16 | Constellation::Qam64 => {
            let m = c.axis_order() as f64;
            let p_axis = 2.0 * (1.0 - 1.0 / m) * q;
            excess / m * (1.0 - p_axis)
        }
    };
    Ok(p + delta)
}
