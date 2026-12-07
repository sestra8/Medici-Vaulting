# Start here

This is the step-by-step. Read it top to bottom. Every step says **what you
are doing**, **what to type**, and **what you should see**. If what you see
does not match, stop and look at Step 11 (Troubleshooting) before moving on.

Written for a MacBook Air M2 with 8 GB of RAM.

---

## First, the big picture (read this, it is 60 seconds)

```
 ┌──────────────────────────────────────────────────────────────┐
 │  WHAT WE ARE BUILDING                                        │
 │                                                              │
 │  A safe (a "vault") that holds fake money on a practice      │
 │  version of Solana.                                          │
 │                                                              │
 │  Normal Solana safes have a lock that a future quantum       │
 │  computer is expected to pick. Our safe uses a different     │
 │  kind of lock that nobody knows how to pick, quantum         │
 │  computer or not.                                            │
 │                                                              │
 │  The catch: our key works ONE TIME. Like a match. You        │
 │  strike it once, it is used up. So every time the safe       │
 │  pays out, the leftover money automatically moves into a     │
 │  NEW safe with a NEW key.                                    │
 └──────────────────────────────────────────────────────────────┘
```

```
 ┌──────────────────────────────────────────────────────────────┐
 │  NOTHING HERE COSTS REAL MONEY                               │
 │                                                              │
 │  We only ever touch "devnet". Devnet is Solana's practice    │
 │  playground. The SOL on it is play money — you get it free   │
 │  and it is worth nothing. You cannot lose a cent here, and   │
 │  you cannot break anything real.                             │
 └──────────────────────────────────────────────────────────────┘
```

---

## Step 1 — Open the Terminal

**What you are doing:** opening the app where you type commands. Everything
below happens here.

1. Press `Command` + `Space`
2. Type `Terminal`
3. Press `Return`

**What you should see:** a window with white or black background and a blinking
cursor, showing something like `yourname@MacBook-Air ~ %`.

> **What's going on:** This is just a different way to use your Mac. Instead of
> clicking buttons, you type the name of what you want and press Return. That
> is the whole idea.

---

## Step 2 — Get the code onto your Mac

**What you are doing:** copying this project from GitHub down to your laptop.

Type this and press Return:

```bash
cd ~/Documents
git clone https://github.com/sestra8/Medici-Vaulting.git
cd Medici-Vaulting
```

**What you should see:** a few lines about "Cloning into Medici-Vaulting",
then your cursor comes back. Your prompt now ends in `Medici-Vaulting %`.

> **What's going on:** `cd` means "go into this folder". `git clone` means
> "download a copy of this project". So: go to Documents, download the
> project, go into it.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  IF IT SAYS "git: command not found"                         │
 │                                                              │
 │  Your Mac has not set up its developer tools yet. Type:      │
 │                                                              │
 │      xcode-select --install                                  │
 │                                                              │
 │  A window pops up. Click Install. Wait (it takes 5–10        │
 │  minutes). Then come back and try Step 2 again.              │
 └──────────────────────────────────────────────────────────────┘
```

---

## Step 3 — Install Node

**What you are doing:** installing the thing that runs the JavaScript half of
this project.

First check whether you already have it:

```bash
node --version
```

**If you see `v22.something` or higher** — you are done, skip to Step 4.

**If you see "command not found" or a number below v22**, install it:

```bash
curl -fsSL https://fnm.vercel.app/install | bash
source ~/.zshrc
fnm install 22
fnm use 22
```

Then check again with `node --version`. You want `v22` or higher.

> **What's going on:** Node is a program that runs JavaScript outside of a web
> browser. We need version 22 or newer because this project uses a newer
> feature for reading TypeScript files directly.

---

## Step 4 — Run the first test (no installing anything else!)

**What you are doing:** proving the maths works, before you install anything
heavy.

```bash
npm install
npm test
```

**What you should see:** a list of test names, then at the bottom:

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
 │  Four of them compared the JavaScript against the Rust       │
 │  program, number for number, to make sure the two halves     │
 │  of this project agree. If they ever disagreed, a safe       │
 │  could be built with a lock whose key cannot be made —       │
 │  money in, nothing out, forever.                             │
 │                                                              │
 │  One test specifically re-creates the bug that made the      │
 │  real solana-winternitz v0.1.0 library forgeable, and        │
 │  checks our version refuses it.                              │
 │                                                              │
 │  No blockchain. No waiting. No RAM. It took under a second.  │
 └──────────────────────────────────────────────────────────────┘
```

If this passed, the hardest part of the project is already working. Everything
from here is plumbing.

---

## Step 4b — Open the project in your browser

**What you are doing:** looking at the thing that explains the whole project,
running on your own machine. Still no heavy installs — this needs nothing but
the Node you already have.

```bash
npm run site
```

**What you should see:**

```
  The Medici Ledger is running.

      http://localhost:8080
```

Hold `Command` and click that link, or paste it into your browser.

