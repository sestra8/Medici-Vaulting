/* ═══════════════════════════════════════════════════════════
   App shell — injects sidebar, top bar, and mobile bottom nav
   on every page. The active page is detected from location.
   ═══════════════════════════════════════════════════════════ */
(() => {
  // Each nav entry: slug, label, breadcrumb, filename, SVG icon path.
  const NAV = [
    {slug:'home',  l:'Home',    f:'index.html',
     i:'<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>'},
    {slug:'launch',l:'Launch',  f:'launchpad.html',
     i:'<path d="M14.5 3h5.5v5.5M20 3l-8.5 8.5M12 4H5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h13a2 2 0 0 0 2-2v-7"/>'},
    {slug:'desk',  l:'Watch Desk', f:'desk.html',
     i:'<circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="8"/><path d="M12 4v2M12 18v2M4 12h2M18 12h2"/>'},
    {slug:'yield', l:'Yield',   f:'yield.html',
     i:'<path d="M3 17l6-6 4 4 8-8M15 7h6v6"/>'},
    {slug:'data',  l:'Data',    f:'harm.html',
     i:'<path d="M4 20h16M6 20V10m4 10V6m4 14v-8m4 8V4"/>'},
    {slug:'console',l:'Console', f:'console.html',
     i:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9l3 3-3 3M13 15h4"/>'},
    {slug:'content',l:'Content', f:'social.html',
     i:'<path d="M3 5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H9l-4 4V5z"/><path d="M7 8h10M7 12h7"/>'},
  ];
  const BADGES = {desk:'10'};  // active briefs
  const HERE = (() => {
    const file = (location.pathname.split('/').pop() || 'index.html').toLowerCase();
    return (NAV.find(n => n.f === file) || NAV[0]).slug;
  })();
  const cur = NAV.find(n => n.slug === HERE);

  const svg = (d, cls='side-ico') =>
    `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor"
     stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;

  const MARK = `<svg class="mk" viewBox="0 0 32 32" aria-hidden="true">
    <circle cx="16" cy="16" r="15" fill="none" stroke="var(--line-3)" stroke-width="1"/>
    <circle cx="16" cy="6.6" r="3.1" fill="var(--gold)"/>
    <circle cx="8.2" cy="12.4" r="3.1" fill="var(--gold)" opacity=".82"/>
    <circle cx="23.8" cy="12.4" r="3.1" fill="var(--gold)" opacity=".82"/>
    <circle cx="8.2" cy="20.6" r="3.1" fill="var(--gold)" opacity=".64"/>
    <circle cx="23.8" cy="20.6" r="3.1" fill="var(--gold)" opacity=".64"/>
    <circle cx="16" cy="26" r="3.1" fill="var(--gold)" opacity=".46"/>
  </svg>`;

  // sidebar
  const side = document.createElement('aside'); side.id = 'side';
  side.innerHTML = `
    <a class="side-brand" href="index.html">${MARK}
      <b>Medici</b><span>PREVIEW</span></a>
    <div class="side-section">
      <p class="side-section-l">Workspace</p>
      <div class="side-list">
        ${NAV.map(n => `<a class="side-item ${n.slug===HERE?'on':''}" href="${n.f}">
          ${svg(n.i)}<span class="side-label">${n.l}</span>
          ${BADGES[n.slug]?`<span class="side-badge">${BADGES[n.slug]}</span>`:''}
        </a>`).join('')}
      </div>
    </div>
    <div class="side-foot">
      <div class="row"><span>Our own score</span><b>30 / 100</b></div>
      <div class="row" style="margin-top:6px"><span>Status</span><b style="color:var(--wait)">unaudited</b></div>
      <a href="https://github.com/sestra8/Medici-Vaulting" rel="noopener">
        <span>Source &middot; </span>github.com/sestra8
      </a>
    </div>`;

  // backdrop (mobile)
  const bd = document.createElement('div'); bd.id = 'backdrop';

  // top bar
  const top = document.createElement('div'); top.id = 'top';
  top.innerHTML = `
    <button class="top-collapse" id="sideToggle" aria-label="Toggle sidebar">
      ${svg('<path d="M3 6h18M3 12h12M3 18h18"/>', '')}
    </button>
    <div class="top-crumb">
      <span class="trunk">Medici</span><span class="sep">/</span><b>${cur.l}</b>
    </div>
    <div class="top-spacer"></div>
    <div class="top-status">
      <span class="chip chip-pulse"><span class="led wait"></span>Preview &middot; <b>0</b> launched</span>
      <span class="chip score">Score&nbsp;<b>30/100</b></span>
      <span class="chip status-pill"><b>W-OTS+</b> &middot; devnet</span>
    </div>`;

  // mobile bottom nav — only 5 items fit comfortably
  const mobile = document.createElement('nav'); mobile.id = 'mbot';
  mobile.innerHTML = NAV.slice(0,5).map(n => `
    <a href="${n.f}" class="${n.slug===HERE?'on':''}">${svg(n.i,'')}
      <span>${n.l.split(' ')[0]}</span></a>`).join('');

  document.body.classList.add('app');
  document.body.prepend(bd, side, top, mobile);

  // sidebar collapse persists via localStorage; mobile uses show-side
  const narrow = () => matchMedia('(max-width:860px)').matches;
  const setMini = v => {
    document.body.classList.toggle('mini', v);
    try { localStorage.setItem('medici-mini', v ? '1' : '0'); } catch(e){}
  };
  try { if (localStorage.getItem('medici-mini') === '1' && !narrow()) setMini(true); } catch(e){}

  document.getElementById('sideToggle').onclick = () => {
    if (narrow()) document.body.classList.toggle('show-side');
    else setMini(!document.body.classList.contains('mini'));
  };
  bd.onclick = () => document.body.classList.remove('show-side');

  // Replace the old legacy header/announcement with nothing — they're duplicates now.
  document.querySelectorAll('.annc, header:not(#top)').forEach(el => { if (!el.id || el.id!=='top') el.remove(); });
})();
