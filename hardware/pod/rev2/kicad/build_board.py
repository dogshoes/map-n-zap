#!/usr/bin/env python3
"""Rebuild the CYE Radio Pod (EPD REV 2) board from coordinates measured off photos.

Run inside KiCad 9:  python3 build_board.py
Units are inches on the component side, x toward the connectors, y down;
the origin is J4 pin 1. INFERRED marks copper hidden in every photo.
"""
import csv
import os
import pcbnew
from pcbnew import VECTOR2I, F_Cu, B_Cu, F_SilkS, F_Fab, F_CrtYd, Edge_Cuts, F_Mask, F_Paste

HERE = os.path.dirname(os.path.abspath(__file__))
OX, OY = 3.0, 2.5                       # sheet offset
mm = lambda v: pcbnew.FromMM(round(v * 25.4, 4))
P = lambda x, y: VECTOR2I(mm(x + OX), mm(y + OY))
# 118 x 74 mm, centred on the edges measured in the photos
X0, X1, Y0, Y1 = .435 - 59 / 25.4, .435 + 59 / 25.4, -.167 - 37 / 25.4, -.167 + 37 / 25.4
HOLE = 3.5 / 25.4                       # mounting hole diameter, 3.5 mm on the original
HOLE_GAP = 1.75                         # mounting holes along the long sides, 44.5 mm on the original
HOLES = [(.4255 + k * HOLE_GAP, y) for k in (-1, 0, 1) for y in (-1.422, 1.078)]   # 2.5 in across, 63.5 mm on the original

OUT = os.path.join(HERE, "cye_radio_pod_rev2.kicad_pcb")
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
# 180 = upside down with the connectors on the right; 270 = reads downward.
LABELS = {
    "C1": (2.645, .575, 2.703, .652, 270), "C2": (2.055, .805, 2.143, .868, 180), "C3": (1.840, .805, 1.933, .868, 180),
    "C4": (1.250, -.558, 1.338, -.502, 180), "C5": (1.420, .458, 1.478, .547, 270), "C6": (1.560, .413, 1.620, .502, 270),
    "C7": (1.272, .413, 1.335, .500, 270), "C8": (1.708, .413, 1.765, .505, 270), "C9": (.215, .010, .270, .105, 270),
    "C10": (.300, -.460, .428, -.403, 180), "C11": (.087, -.227, .145, -.097, 270), "C12": (-.305, -.190, -.175, -.133, 180),
    "C13": (-.305, -.460, -.175, -.403, 180), "C14": (1.713, -1.027, 1.848, -.970, 180), "C15": (1.443, -1.032, 1.575, -.978, 180),
    "D1": (1.373, -.828, 1.428, -.755, 270), "R1": (1.145, -.343, 1.203, -.270, 270), "R2": (1.147, -.140, 1.208, -.060, 270),
    "R3": (1.713, -.820, 1.772, -.730, 270), "U1": (1.285, .045, 1.363, .100, 180), "U2": (.893, -.190, .978, -.133, 180),
    "U3": (-.260, -.315, -.172, -.258, 180), "U4": (1.660, -1.250, 1.753, -1.195, 180), "VR1": (2.220, .717, 2.340, .772, 180),
    "J1": (.908, -.438, .973, -.383, 180), "J2": (.603, -.195, .675, -.140, 180), "J4": (-.902, -.200, -.825, -.145, 180),
    "P1": (2.235, -.325, 2.310, -.270, 180), "P2": (2.085, .173, 2.205, .252, 180),
    "FIL1": (1.982, -.905, 2.105, -.853, 180), "FIL2": (1.978, -.415, 2.112, -.357, 180)}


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
    f.SetFPID(pcbnew.LIB_ID("cye_pod", ref))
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

# --- power
part("P2", "DC jack, centre positive", [(1, 2.2625, .08, .062, .15, "VIN", (.032, .12), "rect"),
     (2, 2.5, .08, .062, .15, G, (.032, .12), "rect"), (3, 2.375, -.1075, .15, .062, None, (.12, .032), "rect")],
     (2.225, -.16, 2.755, .30), True)
part("VR1", "L78L05ABU (8C)", [(1, 2.41, .678, .06, .036, V), (2, 2.41, .619, .06, .036, G), (3, 2.41, .56, .06, .036, "VIN"),
     (2, 2.262, .619, .06, .08, G)], None)
