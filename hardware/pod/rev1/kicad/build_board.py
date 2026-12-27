#!/usr/bin/env python3
"""Rebuild the CYE Robot Base (EPD REV 1) pod board from coordinates measured off photos.

Run inside KiCad 9:  python3 build_board.py
Units are inches on the component side, x to the right, y down, with J3 at bottom left;
the origin is J4 pin 1. INFERRED marks copper hidden in every photo.
"""
import csv
import math
import os
import pcbnew
from pcbnew import VECTOR2I, F_Cu, B_Cu, F_SilkS, F_Fab, Edge_Cuts, B_Mask

HERE = os.path.dirname(os.path.abspath(__file__))
OX, OY = 4.0, 2.5                       # sheet offset
mm = lambda v: pcbnew.FromMM(round(v * 25.4, 4))
P = lambda x, y: VECTOR2I(mm(x + OX), mm(y + OY))
# Outline: height 50.8 mm measured with calipers; the rest scaled from the 0.1 in module pins.
# The scaled sizes were then checked against the original.
# The board is symmetrical about CX.
CX, Y0, Y1 = .188, -.316, 1.684
EDGE = [(3.154, Y0), (3.278, -.134), (3.278, 1.073), (3.0, Y1)]        # half width, y
ARCH_W, ARCH_D = 1.185, .522            # opening at the edge, depth
HOLE = 3.3 / 25.4                       # all large holes, 3.3 mm on the original

OUT = os.path.join(HERE, "cye_robot_base_rev1.kicad_pcb")
b = pcbnew.BOARD()
ds = b.GetDesignSettings()
ds.m_MinClearance = pcbnew.FromMM(0.15)
ds.m_TrackMinWidth = pcbnew.FromMM(0.2)
ds.m_CopperEdgeClearance = pcbnew.FromMM(0.3)
b.GetAllNetClasses()["Default"].SetClearance(pcbnew.FromMM(0.17))
nets = {}


def net(n):
    if n and n not in nets:
        nets[n] = pcbnew.NETINFO_ITEM(b, n)
        b.Add(nets[n])
    return nets.get(n)


def line(parent, layer, x0, y0, x1, y1, w=.008):
    s = pcbnew.PCB_SHAPE(parent, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x0, y0)); s.SetEnd(P(x1, y1)); s.SetLayer(layer); s.SetWidth(mm(w)); parent.Add(s)


def rect(parent, layer, x0, y0, x1, y1, w=.008):
    for a in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        line(parent, layer, *a, w)


# Printed labels as measured on the original: left, top, right, bottom, rotation.
LABELS = {
    "P1": (-2.890, -.280, -2.805, -.220, 0), "FIL1": (-2.240, .055, -2.100, .115, 0), "FIL2": (-2.415, -.263, -2.265, -.200, 0),
    "FIL3": (-2.650, .625, -2.500, .690, 0), "R1": (-1.935, -.045, -1.850, .015, 0), "R2": (-1.943, -.170, -1.835, -.103, 0),
    "U1": (-1.912, .470, -1.855, .555, 90), "U2": (-1.935, .192, -1.840, .252, 0), "VR1": (-3.055, .935, -2.932, .998, 0),
    "C1": (-3.008, .787, -2.920, .850, 0), "C2": (-2.662, 1.205, -2.600, 1.300, 90), "C3": (-2.462, 1.205, -2.400, 1.305, 90),
    "C4": (-2.525, .235, -2.462, .330, 90), "C5": (-2.587, .490, -2.522, .590, 90), "C6": (-2.000, .775, -1.945, .875, 90),
    "C7": (-2.267, .970, -2.203, 1.070, 90), "C8": (-2.137, 1.245, -2.075, 1.343, 90), "J1": (.860, -.212, .937, -.155, 0),
    "J2": (2.200, 1.340, 2.283, 1.403, 0), "J3": (-1.940, 1.345, -1.857, 1.408, 0), "J4": (-1.095, -.207, -1.003, -.147, 0)}


BACK = {"EPD": (3.142, 0.744, 3.322, 0.822), "REV 1": (3.063, 0.870, 3.320, 0.941), "BOT SIDE": (2.375, 0.875, 2.801, 0.953)}


