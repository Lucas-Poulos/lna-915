#!/usr/bin/env python3
"""v2, one-off edit of the HAND-EDITED board: BFP740F (TSFP-4-1) -> SAV-551+
(SOT-343), plus the new gate-bias load R8. Not re-runnable (asserts the v1 state).

    $KPY tools/v2/pcb_q1_swap.py          # KiCad's bundled Python (pcbnew)

Q1: KiCad Package_TO_SOT_SMD:SOT-343_SC-70-4 at the same centre, rotated 270 deg.
That orientation puts every terminal on the corner the TSFP-4 used:
    bottom-left  gate   (pin 3)  <- RF_NB0 track, unchanged
    top-right    drain  (pin 1)  <- R7 track, unchanged
    top-left     source (pin 2)  -> L4
    bottom-right source (pin 4)  -> L3
SOT-343 pads are 1.3 x 1.65 mm apart (TSFP-4: 1.3 x 1.0) and 1.05 mm long, so:
  * L4 moves 0.3 mm up and L3 0.3 mm down (with their GND tracks and vias);
    the source-to-inductor tracks are redrawn (0.4 mm, as v1);
  * GND stitching via at (111.42, 106.30) moves to (111.60, 105.85): it was
    0.05 mm from the drain pad;
  * GND via at (112.13, 108.34) moves to (112.25, 108.42): 0.15 mm from the
    source pad, under the 0.2 mm clearance.
Net Net-(Q1-C) is renamed Net-(Q1-D) to match the new symbol's pin name.

R8 4.7 k (0402): Q2A collector (Net-(Q2A-C1)) to GND, beside C7, with a GND via.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[2]
PCB = ROOT / "design/lna-915.kicad_pcb"
PRO = ROOT / "design/lna-915.kicad_pro"
SHEET_UUID = "746675a3-246d-5004-a51a-279bf71ded25"
R8_UUID = sys.argv[1]                      # printed by tools/v2/sch_q1_swap.py
FPDIR = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")

mm = pcbnew.FromMM
um = pcbnew.ToMM
DY = 0.30                                   # L3/L4 shift


def V(x, y):
    return pcbnew.VECTOR2I(int(round(mm(x))), int(round(mm(y))))


def P(v):
    return (round(um(v.x), 3), round(um(v.y), 3))


def near(a, b, tol=0.02):
    return abs(a[0] - b[0]) < tol and abs(a[1] - b[1]) < tol


def main():
    pro_bytes = PRO.read_bytes()
    shutil.copy(PCB, PCB.with_suffix(".kicad_pcb.v1bak"))
    pcbnew.KIID.SeedGenerator(915_002)
    b = pcbnew.LoadBoard(str(PCB))
    old = b.FindFootprintByReference("Q1")
    assert old.GetFPIDAsString() == "lna915:Infineon_TSFP-4-1"
    pos = P(old.GetPosition())
    assert near(pos, (110.8, 108.0))
    netof = {p.GetNumber(): p.GetNet() for p in old.Pads()}

    # ---- drain net rename: Net-(Q1-C) -> Net-(Q1-D)
    oldnet = b.FindNet("Net-(Q1-C)")
    newnet = pcbnew.NETINFO_ITEM(b, "Net-(Q1-D)")
    b.Add(newnet)
    for t in list(b.GetTracks()):
        if t.GetNetCode() == oldnet.GetNetCode():
            t.SetNet(newnet)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() == oldnet.GetNetCode():
                p.SetNet(newnet)
    netof["3"] = newnet

    # ---- Q1 footprint
    q = pcbnew.FootprintLoad(str(FPDIR / "Package_TO_SOT_SMD.pretty"), "SOT-343_SC-70-4")
    q.SetFPID(pcbnew.LIB_ID("Package_TO_SOT_SMD", "SOT-343_SC-70-4"))
    q.SetReference("Q1")
    q.SetValue("SAV-551+")
    q.GetField(pcbnew.FIELD_T_DATASHEET).SetText("https://www.minicircuits.com/pdfs/SAV-551+.pdf")
    q.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText("GaAs E-pHEMT, 0.045-6 GHz, SOT-343 (1=D 2=S 3=G 4=S)")
    q.SetPath(old.GetPath())
    q.SetPosition(V(*pos))
    q.SetOrientationDegrees(270)
    # v1 pad -> v2 pad by position: B1->G3, C3->D1, E4(top-left)->S2, E2(bottom-right)->S4
    v2net = {"3": netof["1"], "1": netof["3"], "2": netof["4"], "4": netof["2"]}
    for p in q.Pads():
        p.SetNet(v2net[p.GetNumber()])
    # keep the reference where v1 had it (on silk, left of the part)
    q.Reference().SetPosition(old.Reference().GetPosition())
    q.Reference().SetLayer(old.Reference().GetLayer())
    q.Reference().SetTextSize(old.Reference().GetTextSize())
    q.Reference().SetTextThickness(old.Reference().GetTextThickness())
    q.Reference().SetTextAngle(old.Reference().GetTextAngle())
    q.Reference().SetVisible(old.Reference().IsVisible())
    b.Delete(old)
    b.Add(q)
    pads = {p.GetNumber(): P(p.GetPosition()) for p in q.Pads()}
    print("Q1 pads", pads)
    assert near(pads["3"], (110.15, 108.825)) and near(pads["1"], (111.45, 107.175))

    # ---- move L3 down / L4 up with their GND tracks and vias
    def shift_part(ref, dy, gnd_track_ends, vias):
        f = b.FindFootprintByReference(ref)
        x, y = P(f.GetPosition())
        f.SetPosition(V(x, y + dy))
        for t in list(b.GetTracks()):
            if t.GetClass() == "PCB_VIA" and any(near(P(t.GetPosition()), v) for v in vias):
                xv, yv = P(t.GetPosition())
                t.SetPosition(V(xv, yv + dy))
            elif t.GetClass() == "PCB_TRACK" and t.GetNetname() == "GND":
                s, e = P(t.GetStart()), P(t.GetEnd())
                if any(near(s, g) for g in gnd_track_ends) or any(near(e, g) for g in gnd_track_ends):
                    t.SetStart(V(s[0], s[1] + dy))
                    t.SetEnd(V(e[0], e[1] + dy))
        return {p.GetNumber(): P(p.GetPosition()) for p in f.Pads()}

    l3 = shift_part("L3", +DY, [(111.3, 110.415)], [(110.99, 111.015), (111.61, 111.015)])
    l4 = shift_part("L4", -DY, [(110.3, 105.585)], [(109.99, 104.985), (110.61, 104.985)])

    # source-to-inductor tracks: delete v1 ones, draw new
    for t in list(b.GetTracks()):
        if t.GetClass() == "PCB_TRACK" and t.GetNetname() in ("Net-(L3-Pad1)", "Net-(L4-Pad1)"):
            b.Delete(t)

    def track(net, a, e, w):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(V(*a)); t.SetEnd(V(*e)); t.SetWidth(mm(w)); t.SetLayer(pcbnew.F_Cu)
        t.SetNet(b.FindNet(net)); b.Add(t)
        return t

    # straight down/up from inside the source pad to the inductor pad, x of the inductor
    track("Net-(L3-Pad1)", (l3["1"][0], pads["4"][1]), l3["1"], 0.4)
    track("Net-(L4-Pad1)", (l4["1"][0], pads["2"][1]), l4["1"], 0.4)
    len_e = round(abs(l3["1"][1] - pads["4"][1]) - 0.525 - 0.3, 3)
    print("L3 pads", l3, "L4 pads", l4, "len_e", len_e)

    # ---- the two vias that now crowd Q1's pads
    moves = {(111.423, 106.295): (111.60, 105.85), (112.129, 108.339): (112.25, 108.42)}
    for t in list(b.GetTracks()):
        if t.GetClass() == "PCB_VIA":
            for a, e in moves.items():
                if near(P(t.GetPosition()), a, 0.01):
                    t.SetPosition(V(*e)); print("via", a, "->", e)

    # ---- R8
    r = pcbnew.FootprintLoad(str(FPDIR / "Resistor_SMD.pretty"), "R_0402_1005Metric")
    r.SetFPID(pcbnew.LIB_ID("Resistor_SMD", "R_0402_1005Metric"))
    r.SetReference("R8"); r.SetValue("4.7k")
    r.SetPath(pcbnew.KIID_PATH(f"/{SHEET_UUID}/{R8_UUID}"))
    r.SetPosition(V(108.25, 115.1)); r.SetOrientationDegrees(180)
    r3 = b.FindFootprintByReference("R3")
    for fld in ("Reference", "Value"):
        src = r3.Reference() if fld == "Reference" else r3.Value()
        dst = r.Reference() if fld == "Reference" else r.Value()
        dst.SetLayer(src.GetLayer()); dst.SetTextSize(src.GetTextSize())
        dst.SetTextThickness(src.GetTextThickness()); dst.SetVisible(src.IsVisible())
    r.Reference().SetPosition(V(108.25, 115.85))
    for p in r.Pads():
        p.SetNet(b.FindNet("Net-(Q2A-C1)") if p.GetNumber() == "1" else b.FindNet("GND"))
    b.Add(r)
    rp = {p.GetNumber(): P(p.GetPosition()) for p in r.Pads()}
    c7 = {p.GetNumber(): P(p.GetPosition()) for p in b.FindFootprintByReference("C7").Pads()}
    print("R8 pads", rp, "C7 pads", c7)
    track("Net-(Q2A-C1)", c7["1"], rp["1"], 0.2)
    via = pcbnew.PCB_VIA(b)
    via.SetPosition(V(107.25, 115.45)); via.SetDrill(mm(0.3)); via.SetWidth(mm(0.6))
    via.SetNet(b.FindNet("GND")); b.Add(via)
    track("GND", rp["2"], (107.25, 115.45), 0.3)

    b.Remove(oldnet) if False else None      # left for KiCad to drop on save (no items use it)
    assert b.Save(str(PCB))
    PRO.write_bytes(pro_bytes)
    print("saved; len_e", len_e)


if __name__ == "__main__":
    main()
