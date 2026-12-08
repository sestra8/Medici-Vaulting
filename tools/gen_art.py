#!/usr/bin/env python3
"""Generator for the Medici plate series. Geometry computed, path data emitted exactly."""
import math, random, os

OUT = "/home/claude/medici-vaulting/site/art"
os.makedirs(OUT, exist_ok=True)

VOID="var(--void, #070910)"
GOLD="var(--gold, #c9a356)"
GOLDHI="var(--goldHi, #e3c383)"
FG="var(--fg, #e8eaf0)"
FG2="var(--fg2, #9aa1b2)"
FG3="var(--fg3, #636b7d)"
LINE="var(--line, #1f2533)"
SERIF="Cardo, 'EB Garamond', 'Times New Roman', Georgia, serif"

def f(v):
    """compact number formatting"""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0","") else s

def head(vb, title, desc=None, uid="p"):
    w,h = vb[2], vb[3]
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
         f'width="100%" height="100%" preserveAspectRatio="xMidYMid meet" '
         f'role="img" aria-labelledby="{uid}-t {uid}-d" font-family="{SERIF}">\n'
         f'  <title id="{uid}-t">{title}</title>\n')
    if desc: s += f'  <desc id="{uid}-d">{desc}</desc>\n'
    return s

import re as _re
def write(name, body):
    """Raise any hairline that would fall below ~0.30 device px at a 240px render."""
    vbw = float(_re.search(r'viewBox="0 0 ([\d.]+)', body).group(1))
    floor = round(0.30 * vbw / 240.0, 2)
    def bump(m):
        v = float(m.group(1))
        return f'stroke-width="{f(floor)}"' if v < floor else m.group(0)
    body = _re.sub(r'stroke-width="([\d.]+)"', bump, body)
    p = os.path.join(OUT, name)
    open(p,"w").write(body)
    print(f"{name}: {len(body)} bytes  (hairline floor {floor})")

# ---------------------------------------------------------------- ellipse utils
def epnt(cx,cy,a,b,t):
    return (cx+a*math.cos(t), cy+b*math.sin(t))

def enorm(a,b,t):
    """outward unit normal of ellipse at parameter t"""
    nx, ny = math.cos(t)/a, math.sin(t)/b
    m = math.hypot(nx,ny)
    return nx/m, ny/m

def etick(cx,cy,a,b,t,inner,outer):
    x,y = epnt(cx,cy,a,b,t); nx,ny = enorm(a,b,t)
    return (f"M{f(x-nx*inner)} {f(y-ny*inner)}L{f(x+nx*outer)} {f(y+ny*outer)}")

# ================================================================ GIGLIO
# Florentine lily, viewBox 200x240, axis at x=100.
# Side petals sweep OUTWARD then the tips rise UP-and-OUT (never drooping).
G_CENTRE = ("M100 18C106 32 118 54 123 86C126 112 119 134 114 152"
            "L86 152C81 134 74 112 77 86C82 54 94 32 100 18Z")
G_SIDE   = ("M16 66C8 92 6 120 18 140C29 155 48 162 72 160"
            "C62 149 50 132 44 110C38 92 26 74 16 66Z")
G_BASE   = ("M84 163C86 178 83 190 71 199C84 197 93 201 100 212"
            "C107 201 116 197 129 199C117 190 114 178 116 163Z")
G_BAND   = ("M64 146H136C137.7 146 139 147.3 139 149V159C139 160.7 137.7 162 136 162"
            "H64C62.3 162 61 160.7 61 159V149C61 147.3 62.3 146 64 146Z")
G_STALK  = "M88 145C82 132 76 122 66 112"
G_VEIN_C = "M100 38C97 70 96 112 99 148"
G_VEIN_S = "M23 82C28 104 37 128 54 151"

def giglio(fill=GOLD, edge=GOLDHI, vein=VOID, sw=1.1, veinw=1.2, ident=""):
    """Returns the giglio drawing in its own 200x240 frame coordinates."""
    g = []
    g.append(f'<g fill="{fill}" stroke="{edge}" stroke-width="{f(sw)}" stroke-linejoin="round">')
    # side petals: author once, mirror the second
    g.append(f'<path d="{G_SIDE}"/>')
    g.append(f'<path d="{G_SIDE}" transform="translate(200,0) scale(-1,1)"/>')
    # stamens (Florentine: buds between the petals)
    g.append(f'<g fill="{fill}" stroke="{edge}" stroke-width="{f(sw)}">')
    g.append(f'<ellipse cx="61" cy="104" rx="5.8" ry="10" transform="rotate(-36 61 104)"/>')
    g.append(f'<ellipse cx="139" cy="104" rx="5.8" ry="10" transform="rotate(36 139 104)"/>')
    g.append('</g>')
    g.append(f'<path d="{G_BASE}"/>')
    g.append(f'<path d="{G_CENTRE}"/>')
    g.append(f'<path d="{G_BAND}"/>')
    g.append('</g>')
    # stamen stalks drawn over the petals
    g.append(f'<g fill="none" stroke="{edge}" stroke-width="{f(sw*1.9)}" stroke-linecap="round">')
    g.append(f'<path d="{G_STALK}"/>')
    g.append(f'<path d="{G_STALK}" transform="translate(200,0) scale(-1,1)"/>')
    g.append('</g>')
    # engraved veins
    g.append(f'<g fill="none" stroke="{vein}" stroke-width="{f(veinw)}" stroke-linecap="round" opacity="0.85">')
    g.append(f'<path d="{G_VEIN_C}"/>')
    g.append(f'<path d="{G_VEIN_S}"/>')
    g.append(f'<path d="{G_VEIN_S}" transform="translate(200,0) scale(-1,1)"/>')
    g.append('<path d="M68 150.5H132"/><path d="M68 157.5H132"/>')
    g.append(f'<path d="M100 168C98 180 97 192 99 204"/>')
    g.append('</g>')
    return "\n    ".join(g)