def fit(t, x0, y0, x1, y1, rot, stroke=.0095):
    """Size and place a text so that its drawn strokes exactly fill the given box."""
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetKeepUpright(False); t.SetTextAngle(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T)); t.SetTextThickness(mm(stroke))
    want = (y1 - y0, x1 - x0) if rot % 180 else (x1 - x0, y1 - y0)      # along the text, across it
    size = [.05, .05]

    def drawn():
        p = pcbnew.SHAPE_POLY_SET(); t.TransformTextToPolySet(p, 0, pcbnew.FromMM(.005), pcbnew.ERROR_INSIDE); return p.BBox()
    for _ in range(8):
        t.SetTextSize(VECTOR2I(mm(size[0]), mm(size[1]))); q = drawn()
        w, h = q.GetWidth() / mm(1), q.GetHeight() / mm(1)
        got = (h, w) if rot % 180 else (w, h)
        size = [z * (a - stroke) / (g - stroke) for z, a, g in zip(size, want, got)]
    c = drawn().Centre(); g = P((x0 + x1) / 2, (y0 + y1) / 2)
    t.SetPosition(t.GetPosition() + VECTOR2I(g.x - c.x, g.y - c.y))


rows = []


def part(ref, val, pads, box=None, tht=False, silk=True):
    """pads: (number, x, y, w, h, net[, drill[, shape]]); drill may be (w, h)."""
    f = pcbnew.FOOTPRINT(b)
    cx = sum(p[1] for p in pads) / len(pads); cy = sum(p[2] for p in pads) / len(pads)
    f.SetPosition(P(cx, cy)); f.SetReference(ref); f.SetValue(val)
    f.SetFPID(pcbnew.LIB_ID("cye_base", ref))
    f.SetAttributes(pcbnew.FP_THROUGH_HOLE if tht else pcbnew.FP_SMD)
    for p in pads:
        num, x, y, w, h, n = p[:6]; drill = p[6] if len(p) > 6 else 0
        shape = p[7] if len(p) > 7 else ("rect" if not drill else "circle")
        q = pcbnew.PAD(f); q.SetNumber(str(num)); q.SetSize(VECTOR2I(mm(w), mm(h)))
        q.SetShape({"rect": pcbnew.PAD_SHAPE_RECT, "circle": pcbnew.PAD_SHAPE_CIRCLE}[shape])
        if drill == "npth":
            q.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); q.SetDrillSize(VECTOR2I(mm(w), mm(w)))
            q.SetLayerSet(q.UnplatedHoleMask())
        elif drill:
            q.SetAttribute(pcbnew.PAD_ATTRIB_PTH); q.SetLayerSet(q.PTHMask())
            if isinstance(drill, tuple):
                q.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG); q.SetDrillSize(VECTOR2I(mm(drill[0]), mm(drill[1])))
            else:
                q.SetDrillSize(VECTOR2I(mm(drill), mm(drill)))
        else:
            q.SetAttribute(pcbnew.PAD_ATTRIB_SMD); q.SetLayerSet(q.SMDMask())
        q.SetPosition(P(x, y))
        f.Add(q)
        if n: q.SetNet(net(n))
        if num != "": rows.append((ref, num, n or "(no connection)"))
    if ref in LABELS: fit(f.Reference(), *LABELS[ref])
    if box:
        rect(f, F_Fab, *box, .004)
        if silk: rect(f, F_SilkS, *box)
    f.Value().SetLayer(F_Fab); f.Value().SetVisible(False)
    b.Add(f)


def track(n, w, *pts, layer=F_Cu):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(mm(w)); t.SetLayer(layer)
        t.SetNet(net(n)); b.Add(t)


def via(n, x, y):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(mm(.045)); v.SetDrill(mm(.022)); v.SetNet(net(n)); b.Add(v)


G, V = "GND", "+5V"
# Two-pad parts. Positions are the visible outer part of each pad; "e" extends the pad under the
# body, which the photos cannot show, so that a standard part has enough land to solder to.
def v2(x, y0, y1, n0, n1, w=.062, h=.056, e=.012):
    d = e / 2 if y1 > y0 else -e / 2
    return [(1, x, y0 + d, w, h + e, n0), (2, x, y1 - d, w, h + e, n1)]


def h2(y, x0, x1, n0, n1, w=.05, h=.066, e=.012):
    return [(1, x0 + e / 2, y, w + e, h, n0), (2, x1 - e / 2, y, w + e, h, n1)]


TANT = .03

