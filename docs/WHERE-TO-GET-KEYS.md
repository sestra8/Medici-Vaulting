# Where to get keys and test money

There are **three different kinds of key** in this project and people mix them
up constantly. Here is each one, what it is for, and where it comes from.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  THE THREE KEYS, IN ONE PICTURE                              │
 │                                                              │
 │  1. YOUR WALLET KEY    pays the transaction fees             │
 │                        made by: solana-keygen new            │
 │                        lives in: ~/.config/solana/id.json    │
 │                                                              │
 │  2. THE PROGRAM KEY    the address your program lives at     │
 │                        made by: anchor keys sync             │
 │                        lives in: target/deploy/              │
 │                                                              │
 │  3. THE VAULT KEY      the quantum-safe lock on the money    │
 │                        made by: npm run keygen               │
 │                        lives in: keys/                       │
 │                        ⚠ ONE USE ONLY                        │
 └──────────────────────────────────────────────────────────────┘
```

---

## 1. Your wallet key (and free test SOL)

This is the account that pays fees. On devnet it holds play money.

### Make it

```bash
solana-keygen new --no-bip39-passphrase
solana config set --url devnet
solana address
```

The last command prints your address. Copy it — you need it for the faucet.

### Fill it

```
 ┌──────────────────────────────────────────────────────────────┐
 │  `solana airdrop` DOES NOT WORK ON DEVNET ANY MORE           │
 │                                                              │
 │  Most tutorials, and most AI answers, still tell you to run  │
 │  `solana airdrop 2`. On devnet that now returns HTTP 410.    │
 │  Worse, the Solana CLI reports it as a *rate limit*, so it   │
 │  reads like "try again in a minute" when actually it is      │
 │  switched off for good. Use a web faucet.                    │
 │                                                              │
 │  `solana airdrop` still works against a validator running    │
 │  on your own machine — but we are not using one of those,    │
 │  because it wants about 4 GB of RAM.                         │
 └──────────────────────────────────────────────────────────────┘
```

**Web faucets, in the order I would try them:**

| Faucet | Link | Notes |
|---|---|---|
| Solana Foundation | https://faucet.solana.com | The official one. Try this first. Devnet and testnet. |
| QuickNode | https://faucet.quicknode.com/solana/devnet | Reliable backup. May want a social login. |
| DevnetFaucet.org | https://devnetfaucet.org | Has its own rate limit, separate from the public RPC, so it often works when the others say no. |

Paste your address, choose **devnet**, request. Then check:

```bash
solana balance
```

### How much do you actually need?

| What you are doing | Roughly |
|---|---|
| Running `npm test` | **0 SOL** — no chain involved at all |
| Deploying the program (`anchor deploy`) | 2–5 SOL |
| Running `anchor run chain` | under 0.5 SOL |

Deployment is by far the expensive part. If a faucet gives you 2 SOL at a time
and deployment needs 5, visit two or three of the faucets above.

### Getting devnet SOL back

Devnet SOL is free but the faucets are rate-limited, so it is worth
reclaiming. When you redeploy, the old program buffer sometimes sticks around
holding SOL:

```bash
solana program show --programs          # list what you have deployed
solana program close <BUFFER_ADDRESS>   # reclaim the SOL from a leftover buffer
```

```
 ┌──────────────────────────────────────────────────────────────┐
 │  Closing a PROGRAM (not just a buffer) burns its address     │
 │  permanently. You can never deploy to that address again.    │
 │  Only close buffers unless you are sure.                     │
 └──────────────────────────────────────────────────────────────┘
```

---

## 2. The program key

This is the address your program lives at on the network. You do not create it
by hand:

```bash
anchor keys sync
anchor build
```

`anchor keys sync` generates the keypair, writes the address into
`Anchor.toml` and into `declare_id!(...)` in `programs/medici-vault/src/lib.rs`,
and saves the secret in `target/deploy/medici_vault-keypair.json`.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  KEEP target/deploy/medici_vault-keypair.json IF YOU WANT    │
 │  TO KEEP THE SAME ADDRESS                                    │
 │                                                              │
 │  Lose that file and your next deploy lands on a brand new    │
 │  address. On devnet that costs you nothing but a few         │
 │  minutes. On mainnet it would mean every user, every         │
 │  integration and every link pointing at the old address      │
 │  silently breaks. Build the habit now: back it up.           │
 └──────────────────────────────────────────────────────────────┘
```

