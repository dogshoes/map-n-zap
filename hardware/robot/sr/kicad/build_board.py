#!/usr/bin/env python3
"""Rebuild the Cye SR robot board (EPD REV 4) from coordinates measured off photos.

Run inside KiCad 9:  python3 build_board.py
Units are mm on the component side. x runs from the right-wheel end (J1) to the
left-wheel end (ALM1). y runs from the motor edge to the edge with J2.

Inputs
  ../netlist.csv  which pins connect, and how sure we are
  parts.csv       pad positions and sizes
  copper.csv      tracks and vias, and where each one comes from
"""
import csv
import os
import pcbnew
from pcbnew import VECTOR2I, F_Cu, B_Cu, F_SilkS, F_Fab, Edge_Cuts

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cye_robot_sr.kicad_pcb")
OX, OY = 30, 30                          # sheet offset
DEPTH = 86.6                             # measured with a ruler
mm = lambda v: pcbnew.FromMM(round(float(v), 4))
P = lambda x, y: VECTOR2I(mm(float(x) + OX), mm(float(y) + OY))
rows = lambda f: list(csv.DictReader(open(os.path.join(HERE, f), newline="")))

# Board edge, with the two motor tabs and the slots for the charging wires (J3, J6)
EDGE = [(-.6, 0), (227.3, 0), (227.3, 6.8), (230.3, 6.8), (230.3, 25.8), (227.3, 25.8), (227.3, DEPTH), (171.6, DEPTH), (171.6, 84.1), (168.9, 84.1),
        (168.9, DEPTH), (57.6, DEPTH), (57.6, 84.1), (54.6, 84.1), (54.6, DEPTH), (-.6, DEPTH), (-.6, 25.9), (-3.6, 25.9), (-3.6, 6.9), (-.6, 6.9)]
# Ground areas on the back, simplified from the photos; y from the edge with J2
POUR = [[(0, .4), (54.2, .4), (54.2, 7), (58, 7), (58, .4), (168.4, .4), (168.4, 2.8), (172.4, 2.8), (172.4, 7), (163.4, 7), (163.4, 10), (103, 10), (103, 27),
         (98.8, 35.6), (93.4, 28), (87.5, 28), (87.5, 62), (82.5, 62), (82.5, 73.6), (169.2, 73.6), (169.2, 77), (72.8, 77), (72.8, 78), (14, 78), (8.6, 72), (8.6, 67), (4, 63), (0, 62.5)],
        [(103.8, 59.2), (152, 59.2), (152, 58.5), (169.2, 58.5), (169.2, 73.7), (135.6, 73.7), (135.6, 62.7), (103.8, 62.7)],
        [(108.4, 33), (111, 33), (111, 48), (119, 48), (119, 57), (108.4, 57)],
        [(126.2, 12.6), (131.5, 13), (133.4, 16), (133.4, 20), (131.2, 24), (131.2, 57), (127.9, 57), (127.9, 37), (126.2, 35)],
        [(136.2, 11.2), (145.4, 12), (145.4, 32), (140.2, 32), (140.2, 20.5), (136.2, 20.5)],
        [(148.6, 12.2), (155.2, 12.2), (153.6, 20), (150.8, 23.5), (150.8, 42), (152, 43), (152, 52), (135.4, 52), (133.6, 49), (133.6, 43), (148.6, 42)],
        [(153.6, 38), (155.5, 38), (158, 41.5), (158, 45), (153.6, 45)],
        [(163.4, 50.6), (178.5, 50.6), (178.5, 11), (181.4, 11), (181.4, 30), (182.4, 31), (182.4, 50.6), (195, 50.6), (196.6, 48), (196.6, 29.5), (199, 29.5), (199, 31.5), (206, 31.5),
         (206, 35.2), (198.6, 36), (198.6, 53.2), (169.2, 53.2), (169.2, 59), (163.4, 59)],
        [(172, 49.9), (186.9, 49.9), (186.9, 51), (172, 51)],
        [(198.6, 6.5), (206, 6.5), (206, 13.8), (207.2, 14.2), (207.2, 32), (204, 32), (204, 18.4), (202.5, 18.4), (198.6, 14)]]

b = pcbnew.BOARD()


def rules(board):
    ds = board.GetDesignSettings()
    ds.m_MinClearance = mm(.13); ds.m_TrackMinWidth = mm(.2); ds.m_CopperEdgeClearance = mm(.25); ds.m_ViasMinSize = mm(.6)
    c = board.GetAllNetClasses()["Default"]; c.SetClearance(mm(.13)); c.SetTrackWidth(mm(.25))


rules(b)
nets = {}


def net(name):
    if name and name not in nets:
        nets[name] = pcbnew.NETINFO_ITEM(b, name); b.Add(nets[name])
    return nets.get(name)


def line(parent, layer, x0, y0, x1, y1, w=.2):
    s = pcbnew.PCB_SHAPE(parent, pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(x0, y0)); s.SetEnd(P(x1, y1)); s.SetLayer(layer); s.SetWidth(mm(w)); parent.Add(s)


def text(t, x, y, h, rot=0, stroke=.2):
    t.SetTextSize(VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(stroke)); t.SetKeepUpright(False)
    t.SetTextAngle(pcbnew.EDA_ANGLE(float(rot), pcbnew.DEGREES_T)); t.SetPosition(P(x, y))


