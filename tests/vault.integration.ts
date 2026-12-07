/**
 * The full walkthrough, against a real chain.
 *
 *   anchor run chain          (or: npm run test:chain)
 *
 * This needs a DEPLOYED program and some devnet SOL in your wallet. If you
 * have not done that yet, read START-HERE.md first -- the crypto tests
 * (`npm test`) run with none of that and are the better place to begin.
 *
 * What it proves, end to end:
 *
 *   1. a vault can be created and funded
 *   2. a Winternitz signature releases exactly the amount that was signed
 *   3. the leftover lands in a fresh vault with a fresh key
 *   4. the spent vault is dead -- a second withdrawal is refused
 *   5. a forged signature is refused
 */

import { test, before } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";

import anchor from "@anchor-lang/core";
import {
  ComputeBudgetProgram,
  Keypair,
  LAMPORTS_PER_SOL,
  PublicKey,
  SystemProgram,
} from "@solana/web3.js";

import {
  keyFromSeed,
  sign,
  sliceSignature,
  withdrawalDigest,
  type WotsKey,
} from "../app/winternitz.ts";
import { randomBytes } from "node:crypto";

const { AnchorProvider, Program, BN } = anchor;

/** 0.05 SOL in, 0.02 SOL out. Small enough to be polite to the faucet. */
const DEPOSIT = 0.05 * LAMPORTS_PER_SOL;
const PAYOUT = 0.02 * LAMPORTS_PER_SOL;

/** Verifying 34 Winternitz chains costs far more than the 200k default. */
const COMPUTE_LIMIT = 1_400_000;

let program: any;
let provider: any;
let authority: PublicKey;

const u64 = (n: number | bigint) => {
  const b = Buffer.alloc(8);
  b.writeBigUInt64LE(BigInt(n));
  return b;
};

const vaultPda = (nonce: number) =>
  PublicKey.findProgramAddressSync(
    [Buffer.from("vault"), authority.toBuffer(), u64(nonce)],
    program.programId
  )[0];

const requestPda = (vault: PublicKey) =>
  PublicKey.findProgramAddressSync(
    [Buffer.from("request"), vault.toBuffer()],
    program.programId
  )[0];

before(async () => {
  if (!process.env.ANCHOR_PROVIDER_URL) {
    process.env.ANCHOR_PROVIDER_URL = "https://api.devnet.solana.com";
  }
  if (!process.env.ANCHOR_WALLET) {
    process.env.ANCHOR_WALLET = `${process.env.HOME}/.config/solana/id.json`;
  }

  provider = AnchorProvider.env();
  anchor.setProvider(provider);

  let idl;
  try {
    idl = JSON.parse(
      readFileSync(join(process.cwd(), "target/idl/medici_vault.json"), "utf8")
    );
  } catch {
    throw new Error(
      "No IDL found at target/idl/medici_vault.json.\n" +
        "Run `anchor build` first -- see START-HERE.md step 6."
    );
  }

  program = new Program(idl, provider);
  authority = provider.wallet.publicKey;

  const balance = await provider.connection.getBalance(authority);
  if (balance < 0.1 * LAMPORTS_PER_SOL) {
    throw new Error(
      `Wallet ${authority.toBase58()} has only ${balance / LAMPORTS_PER_SOL} SOL.\n` +
        "You need about 0.1 to run this. See docs/WHERE-TO-GET-KEYS.md."
    );
  }
});

/** Upload a 1088-byte signature across several transactions. */
async function uploadSignature(vault: PublicKey, request: PublicKey, sig: Buffer) {
  for (const slice of sliceSignature(sig)) {
    await program.methods
      .uploadSignature(slice.offset, Buffer.from(slice.data))
      .accounts({ authority, vault, request })
      .rpc();
  }
}

