//! Winternitz one-time signature (W-OTS) verification.
//!
//! WHY THIS EXISTS
//! ---------------
//! Solana accounts are protected by Ed25519 signatures. Ed25519 is an
//! elliptic-curve scheme, and a large quantum computer running Shor's
//! algorithm is expected to break it. NIST IR 8547 deprecates that whole
//! family after 2030 and disallows it after 2035.
//!
//! Winternitz signatures are built only out of a hash function. The best
//! known quantum attack on a hash function is Grover's algorithm, which only
//! halves the security level. SHA-256 therefore still gives 128 bits of
//! post-quantum security, which is the level NIST targets.
//!
//! THE CATCH: a Winternitz key may be used to sign EXACTLY ONCE. Signing two
//! different messages with the same key leaks enough of the private key to
//! forge a third. The vault program enforces the one-time rule on-chain.
//!
//! THE PARAMETERS
//! --------------
//!   hash        SHA-256 (Solana has a native syscall for it, so it is cheap)
//!   w           8 bits per chunk -> each chunk is a value 0..=255
//!   msg chunks  32 (one per byte of the SHA-256 message digest)
//!   cksum chunks 2 (the checksum maxes out at 32 * 255 = 8160, which needs
//!                   13 bits, so two 8-bit chunks hold it)
//!   total       34 chunks -> private key, public key and signature are each
//!               34 * 32 = 1088 bytes
//!
//! WHY THE CHECKSUM IS NOT OPTIONAL
//! --------------------------------
//! Signing chunk `i` with value `v` means revealing `H^(255-v)(sk[i])`.
//! Anyone holding that value can hash it FORWARD, so they can produce the
//! signature for any value GREATER than `v` for free. Without a checksum an
//! attacker could therefore take one signature and forge a signature on any
//! message whose every chunk is larger -- which is exactly the flaw that made
//! solana-winternitz v0.1.0 and v0.1.1 forgeable.
//!
//! The checksum is the sum of `(255 - chunk)` over the message chunks, so
//! raising any message chunk LOWERS the checksum. Lowering a chunk would
//! require hashing BACKWARD, which is a preimage attack. Every forgery
//! therefore needs a hash preimage somewhere, and that is the security claim.

use solana_sha256_hasher::hashv;

/// One chunk per byte of the SHA-256 message digest.
pub const CHUNKS_MSG: usize = 32;
/// Two chunks hold the checksum (max 8160, which needs 13 bits).
pub const CHUNKS_CKSUM: usize = 2;
/// Total chunks in a key or signature.
pub const CHUNKS: usize = CHUNKS_MSG + CHUNKS_CKSUM;
/// Bytes per chunk (SHA-256 output).
pub const HASH_LEN: usize = 32;
/// Total signature length in bytes: 34 * 32 = 1088.
pub const SIG_LEN: usize = CHUNKS * HASH_LEN;
/// Maximum chunk value, i.e. the Winternitz chain length.
pub const W: u16 = 255;

/// Split a 32-byte message digest into its 34 chunk values.
///
/// The first 32 chunks are the digest bytes themselves. The last two carry
/// the checksum, big-endian.
pub fn chunks(msg: &[u8; 32]) -> [u8; CHUNKS] {
    let mut out = [0u8; CHUNKS];
    let mut checksum: u32 = 0;

    for i in 0..CHUNKS_MSG {
        out[i] = msg[i];
        // Each message chunk contributes (W - value) to the checksum, so a
        // larger message chunk always means a smaller checksum.
        checksum += (W as u32) - (msg[i] as u32);
    }

    // checksum <= 32 * 255 = 8160 = 0x1FE0, so the high byte is at most 0x1F
    // and both of these casts are lossless.
    out[CHUNKS_MSG] = ((checksum >> 8) & 0xFF) as u8;
    out[CHUNKS_MSG + 1] = (checksum & 0xFF) as u8;
    out
}

/// Apply SHA-256 to `seed` exactly `n` times.
#[inline]
fn hash_n(seed: &[u8; HASH_LEN], n: u16) -> [u8; HASH_LEN] {
    let mut cur = *seed;
    for _ in 0..n {
        cur = hashv(&[&cur]).to_bytes();
    }
    cur
}

/// Rebuild the public-key hash that `sig` implies for `msg`.
///
/// Verification walks each signature element FORWARD by its chunk value. A
/// correct signature lands every element on the matching public-key element,
/// so hashing the 34 recovered elements together reproduces the public-key
/// hash that was committed when the vault was created.
///
/// Returns `None` only if the signature is the wrong length. A wrong
/// signature returns `Some(garbage)`, and the caller compares it against the
/// stored commitment.
pub fn recover_pk_hash(msg: &[u8; 32], sig: &[u8]) -> Option<[u8; HASH_LEN]> {
    if sig.len() != SIG_LEN {
        return None;
    }

    let c = chunks(msg);
    let mut recovered = [0u8; SIG_LEN];

    for i in 0..CHUNKS {
        let mut element = [0u8; HASH_LEN];
        element.copy_from_slice(&sig[i * HASH_LEN..(i + 1) * HASH_LEN]);
        let walked = hash_n(&element, c[i] as u16);
        recovered[i * HASH_LEN..(i + 1) * HASH_LEN].copy_from_slice(&walked);
    }

    Some(hashv(&[&recovered]).to_bytes())
}