pin_net = {p: r["net"] for r in rows("../netlist.csv") if not r["net"].startswith("(") for p in r["pins"].split()}
used, parts = set(), {}
for r in rows("parts.csv"): parts.setdefault(r["ref"], []).append(r)
for ref, pads in parts.items():
    head = pads[0]; f = pcbnew.FOOTPRINT(b)
    f.SetPosition(P(sum(float(p["x"]) for p in pads) / len(pads), sum(float(p["y"]) for p in pads) / len(pads)))
    f.SetReference(ref); f.SetValue(head["value"]); f.SetFPID(pcbnew.LIB_ID("cye_sr", ref)); tht = any(p["drill"] for p in pads)
    f.SetAttributes(pcbnew.FP_THROUGH_HOLE if tht else pcbnew.FP_SMD)
    for p in pads:
        q = pcbnew.PAD(f); w, h = float(p["w"]), float(p["h"]); q.SetNumber(p["pin"]); q.SetSize(VECTOR2I(mm(w), mm(h)))
        q.SetShape(pcbnew.PAD_SHAPE_CIRCLE if p["shape"] == "circle" else pcbnew.PAD_SHAPE_RECT)
        if p["drill"] == "npth":
            q.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); q.SetDrillSize(VECTOR2I(mm(w), mm(w))); q.SetLayerSet(q.UnplatedHoleMask())
        elif p["drill"]:
            d = [float(v) for v in p["drill"].split("x")]; q.SetAttribute(pcbnew.PAD_ATTRIB_PTH); q.SetLayerSet(q.PTHMask())
            if len(d) == 2: q.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG)
            q.SetDrillSize(VECTOR2I(mm(d[0]), mm(d[-1])))
        else:
            q.SetAttribute(pcbnew.PAD_ATTRIB_SMD); q.SetLayerSet(q.SMDMask())
        q.SetPosition(P(p["x"], p["y"])); f.Add(q); key = f"{ref}.{p['pin']}"
        if key in pin_net: q.SetNet(net(pin_net[key])); used.add(key)
    if head["box"]:
        x0, y0, x1, y1 = map(float, head["box"].split())
        for layer, w in ((F_Fab, .1), (F_SilkS, .2)):
            for a in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)): line(f, layer, *a, w)
    f.Value().SetLayer(F_Fab); f.Value().SetVisible(False)
    if head["label"]:
        x, y, rot = map(float, head["label"].split()); text(f.Reference(), x, y, 1.35, rot)
    else: f.Reference().SetLayer(F_Fab); text(f.Reference(), pads[0]["x"], pads[0]["y"], 1)
    b.Add(f)
if set(pin_net) - used: raise SystemExit(f"netlist pins with no pad: {sorted(set(pin_net) - used)}")

ntracks = 0
for r in rows("copper.csv"):
    pts = [tuple(map(float, q.split())) for q in r["path"].split(";")]
    if r["layer"] == "via":
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(*pts[0])); v.SetWidth(mm(r["width"])); v.SetDrill(mm(.35)); v.SetNet(net(r["net"])); b.Add(v); continue
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(mm(r["width"])); t.SetLayer(F_Cu if r["layer"] == "front" else B_Cu)
        t.SetNet(net(r["net"])); b.Add(t); ntracks += 1

area = pcbnew.SHAPE_POLY_SET()
for poly in POUR:
    one = pcbnew.SHAPE_POLY_SET(); one.NewOutline()
    for x, y in poly: one.Append(P(x, DEPTH - y))
    area.BooleanAdd(one)
for i in range(area.OutlineCount()):             # one KiCad zone for each separate ground area
    z = pcbnew.ZONE(b); z.SetLayer(B_Cu); z.SetNet(net("GND")); z.SetLocalClearance(mm(.4)); z.SetMinThickness(mm(.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(.35)); z.SetThermalReliefSpokeWidth(mm(.45))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_AREA); z.SetMinIslandArea(int(1e12))
    ring = area.Outline(i); shape = z.Outline(); shape.NewOutline()
    for n in range(ring.PointCount()): shape.Append(VECTOR2I(ring.CPoint(n)))
    b.Add(z)
for (x0, y0), (x1, y1) in zip(EDGE, EDGE[1:] + EDGE[:1]): line(b, Edge_Cuts, x0, y0, x1, y1, .1)


def note(s, layer, x, y, h, rot, mirror=False):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(layer); t.SetMirrored(mirror); text(t, x, y, h, rot); b.Add(t)


note("Probotics, Inc.", F_SilkS, 222.3, 77.3, 1.6, 90); note("CYE Robot Board", F_SilkS, 225.4, 75.6, 1.6, 90)
for s, x, y in (("EPD", 217.6, 14.6), ("REV 4", 220.8, 13.4), ("SOLDER SIDE", 223.9, 8.8)): note(s, B_Cu, x, DEPTH - y, 1.5, 270, True)
b.BuildConnectivity()
if not pcbnew.SaveBoard(OUT, b): raise SystemExit("save failed")
c2 = pcbnew.LoadBoard(OUT); rules(c2)            # areas can only be filled on a board that has a project
if not pcbnew.ZONE_FILLER(c2).Fill(c2.Zones()): raise SystemExit("ground fill failed")
if not pcbnew.SaveBoard(OUT, c2): raise SystemExit("save failed")
chk = pcbnew.LoadBoard(OUT)
want = (len(b.GetFootprints()), len(b.GetTracks()), len(b.GetPads())); got = (len(chk.GetFootprints()), len(chk.GetTracks()), len(chk.GetPads()))
if want != got or not want[2]: raise SystemExit(f"saved board is incomplete: {got} != {want}")
print("parts", want[0], "nets", len(nets), "pads", want[2], "track pieces", ntracks)