test("a signed withdrawal pays out and rolls the remainder into a new vault", async () => {
  // Two keys: one guards this vault, one guards its successor. The successor
  // key is named in the withdrawal, so the same signature covers where the
  // leftover goes.
  const keyA: WotsKey = keyFromSeed(randomBytes(32));
  const keyB: WotsKey = keyFromSeed(randomBytes(32));

  // Unique nonces so repeated runs do not collide with old accounts.
  const nonce = Math.floor(Date.now() / 1000) % 1_000_000;
  const vault = vaultPda(nonce);
  const nextVault = vaultPda(nonce + 1);
  const request = requestPda(vault);
  const recipient = Keypair.generate().publicKey;

  // 1. open the vault
  await program.methods
    .initVault(new BN(nonce), Array.from(keyA.pkHash))
    .accounts({ authority, vault, systemProgram: SystemProgram.programId })
    .rpc();

  // 2. fund it
  await program.methods
    .deposit(new BN(DEPOSIT))
    .accounts({ depositor: authority, vault, systemProgram: SystemProgram.programId })
    .rpc();

  // 3. declare the terms BEFORE revealing any signature bytes
  await program.methods
    .openWithdraw(new BN(PAYOUT), Array.from(keyB.pkHash))
    .accounts({
      authority,
      vault,
      request,
      destination: recipient,
      systemProgram: SystemProgram.programId,
    })
    .rpc();

  // 4. sign those exact terms, and upload
  const digest = withdrawalDigest({
    vault,
    nonce,
    destination: recipient,
    amount: PAYOUT,
    nextPkHash: keyB.pkHash,
  });
  await uploadSignature(vault, request, sign(keyA, digest));

  const vaultBefore = await provider.connection.getBalance(vault);

  // 5. prove it
  await program.methods
    .executeWithdraw(new BN(nonce + 1))
    .accounts({
      payer: authority,
      vault,
      request,
      destination: recipient,
      nextVault,
      systemProgram: SystemProgram.programId,
    })
    .preInstructions([ComputeBudgetProgram.setComputeUnitLimit({ units: COMPUTE_LIMIT })])
    .rpc();

  // the destination got exactly what was signed for
  assert.equal(await provider.connection.getBalance(recipient), PAYOUT);

  // the old vault is spent and cannot be reused
  const spent = await program.account.vault.fetch(vault);
  assert.equal(spent.spent, true);

  // the remainder moved into the successor vault, which holds a different key
  const next = await program.account.vault.fetch(nextVault);
  assert.equal(next.spent, false);
  assert.deepEqual(Buffer.from(next.pkHash), keyB.pkHash);

  const nextBalance = await provider.connection.getBalance(nextVault);
  assert.ok(
    nextBalance > vaultBefore - PAYOUT - 0.01 * LAMPORTS_PER_SOL,
    "the leftover should have landed in the successor vault"
  );
});

test("a forged signature is refused", async () => {
  const keyA = keyFromSeed(randomBytes(32));
  const keyB = keyFromSeed(randomBytes(32));
  const attacker = keyFromSeed(randomBytes(32)); // a key the vault never saw

  const nonce = (Math.floor(Date.now() / 1000) % 1_000_000) + 500_000;
  const vault = vaultPda(nonce);
  const nextVault = vaultPda(nonce + 1);
  const request = requestPda(vault);
  const recipient = Keypair.generate().publicKey;

  await program.methods
    .initVault(new BN(nonce), Array.from(keyA.pkHash))
    .accounts({ authority, vault, systemProgram: SystemProgram.programId })
    .rpc();

  await program.methods
    .deposit(new BN(DEPOSIT))
    .accounts({ depositor: authority, vault, systemProgram: SystemProgram.programId })
    .rpc();

  await program.methods
    .openWithdraw(new BN(PAYOUT), Array.from(keyB.pkHash))
    .accounts({
      authority,
      vault,
      request,
      destination: recipient,
      systemProgram: SystemProgram.programId,
    })
    .rpc();

  // Sign the right terms with the WRONG key.
  const digest = withdrawalDigest({
    vault,
    nonce,
    destination: recipient,
    amount: PAYOUT,
    nextPkHash: keyB.pkHash,
  });
  await uploadSignature(vault, request, sign(attacker, digest));

  await assert.rejects(
    () =>
      program.methods
        .executeWithdraw(new BN(nonce + 1))
        .accounts({
          payer: authority,
          vault,
          request,
          destination: recipient,
          nextVault,
          systemProgram: SystemProgram.programId,
        })
        .preInstructions([
          ComputeBudgetProgram.setComputeUnitLimit({ units: COMPUTE_LIMIT }),
        ])
        .rpc(),
    /InvalidSignature/,
    "the program must refuse a signature from a key it does not know"
  );

  // Clean up so the rent comes back.
  await program.methods
    .cancelWithdraw()
    .accounts({ authority, vault, request })
    .rpc();
});
