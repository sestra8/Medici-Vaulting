# Security policy

This project is a vault. If it is wrong, people lose money. So the most
useful thing anyone can do here is break it and tell us.

## Status, stated plainly

**Unaudited. Devnet only. Never deployed to mainnet. Do not put real funds
behind this.**

No third party has reviewed this code. The author is one person. Against our
own ten gates, this project scores **30 out of 100** — we publish that number
rather than hide it, and seven of the ten failures are security failures.

Treat everything here as a working draft that happens to pass its own tests.

## Reporting a vulnerability

**Use GitHub's private vulnerability reporting.** Go to the
[Security tab](https://github.com/sestra8/Medici-Vaulting/security/advisories/new)
and open a draft advisory. That keeps the report private between you and the
maintainer until there is a fix.

Please do **not** open a public issue for anything that could be used to take
funds or forge a signature.

If private reporting is unavailable to you, open a public issue saying only
*"security report, please open a private channel"* — with no detail — and you
will get one.

### What helps

A report is far easier to act on with:

- the commit SHA you were looking at
- which component — `winternitz.rs`, `lib.rs`, `app/winternitz.ts`, the site
- what an attacker gains, concretely: forge a signature, spend twice, drain a
  vault, lock funds permanently, deny service
- a failing test, a transcript, or the exact inputs, if you have them

A plausible-sounding description with no reproduction is still worth sending.
A theory we can check beats a bug we never hear about.

### What you can expect

This is an unfunded project run by one person, so the honest commitment is
small and we would rather state it accurately than promise a response time we
cannot hold:

| | |
|---|---|
| First reply | within 7 days |
| Assessment | within 30 days |
| Fix or public writeup | no date promised |
| Payment | **none — there is no bug bounty** |
| Credit | yes, named in the advisory and the commit, if you want it |

There is no money behind this project, so there is no bounty and it would be
dishonest to imply otherwise. If that changes, this file changes with it.

## Scope

**In scope** — anything that breaks the cryptography or the vault's rules:

- forging a Winternitz signature, including by walking signature elements
  forward past the checksum
- spending a one-time key more than once
- the Rust and TypeScript implementations disagreeing on any input
- moving funds to a destination the signer did not authorise
- permanently locking funds that should be recoverable
- a successor vault that does not receive the remainder

**Out of scope** — real, but not this project's bugs:

- the site's content, wording, or claims (open a normal issue — we want those
  too, just not here)
- anything requiring the attacker to already hold the seed
- denial of service against a public RPC endpoint
- Solana, Anchor, or `solana-sha256-hasher` bugs — report those upstream
- the fact that it is unaudited, which is already disclosed above

## The known-dangerous parts

Rather than make you hunt, here is where we think the risk actually sits:

1. **The checksum in `winternitz.rs`.** It is the only thing preventing a
   forward-walking forgery. A published Winternitz crate shipped without a
   correct one and was forgeable. `forward_walking_forgery_is_rejected` is the
   test that guards this; if you can make it pass while forging, tell us.
2. **The one-time constraint.** `spent` is set on first withdrawal and the
   remainder sweeps to a successor vault in the same instruction. Any path that
   separates those two is a double-spend.
3. **The digest.** `withdrawal_digest` binds vault, nonce, destination, amount
   and the next public-key hash. Anything it fails to bind is substitutable.
4. **Cross-language drift.** `programs/medici-vault/examples/vectors.rs`
   generates vectors that `tests/winternitz.test.ts` must reproduce exactly. CI
   fails if they diverge. A gap in vector coverage is a real finding.
5. **Compute budget.** Worst-case verification is roughly 820k compute units.
   An input that pushes it past the limit is a denial-of-service finding.

## What this project does not claim

Hash-based signatures remove **one** attack: an adversary with a large quantum
computer deriving a private key from a public key. That attack is real and it
is coming.

It is not the attack that empties most wallets today. Phishing, a hot key on a
networked laptop, a malicious program upgrade, and a signing screen that
displays one transaction and signs another are all untouched by better
mathematics. Nothing here should be described as making a token safe.
