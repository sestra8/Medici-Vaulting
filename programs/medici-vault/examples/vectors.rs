//! Generate cross-language test vectors.
//!
//! Run with:  cargo run --example vectors
//!
//! The TypeScript test suite checks itself against exactly these numbers. If
//! the Rust and the TypeScript ever drift apart, a vault would be created
//! with a public key the client can never produce a signature for -- funds
//! locked, permanently. So this file exists to make that drift impossible to
//! miss.

use medici_vault::winternitz::{chunks, recover_pk_hash, CHUNKS, HASH_LEN, SIG_LEN, W};
use solana_sha256_hasher::hashv;

/// Mirror of `deriveSk` in app/winternitz.ts.
fn derive_sk(seed: &[u8; 32]) -> Vec<[u8; HASH_LEN]> {
    (0..CHUNKS)
        .map(|i| hashv(&[seed, b"MEDICI_WOTS_SK_V1", &(i as u16).to_le_bytes()]).to_bytes())
        .collect()
}

fn hash_n(seed: &[u8; HASH_LEN], n: u16) -> [u8; HASH_LEN] {
    let mut cur = *seed;
    for _ in 0..n {
        cur = hashv(&[&cur]).to_bytes();
    }
    cur
}

fn public_key_hash(sk: &[[u8; HASH_LEN]]) -> [u8; HASH_LEN] {
    let mut flat = Vec::with_capacity(SIG_LEN);
    for element in sk {
        flat.extend_from_slice(&hash_n(element, W));
    }
    hashv(&[&flat]).to_bytes()
}

fn sign(sk: &[[u8; HASH_LEN]], msg: &[u8; 32]) -> Vec<u8> {
    let c = chunks(msg);
    let mut out = Vec::with_capacity(SIG_LEN);
    for (i, element) in sk.iter().enumerate() {
        out.extend_from_slice(&hash_n(element, W - c[i] as u16));
    }
    out
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{:02x}", b)).collect()
}

fn main() {
    let seed = [0x01u8; 32];
    let sk = derive_sk(&seed);
    let pk_hash = public_key_hash(&sk);

    // A fixed "withdrawal digest" built from fixed inputs.
    let vault = [0x11u8; 32];
    let destination = [0x22u8; 32];
    let next_pk_hash = [0x33u8; 32];
    let nonce: u64 = 7;
    let amount: u64 = 1_500_000_000;

    let digest = hashv(&[
        b"MEDICI_VAULT_WITHDRAW_V1",
        &vault,
        &nonce.to_le_bytes(),
        &destination,
        &amount.to_le_bytes(),
        &next_pk_hash,
    ])
    .to_bytes();

    let sig = sign(&sk, &digest);
    let recovered = recover_pk_hash(&digest, &sig).expect("length is correct");
    assert_eq!(recovered, pk_hash, "rust self-check failed");

    let c = chunks(&digest);

    println!("{{");
    println!("  \"seed\": \"{}\",", hex(&seed));
    println!("  \"pkHash\": \"{}\",", hex(&pk_hash));
    println!("  \"digest\": \"{}\",", hex(&digest));
    println!("  \"sigSha256\": \"{}\",", hex(&hashv(&[&sig]).to_bytes()));
    println!("  \"sigLen\": {},", sig.len());
    println!("  \"firstChunkValues\": {:?},", &c[..4]);
    println!("  \"checksumChunks\": {:?}", &c[CHUNKS - 2..]);
    println!("}}");
}
