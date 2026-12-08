#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────
#  The heavy half of the toolchain: Solana CLI and Anchor.
#
#  This is deliberately NOT part of the container build. Installing it
#  takes 10–20 minutes and most work on this repo does not need it:
#  the 12 signature tests, the site and the browser test console all
#  run on Node alone.
#
#  Run this only when you want to build or deploy the on-chain program.
# ─────────────────────────────────────────────────────────────────────
set -euo pipefail

SOLANA_VERSION="3.1.10"
ANCHOR_VERSION="1.2.2"

echo "──> Solana CLI ${SOLANA_VERSION}"
sh -c "$(curl -sSfL https://release.anza.xyz/v${SOLANA_VERSION}/install)"
export PATH="$HOME/.local/share/solana/install/active_release/bin:$PATH"
grep -q 'solana/install/active_release' "$HOME/.bashrc" 2>/dev/null || \
  echo 'export PATH="$HOME/.local/share/solana/install/active_release/bin:$PATH"' >> "$HOME/.bashrc"
solana --version

echo "──> Anchor ${ANCHOR_VERSION} via avm (this is the slow part)"
cargo install --git https://github.com/coral-xyz/anchor avm --locked --force
avm install "${ANCHOR_VERSION}"
avm use "${ANCHOR_VERSION}"
anchor --version

echo "──> A devnet keypair, if you do not have one"
[ -f "$HOME/.config/solana/id.json" ] || solana-keygen new --no-bip39-passphrase
solana config set --url devnet

echo
echo "Done. Now:  npm run doctor"
echo
echo "NOTE: 'solana airdrop' returns HTTP 410 on devnet and the CLI reports"
echo "that as a rate limit. Use a web faucet instead — MANUAL.md Part 3."
