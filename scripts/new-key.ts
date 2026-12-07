/**
 * Make a brand new Winternitz key.
 *
 *   npm run keygen
 *
 * Writes a 32-byte seed to keys/<name>.seed.json and prints the public-key
 * hash, which is the only part that goes on-chain.
 *
 * THE SEED IS THE KEY. Anyone who gets it can empty the vault. The keys/
 * folder is in .gitignore, so it will not be committed by accident -- but
 * that only protects you from git, not from anyone with your laptop.
 *
 * AND REMEMBER: one seed, one signature, forever. After a vault pays out,
 * that seed is burned. The program will not accept it twice.
 */

import { randomBytes } from "node:crypto";
import { mkdirSync, writeFileSync, existsSync } from "node:fs";
import { join } from "node:path";

import { keyFromSeed } from "../app/winternitz.ts";

const name = process.argv[2] ?? `vault-${Date.now()}`;
const dir = join(process.cwd(), "keys");
const file = join(dir, `${name}.seed.json`);

if (existsSync(file)) {
  console.error(`\n  Refusing to overwrite ${file}`);
  console.error("  If you overwrite a seed you can never sign with it again,");
  console.error("  and anything in the vault it guards is stuck forever.\n");
  process.exit(1);
}

const seed = randomBytes(32);
const key = keyFromSeed(seed);

mkdirSync(dir, { recursive: true });
writeFileSync(
  file,
  JSON.stringify(
    {
      name,
      seed: seed.toString("hex"),
      pkHash: key.pkHash.toString("hex"),
      created: new Date().toISOString(),
      used: false,
      warning: "One signature only. The seed is the key. Never commit this file.",
    },
    null,
    2
  ),
  { mode: 0o600 }
);

console.log(`
  New Winternitz key: ${name}

  Saved to      keys/${name}.seed.json   (keep this secret, keep this safe)
  Public hash   ${key.pkHash.toString("hex")}

  The public hash is what goes on-chain. The seed never leaves your machine.
  This key signs exactly ONCE.
`);
