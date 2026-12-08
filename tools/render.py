#!/usr/bin/env python3
"""Render the plates with headless Chrome (real var() support) at several widths."""
import os, re, sys, subprocess, shutil, glob

ART="/home/claude/medici-vaulting/site/art"
TMP="/tmp/mrender"
PAL = {"void":"#070910","gold":"#c9a356","goldHi":"#e3c383","fg":"#e8eaf0",
       "fg2":"#9aa1b2","fg3":"#636b7d","line":"#1f2533"}

def vb(src):
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', src)
    return float(m.group(1)), float(m.group(2))

def harness(src, w):
    vw, vh = vb(src)
    h = round(w*vh/vw)
    vars_css = ";".join(f"--{k}:{v}" for k,v in PAL.items())
    html = (f'<!doctype html><meta charset="utf-8"><style>'
            f'html,body{{margin:0;padding:0;background:{PAL["void"]};{vars_css}}}'
            f'#w{{width:{w}px;height:{h}px}}svg{{display:block}}</style>'
            f'<div id="w">{src}</div>')
    return html, w, h

def shot(name, w):
    src = open(os.path.join(ART,name)).read()
    html, ww, hh = harness(src, w)
    base = name.replace(".svg","")
    hp = os.path.join(TMP, f"{base}_{w}.html")
    op = os.path.join(TMP, f"{base}_{w}.png")
    open(hp,"w").write(html)
    if os.path.exists(op): os.remove(op)
    r = subprocess.run(["google-chrome","--headless=new","--disable-gpu","--no-sandbox",
         "--hide-scrollbars","--force-device-scale-factor=1",
         f"--window-size={ww},{hh}", f"--screenshot={op}", "--virtual-time-budget=1500",
         f"file://{hp}"], capture_output=True, text=True, timeout=120)
    if not os.path.exists(op):
        print("FAIL", name, w, r.stderr[-600:]); return None
    return op

if __name__=="__main__":
    os.makedirs(TMP, exist_ok=True)
    names = sys.argv[1:] or sorted(os.path.basename(p) for p in glob.glob(ART+"/*.svg"))
    widths = [240,900]
    env = os.environ.get("WIDTHS")
    if env: widths=[int(x) for x in env.split(",")]
    for n in names:
        for w in widths:
            p = shot(n,w)
            if p: print("ok", p, os.path.getsize(p))