part("C1", "0.1uF (inferred)", v2(2.585, .56, .675, "VIN", G, .062, .05), (2.538, .52, 2.632, .712))
part("C2", "0.1uF 35V tantalum (V104)", v2(2.1, .715, .545, V, G, e=TANT), (2.035, .502, 2.17, .765))
part("C3", "22uF 16V SMD electrolytic", v2(1.875, .705, .525, V, G, .05, .11, e=0), (1.77, .51, 1.98, .72), silk=False)
# --- RS-232
u1n = {1: "C1P", 2: "V+", 3: "C1M", 4: "C2P", 5: "C2M", 6: "V-", 7: None, 8: G, 9: None, 10: None, 11: "RXD",
       12: "TXD", 13: "RS232_IN", 14: "RS232_OUT", 15: G, 16: V}
part("U1", "MAX232CWE", [(p, 1.4 + .05 * (p - 1) if p < 9 else 1.4 + .05 * (16 - p), .0 if p < 9 else -.385, .027, .09, u1n[p])
     for p in range(1, 17)], (1.365, -.325, 1.785, -.06))
part("C7", "1uF 16V tantalum (CA6)", v2(1.3, .18, .35, "C1P", "C1M", e=TANT), (1.232, .125, 1.368, .392))
part("C5", "1uF 16V tantalum (CA6)", v2(1.45, .18, .35, "V+", V, e=TANT), (1.382, .125, 1.518, .392))
part("C6", "1uF 16V tantalum (CA6)", v2(1.6, .18, .35, "C2P", "C2M", e=TANT), (1.532, .125, 1.668, .392))
part("C8", "1uF 16V tantalum (CA6)", v2(1.75, .18, .35, G, "V-", e=TANT), (1.682, .125, 1.822, .392))
part("C4", "0.1uF (inferred)", h2(-.53, 1.4, 1.505, V, G), (1.357, -.578, 1.55, -.485))
part("FIL1", "2-pad SMD filter", h2(-.725, 1.892, 2.085, "RS232_OUT", "P1_TXO", .05, .09), (1.85, -.82, 2.12, -.645))
part("FIL2", "2-pad SMD filter", h2(-.525, 1.892, 2.085, "RS232_IN", "P1_RXI", .05, .09), (1.85, -.617, 2.12, -.445))
part("P1", "RJ11 4P4C right angle", [(1, 2.357, -.6, .055, .055, "P1_TXO", .035, "rect"), (2, 2.255, -.65, .055, .055, "P1_RXI", .035),
     (3, 2.357, -.7, .055, .055, None, .035), (4, 2.255, -.75, .055, .055, G, .035),
     ("", 2.6125, -.48, .128, .128, None, "npth"), ("", 2.6125, -.89, .128, .128, None, "npth")],
     (2.185, -.985, 2.755, -.385), True)
# --- transmit data scaling, automatic transmit keying
part("R1", "13k (133)", v2(1.275, -.365, -.255, "TXD", "TXD_3V", .056, .05), (1.23, -.405, 1.32, -.212))
part("R2", "20k (203)", v2(1.275, -.14, -.03, "TXD_3V", G, .056, .05), (1.23, -.18, 1.32, .01))
part("U2", "LMV321M5 (A13)", [(1, 1.1375, -.125, .045, .025, "TXD_3V"), (2, 1.1375, -.1625, .045, .025, G), (3, 1.1375, -.2, .045, .025, "TX_DATA"),
     (4, 1.035, -.2, .05, .025, "TX_DATA"), (5, 1.035, -.125, .05, .025, V)], None)
part("D1", "1N4148-type MiniMELF", v2(1.5, -.73, -.88, "TXD", "KEY", .075, .055, e=0), (1.443, -.93, 1.557, -.682))
part("R3", "27k (273)", v2(1.65, -.725, -.845, "TXD", "KEY", .056, .05), (1.605, -.885, 1.697, -.688))
part("C14", "0.1uF (inferred)", h2(-1.08, 1.715, 1.825, G, "KEY"), (1.673, -1.13, 1.868, -1.035))
part("C15", "0.1uF (inferred)", h2(-1.08, 1.455, 1.56, V, G), (1.41, -1.13, 1.603, -1.035))
u4n = {1: "KEY", 2: "TX_EN", 3: G, 4: None, 5: G, 6: None, 7: G, 8: None, 9: G, 10: None, 11: G, 12: "RX_EN", 13: "TX_EN", 14: V}
part("U4", "74AC14 SO-14", [(p, 1.612 if p < 8 else 1.378, -1.205 - .05 * (p - 1 if p < 8 else 14 - p), .08, .026, u4n[p])
     for p in range(1, 15)], (1.44, -1.535, 1.55, -1.18))
