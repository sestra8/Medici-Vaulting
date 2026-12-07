use anchor_lang::prelude::*;

#[error_code]
pub enum VaultError {
    #[msg("This vault has already been spent. A Winternitz key is safe to use only once.")]
    VaultAlreadySpent,

    #[msg("The signature upload is not complete yet.")]
    SignatureIncomplete,

    #[msg("The signature upload offset or length is out of range.")]
    BadSignatureChunk,

    #[msg("The Winternitz signature does not match this vault's public key.")]
    InvalidSignature,

    #[msg("The vault does not hold enough spendable lamports for this amount.")]
    InsufficientFunds,

    #[msg("The withdrawal amount must be greater than zero.")]
    ZeroAmount,

    #[msg("This request belongs to a different vault.")]
    VaultMismatch,

    #[msg("The next vault's public key hash does not match the one that was signed.")]
    NextVaultMismatch,

    #[msg("A vault can only be closed once it is spent and empty.")]
    VaultNotClosable,

    #[msg("Arithmetic overflow.")]
    Overflow,
}
