//! # Medici Vault
//!
//! A post-quantum vault for SOL on Solana.
//!
//! Ordinary Solana accounts are guarded by Ed25519, an elliptic-curve
//! signature scheme that a large quantum computer is expected to break. This
//! vault is guarded instead by a Winternitz one-time signature, which is
//! built only from SHA-256 and has no known quantum break beyond Grover's
//! square-root speedup.
//!
//! ## The life of a vault
//!
//! ```text
//!   init_vault        a vault is created, committing to one Winternitz key
//!        |
//!     deposit         SOL goes in (anyone may deposit)
//!        |
//!   open_withdraw     the terms are fixed: amount, destination, next key
//!        |
//! upload_signature    the 1088-byte signature arrives across several
//!        |            transactions, because it does not fit in one
//!        |
//!  execute_withdraw   the signature is checked, the destination is paid,
//!                     the vault is marked spent forever, and the remainder
//!                     moves into a brand new vault with a brand new key
//! ```
//!
//! ## The one-time rule
//!
//! Signing twice with one Winternitz key leaks enough of the private key to
//! forge a third signature. That is not a bug in this program, it is how the
//! scheme works. So the program sets `spent` on the first successful
//! withdrawal and never accepts another signature for that vault. The
//! remainder is swept into a successor vault in the same instruction, so
//! funds are never left sitting behind a burned key.
//!
//! ## Status
//!
//! UNAUDITED. Devnet only. Do not put real funds behind this.

use anchor_lang::prelude::*;

pub mod errors;
pub mod state;
pub mod winternitz;

use errors::VaultError;
use state::{seeds, Vault, WithdrawRequest};
use winternitz::{recover_pk_hash, withdrawal_digest, SIG_LEN};

// Replaced by `anchor keys sync` the first time you build.
declare_id!("Medic1VauLt11111111111111111111111111111111");

#[program]
pub mod medici_vault {
    use super::*;

    /// Create a vault that commits to one Winternitz public key.
    ///
    /// `pk_hash` is SHA-256 over the 34 concatenated public-key elements.
    /// The private key never touches the chain and never touches this
    /// program -- only the commitment does.
    pub fn init_vault(ctx: Context<InitVault>, nonce: u64, pk_hash: [u8; 32]) -> Result<()> {
        let vault = &mut ctx.accounts.vault;
        vault.authority = ctx.accounts.authority.key();
        vault.pk_hash = pk_hash;
        vault.nonce = nonce;
        vault.spent = false;
        vault.bump = ctx.bumps.vault;

        msg!("vault opened: nonce {}", nonce);
        Ok(())
    }

    /// Move lamports into the vault. Anyone may deposit.
    pub fn deposit(ctx: Context<Deposit>, amount: u64) -> Result<()> {
        require!(amount > 0, VaultError::ZeroAmount);

        anchor_lang::system_program::transfer(
            CpiContext::new(
                ctx.accounts.system_program.key(),
                anchor_lang::system_program::Transfer {
                    from: ctx.accounts.depositor.to_account_info(),
                    to: ctx.accounts.vault.to_account_info(),
                },
            ),
            amount,
        )?;

        msg!("deposited {} lamports", amount);
        Ok(())
    }

    /// Declare a withdrawal before revealing any part of the signature.
    ///
    /// Fixing the terms first is what makes the upload safe. The digest the
    /// signature covers is decided here, so somebody watching the signature
    /// arrive chunk by chunk cannot redirect the payment: a signature over
    /// these terms is worthless for any other terms.
    pub fn open_withdraw(
        ctx: Context<OpenWithdraw>,
        amount: u64,
        next_pk_hash: [u8; 32],
    ) -> Result<()> {
        require!(amount > 0, VaultError::ZeroAmount);
        require!(!ctx.accounts.vault.spent, VaultError::VaultAlreadySpent);

        let request = &mut ctx.accounts.request;
        request.vault = ctx.accounts.vault.key();
        request.destination = ctx.accounts.destination.key();
        request.amount = amount;
        request.next_pk_hash = next_pk_hash;
        request.uploaded = 0;
        request.signature = [0u8; SIG_LEN];
        request.bump = ctx.bumps.request;

        msg!("withdrawal opened for {} lamports", amount);
        Ok(())
    }