def giglio_fitted(cx, cy, height, **kw):
    """Place the giglio centred on (cx,cy) at the given total height."""
    s = height/240.0
    tx, ty = cx-100*s, cy-120*s
    return (f'<g transform="translate({f(tx)} {f(ty)}) scale({f(s)})">\n    '
            + giglio(**kw) + '\n  </g>')

def build_giglio():
    s = head((0,0,200,240), "Giglio — the Florentine lily",
             "A fleur-de-lis with side petals sweeping outward and upward and stamens between the petals.", uid="giglio")
    s += f'  <g>\n    {giglio()}\n  </g>\n</svg>\n'
    write("giglio.svg", s)


# ================================================================ PALLE ORBIT
# Six palle (1-2-2-1) read as bodies on concentric elliptical tracks
# about one common focus.  Orbit axes are solved so each ball lies exactly
# on its own track:  dx^2/a^2 + dy^2/b^2 = 1.
CX, CY = 300.0, 196.0
PALLE = [  # label, x, y, r, chosen semi-major a
    ("I",   300.0,  96.0, 34.0, 165.0),
    ("II",  222.0, 152.0, 25.0, 130.0),
    ("III", 378.0, 152.0, 25.0, 108.0),
    ("IV",  234.0, 226.0, 23.0, 100.0),
    ("V",   366.0, 226.0, 23.0,  86.0),
    ("VI",  300.0, 294.0, 21.0, 245.0),
]

def solve_b(dx, dy, a):
    """semi-minor axis of the centred ellipse of semi-major a through (dx,dy)"""
    if abs(dx) < 1e-9: return abs(dy)
    k = 1.0 - (dx*dx)/(a*a)
    if k <= 1e-9: raise ValueError("a too small")
    return math.sqrt(dy*dy/k)

def palla(x, y, r, bright=False):
    """an engraved sphere: one very subtle radial fill, gold limb, engraved hatching"""
    o = []
    o.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#palle-sph)" '
             f'stroke="{GOLD}" stroke-width="{f(2.0 if bright else 1.7)}"/>')
    if bright:
        o.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r+4.5)}" fill="none" stroke="{GOLD}" stroke-width="0.9" opacity="0.6"/>')
    # engraved hatch: short arcs following the lower-right limb
    d=[]
    for k,(rr,a0,a1) in enumerate((( r-3.2, -4, 92), (r-7.0, 10, 78), (r-11.0, 24, 64))):
        if rr < 3: continue
        p0=(x+rr*math.cos(math.radians(a0)), y+rr*math.sin(math.radians(a0)))
        p1=(x+rr*math.cos(math.radians(a1)), y+rr*math.sin(math.radians(a1)))
        d.append(f"M{f(p0[0])} {f(p0[1])}A{f(rr)} {f(rr)} 0 0 1 {f(p1[0])} {f(p1[1])}")
    o.append(f'<path d="{"".join(d)}" fill="none" stroke="{GOLDHI}" stroke-width="0.75" opacity="0.4"/>')
    return "\n    ".join(o)

