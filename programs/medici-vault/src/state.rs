use anchor_lang::prelude::*;

use crate::winternitz::SIG_LEN;

/// A one-time post-quantum vault.
///
/// The vault holds SOL. Spending it requires a Winternitz signature that
/// matches `pk_hash`. Because a Winternitz key is safe to use only once, the
/// vault sets `spent` the moment it pays out and never accepts a second
/// signature. Whatever is left over moves to a fresh vault with a fresh key.
#[account]
#[derive(InitSpace)]
pub struct Vault {
    /// May open and cancel withdrawal requests, and may close a drained
    /// vault to reclaim its rent. Cannot move funds on its own -- only a
    /// valid Winternitz signature can do that.
    pub authority: Pubkey,
    /// Commitment to the Winternitz public key: SHA-256 over the 34
    /// concatenated public-key elements.
    pub pk_hash: [u8; 32],
    /// Position in the key chain. Vault n+1 holds what vault n left behind.
    /// Included in the signed digest so a signature cannot be replayed.
    pub nonce: u64,
    /// Set once a signature has been accepted. Never unset.
    pub spent: bool,
    pub bump: u8,
}

/// A withdrawal that has been declared but not yet proven.
///
/// The signature is 1088 bytes, which does not fit in a Solana transaction
/// alongside the accounts and instruction data. So the request is opened
/// first, the signature is uploaded across several transactions, and only
/// then is it verified and executed.
///
/// Declaring the terms up front is also what makes the scheme safe: the
/// digest is fixed before any part of the signature is public, so a watcher
/// who sees the first chunk cannot change where the money goes.
#[account]
#[derive(InitSpace)]
pub struct WithdrawRequest {
    pub vault: Pubkey,
    /// Who receives `amount`.
    pub destination: Pubkey,
    /// Lamports paid to `destination`.
    pub amount: u64,
    /// Winternitz public-key hash for the vault that receives the remainder.
    pub next_pk_hash: [u8; 32],
    /// How many bytes of `signature` have been uploaded so far.
    pub uploaded: u16,
    /// The Winternitz signature, filled in by `upload_signature`.
    pub signature: [u8; SIG_LEN],
    pub bump: u8,
}

/// Seed prefixes, kept in one place so the client cannot drift from the
/// program.
pub mod seeds {
    pub const VAULT: &[u8] = b"vault";
    pub const REQUEST: &[u8] = b"request";
}
