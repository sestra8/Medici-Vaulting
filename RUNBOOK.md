# The Runbook

Everything you run, when you run it, what "it worked" looks like, and what
to do when it doesn't.

Keep this open while you work. You are not expected to remember any of it.

---

# PART 1 — THE SCHEDULE

## Right now, once: about 3 hours

This is the only big block of time in the whole plan. After this, it is an
hour a week.

| Step | What | How long |
|---|---|---|
| 1 | Install Node, Rust, Solana, Anchor (START-HERE steps 1–7) | 2 hours, mostly waiting |
| 2 | Make a wallet, get free test SOL | 10 min |
| 3 | `npm run doctor` until everything says ok | 5 min |
| 4 | Build and deploy to devnet | 30 min |
| 5 | Run the on-chain test and watch it pass | 10 min |

```
 ┌──────────────────────────────────────────────────────────────┐
 │  START IT WHEN YOU HAVE A FREE AFTERNOON.                    │
 │                                                              │
 │  Most of the time is your Mac compiling while you do         │
 │  something else. But do not start it with 20 minutes free    │
 │  and a meeting coming — step 1 alone can run 25 minutes      │
 │  and you want to be there when it finishes.                  │
 │                                                              │
 │  Close Chrome and Slack first. 8 GB is tight for this.       │
 └──────────────────────────────────────────────────────────────┘
```

## Every Monday: 45 minutes — the Watch Desk

This is the heartbeat. Everything else can slip a week. This should not.

| | What | Who |
|---|---|---|
| 1 | Agents read the week's sources and draft a brief | Them |
| 2 | **You read the draft and open the source it cites** | **You, 20 min** |
| 3 | Check: does the source actually say that? | **You, 10 min** |
| 4 | Sign it, or send it back | **You, 5 min** |
| 5 | Agents draft the posts | Them |
| 6 | Skim, approve | **You, 10 min** |

```
 ┌──────────────────────────────────────────────────────────────┐
 │  IF NOTHING HAPPENED, PUBLISH THAT.                          │
 │                                                              │
 │  "Quiet week. We checked these 14 sources, nothing moved.    │
 │  Here is what we were watching for."                         │
 │                                                              │
 │  That post gets no likes and it is one of the most           │
 │  valuable things you will ever publish. A desk that only     │
 │  appears during a crisis is chasing attention. A desk with   │
 │  a steady rhythm is doing a job — and the rhythm is what     │
 │  makes it mean something when you do break silence.          │
 └──────────────────────────────────────────────────────────────┘
```

## First Sunday of the month: 1 hour

| What | Why |
|---|---|
| `npm run doctor` | Catches toolchain drift before it bites you mid-task |
| `npm test` | Confirms nothing rotted |
| Deadline sweep — what falls due in 14 days | The tracker sheet |
| Check the vault keys you have live | Which are used, which are next |

## Every quarter: 2 hours

| What | Why |
|---|---|
| Read back a quarter of briefs | Did the hedging survive? Did anything drift toward "safe"? |
| Check any brief about someone who paid you | Did it get softer? Be honest. |
| Re-check pinned versions (Anchor, Solana) | They move |
| Re-read what the site claims | Is every sentence still true? |

## When it happens

| Event | You do | Within |
|---|---|---|
| Something at S3 or above | Publish same day | Hours |
| A graduation review | Read evidence, sign or refuse | 30–45 min |
| CI emails you a failure | Open it, read the error | Same day |
| You get something wrong | **Publish the correction first** | Immediately |

## Your first four weeks, with dates

| When | What |
|---|---|
| **Mon 7 Dec** | Install everything. Deploy to devnet. Watch the test pass. |
| **Mon 14 Dec** | First Watch brief. Even if it is a quiet week. |
| **Mon 21 Dec** | Second brief. The habit is the point, not the content. |
| **Mon 28 Dec** | Third brief. |
| **Sun 4 Jan** | First monthly sweep. `npm run doctor`, deadline check. |

Three briefs in a row is where it stops being a plan and becomes a thing
you do.

---

