/* ═══════════════════════════════════════════════════════════
   Content studio.
   A library of post drafts derived from the site's own content.
   Every post is ready to send; the composer fine-tunes them.
   ═══════════════════════════════════════════════════════════ */
(() => {
  // Each draft carries: format tag, source (which site page), venue (X/Reddit),
  // body, and an optional thread continuation for openers. Every piece of data
  // here comes from a specific finding on the site — nothing is invented.
  const POSTS = [
    // ── VERIFICATION (the pinned asset) ─────────────────────────────────────
    {f:'verify', s:'desk', v:'x', b:
`We will NEVER contact you first.
We will NEVER ask for a seed phrase.
We will NEVER ask you to move funds.
We will NEVER charge to recover anything.
Everything we publish is on our site, sourced. If it is not there, it is not us.`},

    // ── DATA / FINDINGS, drawn from harm.html ───────────────────────────────
    {f:'data', s:'harm', v:'x', b:
`Crypto is 54% of all reported US internet-crime losses in 2025.
$11.37bn.
That is not a projection or a market-cycle number. That is the FBI IC3 annual report. Almost none of it was cryptography failing.`},

    {f:'data', s:'harm', v:'x', b:
`Fewer than half of crypto users can identify a seed phrase.
43.4% — peer-reviewed, CHI 2025, n=643.
58% thought they could choose it like a password. Over half store it in cloud or email.
Procedural training does not fix a conceptual gap.`},

    {f:'data', s:'harm', v:'x', b:
`84% of token launches had sniper bots buying within ~2 seconds.
24% had wallets controlled by the creator in the creation block.
Median rug pull: 17 minutes.
Copying insider wallets: lost money in all 32 out-of-sample configurations.
"Being early" is arithmetic, not skill.`},

    {f:'data', s:'harm', v:'x', b:
`Age does not predict being targeted. It predicts how much is taken.
Complaint counts are flat from 30 onward.
Dollars per complaint: ~$16k in your 20s → ~$99k at 60+.
Victims 60+ account for about 39% of reported crypto losses.`},

    {f:'data', s:'harm', v:'x', b:
`Impersonation scams grew about 1,400% in 2025.
Average payment size up over 600%.
The archetype: a fake support agent contacting a worried user.
A credible security desk is an ideal thing to counterfeit. Verify by site, not by DM.`},

    // ── REFUSALS / LIMITATIONS (the differentiating tone) ───────────────────
    {f:'refusal', s:'index', v:'x', b:
`Our own score against our own ten gates: 30/100.
We would not graduate ourselves.
One gate of ten.
That number is on the first screen of every page.`},

    {f:'refusal', s:'launchpad', v:'x', b:
`Projects we have launched: 0.
Capital raised: 0.
Outside audits: 0.
A launchpad with three impressive numbers in its first screen is lying about one of them.`},

    {f:'refusal', s:'yield', v:'x', b:
`We do not take deposits.
We do not hold funds.
We do not pay yield.
Four of the largest consumer yield products that promised otherwise lost over $10bn of customer assets in 2022. One founder is serving 12 years.`},

    {f:'refusal', s:'index', v:'x', b:
`Things we will never say: "safe", "protected", "quantum-proof".
Hash-based signatures are a reasoned bet on current mathematics, not a proof. Nothing ships with words it cannot defend.`},

    // ── FINDINGS from the Watch Desk briefs ────────────────────────────────
    {f:'finding', s:'desk', v:'x', b:
`NSA told national-security operators to move off current cryptography immediately.
Eight major tech companies said the same thing the same day.
Officials did not name the affected algorithms.
A 2030 migration became a this-quarter decision.`},

    {f:'finding', s:'desk', v:'x', b:
`Upbit lost ~$30m in Solana-network assets.
A day after a $10.3bn acquisition was announced for its parent company.
Same shape as Bybit, same shape as Drift: not a broken contract. A compromised authority.`},

    {f:'finding', s:'desk', v:'x', b:
`Bybit lost ~$1.5bn because the signing screen showed a routine transfer and the transaction handed over a cold wallet.
The signers followed procedure. The procedure was the vulnerability.
If your control is "the human checks the screen", you do not have a control.`},

    {f:'finding', s:'desk', v:'x', b:
`A published Winternitz crate was forgeable.
The flaw: it shipped without a correct checksum.
Winternitz signature elements can always be walked forward. Without a checksum that forces every forgery to find a preimage, one signature forges any dominant message.
Read the test called forward_walking_forgery_is_rejected.`},

    // ── QUOTES from the graveyard (yield.html) ─────────────────────────────
    {f:'quote', s:'yield', v:'x', b:
`"They preyed on hope."
A prosecutor describing the founder of Celsius, which lost $5bn of customer assets. He was sentenced to 12 years.
Every product on the graveyard page used the same pitch: safer than a bank.`},

    {f:'quote', s:'yield', v:'x', b:
`Celsius: $5bn lost. Founder sentenced to 12 years.
Genesis via Gemini Earn: ~$900m frozen for 340,000 retail customers.
BlockFi: $100m SEC penalty for selling unregistered yield accounts.
Anchor on TerraUSD: 98% peg loss in under a month.
All promised yield. All advertised a number.`},

    // ── EXPLAINERS (shorter pieces that teach) ─────────────────────────────
    {f:'finding', s:'yield', v:'x', b:
`There are only five sources of yield in crypto:
1. Someone borrowed it.
2. The chain is paying you to secure it.
3. Traders are paying you fees.
4. The protocol prints its own token.
5. The next depositor.
If a product cannot tell you which of the five it is, you have your answer.`},

    {f:'finding', s:'launchpad', v:'x', b:
`The one-time-key constraint in a line:
A Winternitz signature reveals part of its secret. Sign twice and the second signature leaks enough to forge a third.
The vault burns the key on first use and sweeps the remainder to a successor in the same instruction.
That is not a UX choice. It is the maths.`},

    {f:'finding', s:'index', v:'x', b:
`Solana accounts are secured by Ed25519 — an elliptic-curve scheme that Shor's algorithm breaks.
NIST has put dates on it: deprecated 2030, disallowed 2035.
Those dates were set when "quantum computer" meant a 2040 problem. The NSA has since pulled them forward.`},

    // ── THREAD OPENERS (each has a next tweet in `t2`) ─────────────────────
    {f:'quote', s:'harm', v:'x', b:
`If you have just lost crypto to a scam, the most dangerous hour is the next one.
11 of 26 interviewed victims were then targeted by a second scam.
4 paid again — "withdrawal fees" or "taxes".
A thread on what actually works and what does not. →`,
     t2:[
       `Three facts worth memorising, because they are absolute:
1. Private companies cannot issue seizure orders.
2. Exchanges freeze funds only through their own legal process.
3. Law enforcement never charges victims a fee.
Anyone contradicting any of these is not telling the truth.`,
       `What recovery scams look like: an urgent email, a fake FBI badge, a promise to trace funds for an upfront payment.
Fake law firms alone took $9.9m from crypto victims in a single year (FBI PSA I-062424).`,
       `Honest actors mostly cannot recover funds. They should not claim to. If the first move anyone offers you is "I can get it back for X dollars", walk.`,
       `If what you really need is triage — what to report, to whom, within what window — IC3.gov has the FBI reporting form. Report within days, not weeks. Nothing anyone else offers is more useful than that.`,
     ]},

    {f:'quote', s:'launchpad', v:'x', b:
`A launchpad whose projects all "graduate" has told you nothing about its standards.
The refusals are the only evidence that the gates do anything.
A thread on what we check, and what we reject. →`,
     t2:[
       `The ten gates, in one sentence each:
1. Minting switched off. 2. Freezing switched off. 3. No hidden token mover.
4. Liquidity locked. 5. Top ten holders under 35%. 6. Upgrades behind a time lock.`,
       `7. Live code matches an outside audit by someone not paid for the answer.
8. Signers are separate people. 9. Signing setup reviewed by someone outside the project.
10. Quantum key plan on file.`,
       `Graduation requires 80 points, all ten gates, and a named human signing off. The credential expires after six months because key hygiene decays.
We score ourselves: 30/100. One gate out of ten. We publish it.`,
       `A worked refusal: a project was turned down at gate 2 for an unexplained live mint authority. They may reapply the day it is fixed. That is the entire disposition.`,
     ]},

    // ── REDDIT-SHAPED POSTS (longer) ───────────────────────────────────────
    {f:'data', s:'harm', v:'reddit',
     b:`The data on why consumers lose money in crypto, with sources`,
     r:`Spent a few days pulling actual sources — FBI IC3, FTC Consumer Sentinel, Chainalysis, FCA — rather than the usual "crypto losses are up" marketing numbers. Three findings jumped out:

**1. Crypto is now most reported US internet-crime losses by dollar value.**
FBI IC3 2025: 181,565 complaints, $11.37bn — 54% of all reported internet-crime losses. ([report](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf))

**2. Age predicts loss size, not targeting.**
Complaint counts are flat from 30 upward. Dollars per complaint: ~$16k in your 20s, ~$99k at 60+. Victims 60+ account for ~39% of reported crypto losses — not because they are targeted more, but because more is taken when they are.

**3. The biggest unserved gap is after a loss, not before.**
USENIX SOUPS 2025 interviewed 26 investment-scam victims. 6 of 7 who went to police were told the case was hard to pursue. 7 never reported out of shame. **11 of 26 were then hit by recovery scams.** Fake law firms alone took $9.9m from crypto victims in a single year (FBI PSA I-062424).

The only product currently serving the moment after a loss is fraud. That is the entire argument for a non-commercial triage service.

Full data at the site in bio. All figures dated at point of use.`},

    {f:'refusal', s:'yield', v:'reddit',
     b:`Every yield in crypto is one of five things. The fifth is not yield.`,
     r:`A simple framework after too many threads where someone asks "is 24% APY on X real".

**Every return is one of these:**

1. Someone borrowed it — real income. Risk: default past collateral.
2. The chain is paying you to secure it (staking) — real work. Risk: measured in tokens.
3. Traders are paying you fees (LP) — real income, but the pool rebalances against you.
4. The protocol prints its own token — this is **not** income. It is dilution with your name on it. A 40% APY of this kind is a 40% bet on that token.
5. The next depositor is paying you — there is no source. Works until redemptions exceed inflows on one bad week.

**The one-sentence test:** ask a yield product which of these five it is. If it cannot answer, you have your answer.

Checkpoint, 2022: Celsius ($5bn customer losses, founder got 12 years), BlockFi ($100m SEC penalty, charged before any collapse), Genesis via Gemini Earn ($900m frozen for 340k customers), Anchor on TerraUSD (98% peg loss in under a month). All of them advertised a number on the banner.

Not advice. Read the sources before you trust any framework including this one.`},

    // ── CORRECTIONS (the rarest and most valuable tag) ─────────────────────
    {f:'correction', s:'desk', v:'x', b:
`A correction. Of ten briefs, we got one scale wrong. S4 was defined as "money lost". A brief rated S4 for an NSA advisory showed that label though nothing was lost. The rating was right and the scale was wrong. S4 now reads "critical". The rest of the scale is unchanged. First correction published, documented, dated.`},
  ];

  const FORMATS = {verify:'Verify', data:'Data', finding:'Finding', refusal:'Refusal',
    quote:'Quote', correction:'Correction'};
  const SOURCES = {desk:'Watch Desk', harm:'Data', yield:'Yield', launchpad:'Launch', index:'Home'};
  const VENUES  = {x:'X', reddit:'Reddit'};

  const state = { f:new Set(['verify','data','finding','refusal','quote','correction']),
                  s:new Set(['desk','harm','yield','launchpad','index']),
                  v:new Set(['x','reddit']),
                  active:null };

  const el = id => document.getElementById(id);
  function count(obj, key){ return POSTS.filter(p => p[key] === obj).length; }

  function renderFilters() {
    const spec = [
      ['filterFormat','f', Object.keys(FORMATS), FORMATS],
      ['filterSource','s', Object.keys(SOURCES), SOURCES],
      ['filterVenue', 'v', Object.keys(VENUES),  VENUES],
    ];
    for (const [id, key, keys, labels] of spec) {
      const host = el(id); host.innerHTML = '';
      for (const k of keys) {
        const b = document.createElement('button');
        b.className = 'fchip' + (state[key].has(k) ? ' on' : '');
        const c = POSTS.filter(p => p[key === 'f' ? 'f' : key === 's' ? 's' : 'v'] === k).length;
        b.innerHTML = `<span>${labels[k]}</span><span class="ct">${c}</span>`;
        b.onclick = () => {
          if (state[key].has(k)) state[key].delete(k); else state[key].add(k);
          if (!state[key].size) state[key].add(k); // never leave a category empty
          renderFilters(); renderFeed();
        };
        host.appendChild(b);
      }
    }
  }

  function renderFeed() {
    const feed = el('feed'); feed.innerHTML = '';
    const list = POSTS.filter(p => state.f.has(p.f) && state.s.has(p.s) && state.v.has(p.v));
    if (!list.length) {
      feed.innerHTML = `<p style="color:var(--fg-3);font-size:14px">
        Nothing matches. Turn a filter back on.</p>`; return;
    }
    list.forEach((p, idx) => {
      const body = p.b; const ch = body.length; const over = p.v === 'x' && ch > 280;
      const d = document.createElement('div');
      d.className = 'post' + (state.active === p ? ' on' : '');
      d.innerHTML = `
        <div class="post-h">
          <span class="ft ${p.f}">${FORMATS[p.f]}</span>
          <span class="src">${SOURCES[p.s]}${p.t2 ? ' · thread' : ''}</span>
          <span class="src">${VENUES[p.v]}</span>
        </div>
        <p class="body">${body.replace(/</g,'&lt;')}</p>
        <div class="foot">
          <span>via Medici</span>
          <span class="ch${over?' over':''}">${ch} ${p.v === 'x' ? '/ 280' : 'char'}</span>
        </div>`;
      d.onclick = () => { state.active = p; renderFeed(); loadIntoComposer(p); };
      feed.appendChild(d);
    });
  }

  function loadIntoComposer(p) {
    el('editor').value = p.b;
    updateComposer();
  }

  function updateComposer() {
    const txt = el('editor').value;
    const ch = txt.length;
    el('chCount').innerHTML = `<b>${ch}</b> / 280`;
    el('chCount').className = ch > 280 ? 'over' : '';
    const bar = el('chBar');
    bar.style.width = Math.min(100, (ch/280)*100).toFixed(1) + '%';
    bar.className = ch > 280 ? 'over' : ch > 250 ? 'near' : '';
    const encoded = encodeURIComponent(txt);
    el('openX').href = 'https://twitter.com/intent/tweet?text=' + encoded;
    const r = state.active;
    if (r && r.v === 'reddit') {
      el('openRedditCrypto').href = 'https://www.reddit.com/r/CryptoCurrency/submit?title='
        + encodeURIComponent(r.b) + '&text=' + encodeURIComponent(r.r || '');
    } else {
      el('openRedditCrypto').href = 'https://www.reddit.com/r/CryptoCurrency/submit?text='
        + encoded;
    }
  }

  el('editor').addEventListener('input', updateComposer);

  el('copyDraft').onclick = async () => {
    try { await navigator.clipboard.writeText(el('editor').value);
      const lbl = el('copyDraftLbl'); const prev = lbl.textContent;
      lbl.textContent = 'Copied ✓'; setTimeout(()=>lbl.textContent=prev,1500);
    } catch(e){}
  };

  // drafts persist in localStorage
  let saved = [];
  try { saved = JSON.parse(localStorage.getItem('medici-drafts') || '[]'); } catch(e){}
  el('saveCount').textContent = `${saved.length} draft${saved.length===1?'':'s'}`;
  el('saveDraft').onclick = () => {
    const v = el('editor').value.trim(); if (!v) return;
    saved.push({t: Date.now(), body: v});
    try { localStorage.setItem('medici-drafts', JSON.stringify(saved.slice(-50))); } catch(e){}
    el('saveCount').textContent = `${saved.length} draft${saved.length===1?'':'s'}`;
  };

  renderFilters(); renderFeed(); updateComposer();
})();