---

## 3. The vault key — the quantum-safe one

This is the actual subject of the project. It is **not** an ordinary Solana
keypair. It is a Winternitz one-time key: 34 secret values derived from one
32-byte seed.

### Make one

```bash
npm run keygen my-first-vault
```

**What you should see:**

```
  New Winternitz key: my-first-vault

  Saved to      keys/my-first-vault.seed.json
  Public hash   99c5ca07c7410b49...

  The public hash is what goes on-chain. The seed never leaves your machine.
  This key signs exactly ONCE.
```

### The two rules

```
 ┌──────────────────────────────────────────────────────────────┐
 │  RULE 1: THE SEED IS THE KEY                                 │
 │                                                              │
 │  Whoever has the 32-byte seed can empty the vault. There is  │
 │  no password on top of it, no second factor, nothing. The    │
 │  keys/ folder is in .gitignore so git will not pick it up —  │
 │  but that protects you from GitHub, not from anyone who      │
 │  gets hold of your laptop.                                   │
 └──────────────────────────────────────────────────────────────┘
```

```
 ┌──────────────────────────────────────────────────────────────┐
 │  RULE 2: ONE SIGNATURE. EVER.                                │
 │                                                              │
 │  Sign once with a Winternitz key and it is spent, like a     │
 │  struck match.                                               │
 │                                                              │
 │  This is not a limitation we chose. It is how the maths      │
 │  works. A signature reveals part of the private key. One     │
 │  signature reveals a safe amount. TWO signatures over        │
 │  different messages reveal enough for a stranger to build    │
 │  a third signature of their own choosing — and empty the     │
 │  vault.                                                      │
 │                                                              │
 │  The program enforces it: a vault sets `spent` on its first  │
 │  successful withdrawal and never accepts another signature.  │
 │  That is also why the leftover is swept into a fresh vault   │
 │  with a fresh key in the very same instruction — so money    │
 │  is never left sitting behind a burned key.                  │
 └──────────────────────────────────────────────────────────────┘
```

### So you need a new key for every withdrawal

The normal rhythm is: make the next key *before* you spend the current one,
because the withdrawal has to name the successor key as part of what it signs.

```bash
npm run keygen vault-001   # guards the vault now
npm run keygen vault-002   # will guard the leftover
```

When you withdraw from `vault-001`, you pass `vault-002`'s public hash as the
`nextPkHash`. The program creates the successor vault and moves the remainder
into it, all in one transaction.

---

## Fixed keys for testing

`tests/vectors.json` contains a **fixed, published seed** of
`0101...01`. It exists so the JavaScript and the Rust can be checked against
the same numbers.

```
 ┌──────────────────────────────────────────────────────────────┐
 │  That seed is in a public GitHub repo. It is a test fixture  │
 │  and nothing else. Never put anything in a vault guarded by  │
 │  it, not even on devnet — anyone reading this file can       │
 │  sign for it.                                                │
 └──────────────────────────────────────────────────────────────┘
```

For anything you actually run, use `npm run keygen`, which pulls from your
operating system's randomness.

---

## Quick reference

```bash
# wallet
solana-keygen new --no-bip39-passphrase   # make one
solana config set --url devnet            # point at the practice network
solana address                            # show it (paste into a faucet)
solana balance                            # check the play money arrived

# program
anchor keys sync                          # give the program its address

# vault
npm run keygen <name>                     # make a one-time quantum-safe key
```

| I need... | Go to |
|---|---|
| Free devnet SOL | https://faucet.solana.com |
| A backup faucet | https://faucet.quicknode.com/solana/devnet |
| A third faucet | https://devnetfaucet.org |
| To see my transactions | https://explorer.solana.com (switch to Devnet, top right) |