    /// Upload one slice of the Winternitz signature.
    ///
    /// The whole signature is 1088 bytes, and a Solana transaction tops out
    /// at 1232 bytes including accounts and overhead, so it arrives in
    /// pieces. Slices must be written in order and may not overlap or leave
    /// gaps.
    pub fn upload_signature(ctx: Context<UploadSignature>, offset: u16, data: Vec<u8>) -> Result<()> {
        let request = &mut ctx.accounts.request;
        require!(!ctx.accounts.vault.spent, VaultError::VaultAlreadySpent);

        // In-order, gapless, in-bounds.
        require!(offset == request.uploaded, VaultError::BadSignatureChunk);
        let end = (offset as usize)
            .checked_add(data.len())
            .ok_or(VaultError::Overflow)?;
        require!(end <= SIG_LEN, VaultError::BadSignatureChunk);

        request.signature[offset as usize..end].copy_from_slice(&data);
        request.uploaded = end as u16;

        msg!("signature {}/{} bytes", request.uploaded, SIG_LEN);
        Ok(())
    }

    /// Verify the signature, pay the destination, burn the vault, and sweep
    /// the remainder into a successor vault.
    ///
    /// `next_nonce` must be this vault's nonce plus one. The successor vault
    /// is created here with the public-key hash that was named in
    /// `open_withdraw`, so it is covered by the same signature.
    pub fn execute_withdraw(ctx: Context<ExecuteWithdraw>, next_nonce: u64) -> Result<()> {
        let vault_key = ctx.accounts.vault.key();
        let vault_nonce = ctx.accounts.vault.nonce;
        let vault_pk_hash = ctx.accounts.vault.pk_hash;

        require!(!ctx.accounts.vault.spent, VaultError::VaultAlreadySpent);
        require!(
            ctx.accounts.request.vault == vault_key,
            VaultError::VaultMismatch
        );
        require!(
            ctx.accounts.request.uploaded as usize == SIG_LEN,
            VaultError::SignatureIncomplete
        );
        require!(
            next_nonce == vault_nonce.checked_add(1).ok_or(VaultError::Overflow)?,
            VaultError::NextVaultMismatch
        );

        let amount = ctx.accounts.request.amount;
        let next_pk_hash = ctx.accounts.request.next_pk_hash;

        // --- the actual post-quantum check -------------------------------
        let digest = withdrawal_digest(
            &vault_key,
            vault_nonce,
            &ctx.accounts.request.destination,
            amount,
            &next_pk_hash,
        );
        let recovered = recover_pk_hash(&digest, &ctx.accounts.request.signature)
            .ok_or(VaultError::InvalidSignature)?;
        require!(recovered == vault_pk_hash, VaultError::InvalidSignature);
        // -----------------------------------------------------------------

        // Burn the key before any lamports move.
        ctx.accounts.vault.spent = true;

        // Set up the successor vault.
        let next_vault = &mut ctx.accounts.next_vault;
        next_vault.authority = ctx.accounts.vault.authority;
        next_vault.pk_hash = next_pk_hash;
        next_vault.nonce = next_nonce;
        next_vault.spent = false;
        next_vault.bump = ctx.bumps.next_vault;

        // Work out what is actually spendable: the vault must stay
        // rent-exempt or the runtime will wipe it.
        let vault_ai = ctx.accounts.vault.to_account_info();
        let rent_floor = Rent::get()?.minimum_balance(vault_ai.data_len());
        let spendable = vault_ai.lamports().saturating_sub(rent_floor);
        require!(amount <= spendable, VaultError::InsufficientFunds);
        let remainder = spendable - amount;

        **vault_ai.try_borrow_mut_lamports()? -= amount;
        **ctx.accounts.destination.try_borrow_mut_lamports()? += amount;

        if remainder > 0 {
            let next_ai = ctx.accounts.next_vault.to_account_info();
            **vault_ai.try_borrow_mut_lamports()? -= remainder;
            **next_ai.try_borrow_mut_lamports()? += remainder;
        }

        msg!(
            "paid {} lamports, swept {} into vault nonce {}",
            amount,
            remainder,
            next_nonce
        );
        Ok(())
    }

    /// Abandon a withdrawal that was opened but never proven, and reclaim
    /// the request account's rent. Safe at any time before execution: an
    /// unproven request has moved no money.
    pub fn cancel_withdraw(_ctx: Context<CancelWithdraw>) -> Result<()> {
        msg!("withdrawal cancelled");
        Ok(())
    }