# PART 2 — HOW TO RUN EVERY COMMAND

For each one: what it is for, what you type, what success looks like, and
what to do when it doesn't.

Every command below is run from inside the project folder. Get there with:

```bash
cd ~/Documents/Medici-Vaulting
```

---

## `npm run doctor`

**What it is for:** checking your machine is ready, before you waste an
hour on an error that just means something isn't installed.

**Run it:**
```bash
npm run doctor
```

**What good looks like:**
```
  [  ok  ] Node             v22.23.5
  [  ok  ] Rust             rustc 1.97.0
  [  ok  ] Solana CLI       solana-cli 3.1.10
  [  ok  ] Anchor           anchor-cli 1.2.2
  [  ok  ] Wallet           7xKX...9fMz
  [  ok  ] Network          devnet (the practice network — play money)
  [  ok  ] Test SOL         6.2 SOL — enough to deploy.
  ...
  Everything is ready.
```

**What it means when it doesn't:**

- `[ STOP ]` — must be fixed. The fix command is printed right under it.
  Copy it, paste it, run it, run the doctor again.
- `[ todo ]` — fine for now, needed before deploying.
- **It changes nothing.** You can run it a hundred times. It only looks.

> **Run this first, every time, before anything else.** It costs five
> seconds and it is the difference between "it doesn't work" and "here is
> the one thing to fix."

---

## `npm test`

**What it is for:** checking the lock's maths. No internet, no blockchain,
no waiting.

**Run it:**
```bash
npm test
```

**What good looks like:**
```
# tests 12
# pass 12
# fail 0
```

**What those 12 tests actually do** — worth knowing, because they are the
most important thing in the project:

- 4 of them compare the **Rust against the TypeScript**, number for number.
  If those two halves ever disagree, you could build a vault whose key
  cannot be made. Money in, nothing out, forever. These four stop that.
- 1 recreates the **exact bug** that made the real `solana-winternitz`
  v0.1.0 forgeable, and checks ours refuses it.
- The rest check a valid signature works, an invalid one doesn't, and a
  signature for one payment can't be reused for another.

**If it fails:** stop and tell me. This is not a "try again" situation.
These tests failing means the lock is wrong.

---

## `npm run site`

**What it is for:** opening the explainer page on your own machine.

**Run it:**
```bash
npm run site
```

**What good looks like:**
```
  The Medici Ledger is running.

      http://localhost:8080
```

Hold `Command` and click the link.

**To stop it:** go back to the Terminal and press `Control` + `C`.

**Things to actually try on the page:**
- Top right: flip **Plain English** / **Full detail**
- Section III: change the amount, press **Sign it** — those bars are a real
  SHA-256 hash of your withdrawal, computed live
- Then press **Raise every chunk** and watch the grey total go UP while the
  gold checksum goes DOWN by the same amount
- Section IV: filter the Watch Desk by severity

**If the Terminal says "address already in use":** you already have it
running in another window. Either use that one, or:
```bash
PORT=8081 npm run site
```

---

## `npm run keygen`

**What it is for:** making a new one-time vault key.

**Run it:**
```bash
npm run keygen my-first-vault
```

**What good looks like:**
```
  New Winternitz key: my-first-vault

  Saved to      keys/my-first-vault.seed.json
  Public hash   99c5ca07c7410b49...
```

```
 ┌──────────────────────────────────────────────────────────────┐
 │  TWO RULES, AND THEY ARE BOTH ABSOLUTE                       │
 │                                                              │
 │  1. THE SEED IS THE KEY. Anyone who gets that file can       │
 │     empty the vault. keys/ is gitignored so it will not go   │
 │     to GitHub — but that protects you from GitHub, not from  │
 │     anyone holding your laptop.                              │
 │                                                              │
 │  2. ONE SIGNATURE, EVER. Like a match. The program enforces  │
 │     it: a vault that has paid out once will never accept     │
 │     another signature.                                       │
 └──────────────────────────────────────────────────────────────┘
```

**It refuses to overwrite.** If you run it twice with the same name it
stops. That is on purpose — overwriting a seed means anything in that vault
is gone forever.

