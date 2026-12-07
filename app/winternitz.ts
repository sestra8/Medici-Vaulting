/**
 * Winternitz one-time signatures, client side.
 *
 * This file is the mirror image of `programs/medici-vault/src/winternitz.rs`.
 * If you change one, change the other, and run `npm test` -- the test suite
 * checks both against the same fixed vectors, so a drift between them fails
 * loudly instead of quietly locking up a vault.
 *
 * THE ONE RULE: a Winternitz key signs ONCE. Signing twice with the same key
 * leaks enough of the private key for somebody else to forge a third
 * signature. The on-chain program enforces this, but keep it in mind here
 * too: never call `sign` twice with the same seed.
 */

import { createHash } from "crypto";

/** One chunk per byte of the SHA-256 digest. */
export const CHUNKS_MSG = 32;
/** Two chunks carry the checksum (max 8160, which needs 13 bits). */
export const CHUNKS_CKSUM = 2;
/** 34 chunks in total. */
export const CHUNKS = CHUNKS_MSG + CHUNKS_CKSUM;
/** Bytes per chunk. */
export const HASH_LEN = 32;
/** 34 * 32 = 1088 bytes. */
export const SIG_LEN = CHUNKS * HASH_LEN;
/** Chain length / maximum chunk value. */
export const W = 255;

/** Domain tag, byte-for-byte identical to the Rust side. */
const DOMAIN = Buffer.from("MEDICI_VAULT_WITHDRAW_V1", "utf8");
/** Domain tag for deriving a private key from a seed. */
const SK_DOMAIN = Buffer.from("MEDICI_WOTS_SK_V1", "utf8");

function sha256(...parts: Buffer[]): Buffer {
  const h = createHash("sha256");
  for (const p of parts) h.update(p);
  return h.digest();
}

/** Apply SHA-256 to `seed` exactly `n` times. */
function hashN(seed: Buffer, n: number): Buffer {
  let cur = seed;
  for (let i = 0; i < n; i++) cur = sha256(cur);
  return cur;
}

function u16le(n: number): Buffer {
  const b = Buffer.alloc(2);
  b.writeUInt16LE(n, 0);
  return b;
}

function u64le(n: bigint | number): Buffer {
  const b = Buffer.alloc(8);
  b.writeBigUInt64LE(BigInt(n), 0);
  return b;
}

/**
 * A Winternitz key pair.
 *
 * `seed` is the ONLY thing you need to back up -- the 34 private elements
 * are derived from it. Treat it exactly like a wallet seed phrase: anyone
 * holding it can drain the vault it guards.
 */
export interface WotsKey {
  /** 32 bytes. Back this up. Never share it. Never reuse it. */
  seed: Buffer;
  /** The 34 private elements, derived from the seed. */
  sk: Buffer[];
  /** The 32-byte commitment that goes on-chain. */
  pkHash: Buffer;
}

/** Derive the 34 private elements from a 32-byte seed, deterministically. */
function deriveSk(seed: Buffer): Buffer[] {
  if (seed.length !== 32) throw new Error("seed must be exactly 32 bytes");
  const sk: Buffer[] = [];
  for (let i = 0; i < CHUNKS; i++) {
    sk.push(sha256(seed, SK_DOMAIN, u16le(i)));
  }
  return sk;
}

/** Compute the public-key hash: SHA-256 over the 34 fully-walked elements. */
export function publicKeyHash(sk: Buffer[]): Buffer {
  const flat = Buffer.concat(sk.map((element) => hashN(element, W)));
  return sha256(flat);
}

/**
 * Build a key pair from a seed you supply.
 *
 * Pass a seed from `crypto.randomBytes(32)` for a real key. Pass a fixed
 * seed only in tests.
 */
export function keyFromSeed(seed: Buffer): WotsKey {
  const sk = deriveSk(seed);
  return { seed, sk, pkHash: publicKeyHash(sk) };
}

/** Generate a fresh key pair from operating-system randomness. */
export function generateKey(): WotsKey {
  // eslint-disable-next-line @typescript-eslint/no-var-requires
  const { randomBytes } = require("crypto");
  return keyFromSeed(randomBytes(32));
}

