# How the vault works, in plain English

No maths background needed. If you can follow a story about padlocks, you can
follow this.

---

## The problem

Every Solana account today is locked with the same kind of lock, called
**Ed25519**. It is a very good lock. But it belongs to a family of locks that
a big enough quantum computer is expected to pick — not by guessing, but by
running a known procedure called Shor's algorithm that goes straight to the
answer.

Nobody has built that computer yet. The US standards body (NIST) has still
put dates on the calendar: this family of locks is **deprecated after 2030**
and **not allowed after 2035**.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  WHY THAT MATTERS BEFORE 2030                                │
 │                                                              │
 │  "Harvest now, decrypt later." Everything on a blockchain    │
 │  is public and permanent. Somebody can copy the chain today  │
 │  and sit on it. If a quantum computer arrives in 2033, they  │
 │  go back and pick the locks on everything that was ever      │
 │  sitting there.                                              │
 │                                                              │
 │  So a vault meant to hold value into the 2030s has to be     │
 │  built with a different lock *now*. Not later.               │
 └──────────────────────────────────────────────────────────────┘
```

---

## The different lock

Our lock is made from a **hash function** — SHA-256, the same one Bitcoin
uses. A hash function is a one-way street:

```
   "hello"  ──hash──▶  2cf24dba5fb0a30e...        easy
   "hello"  ◀──???──   2cf24dba5fb0a30e...        nobody knows how
```

Easy forwards. Nobody knows how to go backwards.

Quantum computers *do* help a bit here — an algorithm called Grover's makes
guessing roughly twice as fast, in terms of bits. But twice as fast is
nothing like Shor's, which goes straight to the answer. SHA-256 has 256 bits
of strength; halve it and you still have 128 bits, which is the level NIST
says is enough.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  Shor's algorithm:   breaks elliptic-curve locks outright    │
 │  Grover's algorithm: makes hash guessing 2x faster in bits   │
 │                                                              │
 │  That gap is the entire reason this vault exists.            │
 └──────────────────────────────────────────────────────────────┘
```

---

## How you sign with a hash

Here is the whole trick.

**Making the key.** Pick 34 random secret numbers. For each one, hash it 255
times. Those 34 results are your **public key** — you can publish them, since
nobody can hash backwards to find your secrets.

```
  secret #1  ──hash x255──▶  public #1     ← publish this
  secret #2  ──hash x255──▶  public #2     ← publish this
     ...                        ...
  secret #34 ──hash x255──▶  public #34    ← publish this
```

**Signing.** Turn your message into 34 numbers between 0 and 255 (details
below). For each position, instead of hashing 255 times, hash **fewer**
times — by exactly that number.

Say position 1's number is 10. You hash your secret 245 times instead of 255,
and publish that. It is a value nobody could produce, because only you know
the starting secret.

**Checking.** Anyone can take what you published and hash it the remaining 10
times. If they land exactly on public #1, your signature was real.

```
  secret #1 ──245 hashes──▶ [your signature] ──10 more──▶ public #1 ✓
                                               ↑
                               anyone can do this part
```

That is it. No elliptic curves, no exotic mathematics. Just hashing, counted
carefully.

---

## Why the key only works once

Look again at what signing does: it hands out a value that is *partway along*
each chain.

Sign one message, and someone learns the chain at position 245. Fine.

Sign a *second*, different message with the same key, and they learn position
230 on that chain too — and now they have two points on every chain. Combine
them and they can reach places you never authorised. In short order they can
build a signature for a message **you never agreed to**, and empty the vault.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  ONE SIGNATURE PER KEY. EVER.                                │
 │                                                              │
 │  Like a match. Strike it once and it is spent.               │
 │                                                              │
 │  This is not a bug we need to fix, and not a corner we cut.  │
 │  It is how the scheme works, and the vault is designed       │
 │  around it rather than pretending otherwise.                 │
 └──────────────────────────────────────────────────────────────┘
```

So the program keeps a flag. The moment a vault accepts one valid signature,
it sets `spent = true` and will never accept another. Not a second one, not
ever.

---

## So how do you spend twice?

You do not. You use a **new vault each time**, and the program does the
handover for you, in one atomic step.

```
  VAULT #1  (key A)                 VAULT #2  (key B)
  holds 10 SOL                      empty
       │
       │  you sign ONE withdrawal with key A, which says:
       │     "pay 3 SOL to Bob,
       │      and put the rest behind key B"
       ▼
  VAULT #1  (key A)                 VAULT #2  (key B)
  SPENT, empty    ──── 7 SOL ────▶  holds 7 SOL
       │
       └── 3 SOL ──▶ Bob