**Make keys in pairs.** When you withdraw, you must name the *next* key as
part of what you sign:
```bash
npm run keygen vault-001    # guards the vault now
npm run keygen vault-002    # will guard the leftover
```

---

## `anchor build`

**What it is for:** turning the Rust into something Solana can run.

**Run it:**
```bash
anchor build
```

**What good looks like:** a lot of scrolling, then `Finished` near the
bottom. **First time: 5–15 minutes.** After that, much faster.

**If it is killed or says "no space left":** you ran out of memory. Close
everything and try again. To free disk from old builds:
```bash
cargo clean
```
(That just deletes build output. It cannot hurt your code.)

---

## `anchor keys sync`

**What it is for:** giving your program a real address. Every Solana
program has one, like a house number. Yours is currently a placeholder.

**Run it:**
```bash
anchor keys sync
anchor build
```

You must build **again** afterwards, so the program knows its own address.

**You only do this once.** After that the address is yours.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  BACK UP target/deploy/medici_vault-keypair.json             │
 │                                                              │
 │  That file IS your program's address. Lose it and your next  │
 │  deploy lands somewhere new, and every link to the old one   │
 │  breaks. On devnet that costs you ten minutes. Build the     │
 │  habit now, while it is free.                                │
 └──────────────────────────────────────────────────────────────┘
```

---

## `anchor deploy`

**What it is for:** uploading your program to the practice network.

**Run it:**
```bash
anchor deploy --provider.cluster devnet
```

**What good looks like:**
```
Program Id: 7Yk3...xQ2m
Deploy success
```

**Costs roughly 2–5 devnet SOL.** If it says insufficient funds, get more
from https://faucet.solana.com. You may need two or three faucets — see
`docs/WHERE-TO-GET-KEYS.md`.

**Run `npm run doctor` first.** It checks your balance against the deploy
cost, so you find out before the deploy fails halfway.

---

## `anchor run chain`

**What it is for:** the whole thing, end to end, on a real network.

**Run it:**
```bash
anchor run chain
```

**What good looks like:** two tests pass.

**Test 1** creates a vault, funds it, signs a withdrawal with the
quantum-safe key, pays the destination, and watches the leftover roll into
a fresh vault with a fresh key.

**Test 2** tries to pay itself with a forged signature and gets refused.

**This is the moment it is real.** Go look at it: paste your wallet address
into https://explorer.solana.com and switch the network dropdown (top
right) to **Devnet**.

**If it says "No IDL found":** you skipped `anchor build`.

---

# PART 3 — TESTING EVERY FUNCTION

The vault has seven buttons. Here is how to press each one and what should
happen.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  `anchor run chain` already exercises five of these for you. │
 │  This section is for when you want to poke one on its own,   │
 │  or when something broke and you need to find out which      │
 │  step it broke at.                                           │
 └──────────────────────────────────────────────────────────────┘
```

| # | Function | What should happen | How you know it worked |
|---|---|---|---|
| 1 | **init_vault** | A new vault appears with your key's fingerprint | `anchor run chain` logs "vault opened: nonce N" |
| 2 | **deposit** | Lamports go in | Balance on the vault address goes up in Explorer |
| 3 | **open_withdraw** | Terms get written down **before** any signature | Logs "withdrawal opened for N lamports" |
| 4 | **upload_signature** | 1088 bytes arrive in 5 pieces | Logs count up: 256, 512, 768, 1024, 1088 |
| 5 | **execute_withdraw** | Destination paid, vault burned, leftover moved | Logs "paid N, swept M into vault nonce N+1" |
| 6 | **cancel_withdraw** | An unproven request goes away, rent comes back | No money moved |
| 7 | **close_vault** | A spent, empty vault returns its rent | Only works if spent AND empty |

## The four things that should FAIL, and must

These matter more than the ones that pass. A lock that never refuses
anything is not a lock.

