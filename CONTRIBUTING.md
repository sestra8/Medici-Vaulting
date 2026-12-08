# Contributing

The most valuable contribution to this project is a demonstration that part of
it is wrong.

## Before anything else

Read [SECURITY.md](SECURITY.md). If what you found could be used to take funds
or forge a signature, it goes through private reporting, not a pull request.

## Three kinds of contribution, in order of usefulness

**1. Break the cryptography.** A failing test is worth more than an opinion. If
you can forge a signature, spend a one-time key twice, or make the Rust and the
TypeScript disagree on a single input, that is the contribution this project
most needs.

**2. Dispute a gate.** The ten gates are a published instrument and we score
ourselves with them in public. If a gate is wrong, weighted wrong, or gameable,
open an issue using the **Gate dispute** template. "Your scoring is wrong and
here is why" is a welcome issue, including when it is about our own 30/100.

**3. Fix the writing.** Any sentence on the site that overstates what this does
is a bug. We have a rule that the word *safe* is never used as a promise. If
you find a place where we broke our own rule, that is worth an issue.

## Running it

See [MANUAL.md](MANUAL.md). The short version:

```bash
npm install
npm run doctor     # checks your environment, names what is missing
npm test           # 12 tests, no toolchain needed beyond Node
```

`npm test` runs the signature scheme against committed cross-language vectors
and needs nothing but Node 22+. You do not need Rust, Solana or Anchor to
contribute to the TypeScript side or the site.

## The rule that matters

**The Rust and the TypeScript must agree, byte for byte.**

`programs/medici-vault/examples/vectors.rs` is the generator.
`tests/winternitz.test.ts` reproduces its output exactly. CI fails if they
diverge.

If you change anything in `winternitz.rs` or `app/winternitz.ts`:

```bash
cargo run --example vectors > tests/vectors.json
npm test
```

Both sides, in the same commit, or neither. A change to one implementation
alone will be asked to come back with the other.

## Pull requests

- One idea per pull request.
- A change to signing, key handling or the vault state machine needs a test
  that fails before it and passes after.
- Say what you verified and how. "I ran it and looked at the output" is a real
  answer and a good one. "Should work" is not.
- Say plainly what you did **not** check. An honest gap is more useful than a
  confident claim that turns out to be wrong.

Commits are written in plain English, explaining why rather than what. The
diff already says what.

## Style

Rust: `cargo fmt`. TypeScript: two-space indent, no semicolon religion, no
build step — the tests run the `.ts` directly via Node's type stripping.

The site is hand-written HTML with the CSS and the script inline, one file per
page, no framework and no build. Keep it that way. It is a page about not
trusting things you cannot read.

## What will be turned down

- A dependency added to do something small
- A framework or build step for the site
- Any wording that calls this safe, protected, guaranteed, or unhackable
- A feature that takes custody of anyone's funds
- Marketing copy

## Licence

Contributions are made under Apache-2.0, the same licence as the project.
