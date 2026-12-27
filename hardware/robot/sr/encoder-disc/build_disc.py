#!/usr/bin/env python3
"""Draw the Cye encoder disc as SVG and DXF, in millimetres."""
from math import asin, cos, degrees, pi, radians, sin, sqrt

OD = 36.0      # measured
ROOT = 24.0    # measured, diameter at the bottom of the slots
TIP = 10.9     # tooth width at the rim, fitted to a photo; about 10 by hand
BASE = 8.1     # tooth width at the slot bottom, fitted to a photo
TEETH = 5      # counted
THICKNESS = 1.2  # measured; for reference, not used in the 2D drawing
SHAFT = 3.9    # measured; hole is drawn at this size, adjust for the cutter

R, r, h, b = OD / 2, ROOT / 2, TIP / 2, BASE / 2


def rot(x, y, a):
    return x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)


teeth = []
for i in range(TEETH):
    a = 2 * pi * i / TEETH
    # right root, right tip, left tip, left root; first tooth points up
    teeth.append([rot(x, y, a) for x, y in (
        (b, sqrt(r * r - b * b)), (h, sqrt(R * R - h * h)),
        (-h, sqrt(R * R - h * h)), (-b, sqrt(r * r - b * b)))])

# SVG (y points down, so negate y; anticlockwise arcs use sweep 0)
p = lambda q: f"{q[0]:.4f} {-q[1]:.4f}"
d = f"M {p(teeth[0][0])}"
for i, t in enumerate(teeth):
    d += f" L {p(t[1])} A {R} {R} 0 0 0 {p(t[2])} L {p(t[3])}"
    d += f" A {r} {r} 0 0 0 {p(teeth[(i + 1) % TEETH][0])}"
w = OD + 4
with open("encoder-disc.svg", "w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{w}mm" '
            f'viewBox="{-w/2} {-w/2} {w} {w}"><g fill="none" stroke="#000" '
            f'stroke-width="0.1"><path d="{d} Z"/><circle r="{SHAFT/2}"/></g></svg>\n')

# DXF R12; arcs run anticlockwise in degrees
out = ["0", "SECTION", "2", "ENTITIES"]
add = lambda *v: out.extend(str(x) for x in v)
ht, hr = degrees(asin(h / R)), degrees(asin(b / r))
step = 360 / TEETH
for i, t in enumerate(teeth):
    c = 90 + step * i
    for u, v in ((t[0], t[1]), (t[2], t[3])):
        add(0, "LINE", 8, 0, 10, f"{u[0]:.5f}", 20, f"{u[1]:.5f}", 11, f"{v[0]:.5f}", 21, f"{v[1]:.5f}")
    add(0, "ARC", 8, 0, 10, 0, 20, 0, 40, R, 50, f"{(c-ht)%360:.5f}", 51, f"{(c+ht)%360:.5f}")
    add(0, "ARC", 8, 0, 10, 0, 20, 0, 40, r, 50, f"{(c+hr)%360:.5f}", 51, f"{(c+step-hr)%360:.5f}")
add(0, "CIRCLE", 8, 0, 10, 0, 20, 0, 40, SHAFT / 2, 0, "ENDSEC", 0, "EOF")
with open("encoder-disc.dxf", "w") as f:
    f.write("\n".join(out) + "\n")

print(f"slot width at the rim: {2*R*sin(radians(step/2-ht)):.2f} mm")
print(f"slot width at the root: {2*r*sin(radians(step/2-hr)):.2f} mm")
print(f"tooth share of one pitch: {2*ht/step:.0%} at the rim, {2*hr/step:.0%} at the slot bottom")
