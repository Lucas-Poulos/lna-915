#!/usr/bin/env python3
"""One-off edit of the HAND-EDITED design (design/ is the source of truth):
round the board corners and add four M2 mounting holes.

    $KPY tools/pcb/add_mounting_holes.py      # KiCad's bundled Python (pcbnew)

PCB
* Edge.Cuts rectangle -> 4 lines + 4 tangent arcs, R = 1.0 mm. A larger radius
  would cut J3's courtyard in the bottom-left corner.
* H1-H4: KiCad MountingHole_2.2mm_M2_ISO7380_Pad (2.2 mm plated hole, 3.5 mm
  pad = M2 button-head ISO 7380 head), pad on GND. Centres 2.05 mm from the
  edges (pad 0.3 mm from the edge), except:
    - top-right is at x 117.5: in the corner the pad would sit 0.05 mm from
      J2's top ground pad, under the SMA's ground leg;
    - bottom-left is beside J3 on the bottom edge, since J3 fills that corner.
* GND stitching vias under each pad are removed (the plated barrel stitches).
* GND stitching vias under the moved silk text removed (all >= 4.6 mm from
  any RF track, so no via-fence via is touched).
* Silk moved clear of the holes: "IN", the title (two lines, to fit between
  the two top holes), and the two B.Silkscreen notes.

Schematic (design/lna.kicad_sch): H1-H4 MountingHole_Pad symbols on GND, so
the board stays in parity with the schematic.
"""
from __future__ import annotations

import math
import re
import sys
import uuid
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[2]
PCB = ROOT / "design/lna-915.kicad_pcb"
PRO = ROOT / "design/lna-915.kicad_pro"
SCH = ROOT / "design/lna.kicad_sch"
FP_LIB = "MountingHole"
FP_NAME = "MountingHole_2.2mm_M2_ISO7380_Pad"
FP_DIR = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/MountingHole.pretty")
SYM_LIB = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/Mechanical.kicad_sym")
SHEET_UUID = "746675a3-246d-5004-a51a-279bf71ded25"      # the LNA sheet
R_CORNER = 1.0
PAD_R = 1.75
HOLES = {"H1": (102.05, 102.05), "H2": (117.5, 102.05), "H3": (108.6, 121.95), "H4": (121.95, 121.95)}

mm = pcbnew.FromMM
um = pcbnew.ToMM


def V(x, y):
    return pcbnew.VECTOR2I(int(round(mm(x))), int(round(mm(y))))


def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"lna-915/{key}"))