def build_palle():
    W,H = 640,420
    s = head((0,0,W,H), "Palle in orbit — the Medici arms as an orbital diagram",
             "The six Medici palle arranged one, two, two, one and set on six concentric "
             "elliptical tracks about a common focus; the uppermost bears the Florentine lily.", uid="palle")
    out = []
    out.append(f'<defs><radialGradient id="palle-sph" cx="36%" cy="30%" r="78%">'
               f'<stop offset="0" stop-color="{GOLD}" stop-opacity="0.38"/>'
               f'<stop offset="0.62" stop-color="{GOLD}" stop-opacity="0.20"/>'
               f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0.08"/>'
               f'</radialGradient></defs>')
    # ---- plate frame
    out.append(f'<g fill="none" stroke="{LINE}">')
    out.append(f'<rect x="9" y="9" width="{W-18}" height="{H-18}" stroke-width="1.2"/>')
    out.append(f'<rect x="15.5" y="15.5" width="{W-31}" height="{H-31}" stroke-width="0.7"/>')
    out.append('</g>')
    # corner ticks
    ct=[]
    for (ax,ay,sx,sy) in ((15.5,15.5,1,1),(W-15.5,15.5,-1,1),(15.5,H-15.5,1,-1),(W-15.5,H-15.5,-1,-1)):
        ct.append(f"M{f(ax)} {f(ay+sy*13)}L{f(ax)} {f(ay)}L{f(ax+sx*13)} {f(ay)}")
    out.append(f'<path d="{"".join(ct)}" fill="none" stroke="{GOLD}" stroke-width="1.1" opacity="0.75"/>')

    # ---- the shield, as a faint engraved watermark
    out.append(f'<path d="M164 60H436C436 172 404 268 300 338C196 268 164 172 164 60Z" '
               f'fill="none" stroke="{FG3}" stroke-width="1" opacity="0.17"/>')
    # ---- orbits
    orbits=[]
    for (lab,x,y,r,a) in PALLE:
        b = solve_b(x-CX, y-CY, a)
        orbits.append((lab,x,y,r,a,b))
    # outermost first so inner tracks sit on top
    for (lab,x,y,r,a,b) in sorted(orbits, key=lambda o:-o[4]):
        out.append(f'<ellipse cx="{f(CX)}" cy="{f(CY)}" rx="{f(a)}" ry="{f(b)}" fill="none" '
                   f'stroke="{FG3}" stroke-width="0.9" opacity="0.85"/>')
        # station ticks every 30 degrees of eccentric anomaly
        d=[]
        for k in range(12):
            t = math.radians(k*30)
            d.append(etick(CX,CY,a,b,t, 0, 4.5 if k%3 else 7.5))
        out.append(f'<path d="{"".join(d)}" fill="none" stroke="{FG3}" stroke-width="0.7" opacity="0.6"/>')
    # graduated band around the outermost track
    lab,x,y,r,a,b = max(orbits, key=lambda o:o[4])
    out.append(f'<ellipse cx="{f(CX)}" cy="{f(CY)}" rx="{f(a+11)}" ry="{f(b+11)}" fill="none" '
               f'stroke="{LINE}" stroke-width="0.9"/>')
    d=[]
    for k in range(72):
        t = math.radians(k*5)
        d.append(etick(CX,CY,a+11,b+11,t, 11 if k%6==0 else (6 if k%2==0 else 3), 0))
    out.append(f'<path d="{"".join(d)}" fill="none" stroke="{FG3}" stroke-width="0.6" opacity="0.55"/>')

    # ---- radial leaders from the common focus
    d=[]
    for (lab,x,y,r,a,b) in orbits:
        vx,vy = x-CX, y-CY; L=math.hypot(vx,vy); ux,uy = vx/L, vy/L
        d.append(f"M{f(CX+ux*17)} {f(CY+uy*17)}L{f(x-ux*(r+2))} {f(y-uy*(r+2))}")
    out.append(f'<path d="{"".join(d)}" fill="none" stroke="{FG3}" stroke-width="0.7" '
               f'stroke-dasharray="2 3.5" opacity="0.5"/>')

    # ---- the common focus
    out.append(f'<g stroke="{GOLD}" fill="none">')
    out.append(f'<circle cx="{f(CX)}" cy="{f(CY)}" r="14" stroke-width="0.7" stroke-dasharray="1.6 3" opacity="0.8"/>')
    out.append(f'<path d="M{f(CX-9)} {f(CY)}H{f(CX+9)}M{f(CX)} {f(CY-9)}V{f(CY+9)}" stroke-width="0.9"/>')
    out.append(f'<circle cx="{f(CX)}" cy="{f(CY)}" r="2.6" fill="{GOLD}" stroke="none"/>')
    out.append('</g>')

    # ---- the palle
    for i,(lab,x,y,r,a,b) in enumerate(orbits):
        out.append(palla(x,y,r,bright=(i==0)))
    # lily on the uppermost palla
    out.append(giglio_fitted(300, 96, 51, fill=GOLD, edge=GOLDHI, vein=VOID, sw=0.8, veinw=0.0001))

    # ---- numerals
    for (lab,x,y,r,a,b) in orbits:
        vx,vy = x-CX, y-CY; L=math.hypot(vx,vy) or 1; ux,uy = vx/L, vy/L
        lx,ly = x+ux*(r+13), y+uy*(r+13)+3.6
        out.append(f'<text x="{f(lx)}" y="{f(ly)}" fill="{GOLD}" font-size="11" letter-spacing="1.4" '
                   f'text-anchor="middle" opacity="0.95">{lab}</text>')

    # ---- lettering
    T = f'fill="{FG2}" font-size="10.5" letter-spacing="3.2"'
    out.append(f'<text x="28" y="33" {T}>PALLÆ MEDICEÆ</text>')
    out.append(f'<text x="{W-28}" y="33" fill="{GOLD}" font-size="10.5" letter-spacing="3.2" text-anchor="end">TABVLA I</text>')
    out.append(f'<text x="28" y="{H-24}" {T}>SEX CORPORA · ORBIBVS CONCENTRICIS · I–VI</text>')
    out.append(f'<text x="{W-28}" y="{H-24}" fill="{FG3}" font-size="10.5" letter-spacing="3.2" text-anchor="end">FOCVS COMMVNIS</text>')
    out.append(f'<text x="{f(CX+20)}" y="{f(CY+4)}" fill="{GOLD}" font-size="8" letter-spacing="2" opacity="0.8">F</text>')
    s += "  " + "\n  ".join(out) + "\n</svg>\n"
    write("palle-orbit.svg", s)