When you are done looking, come back to the Terminal and press
`Control` + `C` to stop it.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  THINGS TO ACTUALLY TRY ON THE PAGE                          │
 │                                                              │
 │  • Top right: flip "Plain English" to "Full detail". Every   │
 │    explanation on the page is written twice.                 │
 │                                                              │
 │  • Section III: change the amount, press "Sign it". Those    │
 │    bars are a real SHA-256 hash of your withdrawal, computed │
 │    live in your browser. Not a picture of one.               │
 │                                                              │
 │  • Then press "Raise every chunk". Watch the grey total go   │
 │    UP and the gold checksum go DOWN by the same amount.      │
 │    That is the whole reason our lock cannot be forged, and   │
 │    the thing the broken v0.1.0 library left out.             │
 │                                                              │
 │  • Section IV: filter the Watch Desk by severity.            │
 │                                                              │
 │  • Section V: the blackout plan. Still a draft — the open    │
 │    questions are marked [CHECK] and [LAWYER].                │
 └──────────────────────────────────────────────────────────────┘
```

> **Why a server instead of just double-clicking the file?** The page computes
> real SHA-256 using a browser feature that only works on a "secure context".
> Chrome counts a double-clicked file as secure; Safari does not, and the hash
> demo would silently do nothing. `localhost` counts as secure in every
> browser, so `npm run site` is the version that always works. The server is
> about 60 lines of Node with no packages — read it at `scripts/serve.ts`.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  WANT OTHER PEOPLE TO SEE IT, WITHOUT THEM INSTALLING        │
 │  ANYTHING?                                                   │
 │                                                              │
 │  GitHub can host the page for free. On github.com, go to     │
 │  Settings → Pages, set Source to "Deploy from a branch",     │
 │  branch `main`, folder `/site`, and Save. A minute later it  │
 │  is live at a public link you can share.                     │
 │                                                              │
 │  Your call, not mine — it makes the page public to anyone    │
 │  with the link, so I have not touched that setting.          │
 └──────────────────────────────────────────────────────────────┘
```

---

## Step 5 — Install Rust

**What you are doing:** installing the language the on-chain program is
written in. This is the first big install.

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

It will ask you a question. **Press `1` and Return** (the default).

When it finishes, close the Terminal window completely and open a new one
(`Command` + `Q`, then re-open). Then:

```bash
cd ~/Documents/Medici-Vaulting
rustc --version
```

**What you should see:** something like `rustc 1.9x.0`.

> **What's going on:** Rust is the language Solana programs are written in.
> Solana runs programs as compiled machine code, so there has to be a compiler
> step — that is what Rust gives us. The `curl ... | sh` part downloads the
> official installer and runs it. Takes 2–5 minutes.

---

## Step 6 — Install the Solana tools

**What you are doing:** installing the command-line tools that talk to the
Solana network.

```bash
sh -c "$(curl -sSfL https://release.anza.xyz/v3.1.10/install)"
```

Then close the Terminal and open a new one again, and:

```bash
cd ~/Documents/Medici-Vaulting
solana --version
```

**What you should see:** `solana-cli 3.1.10` (or similar).

```
 ┌──────────────────────────────────────────────────────────────┐
 │  IF IT SAYS "solana: command not found"                      │
 │                                                              │
 │  The installer printed a line telling you to add something   │
 │  to your PATH. Run this, which does it permanently:          │
 │                                                              │
 │    echo 'export PATH="$HOME/.local/share/solana/install/\    │
 │    active_release/bin:$PATH"' >> ~/.zshrc                    │
 │    source ~/.zshrc                                           │
 │                                                              │
 │  Then try `solana --version` again.                          │
 └──────────────────────────────────────────────────────────────┘
```

---

## Step 7 — Install Anchor

**What you are doing:** installing the framework that makes Solana programs
much less painful to build.

```bash
cargo install --git https://github.com/solana-foundation/anchor avm --force
avm install 1.2.2
avm use 1.2.2
anchor --version
```

**What you should see:** `anchor-cli 1.2.2`.

> **What's going on:** `avm` is the "Anchor Version Manager" — it lets you
> have several Anchor versions and switch between them. We pin **1.2.2**
> because that is the exact version this project's Rust code was written and
> tested against. A different version may not compile.
>
> This step is the slow one. It compiles Anchor from source. Expect
> **10–25 minutes** on an M2 Air. Your fan may spin up. That is normal. Go
> make a coffee.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  8 GB OF RAM WARNING                                         │
 │                                                              │
 │  Close Chrome, Slack and anything else heavy before this     │
 │  step. Compiling Rust is memory-hungry, and if your Mac      │
 │  runs out it will either crawl or the build will be killed.  │
 │  Give it a clean machine and it will be fine.                │
 └──────────────────────────────────────────────────────────────┘
```

---

## Step 8 — Make a wallet and get free test SOL

**What you are doing:** creating an account on the practice network, and
putting some play money in it.

Make the wallet:

```bash
solana-keygen new --no-bip39-passphrase
solana config set --url devnet
solana address
```

**What you should see:** `solana address` prints a long string of letters and
numbers. **Copy it.** That is your wallet address.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  SAVE THE RECOVERY WORDS                                     │
 │                                                              │
 │  `solana-keygen new` printed 12 words. On devnet they are    │
 │  worth nothing, so this is a safe place to build the habit:  │
 │  write them on paper, not in a file. Never paste a real      │
 │  seed phrase into a chat, an email, or a website.            │
 └──────────────────────────────────────────────────────────────┘
```

