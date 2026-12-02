"""Decorative patterns for the site, written as small SVG files in assets/images/patterns/.

The eight-pointed star of Mudéjar azulejos and Aleppan tilework, a Damascene inlay band of
mother-of-pearl on walnut, walnut grain, Córdoba leather, and a gilt rule.
"""
import math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets/images/patterns")
os.makedirs(OUT, exist_ok=True)

LAPIS, LAPIS_D, LAPIS_M = "#1e3a7b", "#142a5c", "#1b3670"
GOLD, GOLD_B, GOLD_D = "#c49a45", "#e6c372", "#8f6a24"
PEARL, WALNUT = "#efe7d8", "#2e1f15"


def star(cx, cy, R):
    """An eight-pointed star made of two squares, as in a khatam tile."""
    r = R * math.cos(math.pi / 4) / math.cos(math.pi / 8)
    pts = []
    for i in range(16):
        a = i * math.pi / 8 - math.pi / 2
        rad = R if i % 2 == 0 else r
        pts.append(f"{cx + rad * math.cos(a):.2f},{cy + rad * math.sin(a):.2f}")
    return " ".join(pts)


def diamond(cx, cy, s):
    return f"{cx},{cy - s} {cx + s},{cy} {cx},{cy + s} {cx - s},{cy}"


def write(name, svg):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)


GILT = (f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{GOLD_D}"/>'
        f'<stop offset=".45" stop-color="{GOLD_B}"/><stop offset=".7" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD_D}"/></linearGradient>')

# a frieze of tiles: lapis stars on cream, gold diamonds between, gold hairlines
write("tile-band.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="40" height="20" viewBox="0 0 40 20">
<defs>{GILT}</defs>
<rect width="40" height="20" fill="#efe3c6"/>
<path d="M0 .6H40M0 19.4H40" stroke="{GOLD}" stroke-width="1.2"/>
<polygon points="{star(20, 10, 7.6)}" fill="{LAPIS}" stroke="url(#g)" stroke-width="1"/>
<polygon points="{star(20, 10, 3.2)}" fill="{GOLD_B}" opacity=".9"/>
<polygon points="{diamond(0, 10, 3.4)}" fill="url(#g)"/><polygon points="{diamond(40, 10, 3.4)}" fill="url(#g)"/>
<path d="M4 10H12.4M27.6 10H36" stroke="{GOLD}" stroke-width=".7"/>
</svg>''')

# an all-over tile for lapis grounds: gold outlined stars, interlace lines to the tile edges
T = 64
lines = []
for i in range(8):
    a = i * math.pi / 4 - math.pi / 2
    x1, y1 = T / 2 + 18 * math.cos(a), T / 2 + 18 * math.sin(a)
    x2, y2 = T / 2 + 46 * math.cos(a), T / 2 + 46 * math.sin(a)
    lines.append(f"M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}")
write("tile-dark.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{T}" height="{T}" viewBox="0 0 {T} {T}">
<rect width="{T}" height="{T}" fill="{LAPIS_D}"/>
<path d="{''.join(lines)}" stroke="{GOLD}" stroke-opacity=".16" stroke-width="1" fill="none"/>
<polygon points="{star(T / 2, T / 2, 18)}" fill="{LAPIS_M}" stroke="{GOLD}" stroke-opacity=".38" stroke-width="1"/>
<polygon points="{star(T / 2, T / 2, 7)}" fill="none" stroke="{GOLD}" stroke-opacity=".3" stroke-width=".8"/>
<polygon points="{diamond(0, 0, 5)}" fill="{GOLD}" fill-opacity=".28"/><polygon points="{diamond(T, 0, 5)}" fill="{GOLD}" fill-opacity=".28"/>
<polygon points="{diamond(0, T, 5)}" fill="{GOLD}" fill-opacity=".28"/><polygon points="{diamond(T, T, 5)}" fill="{GOLD}" fill-opacity=".28"/>
</svg>''')