# ================================================================ ARMILLARY
def build_armillary():
    W,H = 420,480
    SX,SY = 210.0, 196.0
    R      = 150.0          # stand meridian ring
    Rs     = 128.0          # celestial sphere radius
    TILT   = 46.2           # polar axis inclined to the horizon (co-latitude)
    phi    = math.asin(33.0/Rs)      # foreshortening of the equatorial plane
    s = head((0,0,W,H), "Armillary sphere",
             "A Renaissance armillary sphere: graduated horizon ring, meridian, equator, "
             "tropics and ecliptic about a small earth, carried on a turned stand.", uid="arm")
    o=[]
    # ---------- stand meridian ring (a band with graduations on the upper left)
    o.append(f'<g fill="none" stroke="{GOLD}">')
    o.append(f'<circle cx="{f(SX)}" cy="{f(SY)}" r="{f(R)}" stroke-width="1.5"/>')
    o.append(f'<circle cx="{f(SX)}" cy="{f(SY)}" r="{f(R-9)}" stroke-width="1.1"/>')
    o.append('</g>')
    d=[]
    for k in range(0,360,3):
        a=math.radians(k); L = 9 if k%15==0 else (5.5 if k%6==0 else 3)
        d.append(f"M{f(SX+(R-9)*math.cos(a))} {f(SY+(R-9)*math.sin(a))}"
                 f"L{f(SX+(R-9+L)*math.cos(a))} {f(SY+(R-9+L)*math.sin(a))}")
    o.append(f'<path d="{"".join(d)}" fill="none" stroke="{GOLD}" stroke-width="0.6" opacity="0.55"/>')

    # ---------- celestial rings, inclined by TILT
    o.append(f'<g transform="rotate({f(TILT)} {f(SX)} {f(SY)})" fill="none">')
    # two meridian / colure rings, seen near edge-on
    for rx in (30.0, 86.0):
        o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY)}" rx="{f(rx)}" ry="{f(Rs)}" '
                 f'stroke="{FG3}" stroke-width="0.9" opacity="0.8"/>')
    # tropics and polar circles
    for lat in (23.44, -23.44, 66.56, -66.56):
        la=math.radians(lat)
        rx = Rs*math.cos(la); ry = rx*math.sin(phi)
        oy = Rs*math.sin(la)*math.cos(phi)
        col = FG3 if abs(lat)>40 else FG2
        o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY-oy)}" rx="{f(rx)}" ry="{f(ry)}" '
                 f'stroke="{col}" stroke-width="0.8" opacity="0.75"/>')
    # equator: a graduated gold band
    o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY)}" rx="{f(Rs)}" ry="33" stroke="{GOLD}" stroke-width="1.3"/>')
    o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY)}" rx="{f(Rs-7)}" ry="30.2" stroke="{GOLD}" stroke-width="0.9" opacity="0.85"/>')
    d=[]
    for k in range(0,360,6):
        d.append(etick(SX,SY,Rs,33,math.radians(k), 7 if k%30 else 0, 0))
    o.append(f'<path d="{"".join(d)}" stroke="{GOLD}" stroke-width="0.6" opacity="0.6"/>')
    # ecliptic: great circle inclined 23.44 deg to the equator, same nodes
    rye = Rs*math.sin(phi+math.radians(23.44))
    o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY)}" rx="{f(Rs)}" ry="{f(rye)}" stroke="{GOLDHI}" stroke-width="1.3"/>')
    o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY)}" rx="{f(Rs-7)}" ry="{f(rye-4.3)}" stroke="{GOLDHI}" stroke-width="0.8" opacity="0.8"/>')
    d=[]
    for k in range(12):   # the twelve signs
        d.append(etick(SX,SY,Rs,rye,math.radians(k*30), 7, 2.5))
    o.append(f'<path d="{"".join(d)}" stroke="{GOLDHI}" stroke-width="0.8" opacity="0.7"/>')
    # polar axis with pivots
    o.append(f'<path d="M{f(SX)} {f(SY-R)}V{f(SY+R)}" stroke="{GOLD}" stroke-width="1.1" opacity="0.9"/>')
    for sgn in (-1,1):
        o.append(f'<circle cx="{f(SX)}" cy="{f(SY+sgn*Rs)}" r="3.4" stroke="{GOLD}" stroke-width="1" fill="{VOID}"/>')
    # the earth at the centre
    o.append(f'<circle cx="{f(SX)}" cy="{f(SY)}" r="15" fill="{VOID}" stroke="{FG2}" stroke-width="1.1"/>')
    for rx in (5.0, 10.5):
        o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY)}" rx="{f(rx)}" ry="15" stroke="{FG3}" stroke-width="0.65"/>')
    o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY)}" rx="15" ry="4.4" stroke="{FG3}" stroke-width="0.65"/>')
    o.append('</g>')

    # ---------- horizon ring (level, graduated)
    RH, RHy = 141.0, 38.0
    o.append(f'<g fill="none" stroke="{GOLD}">')
    o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY)}" rx="{f(RH)}" ry="{f(RHy)}" stroke-width="1.5"/>')
    o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY)}" rx="{f(RH-14)}" ry="{f(RHy-4.2)}" stroke-width="1.1"/>')
    o.append('</g>')
    d=[]
    for k in range(0,360,5):
        d.append(etick(SX,SY,RH,RHy,math.radians(k), 14 if k%30==0 else (8 if k%15==0 else 4.5), 0))
    o.append(f'<path d="{"".join(d)}" fill="none" stroke="{GOLD}" stroke-width="0.6" opacity="0.6"/>')
    for lab,ang in (("E",0),("W",180)):
        x,y = epnt(SX,SY,RH-24,RHy-7,math.radians(ang))
        o.append(f'<text x="{f(x)}" y="{f(y+3)}" fill="{GOLDHI}" font-size="9" letter-spacing="1" '
                 f'text-anchor="middle" opacity="0.9">{lab}</text>')

    # ---------- stand
    o.append(f'<g fill="{VOID}" stroke="{GOLD}" stroke-width="1.2">')
    o.append(f'<path d="M{f(SX-7)} {f(SY+R-4)}V{f(SY+R+22)}H{f(SX+7)}V{f(SY+R-4)}" fill="none"/>')
    o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY+R+24)}" rx="20" ry="5"/>')
    o.append(f'<path d="M{f(SX-10)} {f(SY+R+24)}C{f(SX-13)} {f(SY+R+48)} {f(SX-6)} {f(SY+R+58)} {f(SX-7)} {f(SY+R+74)}'
             f'H{f(SX+7)}C{f(SX+6)} {f(SY+R+58)} {f(SX+13)} {f(SY+R+48)} {f(SX+10)} {f(SY+R+24)}Z"/>')
    o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY+R+76)}" rx="27" ry="6.5"/>')
    o.append(f'<path d="M{f(SX-27)} {f(SY+R+76)}V{f(SY+R+82)}C{f(SX-27)} {f(SY+R+86)} {f(SX-46)} {f(SY+R+84)} {f(SX-54)} {f(SY+R+92)}'
             f'H{f(SX+54)}C{f(SX+46)} {f(SY+R+84)} {f(SX+27)} {f(SY+R+86)} {f(SX+27)} {f(SY+R+82)}V{f(SY+R+76)}"/>')
    o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY+R+92)}" rx="54" ry="11"/>')
    o.append(f'<ellipse cx="{f(SX)}" cy="{f(SY+R+92)}" rx="42" ry="8" fill="none" stroke-width="0.7" opacity="0.7"/>')
    o.append('</g>')

    o.append(f'<text x="{f(SX)}" y="{H-18}" fill="{FG2}" font-size="10" letter-spacing="3.4" '
             f'text-anchor="middle">SPHÆRA ARMILLARIS</text>')
    s += "  " + "\n  ".join(o) + "\n</svg>\n"
    write("armillary.svg", s)


