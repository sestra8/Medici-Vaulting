# Medici-Vaulting

[![tests](https://github.com/sestra8/Medici-Vaulting/actions/workflows/test.yml/badge.svg)](https://github.com/sestra8/Medici-Vaulting/actions/workflows/test.yml)

A post-quantum vault for SOL on Solana, guarded by Winternitz one-time
signatures over SHA-256.

> **Status: unaudited. Devnet only. Do not put real funds behind this.**

**→ [MANUAL.md](MANUAL.md)** is the whole thing in one document: installing it
on a Mac assuming nothing, your wallet and free test SOL, building and
deploying, every command with what success looks like, testing all seven vault
functions, the weekly schedule, and what every error means.

---

## Why

Solana accounts are protected by Ed25519, an elliptic-curve signature scheme.
A large quantum computer running Shor's algorithm is expected to break that
whole family. NIST IR 8547 puts dates on it: deprecated after 2030,
disallowed after 2035.

Winternitz signatures are built only out of a hash function. The best known
quantum attack on a hash is Grover's algorithm, which merely halves the
security level — so SHA-256 still gives 128 bits of post-quantum security,
which is the level NIST targets.

The trade-off is that a Winternitz key signs **exactly once**. This vault is
built around that constraint rather than fighting it: every withdrawal burns
the vault and sweeps the remainder into a successor vault with a fresh key, in
the same instruction.

## How it works, in five steps

```
  init_vault        a vault is created, committing to one Winternitz key
       |
    deposit         SOL goes in (anyone may deposit)
       |
  open_withdraw     the terms are fixed: amount, destination, successor key
       |
upload_signature    the 1088-byte signature arrives across five transactions,
       |            because it does not fit in one
       |
 execute_withdraw   the signature is checked on-chain, the destination is
                    paid, the vault is marked spent forever, and the leftover
                    moves into a brand new vault with a brand new key
```

Fixing the terms *before* any signature byte is revealed is what makes the
multi-transaction upload safe: a signature over those terms is worthless for
any other terms, so a watcher who sees the first chunk arrive cannot redirect
the payment.

## Parameters

| | |
|---|---|
| Hash | SHA-256 (native `sol_sha256` syscall) |
| Winternitz `w` | 8 bits per chunk, chain length 255 |
| Message chunks | 32 |
| Checksum chunks | 2 |
| Signature size | 1088 bytes |
| Post-quantum security | 128-bit (Grover-adjusted) |

### Why the checksum is not optional

Signing chunk `i` with value `v` reveals `H^(255-v)(sk[i])`. Anyone holding
that can hash it **forward**, so they get the signature for any *larger* value
free. Without a checksum, one signature forges any message whose every chunk
is larger — which is exactly the flaw that made `solana-winternitz` v0.1.0 and
v0.1.1 forgeable.

The checksum sums `(255 - chunk)`, so raising a message chunk **lowers** it.
Every forgery therefore needs a hash run backward somewhere, which is a
preimage attack. `forward_walking_forgery_is_rejected` in
`programs/medici-vault/src/winternitz.rs` re-creates that exact attack and
checks it fails.

## Running it

```bash
npm install
npm test          # crypto tests: no chain, no validator, under a second
npm run site      # the explainer page at http://localhost:8080
```

`npm run site` serves `site/index.html`, a single self-contained page that
explains the whole project at two reading levels, runs the Watch Desk with
working filters, scores the ten gates live, and computes real SHA-256 in the
browser so you can watch the Winternitz checksum move against the message
chunks. It needs no packages and no chain.

```bash
anchor build
anchor keys sync && anchor build
anchor deploy --provider.cluster devnet
anchor run chain  # the full on-chain walkthrough
```

`npm test` needs nothing but Node 22+. Everything else needs the full Solana
toolchain — see [START-HERE.md](START-HERE.md).

## Layout

```
programs/medici-vault/src/
  lib.rs            instructions and account validation
  winternitz.rs     the signature scheme + its unit tests
  state.rs          account layouts
  errors.rs
app/winternitz.ts   the same scheme, client side
site/index.html     the explainer page: live hash demo, Watch Desk,
                    readiness calculator, blackout plan
scripts/
  new-key.ts        generate a one-time key
  serve.ts          serve the explainer page on localhost, no deps
tests/
  winternitz.test.ts    crypto tests, incl. Rust/TS agreement
  vault.integration.ts  the on-chain walkthrough
  vectors.json          cross-language test vectors
docs/
  WHERE-TO-GET-KEYS.md        wallets, faucets, the three kinds of key
  HOW-THE-VAULT-WORKS.md      the scheme in plain English
.github/workflows/test.yml    CI: both test suites + cross-language agreement
```

This repository is public and holds the code, the tests and the explainer
site. Operating and continuity documents are kept out of it on purpose —
the continuity runbook describes how keys are held, which is a map for
anyone planning to take them.

### The Rust and the TypeScript must agree

Both sides implement the same scheme. If they ever drift, a client could
commit a public key it can never produce a valid signature for — funds in,
nothing out, permanently.

`tests/vectors.json` is generated by the Rust
(`cargo run --example vectors`) and checked by the TypeScript tests. A drift
fails the build instead of locking a vault.

## Toolchain

Pinned, because Anchor 1.x was a breaking release:

| | |
|---|---|
| Anchor | 1.2.2 |
| Solana CLI | 3.1.10 |
| Rust | 1.97+ |
| Node | 22+ |

Notable Anchor 1.x changes this code already accounts for: the TypeScript
package is `@anchor-lang/core` (not `@coral-xyz/anchor`), `CpiContext::new`
takes a `Pubkey` rather than an `AccountInfo`, and
`anchor_lang::solana_program::hash` is gone — SHA-256 now comes from the
`solana-sha256-hasher` crate.

## What is not done

- Not audited by anyone outside this project
- SOL only; no SPL token support
- No front end
- No key-rotation tooling beyond `scripts/new-key.ts`
- Worst-case verification is roughly 820k compute units, so
  `execute_withdraw` needs an explicit compute-budget bump (the integration
  test sets 1.4M)

## Licence

Apache-2.0

## Shorts

`tools/shorts/` renders vertical 1080×1920 H.264 video from an HTML
template, for YouTube Shorts and the like.

```bash
python3 tools/shorts/render.py out/short.mp4 --fps 30
```

The animation is driven by `seek(t)` rather than by the clock, so rendering
is deterministic: the same source always produces the same frames, and a
short can be regenerated after a copy change instead of being re-edited.
The figures on screen are computed by the page from a real SHA-256 digest,
so they are the real values rather than a mock-up.

Needs `playwright` (chromium) and `ffmpeg` with `libx264`.
