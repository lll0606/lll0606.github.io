"""Draws the four research sketches as SVG files.

Plain Python (standard library only) writes SVG code by hand. The slight hand-drawn
wobble is an SVG filter that the browser applies when it shows the picture.

Usage:  python3 tools/make_sketches.py            (writes into assets/img/)
"""
import random, math, sys, pathlib
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "assets" / "img"
INK = "#1d2733"; SEA = "#1f6f9f"; SEAL = "#d6e8f3"; SUN = "#f2c230"; SOFT = "#8a96a3"

def svg(body, vb="0 0 320 170"):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">
<defs><filter id="r" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="1" seed="4"/><feDisplacementMap in="SourceGraphic" scale="1.3"/></filter>
<marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M1 1 L8 5 L1 9" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g filter="url(#r)" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" font-family="Segoe Print, Bradley Hand, Comic Sans MS, sans-serif">
{body}
</g></svg>'''

def c(x, y, r, fill="#fff", stroke=INK, sw=2.1):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def t(x, y, s, size=14, fill="#5b6775", anchor="middle"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" stroke="none" text-anchor="{anchor}">{s}</text>'

# 1 · oxide restructuring and amorphisation
random.seed(7)
b = []
for j in range(4):
    for i in range(5):
        x, y = 26 + i * 20, 62 + j * 20
        b.append(c(x, y, 8))
        if i < 4 and j < 3: b.append(c(x + 10, y + 10, 3.6, SEA, SEA, 1.2))
b.append(t(66, 150, "as made"))
b.append(f'<path d="M136 96 C 150 84, 168 84, 182 96" marker-end="url(#ah)"/>')
b.append(f'<path d="M156 58 L150 72 L160 72 L153 86" stroke="{SUN}" stroke-width="2.4"/>')
b.append(t(159, 112, "at work"))
pts = []
while len(pts) < 19:
    x, y = random.uniform(204, 300), random.uniform(62, 128)
    if all(math.hypot(x - a, y - bb) > 15.5 for a, bb in pts): pts.append((x, y))
for x, y in pts: b.append(c(x, y, 8))
for k in range(7):
    x, y = random.uniform(206, 298), random.uniform(64, 128)
    b.append(c(x, y, 3.6, SEA, SEA, 1.2))
for x0, y0 in [(226, 50), (262, 40), (290, 52)]:
    b.append(c(x0, y0, 3.6, SEA, SEA, 1.2))
    b.append(f'<path d="M{x0} {y0+7} q -4 6 0 10" stroke="{SOFT}" stroke-dasharray="2 3"/>')
b.append(t(252, 150, "reshaped, amorphous"))
(OUT / "sketch-restructuring.svg").write_text(svg("\n".join(b), "4 30 326 130"), encoding="utf-8")

# 2 · machine-learning potentials you can trust
random.seed(3)
b = []
b.append(f'<path d="M30 92 C 28 52, 78 34, 118 44 C 158 54, 172 82, 160 112 C 148 140, 92 148, 60 134 C 40 126, 31 110, 30 92 Z" fill="{SEAL}" stroke="{SEA}"/>')
dots = []
while len(dots) < 70:
    x, y = random.uniform(40, 158), random.uniform(48, 138)
    if ((x - 96) / 66) ** 2 + ((y - 92) / 44) ** 2 < 0.85: dots.append((x, y))
for x, y in dots: b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.6" fill="{SOFT}" stroke="none"/>')
for x, y in [(62, 80), (98, 62), (132, 96), (84, 120), (112, 78)]:
    b.append(c(x, y, 4, SUN, INK, 1.3))
b.append(f'<circle cx="188" cy="58" r="2.2" fill="#d0604a" stroke="none"/>')
b.append(t(196, 50, "?", 14, "#d0604a"))
b.append(t(96, 30, "latent-space map"))
b.append(f'<path d="M168 104 C 184 100, 196 100, 210 102" marker-end="url(#ah)"/>')
b.append(t(190, 122, "pick"))
L = [[(228, 76), (228, 104), (228, 132)], [(262, 66), (262, 92), (262, 118), (262, 144)], [(294, 105)]]
for a, bb in zip(L, L[1:]):
    for p in a:
        for q in bb: b.append(f'<path d="M{p[0]} {p[1]} L{q[0]} {q[1]}" stroke="{SOFT}" stroke-width="1"/>')
for layer in L:
    for x, y in layer: b.append(c(x, y, 6))
b.append(f'<path d="M286 72 l6 7 l12 -16" stroke="{SEA}" stroke-width="2.4"/>')
(OUT / "sketch-mlp.svg").write_text(svg("\n".join(b), "18 14 296 140"), encoding="utf-8")

# 3 · polarons and spins
b = []
xs = [30 + 26 * i for i in range(11)]
for x in xs: b.append(c(x, 134, 14))
for x in xs[:-1]: b.append(c(x + 13, 120, 4.2, SEA, SEA, 1.2))
for x in xs: b.append(c(x, 108, 14))
cl = [(178, 84), (196, 84), (214, 84), (187, 68), (205, 68), (196, 52)]
for x, y in cl: b.append(c(x, y, 8.5, "#e3e6ea"))
px = xs[2]
b.append(f'<circle cx="{px}" cy="108" r="18" fill="{SUN}" opacity="0.35" stroke="none"/>')
b.append(c(px, 108, 11, SUN))
b.append(t(px, 112, "e⁻", 13, INK))
b.append(f'<path d="M{px+6} 94 C {px+14} 76, {xs[3]+4} 76, {xs[3]} 94" stroke-dasharray="3 4" marker-end="url(#ah)"/>')
b.append(f'<path d="M{xs[3]+6} 94 C {xs[3]+14} 76, {xs[4]+4} 78, {xs[4]-2} 92" stroke="{SOFT}" stroke-dasharray="3 4" marker-end="url(#ah)"/>')
b.append(t(px - 2, 64, "polaron hops", 14))
for x, up in [(xs[8], True), (xs[9], False), (xs[10], True)]:
    d = f'M{x} 116 L{x} 100' if up else f'M{x} 100 L{x} 116'
    b.append(f'<path d="{d}" stroke="{SEA}" stroke-width="2" marker-end="url(#ah)"/>')
b.append(t(xs[9] + 6, 76, "spins", 14))
(OUT / "sketch-polaron.svg").write_text(svg("\n".join(b), "12 36 296 114"), encoding="utf-8")

# 4 · water and ions at electrodes
random.seed(11)
b = []
b.append(f'<rect x="14" y="124" width="292" height="34" rx="4" fill="#eef1f4"/>')
for x in range(24, 300, 14): b.append(f'<path d="M{x} 156 L{x+12} 128" stroke="{SOFT}" stroke-width="1"/>')
for x in range(34, 300, 34): b.append(f'<path d="M{x-4} 118 L{x+4} 118" stroke="{SEA}" stroke-width="2"/>')
def water(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    h1 = (x + 9 * math.cos(a - 0.9), y + 9 * math.sin(a - 0.9)); h2 = (x + 9 * math.cos(a + 0.9), y + 9 * math.sin(a + 0.9))
    return f'<path d="M{h1[0]:.1f} {h1[1]:.1f} L{x} {y} L{h2[0]:.1f} {h2[1]:.1f}" stroke-width="1.4"/>' + c(x, y, 4.2, "#fff", INK, 1.4) + c(*h1, 2.2, "#fff", INK, 1.1) + c(*h2, 2.2, "#fff", INK, 1.1)
ions = [(78, 92), (182, 70), (262, 96)]
taken = list(ions) + [(132, 104), (150, 104), (168, 104), (150, 84)]
for x, y in ions:
    b.append(c(x, y, 10, SEAL, SEA, 1.6)); b.append(t(x, y + 4, "+", 13, SEA))
n = 0
while n < 17:
    x, y = random.uniform(24, 298), random.uniform(24, 112)
    if all(math.hypot(x - a, y - bb) > 22 for a, bb in taken):
        taken.append((x, y)); b.append(water(x, y, random.uniform(0, 6.28))); n += 1
for x, col in [(132, "#fff"), (150, "#555"), (168, "#fff")]:
    b.append(c(x, 104, 6 if col == "#fff" else 5.5, "#fff" if col == "#fff" else "#e3e6ea"))
b.append(f'<path d="M138 104 L144 104 M156 104 L162 104" stroke-width="1.4"/>')
b.append(t(150, 90, "CO₂", 14, INK))
(OUT / "sketch-interface.svg").write_text(svg("\n".join(b), "8 10 304 152"), encoding="utf-8")
print("ok")
