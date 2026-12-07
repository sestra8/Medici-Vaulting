/**
 * Check whether this machine is ready to build and deploy to devnet.
 *
 *   npm run doctor
 *
 * Every check says what it found and, if something is wrong, the exact
 * command to fix it. Nothing here changes anything -- it only looks.
 *
 * Run this before `anchor build` and again before `anchor deploy`. Most of
 * the time lost to a first deploy goes on one missing thing with an error
 * message that does not say which.
 */

import { execSync } from "node:child_process";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { homedir } from "node:os";

type State = "ok" | "warn" | "bad";

const RESULTS: { state: State; title: string; detail: string; fix?: string }[] = [];

function run(cmd: string): string | null {
  try {
    return execSync(cmd, { stdio: ["ignore", "pipe", "ignore"] }).toString().trim();
  } catch {
    return null;
  }
}

function add(state: State, title: string, detail: string, fix?: string) {
  RESULTS.push({ state, title, detail, fix });
}

const ROOT = process.cwd();

// ── 1. Node ───────────────────────────────────────────────────────────
{
  const major = Number(process.versions.node.split(".")[0]);
  if (major >= 22) {
    add("ok", "Node", `v${process.versions.node}`);
  } else {
    add("bad", "Node", `v${process.versions.node} is too old; this project needs 22 or newer.`,
      "fnm install 22 && fnm use 22");
  }
}

// ── 2. Rust ───────────────────────────────────────────────────────────
{
  const v = run("rustc --version");
  if (v) add("ok", "Rust", v);
  else add("bad", "Rust", "Not installed. The on-chain program is written in Rust.",
    `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh`);
}

// ── 3. Solana CLI ─────────────────────────────────────────────────────
const solana = run("solana --version");
{
  if (solana) add("ok", "Solana CLI", solana);
  else add("bad", "Solana CLI", "Not found on your PATH.",
    `sh -c "$(curl -sSfL https://release.anza.xyz/v3.1.10/install)"   # then open a NEW Terminal`);
}

// ── 4. Anchor ─────────────────────────────────────────────────────────
{
  const v = run("anchor --version");
  const want = "1.2.2";
  if (!v) {
    add("bad", "Anchor", "Not found on your PATH.",
      `cargo install --git https://github.com/solana-foundation/anchor avm --force && avm install ${want} && avm use ${want}`);
  } else if (!v.includes(want)) {
    add("warn", "Anchor", `${v} — this project is pinned to ${want}, and a different version may not compile.`,
      `avm install ${want} && avm use ${want}`);
  } else {
    add("ok", "Anchor", v);
  }
}

// ── 5. Wallet ─────────────────────────────────────────────────────────
const walletPath = join(homedir(), ".config", "solana", "id.json");
const hasWallet = existsSync(walletPath);
{
  if (hasWallet) {
    const addr = run("solana address");
    add("ok", "Wallet", addr ? `${addr}` : "Key file present.");
  } else {
    add("bad", "Wallet", "No keypair at ~/.config/solana/id.json.",
      "solana-keygen new --no-bip39-passphrase");
  }
}

// ── 6. Cluster ────────────────────────────────────────────────────────
{
  const url = run("solana config get json_rpc_url");
  if (!url) {
    add("warn", "Network", "Could not read your Solana config.", "solana config set --url devnet");
  } else if (/devnet/.test(url)) {
    add("ok", "Network", "devnet (the practice network — play money)");
  } else if (/mainnet/.test(url)) {
    add("bad", "Network", "Pointed at MAINNET. That is real money. This project is devnet-only and unaudited.",
      "solana config set --url devnet");
  } else {
    add("warn", "Network", url.replace(/^.*?:\s*/, ""), "solana config set --url devnet");
  }
}

// ── 7. Balance ────────────────────────────────────────────────────────
if (solana && hasWallet) {
  const raw = run("solana balance");
  const sol = raw ? parseFloat(raw) : NaN;
  if (Number.isNaN(sol)) {
    add("warn", "Test SOL", "Could not read your balance. The network may be unreachable.");
  } else if (sol >= 5) {
    add("ok", "Test SOL", `${sol} SOL — enough to deploy.`);
  } else if (sol > 0) {
    add("warn", "Test SOL", `${sol} SOL. Deploying this program costs roughly 2–5. Top up before you deploy.`,
      "Open https://faucet.solana.com — `solana airdrop` no longer works on devnet");
  } else {
    add("bad", "Test SOL", "0 SOL. You cannot deploy without devnet SOL.",
      "Open https://faucet.solana.com and paste your address (see docs/WHERE-TO-GET-KEYS.md)");
  }
}

// ── 8. Program ID synced ──────────────────────────────────────────────
{
  const libPath = join(ROOT, "programs", "medici-vault", "src", "lib.rs");
  const lib = existsSync(libPath) ? readFileSync(libPath, "utf8") : "";
  const declared = lib.match(/declare_id!\("([^"]+)"\)/)?.[1];
  const keypair = join(ROOT, "target", "deploy", "medici_vault-keypair.json");

  if (declared === "Medic1VauLt11111111111111111111111111111111") {
    add("bad", "Program address", "Still the placeholder. Deploy will fail until the program has a real address.",
      "anchor keys sync && anchor build");
  } else if (!declared) {
    add("warn", "Program address", "Could not read declare_id! from lib.rs.");
  } else if (!existsSync(keypair)) {
    add("warn", "Program address", `${declared} — but target/deploy/medici_vault-keypair.json is missing. Without it you cannot redeploy to this same address.`);
  } else {
    add("ok", "Program address", declared);
  }
}

// ── 9. Built? ─────────────────────────────────────────────────────────
{
  const deployDir = join(ROOT, "target", "deploy");
  const so = existsSync(deployDir)
    ? readdirSync(deployDir).filter((f) => f.endsWith(".so"))
    : [];
  if (so.length) add("ok", "Build", `${so.join(", ")} is built.`);
  else add("warn", "Build", "Not built yet. Needed before deploying or running the on-chain test.", "anchor build");
}

// ── 10. IDL ───────────────────────────────────────────────────────────
{
  const idl = join(ROOT, "target", "idl", "medici_vault.json");
  if (existsSync(idl)) add("ok", "IDL", "Present — the on-chain test can find the program.");
  else add("warn", "IDL", "Missing. `anchor run chain` will stop with 'No IDL found'.", "anchor build");
}

// ── Report ────────────────────────────────────────────────────────────
const MARK = { ok: "  ok  ", warn: " todo ", bad: " STOP " };

console.log("\n  Medici Vaulting — environment check\n");
console.log("  " + "─".repeat(66));
for (const r of RESULTS) {
  console.log(`  [${MARK[r.state]}] ${r.title.padEnd(16)} ${r.detail}`);
  if (r.fix) console.log(`${" ".repeat(27)}fix:  ${r.fix}`);
}
console.log("  " + "─".repeat(66));

const bad = RESULTS.filter((r) => r.state === "bad").length;
const warn = RESULTS.filter((r) => r.state === "warn").length;

if (bad) {
  console.log(`\n  ${bad} thing${bad === 1 ? "" : "s"} must be fixed before you can deploy.`);
  console.log("  Work down the STOP lines above, then run this again.\n");
  process.exit(1);
} else if (warn) {
  console.log(`\n  Ready to build. ${warn} thing${warn === 1 ? "" : "s"} still to do before deploying:`);
  console.log("  run the fixes above, then this again.\n");
} else {
  console.log("\n  Everything is ready. Next:\n");
  console.log("      anchor deploy --provider.cluster devnet");
  console.log("      anchor run chain\n");
}