# --- cable, power
P1N = {1: "P1_TXO", 2: "P1_RXI", 3: "P1_DTR", 4: G, 5: "VIN"}
part("P1", "Solder pads: RX TX DTR GND +15V", [(p, -2.71, -.1 + .1 * (p - 1), .14, .085, P1N[p]) for p in range(1, 6)], None)
part("VR1", "L78L05ABU (8C)", [(1, -2.755, 1.034, .06, .036, V), (2, -2.755, .975, .06, .036, G), (3, -2.755, .916, .06, .036, "VIN"),
     (2, -2.903, .975, .06, .08, G)], None)
part("C1", "0.1uF (inferred)", h2(.82, -2.82, -2.71, G, "VIN"), (-2.875, .777, -2.68, .865))
part("C2", "0.1uF 35V tantalum (V104)", v2(-2.625, 1.0, 1.16, V, G, e=TANT), (-2.707, .92, -2.562, 1.195))
part("C3", "22uF 16V SMD electrolytic", v2(-2.41, .96, 1.15, V, G, .05, .11, e=0), (-2.52, .95, -2.30, 1.165), silk=False)
# --- RS-232
u1n = {1: "C1P", 2: "V+", 3: "C1M", 4: "C2P", 5: "C2M", 6: "V-", 7: None, 8: "RS232_DTR", 9: "TX_EN", 10: None, 11: "RXD",
       12: "TXD", 13: "RS232_IN", 14: "RS232_OUT", 15: G, 16: V}
part("U1", "MAX232CWE", [(p, -2.305 + .05 * (p - 1 if p < 9 else 16 - p), .62 if p < 9 else .245, .027, .09, u1n[p])
     for p in range(1, 17)], (-2.32, .295, -1.92, .56), silk=False)
part("C7", "1uF 16V tantalum (CA6)", v2(-2.22, .755, .915, "C1P", "C1M", e=TANT), (-2.3, .69, -2.157, .952))
part("C6", "1uF 16V tantalum (CA6)", v2(-2.085, .755, .915, "C2P", "C2M", e=TANT), (-2.157, .69, -2.03, .952))
part("C8", "1uF 16V tantalum (CA6)", v2(-2.09, 1.175, 1.01, G, "V-", e=TANT), (-2.168, .97, -2.03, 1.235))
part("C5", "1uF 16V tantalum (CA6)", v2(-2.41, .63, .47, "V+", V, e=TANT), (-2.49, .42, -2.352, .688))
part("C4", "0.1uF (inferred)", v2(-2.38, .245, .355, V, G), (-2.437, .205, -2.35, .39))
part("FIL1", "2-pad SMD filter", h2(.08, -2.48, -2.285, "P1_TXO", "RS232_OUT", .05, .13), (-2.525, -.01, -2.257, .162))
part("FIL2", "2-pad SMD filter", h2(-.083, -2.48, -2.285, "P1_RXI", "RS232_IN", .05, .13), (-2.525, -.18, -2.257, -.01))
part("FIL3", "2-pad SMD filter", h2(.805, -2.6, -2.405, "P1_DTR", "RS232_DTR", .05, .13), (-2.64, .707, -2.367, .885))
# --- transmit data scaling
part("R1", "13k (13x)", h2(-.022, -2.115, -1.995, "TXD", "TXD_3V", .05, .056), (-2.153, -.068, -1.965, .017))
part("R2", "20k (203)", h2(-.133, -2.115, -1.995, G, "TXD_3V", .05, .056), (-2.153, -.177, -1.965, -.093))
part("U2", "LMV321M5 (inferred)", [(1, -1.957, .08, .05, .025, "TXD_3V"), (2, -1.957, .1175, .05, .025, G), (3, -1.957, .155, .05, .025, "TX_DATA"),
     (4, -1.855, .155, .05, .025, "TX_DATA"), (5, -1.855, .08, .05, .025, V)], None)
# --- radios
j1x = {1: .3, 2: .4, **{p: .7 + .1 * (p - 3) for p in range(3, 11)}}
j1n = {1: G, 2: "TX_RF", 3: G, 4: G, 5: G, 6: None, 7: "TX_EN", 8: V, 9: G, 10: "TX_DATA"}
part("J1", "Linx TXM-900-HP series (903.37 MHz)", [(p, j1x[p], 0, .065, .065, j1n[p], .035, "rect" if p == 1 else "circle") for p in range(1, 11)],
     (.19, -.1, 1.48, 1.16), True)