# ================================================================ QUADRANT
def build_quadrant():
    W,H = 460,400
    VX,VY = 70.0, 46.0
    R     = 290.0
    ROT   = 7.0            # the instrument stands a little off true
    ARM   = 41.0           # the sighting arm's setting, in degrees from the limb's zero
    s = head((0,0,W,H), "Mural quadrant",
             "A ninety-degree graduated quadrant with degree numerals, a sighting arm with "
             "two vanes and an index, and a plumb line hanging true past the limb.", uid="quad")
    o=[]
    o.append(f'<g transform="rotate({f(ROT)} {f(VX)} {f(VY)})">')
    # ---- the two frame beams
    o.append(f'<path d="M{f(VX-19)} {f(VY+R)}V{f(VY-19)}H{f(VX+R)}V{f(VY)}'
             f'H{f(VX)}V{f(VY+R)}Z" fill="none" stroke="{GOLD}" stroke-width="1.3" stroke-linejoin="miter"/>')
    o.append(f'<path d="M{f(VX-19)} {f(VY-19)}L{f(VX)} {f(VY)}" fill="none" stroke="{GOLD}" stroke-width="0.8" opacity="0.6"/>')
    # ---- the limb
    def arc(r, sw, col, op=1.0):
        return (f'<path d="M{f(VX+r)} {f(VY)}A{f(r)} {f(r)} 0 0 1 {f(VX)} {f(VY+r)}" fill="none" '
                f'stroke="{col}" stroke-width="{f(sw)}" opacity="{op}"/>')
    o.append(arc(R, 1.5, GOLD))
    o.append(arc(R-20, 1.1, GOLD, 0.9))
    o.append(arc(R-30, 0.9, FG3, 0.85))
    o.append(f'<path d="M{f(VX+R)} {f(VY)}L{f(VX+R-30)} {f(VY)}M{f(VX)} {f(VY+R)}L{f(VX)} {f(VY+R-30)}" '
             f'fill="none" stroke="{GOLD}" stroke-width="1.1"/>')
    # ---- graduations: every degree, heavier at five and ten
    for step, length, col, sw, op in ((1, 7, FG3, 0.7, 0.6), (5, 13, FG2, 0.9, 0.85), (10, 20, GOLD, 1.1, 1.0)):
        d=[]
        for k in range(0, 91, step):
            if step==1 and k%5==0: continue
            if step==5 and k%10==0: continue
            a = math.radians(k)
            d.append(f"M{f(VX+R*math.cos(a))} {f(VY+R*math.sin(a))}"
                     f"L{f(VX+(R-length)*math.cos(a))} {f(VY+(R-length)*math.sin(a))}")
        o.append(f'<path d="{"".join(d)}" fill="none" stroke="{col}" stroke-width="{f(sw)}" opacity="{op}"/>')
    # ---- the sighting arm
    a = math.radians(ARM); ca, sa = math.cos(a), math.sin(a)
    px, py = -sa, ca
    tip = (VX+(R+6)*ca, VY+(R+6)*sa)
    def off(pt, w): return (pt[0]+px*w, pt[1]+py*w)
    p1,p2 = off((VX,VY), 5), off(tip, 5); p3,p4 = off(tip,-5), off((VX,VY),-5)
    o.append(f'<path d="M{f(p1[0])} {f(p1[1])}L{f(p2[0])} {f(p2[1])}L{f(p3[0])} {f(p3[1])}L{f(p4[0])} {f(p4[1])}Z" '
             f'fill="{VOID}" stroke="{GOLDHI}" stroke-width="1.2"/>')
    o.append(f'<path d="M{f(VX)} {f(VY)}L{f(tip[0])} {f(tip[1])}" stroke="{GOLDHI}" stroke-width="0.6" opacity="0.6"/>')
    # two sight vanes
    for rr,hh in ((118.0, 17.0), (238.0, 17.0)):
        c = (VX+rr*ca, VY+rr*sa)
        v1,v2 = off(c, hh), off(c,-hh)
        o.append(f'<path d="M{f(v1[0])} {f(v1[1])}L{f(v2[0])} {f(v2[1])}" stroke="{GOLDHI}" stroke-width="2.4" stroke-linecap="round"/>')
        o.append(f'<circle cx="{f(c[0])}" cy="{f(c[1])}" r="2.6" fill="{VOID}" stroke="{GOLDHI}" stroke-width="1"/>')
    # index block riding the limb, with a vernier
    c = (VX+(R-10)*ca, VY+(R-10)*sa)
    b1,b2 = off(c, 13), off(c,-13)
    o.append(f'<path d="M{f(b1[0])} {f(b1[1])}L{f(b2[0])} {f(b2[1])}" stroke="{GOLD}" stroke-width="3.4"/>')
    d=[]
    for t in (-9,-4.5,0,4.5,9):
        q = off(c, t)
        d.append(f"M{f(q[0]-ca*7)} {f(q[1]-sa*7)}L{f(q[0]+ca*7)} {f(q[1]+sa*7)}")
    o.append(f'<path d="{"".join(d)}" fill="none" stroke="{VOID}" stroke-width="0.7"/>')
    # ---- numerals, kept upright, set over the arm on a cleared ground
    for k in range(0, 91, 10):
        a = math.radians(k); rr = R-45
        x,y = VX+rr*math.cos(a), VY+rr*math.sin(a)
        o.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="9" fill="{VOID}"/>')
        o.append(f'<text x="{f(x)}" y="{f(y)}" fill="{GOLDHI}" font-size="12.5" text-anchor="middle" '
                 f'dominant-baseline="middle" transform="rotate({f(-ROT)} {f(x)} {f(y)})">{90-k}</text>')
    # the pivot
    o.append(f'<circle cx="{f(VX)}" cy="{f(VY)}" r="6.5" fill="{VOID}" stroke="{GOLD}" stroke-width="1.3"/>')
    o.append(f'<circle cx="{f(VX)}" cy="{f(VY)}" r="2" fill="{GOLD}"/>')
    o.append('</g>')

    # ---- the plumb line, hanging true (outside the rotated group)
    o.append(f'<path d="M{f(VX)} {f(VY)}V347" fill="none" stroke="{FG}" stroke-width="1.1"/>')
    o.append(f'<path d="M{f(VX)} 345L{f(VX+6.5)} 353C{f(VX+6.5)} 363 {f(VX+3)} 370 {f(VX)} 375'
             f'C{f(VX-3)} 370 {f(VX-6.5)} 363 {f(VX-6.5)} 353Z" fill="{VOID}" stroke="{FG}" stroke-width="1.2"/>')
    o.append(f'<circle cx="{f(VX)}" cy="336" r="3" fill="none" stroke="{FG}" stroke-width="1"/>')

    # ---- maker's mark in the open part of the sector
    o.append(f'<g opacity="0.45">' + giglio_fitted(214, 116, 42, fill=GOLD, edge=GOLD, vein=VOID, sw=0.7, veinw=0.0001) + '</g>')
    o.append(f'<text x="214" y="152" fill="{FG2}" font-size="9.5" letter-spacing="2.6" opacity="0.75" text-anchor="middle">FLORENTI\u00c6</text>')
    # ---- lettering
    o.append(f'<text x="{W-20}" y="28" fill="{GOLD}" font-size="10.5" letter-spacing="3.2" text-anchor="end">TABVLA III</text>')
    o.append(f'<g fill="none" stroke="{LINE}" stroke-width="1"><rect x="302" y="292" width="138" height="86"/>'
             f'<rect x="306" y="296" width="130" height="78" stroke-width="0.7"/></g>')
    for i,(t,col,fs,ls) in enumerate((("QVADRANS",GOLD,11.5,3.2), ("MVRALIS",GOLD,11.5,3.2),
                                      ("RADIVS · CCXC",FG2,9,2.2), ("GRADVS · XC",FG2,9,2.2),
                                      ("PERPENDICVLVM",FG2,9.5,2.2))):
        o.append(f'<text x="371" y="{316+i*14}" fill="{col}" font-size="{f(fs)}" letter-spacing="{f(ls)}" '
                 f'text-anchor="middle">{t}</text>')
    s += "  " + "\n  ".join(o) + "\n</svg>\n"
    write("quadrant.svg", s)