def main():
    pro_bytes = PRO.read_bytes()
    sym_uuids = {h: uid(f"mounting-hole-{h}") for h in HOLES}
    b = pcbnew.LoadBoard(str(PCB))
    log = []

    # ---- 1. rounded board outline
    rect = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
    assert len(rect) == 1 and rect[0].GetShape() == pcbnew.SHAPE_T_RECT, "expected one Edge.Cuts rectangle"
    r0 = rect[0]
    x0, y0 = um(r0.GetStart().x), um(r0.GetStart().y)
    x1, y1 = um(r0.GetEnd().x), um(r0.GetEnd().y)
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
    w = r0.GetWidth()
    b.Delete(r0)
    R = R_CORNER
    k = R * (1 - 1 / math.sqrt(2))
    segs = [((x0 + R, y0), (x1 - R, y0)), ((x1, y0 + R), (x1, y1 - R)),
            ((x1 - R, y1), (x0 + R, y1)), ((x0, y1 - R), (x0, y0 + R))]
    arcs = [((x1 - R, y0), (x1 - k, y0 + k), (x1, y0 + R)), ((x1, y1 - R), (x1 - k, y1 - k), (x1 - R, y1)),
            ((x0 + R, y1), (x0 + k, y1 - k), (x0, y1 - R)), ((x0, y0 + R), (x0 + k, y0 + k), (x0 + R, y0))]
    for a, e in segs:
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*a)); s.SetEnd(V(*e)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(w); b.Add(s)
    for a, m_, e in arcs:
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(V(*a), V(*m_), V(*e)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(w); b.Add(s)
    log.append(f"outline {x0}-{x1} x {y0}-{y1} mm, corners R {R} mm")

    # ---- 2. mounting holes
    gnd = b.FindNet("GND")
    for ref, (cx, cy) in HOLES.items():
        for v in list(b.GetTracks()):
            if v.GetClass() == "PCB_VIA" and math.dist((um(v.GetPosition().x), um(v.GetPosition().y)), (cx, cy)) < 2.0:
                assert v.GetNetname() == "GND", (ref, v.GetNetname())
                b.Delete(v)
                log.append(f"{ref}: removed GND via under the pad")
        f = pcbnew.FootprintLoad(str(FP_DIR), FP_NAME)
        f.SetFPID(pcbnew.LIB_ID(FP_LIB, FP_NAME))
        f.SetReference(ref); f.SetValue("M2")
        f.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText("M2 mounting hole, plated, GND (ISO 7380 button head)")
        f.Value().SetVisible(False)
        f.SetPosition(V(cx, cy))
        f.SetPath(pcbnew.KIID_PATH(f"/{SHEET_UUID}/{sym_uuids[ref]}"))
        f.SetSheetname("/LNA/"); f.SetSheetfile("lna.kicad_sch")
        r = f.Reference()
        r.SetLayer(pcbnew.F_Fab); r.SetTextSize(V(0.4, 0.4)); r.SetTextThickness(mm(0.06)); r.SetPosition(V(cx, cy))
        for p in f.Pads():
            p.SetNet(gnd)
        b.Add(f)
        log.append(f"{ref} at ({cx}, {cy})")

    # ---- 3. silk clear of the holes
    texts = {d.GetText(): d for d in b.GetDrawings() if d.GetClass() == "PCB_TEXT"}
    t = texts["IN"]; t.SetPosition(V(105.1, 104.0)); log.append("IN -> (105.1, 104.0)")
    t = texts["LNA-915  BFP740F"]          # 0.8 mm already (legible minimum): two lines instead
    t.SetText("LNA-915\nBFP740F")
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetPosition(V(109.78, 101.75))
    bb = t.GetBoundingBox()
    log.append(f"title on two lines, x {um(bb.GetLeft()):.2f}-{um(bb.GetRight()):.2f}")
    for txt, y in (("JLC04161H-7628", 117.3), ("J3: 1=+3V3 2=GND", 118.8)):
        t = texts[txt]; t.SetPosition(V(115.3, y)); log.append(f"B.Silk '{txt}' -> (115.3, {y})")
    # GND stitching vias under moved silk: the fab clips silk at every drill.
    # Only GND vias >= 2 mm from any RF track (so no fence via) are removed.
    rf = [(um(t.GetStart().x), um(t.GetStart().y), um(t.GetEnd().x), um(t.GetEnd().y))
          for t in b.GetTracks() if t.GetClass() != "PCB_VIA" and "RF_" in t.GetNetname()]
    for txt in ("IN", "LNA-915  BFP740F", "JLC04161H-7628", "J3: 1=+3V3 2=GND"):
        t = texts[txt]; bb = t.GetBoundingBox()
        tx0, ty0, tx1, ty1 = um(bb.GetLeft()) - 0.1, um(bb.GetTop()) - 0.1, um(bb.GetRight()) + 0.1, um(bb.GetBottom()) + 0.1
        for v in list(b.GetTracks()):
            if v.GetClass() != "PCB_VIA":
                continue
            x, y, r = um(v.GetPosition().x), um(v.GetPosition().y), um(v.GetDrillValue()) / 2
            if not (x + r > tx0 and x - r < tx1 and y + r > ty0 and y - r < ty1):
                continue
            assert v.GetNetname() == "GND", (txt, v.GetNetname(), x, y)
            assert min(seg_d((x, y), q) for q in rf) >= 2.0, (txt, x, y)
            b.Delete(v)
            log.append(f"removed GND stitching via at ({x:.2f}, {y:.2f}) under '{t.GetText()}'")

    b.Save(str(PCB))
    PRO.write_bytes(pro_bytes)          # pcbnew Save() rewrites the project file

    # ---- 4. schematic symbols
    schematic(sym_uuids, log)
    print("\n".join(log))


def seg_d(p, q):
    (px, py), (ax, ay, bx, by) = p, q
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def block_at(text, start):
    d = 0; i = start
    while True:
        c = text[i]
        if c == '"':
            i += 1
            while text[i] != '"':
                i += 2 if text[i] == "\\" else 1
        elif c == "(":
            d += 1
        elif c == ")":
            d -= 1
            if d == 0:
                return start, i + 1
        i += 1


def schematic(sym_uuids, log):
    s = SCH.read_text()
    if '"Mechanical:MountingHole_Pad"' in s:
        raise SystemExit("schematic already has mounting holes")
    lib = SYM_LIB.read_text()
    i = lib.index('\t(symbol "MountingHole_Pad"'); a, e = block_at(lib, i + 1)
    sym = lib[a:e].replace('(symbol "MountingHole_Pad"', '(symbol "Mechanical:MountingHole_Pad"', 1)
    sym = "\n".join("\t" + ln for ln in ("\t" + sym).split("\n"))[1:]
    j = s.index("(lib_symbols"); la, lb = block_at(s, j)
    s = s[:lb - 1].rstrip("\t") + sym + "\n\t" + s[lb - 1:]
    inst_path = re.search(r'\(instances\s*\(project "lna-915"\s*\(path "([^"]+)"', s).group(1)
    # template: an existing GND power symbol
    gi = s.index('(property "Reference" "#PWR0001"'); gj = s.rindex("\n\t(symbol\n", 0, gi) + 1
    ga, gb = block_at(s, gj); gnd_tmpl = s[ga:gb]
    gx, gy = re.search(r"\(lib_id \"power:GND\"\)\s*\(at ([\d.]+) ([\d.]+) 0\)", gnd_tmpl).groups()
    used = [int(n) for n in re.findall(r'"#PWR(\d+)"', s)]
    pwr = max(used) + 1
    out = []
    x = 200.66
    for n, ref in enumerate(HOLES):
        hx, hy = x + 12.7 * n, 139.7
        out.append(f"""	(symbol
		(lib_id "Mechanical:MountingHole_Pad")
		(at {hx:g} {hy:g} 0)
		(unit 1)
		(body_style 1)
		(exclude_from_sim no)
		(in_bom no)
		(on_board yes)
		(in_pos_files yes)
		(dnp no)
		(uuid "{sym_uuids[ref]}")
		(property "Reference" "{ref}"
			(at {hx + 2.54:g} {hy - 2.54:g} 0)
			(effects
				(font
					(size 1.27 1.27)
				)
				(justify left)
			)
		)
		(property "Value" "M2"
			(at {hx + 2.54:g} {hy:g} 0)
			(effects
				(font
					(size 1.27 1.27)
				)
				(justify left)
			)
		)
		(property "Footprint" "{FP_LIB}:{FP_NAME}"
			(at {hx:g} {hy:g} 0)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Datasheet" ""
			(at {hx:g} {hy:g} 0)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Description" "M2 mounting hole, plated, GND (ISO 7380 button head)"
			(at {hx:g} {hy:g} 0)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(pin "1"
			(uuid "{uid(f'mounting-hole-{ref}-pin')}")
		)
		(instances
			(project "lna-915"
				(path "{inst_path}"
					(reference "{ref}")
					(unit 1)
				)
			)
		)
	)""")
        # GND symbol at the hole symbol's pin (pin end at y + 2.54)
        g = gnd_tmpl
        g = re.sub(r'\(uuid "[^"]+"\)', f'(uuid "{uid(f"mounting-hole-{ref}-gnd")}")', g, count=1)
        g = re.sub(r'(\(pin "1"\s*\(uuid ")[^"]+', lambda m_: m_.group(1) + uid(f"mounting-hole-{ref}-gnd-pin"), g)
        g = g.replace('"#PWR0001"', f'"#PWR{pwr:04d}"')
        dx, dy = hx - float(gx), hy + 2.54 - float(gy)
        g = re.sub(r"\(at ([\d.]+) ([\d.]+)( \d+)?\)",
                   lambda m_: f"(at {float(m_.group(1)) + dx:g} {float(m_.group(2)) + dy:g}{m_.group(3) or ''})", g)
        out.append(g)
        log.append(f"schematic {ref} at ({hx:g}, {hy:g}) + #PWR{pwr:04d}")
        pwr += 1
    note = f"""	(text "Mounting holes: M2, 2.2 mm plated, 3.5 mm pad on GND (ISO 7380 button head)."
		(exclude_from_sim yes)
		(at {x - 2.54:g} 130.81 0)
		(effects
			(font
				(size 1.27 1.27)
			)
			(justify left bottom)
		)
		(uuid "{uid('mounting-hole-note')}")
	)"""
    last = s.rindex("\n\t(symbol\n") + 1; a, e = block_at(s, last)
    s = s[:e] + "\n" + "\n".join(out) + "\n" + note + s[e:]
    SCH.write_text(s)


if __name__ == "__main__":
    sys.exit(main())