```

Both halves are inside the one signature, so they happen together or not at
all. There is never a moment where money sits behind a key that has already
been used.

This is why `npm run keygen` matters: **you make the next key before you spend
the current one**, because the withdrawal has to name its successor.

---

## The part that is easy to get wrong

Remember that signing means hashing *fewer* times than the full 255. Here is
the hole that creates.

Suppose position 1's number is 10, so you published the chain at step 245.
Anyone who sees it can hash it **forward** — one more step, ten more steps,
whatever. So they can produce the correct signature value for position 1
being 11, or 12, or 50.

They can do that for every position. Which means they could claim a
completely different message — as long as every one of its 34 numbers is
**bigger** than yours.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  THIS IS A REAL BUG THAT REALLY SHIPPED                      │
 │                                                              │
 │  The solana-winternitz library, versions 0.1.0 and 0.1.1,    │
 │  left out the fix described below. Signatures made with      │
 │  those versions were forgeable. Versions 0.2.0 and 0.3.0     │
 │  corrected it, but the broken versions are still             │
 │  downloadable — so anyone who built on them earlier needs    │
 │  to check what they are actually running.                    │
 └──────────────────────────────────────────────────────────────┘
```

**The fix: a checksum that runs the other way.**

Two of the 34 numbers are not part of your message at all. They hold a
checksum: add up `(255 − number)` across all 32 message numbers.

The point is the direction. Make a message number **bigger**, and the checksum
gets **smaller**. And a smaller number means the attacker needs the chain
hashed *fewer* times — which means hashing **backward**. Which is the one
thing nobody can do.

```
  attacker raises a message number   ──▶  checksum must go DOWN
  going down a chain                 ──▶  requires hashing backward
  hashing backward                   ──▶  impossible
```

Every possible forgery runs into that wall. That is the whole security
argument, and it is why those two extra numbers are not optional.

There is a test that re-creates this exact attack and checks our version
refuses it, in both languages:

- Rust: `forward_walking_forgery_is_rejected`
- TypeScript: `the checksum blocks the forward-walking forgery`

---

## Why the signature arrives in pieces

34 positions × 32 bytes each = **1088 bytes**.

A Solana transaction cannot exceed **1232 bytes** total, and that has to
include the account list and instruction overhead too. So the signature will
not fit in one go.

The vault handles it in two stages:

1. **Declare the terms first.** Amount, destination, successor key. Written
   on-chain before a single signature byte is revealed.
2. **Then upload the signature** across five transactions.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  WHY THAT ORDER MATTERS                                      │
 │                                                              │
 │  Someone is watching the chain and sees your first chunk     │
 │  of signature appear. Can they do anything with it?          │
 │                                                              │
 │  No — because the terms were already fixed, and a signature  │
 │  is only valid for the exact terms it was made for. A        │
 │  partial signature for "pay Bob 3 SOL" is worthless for      │
 │  "pay Mallory 10 SOL". There is nothing to steal.            │
 │                                                              │
 │  Had we uploaded the signature first and the terms second,   │
 │  that would be a very different story.                       │
 └──────────────────────────────────────────────────────────────┘
```

---

## What this vault does *not* protect you from

Worth being blunt, because "quantum-safe" gets used as if it means "safe".

- **Losing your seed.** The 32-byte seed in `keys/` is the whole key. Lose it,
  the money is gone. Someone copies it, the money is theirs.
- **Signing the wrong thing.** If you are tricked into signing "pay Mallory
  everything", the vault does exactly as instructed. This is the Bybit
  failure: in February 2025 roughly $1.5 billion left because the *screen*
  lied about what was being signed. Experienced people, hardware wallets,
  multisig, correct process — and the transaction they approved was not the
  one they saw. The lock was never the problem.
- **Bugs in this code.** It has not been audited. That is the single biggest
  risk here, and it is why this is devnet-only until an outside auditor has
  gone through it.
- **Everything that is not the signature.** Your laptop, your backups, who
  you trust.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  A quantum-safe lock on a door you open for the wrong        │
 │  person is just a very expensive door.                       │
 └──────────────────────────────────────────────────────────────┘
```

---

## Want to read the actual code?

It is short and commented to be read:

| File | What is in it |
|---|---|
| `programs/medici-vault/src/winternitz.rs` | The lock. ~130 lines plus tests. |
| `programs/medici-vault/src/lib.rs` | The five things a vault can do. |
| `app/winternitz.ts` | The same lock in JavaScript, for your laptop. |
