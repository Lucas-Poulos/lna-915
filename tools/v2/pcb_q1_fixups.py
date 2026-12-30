#!/usr/bin/env python3
"""v2, one-off, after tools/v2/pcb_q1_swap.py: DRC clean-up of the Q1 swap.

    $KPY tools/v2/pcb_q1_fixups.py

1. Project footprint lna915:MiniCircuits_MMM1362_SOT-343 = KiCad's
   SOT-343_SC-70-4 (pads, courtyard, fab unchanged) without its silkscreen
   body lines and pin-1 triangle: at this spacing they sit on C5's silk and in
   the RF mask openings. Pin 1 (drain) stays marked on F.Fab. Q1 is re-placed
   with it (same position, orientation, nets, schematic link).
2. Footprint fields MPN / Manufacturer / Note / Sim_Model on Q1 and R8, as in
   the schematic (parity).
3. The hand-drawn F.Mask opening over the source-to-L4 track follows the
   track to its new position (same margins as v1: track +-0.35 mm, 0.3 mm
   past the inductor pad centre, 0.24 mm past the Q1 pad centre).
4. Body-to-body clearances between Q1 and its RF neighbours are printed. KiCad's
   courtyards (each with its own margin) overlap there; the .kicad_dru rule
   "Q1 RF neighbours" allows exactly those five pairs.
"""
from __future__ import annotations

import re
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[2]
PCB = ROOT / "design/lna-915.kicad_pcb"
PRO = ROOT / "design/lna-915.kicad_pro"
LIBDIR = ROOT / "design/lib/lna915.pretty"
NAME = "MiniCircuits_MMM1362_SOT-343"
SRC = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/Package_TO_SOT_SMD.pretty/SOT-343_SC-70-4.kicad_mod")
mm = pcbnew.FromMM
um = pcbnew.ToMM

FIELDS = {
    "Q1": {"MPN": "SAV-551+", "Manufacturer": "Mini-Circuits",
           "Note": "Active part (DigiKey 2026-12-28); replaces EOL BFP740F. ESD HBM class 1A (250 V)",
           "Sim_Model": "Mini-Circuits/Modelithics s2p + noise, VDS 3 V / ID 15 mA (0.1-18 GHz)"},
    "R8": {"MPN": "RK73H1ETTP4701F", "Manufacturer": "KOA",
           "Note": "servo load: Q2A collector current -> V_GS (FET gate draws no DC)", "Sim_Model": "DC only"},
}
# body outlines (nominal, mm): SOT-343 2.0 x 1.25 (Mini-Circuits MMM1362 = SC-70-4), 0402 1.0 x 0.5
BODY = {"Q1": (2.0, 1.25), "0402": (1.0, 0.5)}


def V(x, y):
    return pcbnew.VECTOR2I(int(round(mm(x))), int(round(mm(y))))


def make_footprint():
    t = SRC.read_text()
    t = t.replace('(footprint "SOT-343_SC-70-4"', f'(footprint "{NAME}"')
    t = re.sub(r'\(descr "[^"]*"\)', '(descr "Mini-Circuits case MMM1362 = SOT-343 (SC-70-4), SAV-541+/551+/581+. '
               'Pads and courtyard from KiCad SOT-343_SC-70-4; silkscreen body removed for the tight RF layout '
               '(pin 1 = drain marked on F.Fab)")', t)
    # drop every graphic on F.SilkS (the Reference property stays)
    out, i = [], 0
    for m in re.finditer(r'\n\t\(fp_(?:line|poly|arc|circle)\n.*?\n\t\)', t, re.S):
        if '(layer "F.SilkS")' in m.group(0):
            out.append(t[i:m.start()]); i = m.end()
    out.append(t[i:])
    t = "".join(out)
    assert "F.SilkS\")\n\t)" not in t.split("(attr smd)")[1]
    (LIBDIR / f"{NAME}.kicad_mod").write_text(t)


