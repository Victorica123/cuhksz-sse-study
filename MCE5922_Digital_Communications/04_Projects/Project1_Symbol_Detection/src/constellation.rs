//! The report's four unit-average-energy constellations.
//! Samples are (I, Q); bits are transmitted most-significant bit first.

pub type Iq = (f64, f64);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Constellation {
    Bpsk,
    Qpsk,
    Qam16,
    Qam64,
}

impl Constellation {
    pub const ALL: [Self; 4] = [Self::Bpsk, Self::Qpsk, Self::Qam16, Self::Qam64];

    pub fn name(self) -> &'static str {
        match self {
            Self::Bpsk => "bpsk",
            Self::Qpsk => "qpsk",
            Self::Qam16 => "16qam",
            Self::Qam64 => "64qam",
        }
    }

    pub fn bits_per_symbol(self) -> usize {
        match self {
            Self::Bpsk => 1,
            Self::Qpsk => 2,
            Self::Qam16 => 4,
            Self::Qam64 => 6,
        }
    }

    pub fn order(self) -> usize {
        1 << self.bits_per_symbol()
    }

    pub fn axis_order(self) -> usize {
        match self {
            Self::Bpsk | Self::Qpsk => 2,
            Self::Qam16 => 4,
            Self::Qam64 => 8,
        }
    }

    /// Half the spacing between neighboring points on one axis.
    pub fn axis_scale(self) -> f64 {
        match self {
            Self::Bpsk => 1.0,
            Self::Qpsk => 1.0 / 2.0_f64.sqrt(),
            Self::Qam16 => 1.0 / 10.0_f64.sqrt(),
            Self::Qam64 => 1.0 / 42.0_f64.sqrt(),
        }
    }

    pub fn symbol_energy(self) -> f64 {
        1.0
    }

    pub fn noise_density(self, ebn0_db: f64) -> Result<f64, String> {
        if !ebn0_db.is_finite() {
            return Err("Eb/N0 must be finite".into());
        }
        let gamma = 10.0_f64.powf(ebn0_db / 10.0);
        let n0 = self.symbol_energy() / (self.bits_per_symbol() as f64 * gamma);
        if !n0.is_finite() || n0 <= 0.0 {
            return Err("Eb/N0 is outside the supported numerical range".into());
        }
        Ok(n0)
    }
}

/// Gray label interpreted as a binary integer -> increasing amplitude index.
pub(crate) fn gray_to_rank(mut gray: usize) -> usize {
    let mut rank = 0;
    while gray != 0 {
        rank ^= gray;
        gray >>= 1;
    }
    rank
}

pub(crate) fn read_word(bits: &[u8]) -> usize {
    bits.iter()
        .fold(0, |value, &bit| (value << 1) | bit as usize)
}

pub(crate) fn append_word(out: &mut Vec<u8>, value: usize, width: usize) {
    out.extend((0..width).rev().map(|i| ((value >> i) & 1) as u8));
}

/// A fixed, exhaustive known bit string: every binary label once in order.
pub fn exhaustive_bits(c: Constellation) -> Vec<u8> {
    let k = c.bits_per_symbol();
    let mut bits = Vec::with_capacity(c.order() * k);
    for label in 0..c.order() {
        append_word(&mut bits, label, k);
    }
    bits
}

pub fn mean_energy(samples: &[Iq]) -> Result<f64, String> {
    if samples.is_empty() {
        return Err("cannot measure the energy of an empty block".into());
    }
    if samples
        .iter()
        .any(|&(i, q)| !i.is_finite() || !q.is_finite())
    {
        return Err("sample coordinates must be finite".into());
    }
    Ok(samples.iter().map(|&(i, q)| i * i + q * q).sum::<f64>() / samples.len() as f64)
}