Now get the free SOL. **Open a web browser** and go to:

### 👉 https://faucet.solana.com

Paste your address, pick **devnet**, and ask for SOL.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  DO NOT USE `solana airdrop` — IT NO LONGER WORKS            │
 │                                                              │
 │  Nearly every tutorial online still tells you to type        │
 │  `solana airdrop 2`. On devnet that now comes back as an     │
 │  HTTP 410 error, which the Solana CLI unhelpfully reports    │
 │  as a "rate limit", so it looks like you just need to wait.  │
 │  You don't. It is switched off. Use the web faucet.          │
 │                                                              │
 │  More faucets, and what to do if one is dry:                 │
 │  docs/WHERE-TO-GET-KEYS.md                                   │
 └──────────────────────────────────────────────────────────────┘
```

Check it arrived:

```bash
solana balance
```

**What you should see:** something like `2 SOL`. If it says `0 SOL`, wait 30
seconds and try again.

---

## Step 9 — Build the program

**What you are doing:** turning the Rust source code into something Solana can
actually run.

```bash
anchor build
```

**What you should see:** a lot of scrolling text, then `Finished` near the
bottom. First build takes **5–15 minutes**. Later builds are much faster.

Now give your program its permanent address:

```bash
anchor keys sync
anchor build
```

> **What's going on:** Every Solana program has an address, like a house
> number. The code currently has a placeholder. `anchor keys sync` generates a
> real one and writes it into both `Anchor.toml` and the Rust source. Then you
> build again so the program knows its own address. Doing this is required —
> deployment fails without it.

---

## Step 10 — Put it on the practice network

**What you are doing:** uploading your program to devnet so it can actually
run.

```bash
anchor deploy --provider.cluster devnet
```

**What you should see:** `Program Id: <a long address>` and `Deploy success`.

Now run the real thing:

```bash
anchor run chain
```

**What you should see:** two tests pass. The first one creates a vault, funds
it, signs a withdrawal with the quantum-safe key, and watches the leftover
roll into a fresh vault. The second one tries to pay itself with a forged
signature and gets refused.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  THAT'S IT. YOU'RE RUNNING A POST-QUANTUM VAULT.             │
 │                                                              │
 │  Go look at it: paste your wallet address into              │
 │  https://explorer.solana.com and switch the network          │
 │  dropdown (top right) to Devnet. You will see every          │
 │  transaction you just made.                                  │
 └──────────────────────────────────────────────────────────────┘
```

---

## Step 11 — Troubleshooting

**"command not found" for solana, anchor, cargo, or node**
The install worked but your Terminal does not know where to find it yet. Close
Terminal completely (`Command` + `Q`) and open it fresh. If it still fails,
re-read the box in the relevant step above.

**`anchor build` fails with "no space left" or gets killed**
You ran out of RAM or disk. Close every other app and try again. To free up
disk from old builds: `cargo clean`.

**`anchor deploy` fails with "insufficient funds"**
Deploying costs devnet SOL (roughly 2–5 SOL for a program this size). Go back
to the faucet in Step 8 and get more. You may need to visit a second faucet —
see `docs/WHERE-TO-GET-KEYS.md`.

**`anchor run chain` says "No IDL found"**
You skipped `anchor build`, or it did not finish. Go back to Step 9.

**The forged-signature test fails**
Stop and tell me. That test failing would mean the lock does not work, which
is the one result worth taking seriously.

**Everything is slow**
8 GB is tight for this. Quit Chrome and Slack before building. Once built,
running tests is light.

---

## What each folder is

```
Medici-Vaulting/
├── START-HERE.md          ← you are here
├── README.md              ← the short version
│
├── programs/medici-vault/ ← the Rust program that runs ON Solana
│   └── src/
│       ├── lib.rs         ← the five things the vault can do
│       ├── winternitz.rs  ← the quantum-safe lock itself
│       └── state.rs       ← what a vault record looks like
│
├── app/winternitz.ts      ← the same lock, in JavaScript, for your laptop
├── site/index.html        ← the explainer page (npm run site)
├── scripts/
│   ├── new-key.ts         ← makes you a new one-time key
│   └── serve.ts           ← serves the explainer page on localhost
├── tests/                 ← the tests you ran in Step 4 and Step 10
└── docs/
    ├── WHERE-TO-GET-KEYS.md    ← faucets, wallets, test SOL
    └── HOW-THE-VAULT-WORKS.md  ← the plain-English explanation
```

---

## Where this is NOT finished

Being straight with you about what is and is not done:

- **It has not been audited.** Nobody outside this project has reviewed the
  cryptography or the program. Until that happens, devnet only.
- **Only SOL.** It does not hold SPL tokens yet.
- **No front end.** Everything is command line for now.
- **The program ID is a placeholder** until you run `anchor keys sync`.

Real money goes nowhere near this until an outside auditor has signed off.
That gate is already in the project plan, and it has not moved.