# --- radios
j1x = {1: -.075, 2: .025, **{p: .325 + .1 * (p - 3) for p in range(3, 11)}}
j1n = {1: G, 2: "TX_RF", 3: G, 4: G, 5: G, 6: None, 7: "TX_EN", 8: V, 9: G, 10: "TX_DATA"}
part("J1", "Linx TXM-900-HP series (903.37 MHz)", [(p, j1x[p], -.575, .065, .065, j1n[p], .035) for p in range(1, 11)],
     (-.145, -1.31, 1.115, -.485), True)
j4n = {1: "RX_RF", **{p: G for p in range(2, 13)}, 13: "RX_EN", 14: None, 15: G, 16: V, 17: None, 18: "RXD"}
part("J4", "Linx RXM-900-HP series (903.37 MHz)", [(p, -.1 * (p - 1), 0, .065, .065, j4n[p], .035) for p in range(1, 19)],
     (-1.77, -.092, .115, .87), True)
# --- RF switch, antenna
part("U3", "NEC uPG152TA (G1B)", [(1, -.012, -.2375, .06, .025, "RX_SW"), (2, -.012, -.275, .06, .025, G), (3, -.012, -.3125, .06, .025, "TX_SW"),
     (4, .118, -.3125, .06, .025, "RX_EN"), (5, .118, -.275, .06, .025, "ANT_SW"), (6, .118, -.2375, .06, .025, "TX_EN")], None)
part("C13", "51pF (inferred)", h2(-.42, -.07, .027, "TX_SW", "TX_RF", .05), (-.113, -.467, .066, -.373))
part("C12", "51pF (inferred)", h2(-.15, -.07, .03, "RX_SW", "RX_RF", .05), (-.113, -.195, .072, -.105))
part("C10", "1000pF (inferred)", h2(-.42, .125, .23, "RX_EN", G, .05), (.082, -.467, .273, -.373))
part("C9", "1000pF (inferred)", v2(.175, -.045, .05, "TX_EN", G, .06, .05), (.133, -.093, .217, .098))
part("C11", "51pF (inferred)", v2(.225, -.27, -.17, "ANT_SW", "ANT", .06, .05), (.182, -.31, .268, -.127))
part("J2", "RP-SMA vertical jack", [(1, .4175, -.165, .09, .09, "ANT", .055)] +
     [(2, .4175 + i, -.165 + j, .11, .11, G, .065) for i in (-.1, .1) for j in (-.1, .1)], (.275, -.325, .6, .0), True)
for i, (x, y) in enumerate(HOLES):
    part(f"H{i+1}", "Mounting hole", [("", x, y, HOLE, HOLE, None, "npth")], None); [f.Reference().SetLayer(F_Fab) for f in b.GetFootprints() if f.GetReference().startswith("H")]

