//! Forward error correction (stubs until M2).

/// M2: encode information bits. Choose Hamming (7,4) **or** a small convolutional code.
pub fn encode(_info_bits: &[u8]) -> Vec<u8> {
    unimplemented!("M2: implement FEC encode (Hamming or conv)");
}

/// M2: decode coded bits / soft metrics back to information bits.
pub fn decode(_rx: &[u8]) -> Vec<u8> {
    unimplemented!("M2: implement FEC decode (syndrome or Viterbi)");
}