| Try this | It must | Why |
|---|---|---|
| Sign with the wrong key | **Refuse** — `InvalidSignature` | Someone else's key must not open your vault |
| Use a vault twice | **Refuse** — `VaultAlreadySpent` | Two signatures leak the key |
| Execute before uploading all 1088 bytes | **Refuse** — `SignatureIncomplete` | Half a proof is not a proof |
| Withdraw more than the vault holds | **Refuse** — `InsufficientFunds` | Obvious, but check it |

`anchor run chain` already tests the first one. If you want to check the
others, change the test file and run it again.

---

# PART 4 — WHEN IT BREAKS

## Errors you will probably hit

| It says | It means | Do this |
|---|---|---|
| `command not found: solana` / `anchor` / `cargo` | Installed, but this Terminal doesn't know yet | Quit Terminal completely (`Cmd+Q`), open fresh |
| `insufficient funds` on deploy | Not enough devnet SOL | https://faucet.solana.com, then try again |
| `No IDL found` | You skipped `anchor build` | `anchor build` |
| `couldn't find a program id` | Address still a placeholder | `anchor keys sync && anchor build` |
| `Error: Account does not exist` | Deployed to a different network than you're reading | `solana config set --url devnet` |
| `address already in use` | The site is already running | `Control`+`C` in the other window, or `PORT=8081 npm run site` |
| Build killed, or "no space left" | Ran out of RAM or disk | Close everything, `cargo clean`, retry |
| `airdrop request failed` / rate limit | **`solana airdrop` is switched off on devnet** | Use the web faucet. It is not coming back. |

## Errors from the program itself

These are your vault refusing something. **A refusal is the vault working.**

| Error | What it means |
|---|---|
| `VaultAlreadySpent` | You used this key once already. Make a new vault. |
| `InvalidSignature` | The signature doesn't match this vault's key |
| `SignatureIncomplete` | Not all 1088 bytes uploaded yet |
| `BadSignatureChunk` | Pieces arrived out of order |
| `InsufficientFunds` | Asked for more than it holds (must stay rent-exempt) |
| `VaultNotClosable` | Can't close a vault that is unspent or still holds money |

## The order to try things when you are stuck

```
  1. npm run doctor          ← 90% of problems show up here
  2. Quit Terminal, reopen   ← fixes every "command not found"
  3. npm test                ← is the maths still fine?
  4. anchor build            ← is it built?
  5. solana balance          ← do you have test SOL?
  6. Ask me, with the exact error text
```

```
 ┌──────────────────────────────────────────────────────────────┐
 │  WHEN YOU ASK ME, PASTE THE WHOLE ERROR.                     │
 │                                                              │
 │  Not "the build failed" — the actual red text, all of it.    │
 │  The useful line is often four lines above the one that      │
 │  looks important.                                            │
 └──────────────────────────────────────────────────────────────┘
```

---

# PART 5 — WHAT YOU SHOULD NEVER DO

| Never | Why |
|---|---|
| Point at **mainnet** | This is unaudited. `npm run doctor` shouts if you do. |
| Put real money in any vault | Same reason. Devnet only until an outside audit. |
| Commit anything from `keys/` | The seed is the key. It is gitignored — leave it that way. |
| Reuse a vault key | One signature. Ever. |
| Overwrite a seed file | Anything in that vault becomes unreachable |
| Say "safe", "guaranteed", "quantum-proof" | Those are the words that preceded every loss people remember |
| Delete `target/deploy/medici_vault-keypair.json` | That is your program's address |

---

# The one-page version

```bash
cd ~/Documents/Medici-Vaulting

npm run doctor      # is my machine ready?          — run this first, always
npm test            # is the maths right?           — 1 second, no internet
npm run site        # show me the page              — localhost:8080
npm run keygen NAME # make a one-time vault key

anchor build                            # compile
anchor keys sync && anchor build        # give it an address (once)
anchor deploy --provider.cluster devnet # put it on the practice network
anchor run chain                        # the whole thing, end to end
```

**Monday, 45 minutes:** read the brief, check the source, sign it.
**First Sunday:** `npm run doctor`, `npm test`, deadline sweep.
**Quarterly:** read back the briefs, check nothing drifted toward "safe".
