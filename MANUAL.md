# Medici Vaulting — the whole manual

Everything in one place: installing it on your Mac, running it, testing it,
fixing it when it breaks, and the weekly rhythm once it works.

Written for a MacBook Air M2 with 8 GB of RAM. Assumes you have never used
a Terminal.

**Read top to bottom the first time.** After that, use the contents to jump.

---

## Contents

- [Part 0 — What this is, and what you need](#part-0--what-this-is-and-what-you-need)
- [Part 1 — Install everything](#part-1--install-everything)
- [Part 2 — Your wallet and free test money](#part-2--your-wallet-and-free-test-money)
- [Part 3 — Build it and put it on the test network](#part-3--build-it-and-put-it-on-the-test-network)
- [Part 4 — Every command, what it does, what good looks like](#part-4--every-command)
- [Part 5 — Testing all seven functions](#part-5--testing-all-seven-functions)
- [Part 6 — The schedule](#part-6--the-schedule)
- [Part 7 — When it breaks](#part-7--when-it-breaks)
- [Part 8 — Never do these](#part-8--never-do-these)
- [Part 9 — The one-page card](#part-9--the-one-page-card)

---

# Part 0 — What this is, and what you need

## In sixty seconds

```
 ┌──────────────────────────────────────────────────────────────┐
 │  Imagine a safe. Every safe on Solana today uses the same    │
 │  kind of lock. It is a good lock — but a quantum computer,   │
 │  once one is big enough, is expected to pick it. Not by      │
 │  guessing. By going straight to the answer.                  │
 │                                                              │
 │  Nobody has built one that big. But the people who set US    │
 │  security standards have put dates on the calendar: that     │
 │  lock is retired after 2030 and banned after 2035.           │
 │                                                              │
 │  So we built a different lock, out of a one-way street       │
 │  called a hash. Easy to walk down, nobody knows how to walk  │
 │  back up — quantum computer or not.                          │
 │                                                              │
 │  The catch: our key works ONCE. Like a match.                │
 └──────────────────────────────────────────────────────────────┘
```

That "once" sounds like a problem. It is actually the design. Every time
the vault pays out, it burns itself and sweeps the leftover into a brand
new vault with a brand new key, in the same instant. You are never left
holding a used match.

## Nothing here costs real money

```
 ┌──────────────────────────────────────────────────────────────┐
 │  Everything runs on DEVNET — Solana's practice playground.   │
 │  The coins there are free and worth nothing. You cannot      │
 │  lose a cent and you cannot break anything real.             │
 │                                                              │
 │  The code has not been audited by anyone outside this        │
 │  project. Until it has, devnet is where it stays.            │
 └──────────────────────────────────────────────────────────────┘
```

## What you need

| | |
|---|---|
| A Mac | M1/M2/M3, any. 8 GB RAM is enough but tight. |
| Free disk | About 15 GB. Builds are big. |
| Time | One 3-hour afternoon. Mostly waiting while it compiles. |
| Internet | For installing and for the test network. |
| Money | None. |

```
 ┌──────────────────────────────────────────────────────────────┐
 │  PICK A FREE AFTERNOON.                                      │
 │                                                              │
 │  Step 7 alone can run 25 minutes. Do not start this with     │
 │  20 minutes and a meeting coming.                            │
 │                                                              │
 │  Close Chrome, Slack and anything heavy first. Compiling     │
 │  Rust eats memory, and on 8 GB a crowded machine will        │
 │  either crawl or have the build killed.                      │
 └──────────────────────────────────────────────────────────────┘
```

---

# Part 1 — Install everything

## Step 1 — Open the Terminal

**What you are doing:** opening the app where you type commands. Everything
below happens here.

1. Press `Command` + `Space`
2. Type `Terminal`
3. Press `Return`

**You should see:** a window with a blinking cursor, showing something like
`yourname@MacBook-Air ~ %`.

> **What's going on:** this is just another way to use your Mac. Instead of
> clicking buttons you type the name of what you want and press Return.
> That is the whole idea.

---

## Step 2 — Get the code

```bash
cd ~/Documents
git clone https://github.com/sestra8/Medici-Vaulting.git
cd Medici-Vaulting
```

**You should see:** a few lines about "Cloning into Medici-Vaulting", then
your cursor returns. Your prompt now ends in `Medici-Vaulting %`.

> **What's going on:** `cd` means "go into this folder". `git clone` means
> "download a copy of this project". So: go to Documents, download the
> project, go into it.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  IF IT SAYS "git: command not found"                         │
 │                                                              │
 │  Your Mac hasn't set up its developer tools. Type:           │
 │                                                              │
 │      xcode-select --install                                  │
 │                                                              │
 │  A window appears. Click Install. Wait 5–10 minutes. Then    │
 │  try Step 2 again.                                           │
 └──────────────────────────────────────────────────────────────┘
```

---

## Step 3 — Node

First check whether you already have it:

```bash
node --version
```

**If you see `v22` or higher** — skip to Step 4.

**Otherwise:**

```bash
curl -fsSL https://fnm.vercel.app/install | bash
source ~/.zshrc
fnm install 22
fnm use 22
```

Then `node --version` again. You want v22 or higher.

> **What's going on:** Node runs JavaScript outside a web browser. Version
> 22+ specifically, because this project reads TypeScript files directly
> using a newer feature.

---

## Step 4 — Your first real test, with nothing else installed

```bash
npm install
npm test
```

**You should see:**

```
# tests 12
# pass 12
# fail 0
```

```
 ┌──────────────────────────────────────────────────────────────┐
 │  YOU JUST DID SOMETHING REAL                                 │
 │                                                              │
 │  Those 12 tests checked the quantum-safe lock itself.        │
 │                                                              │
 │  4 of them compared the Rust against the JavaScript,         │
 │  number for number. If those two halves ever disagreed, you  │
 │  could build a vault whose key cannot be made — money in,    │
 │  nothing out, forever. Those four stop that happening.       │
 │                                                              │
 │  1 recreates the exact bug that made the real                │
 │  solana-winternitz v0.1.0 library forgeable, and checks our  │
 │  version refuses it.                                         │
 │                                                              │
 │  No blockchain. No waiting. Under a second.                  │
 └──────────────────────────────────────────────────────────────┘
```

**If this passed, the hardest part of the project already works.**
Everything from here is plumbing.

---

## Step 5 — Look at the project in your browser

Still nothing heavy installed.

```bash
npm run site
```

**You should see:**

```
  The Medici Ledger is running.

      http://localhost:8080
```

Hold `Command` and click the link. When you're done, come back to the
Terminal and press `Control` + `C` to stop it.

**Things worth actually trying:**

- Top right: flip **Plain English** to **Full detail**. Every explanation
  on that page is written twice.
- Section III: change the amount, press **Sign it**. Those bars are a real
  SHA-256 hash of your withdrawal, computed live in your browser.
- Then press **Raise every chunk**. Watch the grey total go **up** and the
  gold checksum go **down** by the same amount. That is the whole reason
  the lock can't be forged.
- Section IV: filter the Watch Desk by severity.

> **Why a server instead of double-clicking the file?** The page computes
> real SHA-256 through a browser feature that only works on a "secure
> context". Chrome counts a double-clicked file as secure; Safari does not,
> and the demo would silently do nothing. `localhost` counts as secure
> everywhere.

---

## Step 6 — Rust

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

It asks a question. **Press `1` then Return** (the default).

When it finishes, **quit Terminal completely** (`Command` + `Q`) and open a
new one. Then:

```bash
cd ~/Documents/Medici-Vaulting
rustc --version
```

**You should see:** something like `rustc 1.9x.0`.

> **What's going on:** Rust is the language the on-chain program is written
> in. Solana runs compiled machine code, so there has to be a compiler
> step. Takes 2–5 minutes.

---

## Step 7 — Solana

```bash
sh -c "$(curl -sSfL https://release.anza.xyz/v3.1.10/install)"
```

**Quit Terminal and open a new one again**, then:

```bash
cd ~/Documents/Medici-Vaulting
solana --version
```

**You should see:** `solana-cli 3.1.10` or similar.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  IF IT SAYS "solana: command not found"                      │
 │                                                              │
 │  The installer printed a line about your PATH. Run this,     │
 │  which fixes it permanently:                                 │
 │                                                              │
 │    echo 'export PATH="$HOME/.local/share/solana/install/\    │
 │    active_release/bin:$PATH"' >> ~/.zshrc                    │
 │    source ~/.zshrc                                           │
 │                                                              │
 │  Then try `solana --version` again.                          │
 └──────────────────────────────────────────────────────────────┘
```

---

## Step 8 — Anchor

```bash
cargo install --git https://github.com/solana-foundation/anchor avm --force
avm install 1.2.2
avm use 1.2.2
anchor --version
```

**You should see:** `anchor-cli 1.2.2`.

> **What's going on:** `avm` is the Anchor Version Manager — it lets you
> keep several Anchor versions and switch. We pin **1.2.2** because that is
> exactly what this project's code was written and tested against. A
> different version may not compile.
>
> **This is the slow one. 10–25 minutes on an M2 Air.** Your fan will spin
> up. That's normal. Go make coffee.

---

## Step 9 — Check your machine

```bash
npm run doctor
```

This looks at everything and tells you exactly what is still missing.

**You should see** a list, with `[ STOP ]` on anything blocking and the
**exact command to fix it** printed underneath.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  RUN THIS BEFORE EVERYTHING, FOREVER.                        │
 │                                                              │
 │  It costs five seconds and it is the difference between      │
 │  "it doesn't work" and "here is the one thing to fix".       │
 │                                                              │
 │  It only LOOKS. It changes nothing. Run it a hundred times.  │
 └──────────────────────────────────────────────────────────────┘
```

---

# Part 2 — Your wallet and free test money

## Step 10 — Make a wallet

```bash
solana-keygen new --no-bip39-passphrase
solana config set --url devnet
solana address
```

`solana address` prints a long string. **Copy it.**

```
 ┌──────────────────────────────────────────────────────────────┐
 │  SAVE THE 12 WORDS                                           │
 │                                                              │
 │  `solana-keygen new` printed 12 recovery words. On devnet    │
 │  they're worth nothing, so this is a safe place to build     │
 │  the habit: write them on paper, not in a file. Never paste  │
 │  a real seed phrase into a chat, an email or a website.      │
 └──────────────────────────────────────────────────────────────┘
```

## Step 11 — Get free test SOL

**Open a browser** and go to:

### 👉 https://faucet.solana.com

Paste your address, choose **devnet**, request.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  DO NOT USE `solana airdrop` — IT IS SWITCHED OFF            │
 │                                                              │
 │  Nearly every tutorial online still says `solana airdrop 2`. │
 │  On devnet that now returns an HTTP 410 error, which the     │
 │  Solana tool unhelpfully reports as a "rate limit" — so it   │
 │  reads like "wait a minute" when actually it is gone for     │
 │  good. Use the web faucet.                                   │
 └──────────────────────────────────────────────────────────────┘
```

Check it arrived:

```bash
solana balance
```

**You should see** something like `2 SOL`. If it says `0`, wait 30 seconds
and try again.

### How much do you need?

| Doing what | Roughly |
|---|---|
| `npm test` | **0 SOL** — no chain involved |
| Deploying | **2–5 SOL** |
| `anchor run chain` | under 0.5 SOL |

Deploying is the expensive part. If one faucet gives 2 SOL and you need 5,
visit more than one:

| Faucet | Link |
|---|---|
| Solana Foundation | https://faucet.solana.com |
| QuickNode | https://faucet.quicknode.com/solana/devnet |
| DevnetFaucet | https://devnetfaucet.org |

---

# Part 3 — Build it and put it on the test network

## Step 12 — Build

```bash
anchor build
```

**You should see:** lots of scrolling, then `Finished` near the bottom.
**First build: 5–15 minutes.** Later ones much faster.

## Step 13 — Give your program an address

```bash
anchor keys sync
anchor build
```

You must build **again** afterwards so the program knows its own address.

> **What's going on:** every Solana program has an address, like a house
> number. The code ships with a placeholder. `anchor keys sync` generates a
> real one and writes it into the right files. **Deployment fails without
> this.** You only do it once.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  BACK UP target/deploy/medici_vault-keypair.json             │
 │                                                              │
 │  That file IS your program's address. Lose it and your next  │
 │  deploy lands somewhere new, and every link to the old one   │
 │  breaks. On devnet that costs ten minutes. Build the habit   │
 │  now, while it's free.                                       │
 └──────────────────────────────────────────────────────────────┘
```

## Step 14 — Deploy

```bash
npm run doctor                            # check balance first
anchor deploy --provider.cluster devnet
```

**You should see:** `Program Id: <long address>` and `Deploy success`.

## Step 15 — Run the whole thing

```bash
anchor run chain
```

**You should see:** two tests pass.

**Test 1** creates a vault, funds it, signs a withdrawal with the
quantum-safe key, pays the destination, and watches the leftover roll into
a fresh vault with a fresh key.

**Test 2** tries to pay itself with a forged signature and gets refused.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  THAT'S IT. YOU'RE RUNNING A POST-QUANTUM VAULT.             │
 │                                                              │
 │  Go look: paste your wallet address into                     │
 │  https://explorer.solana.com and switch the network          │
 │  dropdown (top right) to Devnet. Every transaction you just  │
 │  made is there.                                              │
 └──────────────────────────────────────────────────────────────┘
```

---

# Part 4 — Every command

All run from inside the project folder: `cd ~/Documents/Medici-Vaulting`

| Command | What for | Needs |
|---|---|---|
| `npm run doctor` | Is my machine ready? | Nothing |
| `npm test` | Is the maths right? | Node only |
| `npm run site` | Show me the page | Node only |
| `npm run keygen NAME` | Make a one-time vault key | Node only |
| `anchor build` | Compile the program | Full toolchain |
| `anchor keys sync` | Give it an address (once) | Full toolchain |
| `anchor deploy --provider.cluster devnet` | Put it on the test network | Toolchain + SOL |
| `anchor run chain` | The whole thing, end to end | Deployed |

## `npm run doctor`

Ten checks: Node, Rust, Solana, Anchor version against the pin, wallet,
which network, balance against deploy cost, whether the program address is
still a placeholder, build output, IDL.

Every failure prints the exact fix command. **It changes nothing.**

## `npm test`

**If it fails: stop and tell me.** This is not a try-again. These tests
failing means the lock is wrong.

## `npm run site`

Stop it with `Control` + `C`. If it says "address already in use", it's
already running in another window — or use `PORT=8081 npm run site`.

## `npm run keygen`

```bash
npm run keygen my-first-vault
```

```
 ┌──────────────────────────────────────────────────────────────┐
 │  TWO ABSOLUTE RULES                                          │
 │                                                              │
 │  1. THE SEED IS THE KEY. Anyone with that file can empty     │
 │     the vault. keys/ is gitignored so it won't reach         │
 │     GitHub — but that protects you from GitHub, not from     │
 │     anyone holding your laptop.                              │
 │                                                              │
 │  2. ONE SIGNATURE, EVER. The program enforces it: a vault    │
 │     that has paid out once will never accept another.        │
 └──────────────────────────────────────────────────────────────┘
```

**It refuses to overwrite.** Run it twice with the same name and it stops —
overwriting a seed means anything in that vault is gone forever.

**Make keys in pairs**, because a withdrawal must name the *next* key as
part of what it signs:

```bash
npm run keygen vault-001    # guards the vault now
npm run keygen vault-002    # will guard the leftover
```

---

# Part 5 — Testing all seven functions

`anchor run chain` already exercises five of these. This is for poking one
on its own, or finding which step broke.

| # | Function | What should happen | How you know |
|---|---|---|---|
| 1 | **init_vault** | A vault appears with your key's fingerprint | Log: "vault opened: nonce N" |
| 2 | **deposit** | Money goes in | Balance rises in Explorer |
| 3 | **open_withdraw** | Terms written down **before** any signature | Log: "withdrawal opened for N lamports" |
| 4 | **upload_signature** | 1088 bytes arrive in 5 pieces | Log counts: 256, 512, 768, 1024, 1088 |
| 5 | **execute_withdraw** | Paid, vault burned, leftover moved | Log: "paid N, swept M into vault nonce N+1" |
| 6 | **cancel_withdraw** | Unproven request removed, rent back | No money moved |
| 7 | **close_vault** | Spent empty vault returns its rent | Only if spent AND empty |

## The four things that must FAIL

These matter more than the passes. **A lock that never refuses anything is
not a lock.**

| Try | Must say | Why |
|---|---|---|
| Sign with the wrong key | `InvalidSignature` | Someone else's key must not open your vault |
| Use a vault twice | `VaultAlreadySpent` | Two signatures leak the key |
| Execute before all 1088 bytes | `SignatureIncomplete` | Half a proof is not a proof |
| Withdraw more than it holds | `InsufficientFunds` | Obvious, but check it |

`anchor run chain` tests the first. For the others, edit
`tests/vault.integration.ts` and run again.

---

# Part 6 — The schedule

## Once, today: ~3 hours

Parts 1 to 3 above. The only big block in the whole plan.

## Every Monday: 45 minutes — the Watch Desk

**This is the heartbeat.** Everything else can slip a week. This shouldn't.

| | What | Who |
|---|---|---|
| 1 | Agents read the week's sources, draft a brief | Them |
| 2 | **Read the draft, open the source it cites** | **You, 20 min** |
| 3 | Check: does the source actually say that? | **You, 10 min** |
| 4 | Sign it, or send it back | **You, 5 min** |
| 5 | Agents draft the posts | Them |
| 6 | Skim, approve | **You, 10 min** |

```
 ┌──────────────────────────────────────────────────────────────┐
 │  IF NOTHING HAPPENED, PUBLISH THAT.                          │
 │                                                              │
 │  "Quiet week. We checked these 14 sources, nothing moved."   │
 │                                                              │
 │  That post gets no likes and it is one of the most           │
 │  valuable things you will publish. A desk that only appears  │
 │  during a crisis is chasing attention. A desk with a steady  │
 │  rhythm is doing a job — and the rhythm is what makes it     │
 │  mean something when you do break silence.                   │
 └──────────────────────────────────────────────────────────────┘
```

## First Sunday of the month: 1 hour

```bash
npm run doctor      # catches toolchain drift before it bites
npm test            # confirms nothing rotted
```
Plus: what falls due in 14 days, and which vault keys are live.

## Every quarter: 2 hours

- Read back a quarter of briefs. Did the hedging survive?
- Check any brief about someone who paid you. Did it get softer? Be honest.
- Re-check pinned versions (Anchor, Solana) — they move.
- Re-read what the site claims. Is every sentence still true?

## When it happens

| Event | Do | Within |
|---|---|---|
| Something at S3+ | Publish | Same day |
| A graduation review | Read evidence, sign or refuse | 30–45 min |
| CI emails a failure | Open it, read the error | Same day |
| **You got something wrong** | **Publish the correction first** | Immediately |

## Your first four weeks

| When | What |
|---|---|
| **Mon 7 Dec** | Install. Deploy. Watch the test pass. |
| **Mon 14 Dec** | First Watch brief. Even if quiet. |
| **Mon 21 Dec** | Second. The habit is the point. |
| **Mon 28 Dec** | Third. |
| **Sun 4 Jan** | First monthly sweep. |

Three in a row is where it stops being a plan.

---

# Part 7 — When it breaks

## The order to try things

```
  1. npm run doctor          ← 90% of problems show up here
  2. Quit Terminal, reopen   ← fixes every "command not found"
  3. npm test                ← is the maths still fine?
  4. anchor build            ← is it built?
  5. solana balance          ← do I have test SOL?
  6. Ask me, with the exact error text
```

## Errors you'll probably hit

| It says | It means | Do |
|---|---|---|
| `command not found: solana` / `anchor` / `cargo` | Installed, but this Terminal doesn't know yet | Quit Terminal (`Cmd+Q`), open fresh |
| `insufficient funds` on deploy | Not enough devnet SOL | Faucet, then retry |
| `No IDL found` | You skipped `anchor build` | `anchor build` |
| `couldn't find a program id` | Address still a placeholder | `anchor keys sync && anchor build` |
| `Account does not exist` | Reading a different network than you deployed to | `solana config set --url devnet` |
| `address already in use` | Site already running | `Control`+`C`, or `PORT=8081 npm run site` |
| Build killed / "no space left" | Out of RAM or disk | Close everything, `cargo clean`, retry |
| `airdrop request failed` | **`solana airdrop` is off on devnet** | Use the web faucet. Not coming back. |

## Errors from the program itself

**A refusal is the vault working.**

| Error | Means |
|---|---|
| `VaultAlreadySpent` | Key already used once. Make a new vault. |
| `InvalidSignature` | Signature doesn't match this vault's key |
| `SignatureIncomplete` | Not all 1088 bytes uploaded |
| `BadSignatureChunk` | Pieces arrived out of order |
| `InsufficientFunds` | Asked for more than it holds |
| `VaultNotClosable` | Vault is unspent or still holds money |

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

# Part 8 — Never do these

| Never | Why |
|---|---|
| Point at **mainnet** | Unaudited. `npm run doctor` shouts if you do. |
| Put real money in a vault | Same reason. Devnet until an outside audit. |
| Commit anything in `keys/` | The seed is the key. It's gitignored — leave it. |
| Reuse a vault key | One signature. Ever. |
| Overwrite a seed file | Anything in that vault becomes unreachable |
| Say "safe", "guaranteed", "quantum-proof" | Those are the words that preceded every loss people remember |
| Delete `target/deploy/medici_vault-keypair.json` | That's your program's address |

---

# Part 9 — The one-page card

```bash
cd ~/Documents/Medici-Vaulting

# ── no toolchain needed ──────────────────────────────────────
npm run doctor        # is my machine ready?    ← run this first, always
npm test              # is the maths right?     ← 1 second, no internet
npm run site          # show me the page        ← localhost:8080
npm run keygen NAME   # make a one-time key

# ── needs the full toolchain ─────────────────────────────────
anchor build                              # compile
anchor keys sync && anchor build          # give it an address (once)
anchor deploy --provider.cluster devnet   # onto the practice network
anchor run chain                          # the whole thing, end to end
```

**Faucet:** https://faucet.solana.com — `solana airdrop` does not work
**Explorer:** https://explorer.solana.com — switch to Devnet, top right

**Monday, 45 min:** read the brief, check the source, sign it
**First Sunday:** `npm run doctor`, `npm test`, deadline sweep
**Quarterly:** read back the briefs, check nothing drifted toward "safe"

---

## Where this is not finished

- **Not audited.** Nobody outside this project has reviewed the
  cryptography or the program. Devnet only until that changes.
- **SOL only.** No SPL token support yet.
- **The retrofit path is described but not built.** Moving an existing
  token's authorities behind the vault has no code yet.
- **No front end.** Command line for now.
- **Never deployed.** Parts 3 onward have not been run by anyone yet.

Real money goes nowhere near this until an outside auditor has signed off.

---

# The test console

Everything in Part 4 and Part 5 can also be run **in a browser**, with no
Terminal at all.

```bash
npm run site
```

Then open **http://localhost:8080/console.html** and press **Run
everything**.

It runs, live on your machine:

- the **nine signature tests** — including the one that recreates the bug
  that made `solana-winternitz` v0.1.0 forgeable
- the **four agreement tests** — the JavaScript recomputing the numbers the
  Rust committed, which is the check that stops a vault being created with
  a key nobody can sign for
- **all seven vault instructions**, stepped through with the live account
  state beside them
- the **four refusals** — wrong key, second use, incomplete signature,
  overdraw — each actually attempted and required to fail with the right
  error

These are real computations on real SHA-256, not a recording. The first
test proves the console's own hash function matches your browser's Web
Crypto before anything else is allowed to rely on it.

**What it cannot tell you**, and says so on the page: it does not compile
the Rust, does not touch a chain, and cannot measure compute units or rent.
The vault section is a faithful simulation of the program's logic, so a
logic error shows up — but anything that only appears on-chain needs
`anchor run chain` against devnet.