# a Damascene inlay band: mother-of-pearl lozenges on walnut, gold borders
write("inlay.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="28" height="24" viewBox="0 0 28 24">
<rect width="28" height="24" fill="#24170f"/>
<path d="M0 1H28M0 23H28" stroke="{GOLD}" stroke-width="1.4"/>
<polygon points="{diamond(14, 12, 7.5)}" fill="{PEARL}" fill-opacity=".92"/>
<polygon points="{diamond(14, 12, 4)}" fill="{LAPIS}"/>
<polygon points="0,3 4,3 0,7" fill="{PEARL}" fill-opacity=".55"/><polygon points="28,3 24,3 28,7" fill="{PEARL}" fill-opacity=".55"/>
<polygon points="0,21 4,21 0,17" fill="{PEARL}" fill-opacity=".55"/><polygon points="28,21 24,21 28,17" fill="{PEARL}" fill-opacity=".55"/>
<circle cx="0" cy="12" r="1.6" fill="{GOLD_B}"/><circle cx="28" cy="12" r="1.6" fill="{GOLD_B}"/>
</svg>''')

# walnut grain
write("wood.svg", '''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="160" viewBox="0 0 480 160">
<filter id="w" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.003 0.11" numOctaves="4" seed="7" stitchTiles="stitch"/>
<feColorMatrix values="0 0 0 0 .16  0 0 0 0 .09  0 0 0 0 .04  0 0 0 -1.6 1.05"/></filter>
<filter id="f" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.02 0.9" numOctaves="2" seed="3" stitchTiles="stitch"/>
<feColorMatrix values="0 0 0 0 .55  0 0 0 0 .38  0 0 0 0 .22  0 0 0 .5 -.12"/></filter>
<rect width="480" height="160" fill="#3a2719"/>
<rect width="480" height="160" filter="url(#w)" opacity=".75"/>
<rect width="480" height="160" filter="url(#f)" opacity=".5"/>
</svg>''')

# Córdoba leather
write("leather.svg", '''<svg xmlns="http://www.w3.org/2000/svg" width="320" height="320" viewBox="0 0 320 320">
<filter id="p" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="2" seed="11" stitchTiles="stitch"/>
<feColorMatrix values="0 0 0 0 .12  0 0 0 0 .04  0 0 0 0 .02  0 0 0 1.4 -.55"/></filter>
<filter id="b" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".012" numOctaves="3" seed="5" stitchTiles="stitch"/>
<feColorMatrix values="0 0 0 0 .55  0 0 0 0 .25  0 0 0 0 .14  0 0 0 1.2 -.5"/></filter>
<rect width="320" height="320" fill="#5a2317"/>
<rect width="320" height="320" filter="url(#b)" opacity=".28"/>
<rect width="320" height="320" filter="url(#p)" opacity=".6"/>
</svg>''')

# a gilt rule with a lapis centre, for under titles
write("rule-gilt.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="180" height="16" viewBox="0 0 180 16">
<defs><linearGradient id="h" x1="0" x2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity="0"/><stop offset=".35" stop-color="{GOLD}"/>
<stop offset=".5" stop-color="{GOLD_B}"/><stop offset=".65" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>{GILT}</defs>
<path d="M0 8H72M108 8H180" stroke="url(#h)" stroke-width="1.2"/>
<polygon points="{star(90, 8, 7.4)}" fill="url(#g)"/>
<polygon points="{star(90, 8, 3.6)}" fill="{LAPIS}"/>
<polygon points="{diamond(76, 8, 2.4)}" fill="{GOLD}"/><polygon points="{diamond(104, 8, 2.4)}" fill="{GOLD}"/>
</svg>''')

# the brand mark / favicon: a gold lamed on lapis, gold ring
write("../mark.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs>{GILT}
<radialGradient id="l" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#2f56a8"/><stop offset="1" stop-color="{LAPIS_D}"/></radialGradient></defs>
<circle cx="32" cy="32" r="31" fill="url(#g)"/><circle cx="32" cy="32" r="28" fill="url(#l)"/>
<text x="32" y="45" text-anchor="middle" font-family="Frank Ruhl Libre, Times New Roman, serif" font-size="38" fill="{GOLD_B}">ל</text></svg>''')
print("patterns written to", OUT)
