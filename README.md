<div align="center">

<img src="site/art/banner.svg" width="620" alt="The six Medici palle set on orbital tracks about a common focus">

# Medici Vaulting

**A post-quantum vault for SOL, guarded by Winternitz one-time signatures over SHA-256.**

[![tests](https://github.com/sestra8/Medici-Vaulting/actions/workflows/test.yml/badge.svg)](https://github.com/sestra8/Medici-Vaulting/actions/workflows/test.yml)
[![licence](https://img.shields.io/badge/licence-Apache--2.0-blue)](LICENSE)
[![status](https://img.shields.io/badge/status-unaudited%20·%20devnet%20only-d4a03c)](SECURITY.md)
[![readiness](https://img.shields.io/badge/our%20own%20score-30%2F100-dd5f52)](#our-own-score)

</div>

> [!WARNING]
> **Unaudited. Devnet only. Never deployed to mainnet. Do not put real funds
> behind this.** No third party has reviewed this code. Against our own ten
> gates this project scores **30 out of 100**, and we publish that number
> rather than hide it. See [SECURITY.md](SECURITY.md).

---

The Medici bank's advantage was never that it had the most money. It was
double-entry bookkeeping, the *lettera di cambio*, and branch ledgers
reconciled against a central book — instruments that made counterparty risk
legible, so value could move between cities without moving metal.

This is an instrument in that sense. It does not hold your funds, promise you
a return, or make your token safe. It narrows one specific failure and
publishes exactly how.

---

## What this is

Solana accounts are secured by Ed25519, an elliptic-curve scheme. A large
quantum computer running Shor's algorithm is expected to break that whole
family. NIST IR 8547 puts dates on it: **deprecated after 2030, disallowed
after 2035.**

Winternitz signatures are built out of a hash function and nothing else. The
best known quantum attack on a hash is Grover's algorithm, which merely halves
the security level — so SHA-256 still leaves **128 bits** of post-quantum
security, the level NIST targets.

The trade-off is that a Winternitz key signs **exactly once**. This vault is
built around that constraint rather than fighting it: every withdrawal burns
the key and sweeps the remainder to a successor vault with a fresh one, in the
same instruction.

---

## Run it

Three ways in, from fastest to most complete.

### 1. In a browser — any device, nothing to install

`site/console.html` runs the entire signature scheme and every vault
instruction client-side on real SHA-256, and shows each of 24 checks passing
or failing. It is one self-contained file with no framework, no build and no
network calls.

Download that one file and open it, or serve the site locally:

```bash
npm install
npm run site        # http://localhost:8080
```

This works on a phone. It is also the honest way to check the claims on the
site without taking anyone's word for them.

### 2. In Codespaces — the full toolchain, from any device including a phone

Press **`.`** on this repository, or **Code → Codespaces → Create codespace**.
You get a Linux machine with Rust and Node already installed, in a browser tab,
on whatever you are holding.

```bash
npm test                               # 12 tests, ~0.4s
npm run site                           # port 8080 forwards automatically
bash .devcontainer/install-solana.sh   # only if you want to build the program
```

The Solana CLI and Anchor are deliberately **not** in the container image —
installing them takes 10–20 minutes and most work here does not need them.

### 3. Locally

```bash
git clone https://github.com/sestra8/Medici-Vaulting.git
cd Medici-Vaulting
npm install
npm run doctor      # 10 environment checks; names exactly what is missing
npm test
```

**[MANUAL.md](MANUAL.md) is the whole thing in one document** — installing from
nothing, getting a wallet and free test SOL, building, deploying, exercising
all seven vault instructions, and what every error message means.

---

## What runs where

| | 12 signature tests | Site + test console | Build & deploy the program |
|---|:---:|:---:|:---:|
| **macOS** — Apple Silicon or Intel | yes | yes | yes |
| **Linux** | yes | yes | yes |
| **Windows 11** | yes | yes | yes, **inside WSL2** |
| **iPhone / iPad / Android** | via Codespaces | yes, directly in the browser | via Codespaces |
| **Chromebook** | via Codespaces | yes | via Codespaces |

Notes, stated rather than glossed over:

- **Windows.** The Solana and Anchor toolchain is Unix-only in practice. Run it
  under WSL2 (`wsl --install`, then follow the Linux path inside it). The tests,
  the site and the console all run fine on native Windows with Node alone.
- **Phones and tablets.** Nothing compiles Rust on a phone. What a phone *can*
  do is open the test console, which is a real check and not a demo, and drive
  a Codespace in a browser tab — which is a full Linux machine, so everything
  works there.
- **8GB Macs.** `anchor build` is memory-hungry. Close everything else; the
  first build takes a while and then caches.

---

## How it works, in five steps

1. **A key is a pile of hashes.** 34 random 32-byte secrets. The public key is
   each secret hashed 255 times, and the hash of all of that is what the chain
   stores.
2. **A signature reveals partial chains.** The message digest is cut into 32
   chunks of one byte. Chunk *i* releases secret *i* hashed *value* times.
3. **A verifier walks each chain the rest of the way** and rebuilds the public
   key. If it matches, the signature holds.
4. **Two chunks of checksum stop the obvious forgery.** Signature elements can
   always be walked *forward*, so without a checksum one signature forges any
   message whose chunks all dominate it. Raising a message chunk lowers the
   checksum, so every forgery needs a preimage. [A published Winternitz crate
   shipped without this and was forgeable.](SECURITY.md#the-known-dangerous-parts)
5. **The key is then dead.** `spent` is set on first withdrawal and the
   remainder sweeps to a successor vault with a fresh key, in the same
   instruction.

### Parameters

| | |
|---|---|
| Hash | SHA-256 |
| Winternitz parameter *w* | 8 bits (255 hashes per chain) |
| Chunks | 32 message + 2 checksum = **34** |
| Signature size | **1,088 bytes** (34 × 32) |
| Post-quantum security | 128 bits after Grover |

1,088 bytes does not fit in one Solana transaction — the limit is 1,232 bytes
including accounts and overhead — so a signature is uploaded in **five slices**
and verified on the sixth instruction.

---

## Our own score

The ten gates are a published instrument, and it would be strange to hand out
a checklist and never stand on it. Scored against our own:

| # | Gate | Points | Us |
|---|---|---:|---|
| 1 | Minting switched off | 8 | ✗ |
| 2 | Freezing switched off | 7 | ✗ |
| 3 | No hidden token mover | 8 | ✗ |
| 4 | Liquidity locked | 6 | ✗ |
| 5 | Top 10 holders under 35% | 6 | ✗ |
| 6 | Upgrades behind a time lock | 12 | ✗ |
| 7 | Live code matches an outside audit | 11 | ✗ |
| 8 | Signers are separate people | 6 | ✗ |
| 9 | Signing setup reviewed | 6 | ✗ |
| 10 | Quantum key plan on file | 30 | **✓** |
| | **Total** | **30 / 100** | |

Five of those need a token, and no token has been launched. They score zero
rather than being waived, because waiving a gate inflates a score and not
inflating is the only thing the instrument is for.

**[Dispute a gate →](https://github.com/sestra8/Medici-Vaulting/issues/new?template=gate_dispute.yml)**

---

## Layout

```
programs/medici-vault/src/
  winternitz.rs      the signature scheme + 6 unit tests
  lib.rs             7 instructions: init, deposit, open, upload,
                     execute, cancel, close
  state.rs errors.rs
  examples/vectors.rs  generates the cross-language test vectors

app/winternitz.ts    the TypeScript mirror — must agree byte for byte
tests/
  vectors.json       committed output of the Rust generator
  winternitz.test.ts 12 tests, enforce the two agree
  vault.integration.ts

scripts/
  doctor.ts          10 environment checks
  new-key.ts         generate a vault key
  serve.ts           zero-dependency static server

site/
  index.html         the case
  launchpad.html     the launchpad interface
  console.html       the browser test console — 24 live checks
  art/               six engraved plates, hand-authored SVG

.devcontainer/       Codespaces: Rust + Node, Solana on demand
MANUAL.md            install → deploy → test, assuming nothing
```

### The Rust and the TypeScript must agree

`examples/vectors.rs` generates; `winternitz.test.ts` reproduces exactly; CI
fails if they diverge. Change one implementation and you change both, in the
same commit:

```bash
cargo run --example vectors > tests/vectors.json
npm test
```

---

## Toolchain

Pinned, because Anchor 1.x was a breaking release:

| | |
|---|---|
| Anchor | 1.2.2 |
| Solana CLI | 3.1.10 |
| Rust | 1.97+ |
| Node | 22+ |

Anchor 1.x changes this code already accounts for: the TypeScript package is
`@anchor-lang/core` (not `@coral-xyz/anchor`), `CpiContext::new` takes a
`Pubkey` rather than an `AccountInfo`, and `anchor_lang::solana_program::hash`
is gone — SHA-256 now comes from the `solana-sha256-hasher` crate.

> `solana airdrop` returns **HTTP 410** on devnet and the CLI misreports it as
> a rate limit. Use a web faucet. Most tutorials still tell you otherwise.

---

## What is not done

- **Never deployed to any chain**, including devnet. Tested locally and
  nowhere else.
- Not audited by anyone outside this project
- One maintainer, so no second signer — a real single point of failure that no
  wording fixes
- SOL only; no SPL token support
- The retrofit path for existing tokens is designed and **not built**
- No key-rotation tooling beyond `scripts/new-key.ts`
- Worst-case verification is ~820k compute units, so `execute_withdraw` needs
  an explicit compute-budget bump (the integration test sets 1.4M)

---

## Contributing

The most valuable contribution is a demonstration that part of this is wrong.
See [CONTRIBUTING.md](CONTRIBUTING.md), and
[SECURITY.md](SECURITY.md) first if it could move funds.

## Licence

[Apache-2.0](LICENSE). The vault spec is published so it can be copied,
broken, and built on.