j4n = {1: "RX_RF", **{p: G for p in range(2, 13)}, 13: V, 14: None, 15: G, 16: V, 17: None, 18: "RXD"}
part("J4", "Linx RXM-900-HP series (903.37 MHz)", [(p, -.1 * (p - 1), 0, .065, .065, j4n[p], .035, "rect" if p == 1 else "circle") for p in range(1, 19)],
     (-1.81, -.1, .09, 1.16), True)
# --- charging plates: one plated and one plain hole each
part("J2", "Charging contact, TO ROBOT +", [(1, 2.11, 1.495, .19, .19, "VIN", HOLE), ("", 2.755, 1.495, HOLE, HOLE, None, "npth")], None, True)
part("J3", "Charging contact, TO ROBOT -", [(1, -1.737, 1.49, .19, .19, G, HOLE), ("", -2.396, 1.49, HOLE, HOLE, None, "npth")], None, True)
part("H1", "Mounting hole", [("", .2, -.184, HOLE, HOLE, None, "npth")], None)
[f.Reference().SetLayer(F_Fab) for f in b.GetFootprints() if f.GetReference() == "H1"]

# --- front copper
track("VIN", .022, (-2.72, .3), (-2.72, .82), (-2.755, .855), (-2.755, .916))
track("VIN", .022, (-2.71, .3), (-2.92, .3), (-2.92, -.21), (-2.845, -.285), (2.065, -.285), (2.128, -.222), (2.128, 1.36))
track(V, .022, (-2.755, 1.03), (-2.74, 1.015), (-2.41, 1.015), (-2.41, .96))
track(V, .022, (-2.53, 1.015), (-2.53, .285), (-2.5, .255), (-2.38, .255), (-2.38, .235))   # under FIL3 and C3 INFERRED
track(V, .022, (-2.53, .48), (-2.41, .48))
track(V, .025, (-2.38, .235), (-2.38, .175), (-2.32, .175), (-2.305, .19), (-2.305, .235))
track(V, .022, (-2.38, .175), (-2.38, -.24), (-1.545, -.24), (-1.5, -.195), (-1.5, 0))     # under FIL1 and FIL2 INFERRED
track(V, .022, (-1.5, 0), (-1.5, .165), (-1.465, .2), (1.165, .2), (1.2, .165), (1.2, 0))  # under J4 and J1 INFERRED
track(V, .022, (-1.2, 0), (-1.2, .2))      # receiver always on; connection measured, path under J4 INFERRED
track(V, .015, (-1.855, .08), (-1.5, .08))                                                 # under J4 INFERRED
track("P1_TXO", .01, (-2.71, -.1), (-2.605, -.1), (-2.572, -.067), (-2.572, .05), (-2.542, .08), (-2.48, .08))
track("P1_RXI", .01, (-2.71, 0), (-2.83, 0), (-2.83, -.18), (-2.795, -.215), (-2.48, -.215), (-2.48, -.083))
track("P1_DTR", .01, (-2.71, .1), (-2.625, .105), (-2.588, .142), (-2.588, .75))
track("RS232_DTR", .01, (-2.405, .805), (-2.362, .805), (-2.308, .859), (-2.308, 1.035), (-2.253, 1.09), (-2.008, 1.09), (-1.955, 1.037), (-1.955, .62))
track("RS232_OUT", .01, (-2.285, .08), (-2.25, .08), (-2.205, .125), (-2.205, .235))
track("RS232_IN", .01, (-2.285, -.083), (-2.193, -.083), (-2.155, -.045), (-2.155, .235))
track("C1P", .01, (-2.305, .62), (-2.305, .745), (-2.283, .767), (-2.22, .767))
track("V+", .01, (-2.41, .59), (-2.355, .59), (-2.33, .565), (-2.33, .53), (-2.255, .53), (-2.255, .62))   # under U1 INFERRED
track("C1M", .01, (-2.205, .62), (-2.205, .665), (-2.155, .715), (-2.155, .885), (-2.17, .9), (-2.22, .915))
track("C2P", .01, (-2.155, .62), (-2.155, .665), (-2.085, .735))
track("C2M", .01, (-2.105, .62), (-2.105, .65), (-2.034, .721), (-2.034, .9), (-2.085, .915))
track("V-", .01, (-2.055, .62), (-2.055, .665), (-2.003, .717), (-2.003, 1.0), (-2.038, 1.035), (-2.09, 1.035))
track("TXD", .01, (-2.105, -.022), (-2.105, .235))
track("TXD_3V", .012, (-1.995, -.133), (-1.995, -.022)); track("TXD_3V", .01, (-2.005, -.022), (-2.005, .052), (-1.977, .08), (-1.957, .08))
track("RXD", .01, (-2.055, .235), (-2.055, -.19), (-1.76, -.19), (-1.7, -.13), (-1.7, 0))
track("TX_DATA", .012, (-1.957, .155), (-1.957, .178), (-1.855, .178), (-1.855, .155))
track("TX_DATA", .012, (-1.855, .178), (-1.605, .178), (-1.528, .255), (1.36, .255), (1.4, .215), (1.4, 0))   # under J4 and J1 INFERRED
track("TX_EN", .012, (-1.955, .235), (-1.955, .283), (-1.93, .308), (1.61, .308), (1.66, .258), (1.66, -.142), (1.624, -.178), (1.146, -.178), (1.11, -.142), (1.1, -.1), (1.1, 0))   # under U1, J4 and J1 INFERRED
# --- ground vias seen on the back photo
for x, y, *t in ((-2.191, -.139, (-2.115, -.139)), (-2.014, .114, (-1.957, .1175)), (-2.256, .327, (-2.255, .235)), (-2.467, .361, (-2.38, .361)),
                 (-2.829, .206, (-2.71, .2)), (-2.813, .760, (-2.82, .82)), (-2.865, .896, (-2.903, .934), (-2.903, .975)), (-1.988, 1.159, (-2.09, 1.159)),
                 (-2.342, 1.165, (-2.41, 1.165)), (-2.728, 1.131, (-2.7, 1.145), (-2.625, 1.145))):
    via(G, x, y); track(G, .015, (x, y), *t)