# ================================================================ STAR CHART
def build_star_chart():
    W,H = 720,420
    L,T,Rg,B = 52.0, 62.0, 668.0, 362.0
    s = head((0,0,W,H), "Star chart with the constellation Pallae",
             "An engraved star plate: right-ascension and declination hairlines, stars at four "
             "magnitudes, and one constellation of six stars in the Medici one-two-two-one order.", uid="star")
    o=[]
    o.append(f'<g fill="none" stroke="{LINE}">')
    o.append(f'<rect x="8" y="8" width="{W-16}" height="{H-16}" stroke-width="1.3"/>')
    o.append(f'<rect x="15" y="15" width="{W-30}" height="{H-30}" stroke-width="0.8"/>')
    o.append('</g>')
    # corner ornaments
    orn=[]
    for (ax,ay,sx,sy) in ((15,15,1,1),(W-15,15,-1,1),(15,H-15,1,-1),(W-15,H-15,-1,-1)):
        for rr in (10,17,24):
            orn.append(f"M{f(ax+sx*rr)} {f(ay)}A{f(rr)} {f(rr)} 0 0 {1 if sx*sy>0 else 0} {f(ax)} {f(ay+sy*rr)}")
    o.append(f'<path d="{"".join(orn)}" fill="none" stroke="{GOLD}" stroke-width="0.9" opacity="0.55"/>')
    o.append('<g fill="%s" opacity="0.8">%s</g>' % (GOLD, "".join(
        f'<circle cx="{f(ax+sx*6)}" cy="{f(ay+sy*6)}" r="1.9"/>'
        for (ax,ay,sx,sy) in ((15,15,1,1),(W-15,15,-1,1),(15,H-15,1,-1),(W-15,H-15,-1,-1)))))
    # field
    o.append(f'<rect x="{f(L)}" y="{f(T)}" width="{f(Rg-L)}" height="{f(B-T)}" fill="none" stroke="{FG3}" stroke-width="1.1"/>')
    xs = [L + i*(Rg-L)/8 for i in range(9)]
    ys = [T + i*(B-T)/4 for i in range(5)]
    d=[]
    for x in xs[1:-1]: d.append(f"M{f(x)} {f(T)}V{f(B)}")
    for y in ys[1:-1]: d.append(f"M{f(L)} {f(y)}H{f(Rg)}")
    o.append(f'<path d="{"".join(d)}" fill="none" stroke="{FG3}" stroke-width="1" opacity="0.3"/>')
    o.append(f'<path d="M{f(xs[4])} {f(T)}V{f(B)}M{f(L)} {f(ys[2])}H{f(Rg)}" fill="none" stroke="{FG3}" '
             f'stroke-width="0.8" stroke-dasharray="6 4" opacity="0.75"/>')
    # edge graduation
    d=[]
    for i in range(8*5+1):
        x = L + i*(Rg-L)/40; ln = 7 if i%5==0 else 3.5
        d.append(f"M{f(x)} {f(T)}v{f(ln)}M{f(x)} {f(B)}v-{f(ln)}")
    for i in range(4*5+1):
        y = T + i*(B-T)/20; ln = 7 if i%5==0 else 3.5
        d.append(f"M{f(L)} {f(y)}h{f(ln)}M{f(Rg)} {f(y)}h-{f(ln)}")
    o.append(f'<path d="{"".join(d)}" fill="none" stroke="{FG3}" stroke-width="0.8" opacity="0.7"/>')
    for i,x in enumerate(xs):
        o.append(f'<text x="{f(x)}" y="{f(T-11)}" fill="{FG2}" font-size="9.5" letter-spacing="1" '
                 f'text-anchor="middle">{20-i}<tspan font-size="7.5">h</tspan></text>')
    for i,y in enumerate(ys):
        v = 40 - i*20
        o.append(f'<text x="{f(L-11)}" y="{f(y+3.4)}" fill="{FG2}" font-size="9.5" letter-spacing="1" '
                 f'text-anchor="end">{"+" if v>0 else ""}{v}°</text>')

    # ---- the constellation: six stars in the one-two-two-one order
    CCx, CCy = 360.0, 208.0
    OFF = [(0,-98),(-78,-43),(76,-43),(-65,29),(65,29),(0,96)]
    GREEK = ["α","β","γ","δ","ε","ζ"]
    CS = [(CCx+dx, CCy+dy) for dx,dy in OFF]
    link = [(0,1),(1,3),(3,5),(5,4),(4,2),(2,0)]
    d=[f"M{f(CS[a][0])} {f(CS[a][1])}L{f(CS[b][0])} {f(CS[b][1])}" for a,b in link]
    o.append(f'<path d="{"".join(d)}" fill="none" stroke="{GOLD}" stroke-width="1" opacity="0.45"/>')
    d2=[f"M{f(CS[a][0])} {f(CS[a][1])}L{f(CS[b][0])} {f(CS[b][1])}" for a,b in ((1,2),(3,4))]
    o.append(f'<path d="{"".join(d2)}" fill="none" stroke="{GOLD}" stroke-width="0.9" '
             f'stroke-dasharray="3 4" opacity="0.3"/>')

    # ---- scattered stars at four magnitudes
    rnd = random.Random(20261208)
    MAG = [(3.6, FG, 1.0), (2.6, FG, 0.95), (1.8, FG2, 0.9), (1.2, FG3, 0.9)]
    plan = [0]*7 + [1]*20 + [2]*46 + [3]*78
    rnd.shuffle(plan)
    pts=[]
    for m in plan:
        for _ in range(60):
            x = rnd.uniform(L+5, Rg-5); y = rnd.uniform(T+5, B-5)
            near = min(math.hypot(x-cx, y-cy) for cx,cy in CS)
            if near < (62 if m < 2 else 34): continue
            if m < 2 and math.hypot(x-CCx, y-CCy) < 112: continue
            if any(math.hypot(x-a, y-b) < 9 for a,b,_ in pts): continue
            pts.append((x,y,m)); break
    for mi,(rr,col,op) in enumerate(MAG):
        circles = "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr)}"/>' for x,y,m in pts if m==mi)
        o.append(f'<g fill="{col}" opacity="{op}">{circles}</g>')
        if mi == 0:
            d=[]
            for x,y,m in pts:
                if m: continue
                d.append(f"M{f(x-8.5)} {f(y)}h17M{f(x)} {f(y-8.5)}v17")
            o.append(f'<path d="{"".join(d)}" fill="none" stroke="{FG}" stroke-width="0.7" opacity="0.5"/>')

    # the six, in gold
    for i,(x,y) in enumerate(CS):
        rr = 5.4 if i==0 else 4.2
        o.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr)}" fill="{GOLD}"/>')
        o.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr+3.4)}" fill="none" stroke="{GOLD}" '
                 f'stroke-width="0.8" opacity="0.55"/>')
        d = f"M{f(x-13)} {f(y)}h26M{f(x)} {f(y-13)}v26"
        o.append(f'<path d="{d}" fill="none" stroke="{GOLDHI}" stroke-width="0.8" opacity="0.6"/>')
        lx, ly = x + (14 if i in (2,4) else -14), y + (-11 if i==0 else 15)
        o.append(f'<text x="{f(lx)}" y="{f(ly)}" fill="{GOLDHI}" font-size="11" '
                 f'text-anchor="{"start" if i in (2,4) else "end"}" opacity="0.9">{GREEK[i]}</text>')
    o.append(f'<text x="{f(CCx)}" y="{f(CCy+126)}" fill="{GOLD}" font-size="11" letter-spacing="5" '
             f'text-anchor="middle">PALLÆ</text>')

    # ---- lettering and the magnitude key
    o.append(f'<text x="{f(W/2)}" y="31" fill="{FG2}" font-size="10.5" letter-spacing="3.6" '
             f'text-anchor="middle">TABVLA STELLARVM · PALLÆ · SEX</text>')
    o.append(f'<text x="50" y="{H-23}" fill="{FG3}" font-size="9" letter-spacing="2.4">ÆQVINOCT. MMXXVI</text>')
    o.append(f'<text x="{W-50}" y="{H-23}" fill="{GOLD}" font-size="9" letter-spacing="2.4" text-anchor="end">TABVLA IV</text>')
    kx = W/2 - 56
    o.append(f'<text x="{f(kx-10)}" y="{H-20}" fill="{FG3}" font-size="8.5" letter-spacing="2" text-anchor="end">MAG.</text>')
    for i,(rr,col,op) in enumerate(MAG):
        x = kx + i*30
        o.append(f'<circle cx="{f(x)}" cy="{H-23.5}" r="{f(rr)}" fill="{col}" opacity="{op}"/>')
        o.append(f'<text x="{f(x+9)}" y="{H-20}" fill="{FG3}" font-size="8.5">{i+1}</text>')
    s += "  " + "\n  ".join(o) + "\n</svg>\n"
    write("star-chart.svg", s)