    /// Reclaim the rent from a vault that is spent and empty.
    pub fn close_vault(ctx: Context<CloseVault>) -> Result<()> {
        let vault_ai = ctx.accounts.vault.to_account_info();
        let rent_floor = Rent::get()?.minimum_balance(vault_ai.data_len());

        require!(
            ctx.accounts.vault.spent && vault_ai.lamports() <= rent_floor,
            VaultError::VaultNotClosable
        );

        msg!("spent vault closed");
        Ok(())
    }
}

#[derive(Accounts)]
#[instruction(nonce: u64)]
pub struct InitVault<'info> {
    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        init,
        payer = authority,
        space = 8 + Vault::INIT_SPACE,
        seeds = [seeds::VAULT, authority.key().as_ref(), &nonce.to_le_bytes()],
        bump
    )]
    pub vault: Account<'info, Vault>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct Deposit<'info> {
    #[account(mut)]
    pub depositor: Signer<'info>,

    #[account(
        mut,
        seeds = [seeds::VAULT, vault.authority.as_ref(), &vault.nonce.to_le_bytes()],
        bump = vault.bump
    )]
    pub vault: Account<'info, Vault>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct OpenWithdraw<'info> {
    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        seeds = [seeds::VAULT, vault.authority.as_ref(), &vault.nonce.to_le_bytes()],
        bump = vault.bump,
        has_one = authority
    )]
    pub vault: Account<'info, Vault>,

    #[account(
        init,
        payer = authority,
        space = 8 + WithdrawRequest::INIT_SPACE,
        seeds = [seeds::REQUEST, vault.key().as_ref()],
        bump
    )]
    pub request: Account<'info, WithdrawRequest>,

    /// CHECK: only its address is recorded; it is paid at execution time.
    pub destination: UncheckedAccount<'info>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct UploadSignature<'info> {
    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        seeds = [seeds::VAULT, vault.authority.as_ref(), &vault.nonce.to_le_bytes()],
        bump = vault.bump,
        has_one = authority
    )]
    pub vault: Account<'info, Vault>,

    #[account(
        mut,
        seeds = [seeds::REQUEST, vault.key().as_ref()],
        bump = request.bump,
        constraint = request.vault == vault.key() @ VaultError::VaultMismatch
    )]
    pub request: Account<'info, WithdrawRequest>,
}

#[derive(Accounts)]
#[instruction(next_nonce: u64)]
pub struct ExecuteWithdraw<'info> {
    #[account(mut)]
    pub payer: Signer<'info>,

    #[account(
        mut,
        seeds = [seeds::VAULT, vault.authority.as_ref(), &vault.nonce.to_le_bytes()],
        bump = vault.bump
    )]
    pub vault: Account<'info, Vault>,

    #[account(
        mut,
        close = payer,
        seeds = [seeds::REQUEST, vault.key().as_ref()],
        bump = request.bump
    )]
    pub request: Account<'info, WithdrawRequest>,

    /// CHECK: checked against the address recorded in the request, which is
    /// part of the signed digest.
    #[account(mut, constraint = destination.key() == request.destination @ VaultError::VaultMismatch)]
    pub destination: UncheckedAccount<'info>,

    #[account(
        init,
        payer = payer,
        space = 8 + Vault::INIT_SPACE,
        seeds = [seeds::VAULT, vault.authority.as_ref(), &next_nonce.to_le_bytes()],
        bump
    )]
    pub next_vault: Account<'info, Vault>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct CancelWithdraw<'info> {
    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        seeds = [seeds::VAULT, vault.authority.as_ref(), &vault.nonce.to_le_bytes()],
        bump = vault.bump,
        has_one = authority
    )]
    pub vault: Account<'info, Vault>,

    #[account(
        mut,
        close = authority,
        seeds = [seeds::REQUEST, vault.key().as_ref()],
        bump = request.bump
    )]
    pub request: Account<'info, WithdrawRequest>,
}

#[derive(Accounts)]
pub struct CloseVault<'info> {
    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        mut,
        close = authority,
        seeds = [seeds::VAULT, vault.authority.as_ref(), &vault.nonce.to_le_bytes()],
        bump = vault.bump,
        has_one = authority
    )]
    pub vault: Account<'info, Vault>,
}