track(G, .015, (-2.755, .975), (-2.903, .975))


def zone(n, layer, pts, solid=False):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(net(n)); z.SetLocalClearance(mm(.012)); z.SetMinThickness(mm(.01))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)            # keep the centres of etched letters
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(.012)); z.SetThermalReliefSpokeWidth(mm(.012))
    o = z.Outline(); o.NewOutline()
    for p in pts: o.Append(P(*p))
    b.Add(z)


def keepout(pts, layer=B_Cu):
    k = pcbnew.ZONE(b); k.SetIsRuleArea(True)
    (k.SetDoNotAllowCopperPour if hasattr(k, "SetDoNotAllowCopperPour") else k.SetDoNotAllowZoneFills)(True)
    k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    k.SetLayer(layer); q = k.Outline(); q.NewOutline()
    for p in pts: q.Append(P(*p) if isinstance(p, tuple) else p)
    b.Add(k)


circle = lambda x, y, r: [(x + r * math.cos(i * math.pi / 24), y + r * math.sin(i * math.pi / 24)) for i in range(48)]
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
# front copper plates; KiCad keeps them a hair away from the unplated holes, where the original has none
zone("VIN", F_Cu, box(1.98, 1.302, 2.952, 1.657), True); zone(G, F_Cu, box(-2.576, 1.302, -1.602, 1.657), True)
# back ground plane, bare around the + plate and the unplated holes
R = ((ARCH_W / 2) ** 2 + ARCH_D ** 2) / (2 * ARCH_D)
a0 = math.asin(ARCH_W / 2 / R); CY = Y1 - ARCH_D + R
m = .03
inset = [(CX - w + m, min(max(y, Y0 + m), Y1 - m)) for w, y in EDGE] + \
        [(CX + (R + m) * math.sin(t), min(CY - (R + m) * math.cos(t), Y1 - m)) for t in (-a0 * 1.06 + a0 * 2.12 * i / 40 for i in range(41))] + \
        [(CX + w - m, min(max(y, Y0 + m), Y1 - m)) for w, y in reversed(EDGE)]
zone(G, B_Cu, inset)
keepout(box(1.885, 1.05, 3.026, 1.75)); keepout(circle(.2, -.184, .113)); keepout(circle(-2.396, 1.49, .148))
# the back of the - plate is bare metal
s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT); s.SetStart(P(-2.576, 1.302)); s.SetEnd(P(-1.602, 1.657)); s.SetLayer(B_Mask); s.SetFilled(True); s.SetWidth(0); b.Add(s)
# board outline
for sgn in (-1, 1):
    for (w0, y0), (w1, y1) in zip(EDGE, EDGE[1:]): line(b, Edge_Cuts, CX + sgn * w0, y0, CX + sgn * w1, y1, .004)