# ================================================================ FLORIN
def build_florin():
    W = 240; C = 120.0
    s = head((0,0,W,W), "Gold florin, obverse",
             "The obverse of a gold florin: a beaded rim, a legend ring and the Florentine lily, "
             "struck in line alone.", uid="florin")
    o=[]
    o.append(f'<defs><path id="florin-leg" d="M{f(C)} {f(C+79.5)}A79.5 79.5 0 0 1 {f(C)} {f(C-79.5)}'
             f'A79.5 79.5 0 0 1 {f(C)} {f(C+79.5)}"/></defs>')
    o.append(f'<circle cx="{f(C)}" cy="{f(C)}" r="114" fill="none" stroke="{FG3}" stroke-width="0.9" opacity="0.6"/>')
    o.append(f'<circle cx="{f(C)}" cy="{f(C)}" r="108" fill="none" stroke="{GOLD}" stroke-width="1.7"/>')
    # beaded rim
    beads=[]
    N=76
    for k in range(N):
        a = 2*math.pi*k/N
        beads.append(f'<circle cx="{f(C+100.5*math.cos(a))}" cy="{f(C+100.5*math.sin(a))}" r="2.3"/>')
    o.append(f'<g fill="{GOLD}" opacity="0.9">{"".join(beads)}</g>')
    o.append(f'<circle cx="{f(C)}" cy="{f(C)}" r="94" fill="none" stroke="{GOLD}" stroke-width="1.1"/>')
    o.append(f'<circle cx="{f(C)}" cy="{f(C)}" r="76" fill="none" stroke="{GOLD}" stroke-width="1.1"/>')
    o.append(f'<circle cx="{f(C)}" cy="{f(C)}" r="71.5" fill="none" stroke="{FG3}" stroke-width="0.7" opacity="0.7"/>')
    o.append(f'<text fill="{GOLDHI}" font-size="12" letter-spacing="2.9">'
             f'<textPath href="#florin-leg" startOffset="50%" text-anchor="middle">'
             f'MEDICI · PROTOCOLLVM · FLORENTIA · MMXXVI</textPath></text>')
    # the lily, struck: solid, then a bright upper-left rim for relief
    o.append(giglio_fitted(C, C+1, 132, fill=GOLD, edge=GOLD, vein=VOID, sw=0.9, veinw=1.0))
    o.append(f'<g transform="translate(-1 -1)" opacity="0.8">'
             + giglio_fitted(C, C+1, 132, fill="none", edge=GOLDHI, vein="none", sw=0.9, veinw=0.0001)
             + '</g>')
    o.append(f'<g fill="{GOLD}" opacity="0.85">'
             f'<circle cx="{f(C)}" cy="{f(C+84)}" r="2.4"/>'
             f'<circle cx="{f(C-13)}" cy="{f(C+83)}" r="1.5"/>'
             f'<circle cx="{f(C+13)}" cy="{f(C+83)}" r="1.5"/></g>')
    s += "  " + "\n  ".join(o) + "\n</svg>\n"
    write("florin.svg", s)


if __name__ == "__main__":
    BUILDERS = [v for k,v in sorted(globals().items()) if k.startswith('build_')]
    for b in BUILDERS: b()

