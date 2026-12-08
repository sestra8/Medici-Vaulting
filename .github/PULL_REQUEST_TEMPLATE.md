## What this changes

<!-- Why, not what. The diff already says what. -->

## What I verified

<!-- Concretely. "I ran npm test and all 12 passed" is a real answer.
     "I rendered the page and looked at it" is a real answer.
     "Should work" is not. -->

## What I did not check

<!-- An honest gap here is more useful than a confident claim that turns out
     to be wrong. "I did not deploy to devnet" is a perfectly good line. -->

## Checklist

- [ ] If I touched `winternitz.rs` **or** `app/winternitz.ts`, I changed both
      and regenerated vectors: `cargo run --example vectors > tests/vectors.json`
- [ ] `npm test` passes (12 tests)
- [ ] A change to signing, key handling or the vault state machine has a test
      that fails before this change and passes after
- [ ] No new dependency, framework or build step
- [ ] Nothing I wrote calls this safe, protected or guaranteed
- [ ] If this is a security fix, it went through
      [private reporting](https://github.com/sestra8/Medici-Vaulting/security/advisories/new) first