line(b, Edge_Cuts, CX - EDGE[0][0], Y0, CX + EDGE[0][0], Y0, .004)
for sgn in (-1, 1): line(b, Edge_Cuts, CX + sgn * EDGE[-1][0], Y1, CX + sgn * ARCH_W / 2, Y1, .004)
a = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC); a.SetArcGeometry(P(CX - ARCH_W / 2, Y1), P(CX, Y1 - ARCH_D), P(CX + ARCH_W / 2, Y1))
a.SetLayer(Edge_Cuts); a.SetWidth(mm(.004)); b.Add(a)
# P1 outline; the lower left step is hidden by the wires, INFERRED
o = [(-2.815, -.18), (-2.612, -.18), (-2.612, .375), (-2.825, .375), (-2.825, .305), (-2.87, .305), (-2.87, -.105), (-2.815, -.105), (-2.815, -.18)]
for p, q in zip(o, o[1:]): line(b, F_SilkS, *p, *q)


def text(s, layer, *where, mirror=False, stroke=.0095, etched=False):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(layer); t.SetMirrored(mirror); fit(t, *where, stroke=stroke)
    if not etched: b.Add(t); return
    p = pcbnew.SHAPE_POLY_SET(); t.TransformTextToPolySet(p, 0, pcbnew.FromMM(.01), pcbnew.ERROR_INSIDE); p.Simplify(); p.Fracture()
    for i in range(p.OutlineCount()):
        c = p.Outline(i); keepout([c.CPoint(j) for j in range(c.PointCount())], layer)


text("Probotics, Inc.", F_SilkS, 2.330, -.130, 3.012, -.038, 0, stroke=.012)
text("CYE Robot Base", F_SilkS, 2.325, .000, 3.100, .077, 0, stroke=.012)
text("TO ROBOT -", F_SilkS, -1.545, 1.545, -1.070, 1.605, 0); text("TO ROBOT +", F_SilkS, 1.395, 1.545, 1.865, 1.605, 0)
for s, w, y in (("RX", .095, -.117), ("TX", .090, -.017), ("DTR", .140, .090), ("GND", .155, .195), ("+15V", .200, .305)):
    text(s, F_SilkS, -2.9 - w, y - .03, -2.9, y + .03, 0)
text("1", F_SilkS, .050, -.045, .072, .012, 0); text("1", F_SilkS, .213, -.045, .235, .012, 0)
text("COMP SIDE", F_Cu, 2.360, 1.157, 2.888, 1.235, 0)                    # copper lettering
# lettering etched out of the ground plane
text("EPD", B_Cu, *BACK["EPD"], 0, mirror=True, etched=True); text("REV 1", B_Cu, *BACK["REV 1"], 0, mirror=True, etched=True)
text("BOT SIDE", B_Cu, *BACK["BOT SIDE"], 0, mirror=True, etched=True)
b.BuildConnectivity()
if not pcbnew.SaveBoard(OUT, b): raise SystemExit("save failed")
# the ground plane can only be filled on a board that has a project, so reload first
c2 = pcbnew.LoadBoard(OUT)
s2 = c2.GetDesignSettings()
s2.m_MinClearance = pcbnew.FromMM(0.15); s2.m_TrackMinWidth = pcbnew.FromMM(0.2); s2.m_CopperEdgeClearance = pcbnew.FromMM(0.3)
c2.GetAllNetClasses()["Default"].SetClearance(pcbnew.FromMM(0.17))
if not pcbnew.ZONE_FILLER(c2).Fill(c2.Zones()): raise SystemExit("ground plane fill failed")
if not pcbnew.SaveBoard(OUT, c2): raise SystemExit("save failed")
chk = pcbnew.LoadBoard(OUT)
want = (len(b.GetFootprints()), len(b.GetTracks()), len(b.GetPads()))
got = (len(chk.GetFootprints()), len(chk.GetTracks()), len(chk.GetPads()))
if want != got or not want[2]: raise SystemExit(f"saved board is incomplete: {got} != {want}")
with open(os.path.join(HERE, "..", "netlist.csv"), "w", newline="") as fh:
    c = csv.writer(fh, lineterminator="\n"); c.writerow(("net", "pins")); d = {}
    for r, n, s in rows: d.setdefault(s, []).append(f"{r}.{n}")
    for s in sorted(d): c.writerow((s, " ".join(dict.fromkeys(d[s]))))
print("parts", len(b.GetFootprints()), "nets", len(nets))