/**
 * Split a 32-byte digest into its 34 chunk values.
 *
 * The checksum runs opposite the message: raising a message chunk lowers the
 * checksum. That is what stops somebody walking a signature forward into a
 * forgery, and it is exactly what solana-winternitz v0.1.0 and v0.1.1 left
 * out.
 */
export function chunks(msg: Buffer): number[] {
  if (msg.length !== 32) throw new Error("message digest must be 32 bytes");
  const out: number[] = new Array(CHUNKS).fill(0);
  let checksum = 0;

  for (let i = 0; i < CHUNKS_MSG; i++) {
    out[i] = msg[i];
    checksum += W - msg[i];
  }

  out[CHUNKS_MSG] = (checksum >> 8) & 0xff;
  out[CHUNKS_MSG + 1] = checksum & 0xff;
  return out;
}

/**
 * Sign a 32-byte digest. Returns 1088 bytes.
 *
 * ONE USE ONLY. After this, the key is burned.
 */
export function sign(key: WotsKey, msg: Buffer): Buffer {
  const c = chunks(msg);
  const parts: Buffer[] = [];
  for (let i = 0; i < CHUNKS; i++) {
    parts.push(hashN(key.sk[i], W - c[i]));
  }
  return Buffer.concat(parts);
}

/** Recover the public-key hash a signature implies. Mirrors the program. */
export function recoverPkHash(msg: Buffer, sig: Buffer): Buffer | null {
  if (sig.length !== SIG_LEN) return null;
  const c = chunks(msg);
  const parts: Buffer[] = [];
  for (let i = 0; i < CHUNKS; i++) {
    parts.push(hashN(sig.subarray(i * HASH_LEN, (i + 1) * HASH_LEN), c[i]));
  }
  return sha256(Buffer.concat(parts));
}

/** Check a signature locally before paying to send it on-chain. */
export function verify(pkHash: Buffer, msg: Buffer, sig: Buffer): boolean {
  const recovered = recoverPkHash(msg, sig);
  return recovered !== null && recovered.equals(pkHash);
}

/**
 * Build the digest a withdrawal commits to.
 *
 * Must match `withdrawal_digest` in the Rust program byte for byte, or the
 * program will reject every signature you produce.
 *
 * `vault` and `destination` are 32-byte public keys.
 */
export function withdrawalDigest(params: {
  vault: Buffer | { toBuffer(): Buffer };
  nonce: bigint | number;
  destination: Buffer | { toBuffer(): Buffer };
  amount: bigint | number;
  nextPkHash: Buffer;
}): Buffer {
  const vault = Buffer.isBuffer(params.vault) ? params.vault : params.vault.toBuffer();
  const destination = Buffer.isBuffer(params.destination)
    ? params.destination
    : params.destination.toBuffer();

  if (vault.length !== 32) throw new Error("vault must be a 32-byte key");
  if (destination.length !== 32) throw new Error("destination must be a 32-byte key");
  if (params.nextPkHash.length !== 32) throw new Error("nextPkHash must be 32 bytes");

  return sha256(
    DOMAIN,
    vault,
    u64le(params.nonce),
    destination,
    u64le(params.amount),
    params.nextPkHash
  );
}

/**
 * Cut a 1088-byte signature into pieces that fit in a transaction.
 *
 * A Solana transaction tops out at 1232 bytes including signatures,
 * accounts and instruction overhead, so the signature cannot go up in one
 * go. 256 bytes a time leaves comfortable headroom: 1088 = 4 x 256 + 64,
 * so five uploads.
 */
export function sliceSignature(sig: Buffer, size = 256): { offset: number; data: Buffer }[] {
  if (sig.length !== SIG_LEN) throw new Error(`signature must be ${SIG_LEN} bytes`);
  const out: { offset: number; data: Buffer }[] = [];
  for (let offset = 0; offset < sig.length; offset += size) {
    out.push({ offset, data: sig.subarray(offset, Math.min(offset + size, sig.length)) });
  }
  return out;
}