def main():
    make_footprint()
    pro = PRO.read_bytes()
    pcbnew.KIID.SeedGenerator(915_003)
    b = pcbnew.LoadBoard(str(PCB))

    old = b.FindFootprintByReference("Q1")
    assert old.GetFPIDAsString() == "Package_TO_SOT_SMD:SOT-343_SC-70-4"
    q = pcbnew.FootprintLoad(str(LIBDIR), NAME)
    q.SetFPID(pcbnew.LIB_ID("lna915", NAME))
    q.SetReference("Q1"); q.SetValue(old.GetValue())
    for fid in (pcbnew.FIELD_T_DATASHEET, pcbnew.FIELD_T_DESCRIPTION):
        q.GetField(fid).SetText(old.GetField(fid).GetText())
    q.SetPath(old.GetPath())
    q.SetPosition(old.GetPosition()); q.SetOrientation(old.GetOrientation())
    nets = {p.GetNumber(): p.GetNet() for p in old.Pads()}
    for p in q.Pads():
        p.SetNet(nets[p.GetNumber()])
    r, ro = q.Reference(), old.Reference()
    r.SetPosition(ro.GetPosition()); r.SetLayer(ro.GetLayer()); r.SetTextSize(ro.GetTextSize())
    r.SetTextThickness(ro.GetTextThickness()); r.SetTextAngle(ro.GetTextAngle()); r.SetVisible(ro.IsVisible())
    q.Value().SetLayer(pcbnew.F_Fab)
    b.Delete(old); b.Add(q)

    for ref, flds in FIELDS.items():
        f = b.FindFootprintByReference(ref)
        for k, v in flds.items():
            f.SetField(k, v)
            fld = f.GetField(k)
            fld.SetVisible(False); fld.SetLayer(pcbnew.F_Fab)

    # mask opening over the L4 track
    l4 = b.FindFootprintByReference("L4")
    l4p1 = next(p for p in l4.Pads() if p.GetNumber() == "1").GetPosition()
    qs = next(p for p in q.Pads() if p.GetNumber() == "2").GetPosition()
    x = um(l4p1.x)
    for d in b.GetDrawings():
        if d.GetLayer() != pcbnew.F_Mask:
            continue
        bb = d.GetBoundingBox()
        if abs(um(bb.GetLeft()) - 109.945) < 0.01 and abs(um(bb.GetTop()) - 106.243) < 0.01:
            d.SetStart(V(x - 0.355, um(l4p1.y) - 0.312))
            d.SetEnd(V(x + 0.341, um(qs.y) + 0.237))
            print("mask rect ->", round(x - 0.355, 3), round(um(l4p1.y) - 0.312, 3), round(x + 0.341, 3), round(um(qs.y) + 0.237, 3))
            break
    else:
        raise SystemExit("L4 mask rectangle not found")

    # body-to-body clearance, Q1 vs neighbours (axis-aligned rectangles)
    def body(f):
        w, h = BODY["Q1"] if f.GetReference() == "Q1" else BODY["0402"]
        ang = round(f.GetOrientationDegrees()) % 180
        if f.GetReference() == "Q1":
            # SOT-343 long side runs between the two pad rows; KiCad frame: along y
            w, h = (h, w) if ang == 0 else (w, h)
        else:
            w, h = (w, h) if ang == 0 else (h, w)
        x, y = um(f.GetPosition().x), um(f.GetPosition().y)
        return x - w / 2, x + w / 2, y - h / 2, y + h / 2

    bq = body(q)
    print("Q1 body", [round(v, 3) for v in bq])
    for ref in ("C5", "L1", "L3", "L4", "R7"):
        bn = body(b.FindFootprintByReference(ref))
        dx = max(bn[0] - bq[1], bq[0] - bn[1], 0)
        dy = max(bn[2] - bq[3], bq[2] - bn[3], 0)
        print(f"  {ref}: body gap {max(dx, dy) if min(dx, dy) == 0 else (dx * dx + dy * dy) ** .5:.3f} mm")

    assert b.Save(str(PCB))
    PRO.write_bytes(pro)
    print("saved")


if __name__ == "__main__":
    main()
