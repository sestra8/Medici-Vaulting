#!/usr/bin/env python3
import os, re, glob
ART="/home/claude/medici-vaulting/site/art"
ORDER=["palle-orbit.svg","armillary.svg","quadrant.svg","star-chart.svg","giglio.svg","florin.svg"]
TITLE={"palle-orbit.svg":"the palle as an orbital diagram","armillary.svg":"armillary sphere",
       "quadrant.svg":"mural quadrant","star-chart.svg":"star chart plate",
       "giglio.svg":"Florentine lily","florin.svg":"gold florin, obverse"}
files=[n for n in ORDER if os.path.exists(os.path.join(ART,n))]
files+=[os.path.basename(x) for x in sorted(glob.glob(ART+"/*.svg")) if os.path.basename(x) not in files]

def vb(n):
    m=re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', open(os.path.join(ART,n)).read())
    return m.group(1), m.group(2)

rows=[]
for n in files:
    w,h = vb(n)
    sizes="".join(
        f'<figure class="s"><img src="{n}" alt="{n}" style="width:{s}px"><figcaption>{s}px</figcaption></figure>'
        for s in (240,420,900))
    rows.append(f'''<section>
  <h2>{n}<span class="m">viewBox 0 0 {w} {h} &middot; {TITLE.get(n,"")}</span></h2>
  <div class="row">{sizes}</div>
</section>''')

inline="".join(
    f'<figure class="s"><div class="ih">{open(os.path.join(ART,n)).read().split("?>")[-1]}</div>'
    f'<figcaption>{n}</figcaption></figure>' for n in files)

html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Medici &mdash; plate proofs</title>
<style>
  :root{{
    --void:#070910; --gold:#c9a356; --goldHi:#e3c383;
    --fg:#e8eaf0; --fg2:#9aa1b2; --fg3:#636b7d; --line:#1f2533;
  }}
  *{{box-sizing:border-box}}
  body{{margin:0;padding:40px 32px 90px;background:var(--void);color:var(--fg2);
       font:14px/1.6 Cardo,"EB Garamond","Times New Roman",Georgia,serif}}
  header{{max-width:980px;margin:0 auto 46px;border-bottom:1px solid var(--line);padding-bottom:22px}}
  h1{{margin:0 0 8px;font-size:17px;font-weight:400;letter-spacing:.42em;color:var(--gold);
      text-transform:uppercase}}
  header p{{margin:0;max-width:62ch;color:var(--fg3);font-size:13px}}
  section{{max-width:980px;margin:0 auto 54px}}
  h2{{font-size:13px;font-weight:400;letter-spacing:.26em;color:var(--fg);margin:0 0 16px;
      padding-bottom:9px;border-bottom:1px solid var(--line);text-transform:uppercase}}
  .m{{float:right;letter-spacing:.14em;color:var(--fg3);font-size:11px;text-transform:none}}
  .row{{display:flex;flex-wrap:wrap;gap:26px;align-items:flex-start}}
  figure.s{{margin:0}}
  figure.s img{{display:block;background:var(--void);border:1px solid var(--line)}}
  .ih{{width:300px;border:1px solid var(--line)}}
  .ih svg{{display:block}}
  figcaption{{margin-top:7px;font-size:11px;letter-spacing:.2em;color:var(--fg3)}}
</style></head>
<body>
<header>
  <h1>Medici &mdash; plate proofs</h1>
  <p>Six hand-authored plates on the house palette. Each is shown at 240, 420 and 900 pixels
  wide, loaded as a standalone file so the <code>var()</code> fallbacks are what you see.
  The last block inlines the same files into this page, where they inherit the custom
  properties from <code>:root</code> instead.</p>
</header>
{"".join(rows)}
<section>
  <h2>Inlined &mdash; palette inherited from the host page<span class="m">300px</span></h2>
  <div class="row">{inline}</div>
</section>
</body></html>
'''
open(os.path.join(ART,"preview.html"),"w").write(html)
print("preview.html:", len(html), "bytes,", len(files), "plates")