/// Build the 32-byte digest that a withdrawal commits to.
///
/// Every field that decides where the money goes is inside the digest, so a
/// signature authorises exactly one withdrawal and nothing else:
///
///   * the domain tag stops a signature being replayed on another protocol
///   * the vault key and nonce pin it to one vault at one point in its life
///   * destination and amount pin down the payment
///   * next_pk_hash pins down the vault the remainder moves to
pub fn withdrawal_digest(
    vault: &anchor_lang::prelude::Pubkey,
    nonce: u64,
    destination: &anchor_lang::prelude::Pubkey,
    amount: u64,
    next_pk_hash: &[u8; 32],
) -> [u8; 32] {
    hashv(&[
        b"MEDICI_VAULT_WITHDRAW_V1",
        vault.as_ref(),
        &nonce.to_le_bytes(),
        destination.as_ref(),
        &amount.to_le_bytes(),
        next_pk_hash,
    ])
    .to_bytes()
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Mirror of the signer, kept in tests only. Real private keys are never
    /// built on-chain -- this exists so the checksum logic can be exercised.
    fn sign(sk: &[[u8; HASH_LEN]; CHUNKS], msg: &[u8; 32]) -> Vec<u8> {
        let c = chunks(msg);
        let mut out = Vec::with_capacity(SIG_LEN);
        for i in 0..CHUNKS {
            out.extend_from_slice(&hash_n(&sk[i], W - c[i] as u16));
        }
        out
    }

    fn public_key_hash(sk: &[[u8; HASH_LEN]; CHUNKS]) -> [u8; HASH_LEN] {
        let mut flat = [0u8; SIG_LEN];
        for i in 0..CHUNKS {
            flat[i * HASH_LEN..(i + 1) * HASH_LEN].copy_from_slice(&hash_n(&sk[i], W));
        }
        hashv(&[&flat]).to_bytes()
    }

    fn test_sk(seed: u8) -> [[u8; HASH_LEN]; CHUNKS] {
        let mut sk = [[0u8; HASH_LEN]; CHUNKS];
        for i in 0..CHUNKS {
            sk[i] = hashv(&[&[seed, i as u8]]).to_bytes();
        }
        sk
    }

    #[test]
    fn checksum_fits_in_two_chunks() {
        // All-zero digest is the worst case: checksum is at its maximum.
        let c = chunks(&[0u8; 32]);
        let recomposed = ((c[CHUNKS_MSG] as u32) << 8) | c[CHUNKS_MSG + 1] as u32;
        assert_eq!(recomposed, 32 * 255);
    }

    #[test]
    fn raising_a_message_chunk_lowers_the_checksum() {
        let low = chunks(&[0u8; 32]);
        let high = chunks(&[255u8; 32]);
        let low_c = ((low[CHUNKS_MSG] as u32) << 8) | low[CHUNKS_MSG + 1] as u32;
        let high_c = ((high[CHUNKS_MSG] as u32) << 8) | high[CHUNKS_MSG + 1] as u32;
        assert!(high_c < low_c, "checksum must move opposite the message");
    }

    #[test]
    fn valid_signature_recovers_the_public_key() {
        let sk = test_sk(7);
        let pk_hash = public_key_hash(&sk);
        let msg = hashv(&[b"pay alice 1 SOL"]).to_bytes();
        let sig = sign(&sk, &msg);
        assert_eq!(recover_pk_hash(&msg, &sig), Some(pk_hash));
    }

    #[test]
    fn signature_does_not_transfer_to_another_message() {
        let sk = test_sk(9);
        let pk_hash = public_key_hash(&sk);
        let msg = hashv(&[b"pay alice 1 SOL"]).to_bytes();
        let other = hashv(&[b"pay mallory 1000 SOL"]).to_bytes();
        let sig = sign(&sk, &msg);
        assert_ne!(recover_pk_hash(&other, &sig), Some(pk_hash));
    }

    #[test]
    fn wrong_length_signature_is_rejected() {
        let msg = [1u8; 32];
        assert_eq!(recover_pk_hash(&msg, &[0u8; SIG_LEN - 1]), None);
        assert_eq!(recover_pk_hash(&msg, &[0u8; SIG_LEN + 1]), None);
    }

    /// The forgery the missing checksum used to allow: hash every element
    /// forward and claim a message whose chunks are all larger.
    #[test]
    fn forward_walking_forgery_is_rejected() {
        let sk = test_sk(11);
        let pk_hash = public_key_hash(&sk);

        // A digest with a low byte we can try to raise.
        let msg = [1u8; 32];
        let sig = sign(&sk, &msg);

        // Attacker raises every message chunk by one and walks the signature
        // elements forward to match. With no checksum this would verify.
        let forged_msg = [2u8; 32];
        let mut forged_sig = Vec::with_capacity(SIG_LEN);
        for i in 0..CHUNKS {
            let mut el = [0u8; HASH_LEN];
            el.copy_from_slice(&sig[i * HASH_LEN..(i + 1) * HASH_LEN]);
            forged_sig.extend_from_slice(&hash_n(&el, 1));
        }

        assert_ne!(recover_pk_hash(&forged_msg, &forged_sig), Some(pk_hash));
    }
}