# --- front copper
track("VIN", .045, (2.2625, .08), (2.2625, .28), (2.41, .4275), (2.41, .56))
track("VIN", .018, (2.41, .56), (2.47, .56), (2.585, .56))
track(V, .04, (2.41, .69), (2.41, .81), (2.385, .835), (1.9, .835), (1.875, .81), (1.875, .705))
track(V, .036, (2.1, .715), (2.1, .835))
track(V, .025, (1.875, .705), (-1.5, .705), (-1.5, 0))            # end under J4 INFERRED
track("RXD", .025, (1.65, .7725), (-1.7, .7725), (-1.7, 0))       # connection measured, path under J4 INFERRED
track(G, .025, (2.41, .619), (2.475, .619)); track(G, .025, (2.41, .619), (2.262, .619))
track("C1P", .01, (1.4, 0), (1.4, .08), (1.38, .1), (1.32, .1), (1.3, .12), (1.3, .18))
track("V+", .01, (1.45, 0), (1.45, .18))
track("C1M", .01, (1.5, 0), (1.5, .08), (1.525, .105), (1.525, .45), (1.505, .47), (1.32, .47), (1.3, .45), (1.3, .35))
track("C2P", .01, (1.55, 0), (1.55, .055), (1.6, .105), (1.6, .18))
track("C2M", .01, (1.6, 0), (1.6, .055), (1.675, .13), (1.675, .335), (1.6, .335))
track("V-", .01, (1.65, 0), (1.65, .055), (1.705, .11), (1.865, .11), (1.9, .145), (1.9, .315), (1.88, .335), (1.75, .335))
track(G, .018, (1.75, 0), (1.825, 0)); track(G, .018, (1.75, .2), (1.85, .2)); track(V, .025, (1.45, .35), (1.45, .425))
track(V, .022, (1.4, -.385), (1.4, -.65)); track(G, .022, (1.45, -.385), (1.45, -.45), (1.505, -.505), (1.505, -.6))
track("RS232_OUT", .01, (1.5, -.385), (1.5, -.435), (1.79, -.725), (1.892, -.725))
track("RS232_IN", .01, (1.55, -.385), (1.55, -.435), (1.64, -.525), (1.892, -.525))
track("P1_TXO", .012, (2.085, -.7025), (2.27, -.7025), (2.357, -.6155))        # connection measured, path under P1 INFERRED
track("P1_RXI", .012, (2.085, -.525), (2.2, -.525), (2.255, -.58), (2.255, -.65))            # connection measured, path under P1 INFERRED
track("TXD", .01, (1.6, -.385), (1.6, -.302), (1.3925, -.302), (1.3375, -.357), (1.275, -.357))   # under U1 INFERRED
track("RXD", .01, (1.65, -.385), (1.65, -.275))                                 # connection measured, path under U1 INFERRED
track("TXD", .01, (1.275, -.365), (1.275, -.675), (1.33, -.73), (1.5, -.73), (1.65, -.73))
track("TXD_3V", .012, (1.275, -.255), (1.275, -.14)); track("TXD_3V", .012, (1.275, -.125), (1.14, -.125))
track(G, .015, (1.275, -.027), (1.2, -.027)); track(G, .015, (1.14, -.1625), (1.1825, -.1625))
track(V, .018, (1.035, -.125), (1.025, -.072))
track("TX_DATA", .015, (1.14, -.2), (1.14, -.24), (1.025, -.24)); track("TX_DATA", .02, (1.025, -.2), (1.025, -.575))
track("KEY", .01, (1.5, -.895), (1.625, -.895), (1.65, -.87), (1.65, -.845))
track("KEY", .01, (1.65, -.825), (1.785, -.825), (1.825, -.865), (1.825, -1.18), (1.8, -1.205), (1.612, -1.205))
track(G, .018, (1.56, -1.08), (1.715, -1.08)); track(V, .02, (1.378, -1.205), (1.3875, -1.195), (1.3875, -1.08), (1.455, -1.08))
track(G, .015, (1.612, -1.305), (1.7025, -1.305), (1.7025, -1.505), (1.612, -1.505)); track(G, .015, (1.612, -1.405), (1.7025, -1.405))
track(G, .015, (1.378, -1.355), (1.2825, -1.355), (1.2825, -1.455), (1.378, -1.455))
track("TX_EN", .012, (1.612, -1.255), (1.378, -1.255))                          # connection measured, path under U4 INFERRED
track("TX_EN", .02, (1.378, -1.255), (.775, -1.255), (.725, -1.205), (.725, -.575))   # connection measured, path under J1 INFERRED
track("TX_EN", .02, (.725, -.575), (.725, .015), (.7, .04), (.26, .04), (.175, -.045))
track("TX_EN", .018, (.175, -.045), (.175, -.13), (.13, -.175), (.118, -.2375))
track("RX_EN", .02, (1.378, -1.305), (.275, -1.305), (.225, -1.255), (.225, -.6475))   # connection measured, path under J1 INFERRED
track("RX_EN", .02, (.225, -.6475), (-1.05, -.6475), (-1.2, -.4975), (-1.2, 0))
track("RX_EN", .02, (.225, -.6475), (.135, -.5575), (.135, -.42)); track("RX_EN", .018, (.125, -.42), (.125, -.3125))
track("TX_RF", .05, (.025, -.575), (.025, -.42)); track("TX_SW", .05, (-.07, -.42), (-.07, -.34)); track("TX_SW", .025, (-.07, -.34), (-.0425, -.3125), (-.012, -.3125))
track("RX_SW", .05, (-.07, -.15), (-.07, -.215)); track("RX_SW", .025, (-.07, -.215), (-.0475, -.2375), (-.012, -.2375))
track("RX_RF", .05, (.03, -.15), (.0, -.12), (0, 0)); track("ANT_SW", .022, (.118, -.275), (.225, -.275))
track("ANT", .05, (.225, -.17), (.4175, -.165)); track(G, .025, (-.012, -.275), (-.125, -.28))
track(G, .02, (.23, -.42), (.2875, -.42)); track(G, .02, (.175, .05), (.1625, .1125))
track(G, .025, (2.1, .545), (2.1, .47)); track(G, .025, (1.875, .525), (1.875, .43)); track(G, .025, (2.585, .675), (2.575, .7425))
# --- vias seen on the back photo
for x, y in ((2.575, .7425), (2.475, .619), (2.1, .47), (1.875, .43), (1.85, .2), (1.825, 0), (1.505, -.6), (1.6375, -1.08), (1.7025, -1.415),
             (1.2825, -1.463), (1.1825, -.1625), (1.2, -.027), (.2875, -.42), (.1625, .1125), (-.125, -.28)): via(G, x, y)
for x, y in ((1.45, .425), (1.45, .705), (1.4, -.65), (1.3875, -1.08), (1.025, -.072)): via(V, x, y)
for x, y in ((1.65, .7725), (1.65, -.275), (1.65, -.65)): via("RXD", x, y)
# --- back copper
track("RXD", .025, (1.65, .7725), (1.65, -.275), layer=B_Cu); track("RXD", .012, (1.65, -.275), (1.65, -.65), layer=B_Cu)
track(V, .025, (1.45, .705), (1.45, .425), (1.4, .375), (1.4, -.65), (1.4, -.77), (1.3875, -.7825), (1.3875, -1.08), layer=B_Cu)
track(V, .025, (1.4, -.072), (1.025, -.072), layer=B_Cu)
track(V, .025, (1.4, -.65), (.8625, -.65), (.825, -.6125), (.825, -.575), layer=B_Cu)
z = pcbnew.ZONE(b); z.SetLayer(B_Cu); z.SetNet(net(G)); z.SetLocalClearance(mm(.012)); z.SetMinThickness(mm(.01))
z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(.012)); z.SetThermalReliefSpokeWidth(mm(.012))
o = z.Outline(); o.NewOutline()
for x, y in ((X0 + .04, Y0 + .04), (X1 - .04, Y0 + .04), (X1 - .04, Y1 - .04), (X0 + .04, Y1 - .04)): o.Append(P(x, y))
b.Add(z)
# copper kept clear of mounting holes and RJ11 posts, as on the original
import math
for x, y in HOLES + [(2.6125, -.48), (2.6125, -.89)]:
    k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowCopperPour(True) if hasattr(k, "SetDoNotAllowCopperPour") else k.SetDoNotAllowZoneFills(True)
    k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    k.SetLayer(B_Cu); q = k.Outline(); q.NewOutline()
    for i in range(48): q.Append(P(x + .148 * math.cos(i * math.pi / 24), y + .148 * math.sin(i * math.pi / 24)))
    b.Add(k)
rect(b, Edge_Cuts, X0, Y0, X1, Y1, .004)


def text(s, layer, *where, mirror=False, stroke=.0095):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(layer); t.SetMirrored(mirror); fit(t, *where, stroke=stroke); b.Add(t)


text("Probotics, Inc.", F_SilkS, -1.667, -1.375, -1.580, -.695, 270, stroke=.012)
text("CYE Radio Pod Board", F_SilkS, -1.780, -1.375, -1.700, -.345, 270, stroke=.012)
line(b, F_SilkS, .312, -.413, .332, -.450, .0075)     # the 0 in C10 is slashed on the original
# lettering etched in the copper
text("COMP SIDE", F_Cu, -1.565, -.677, -1.490, -.155, 270)
text("SOLDER SIDE", B_Cu, -1.7865, -1.4096, -1.7019, -.7702, 270, mirror=True)
text("REV 2", B_Cu, -1.6423, -1.0346, -1.5606, -.7558, 270, mirror=True)
text("EPD", B_Cu, -1.5125, -.938, -1.4356, -.754, 270, mirror=True)
k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowCopperPour(True) if hasattr(k, "SetDoNotAllowCopperPour") else k.SetDoNotAllowZoneFills(True)
k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
k.SetLayer(B_Cu); q = k.Outline(); q.NewOutline()
for x, y in ((-1.652, -1.434), (-1.830, -1.434), (-1.830, -.732), (-1.688, -.732), (-1.688, -.714), (-1.371, -.714), (-1.371, -1.068), (-1.652, -1.068)):
    q.Append(P(x, y))
b.Add(k)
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
