#!/usr/bin/env python3
"""ONE-SHOT bootstrap for the lna-915 KiCad project (schematic side).

Writes ../../design/ from design_values.json (component values, MPNs and
footprints chosen by the simulation flow). After the first run design/ is the
source of truth and is meant to be edited in KiCad; re-running OVERWRITES the
schematics and refuses to if design/*.lck shows KiCad has the project open.

Sheets
  Root   title, design summary notes, one hierarchical block
  LNA    complete circuit: RF path, emitter degeneration, feedback, snubber,
         PNP active bias, supply input and decoupling
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import kicad_sch as ks  # noqa: E402
from kicad_sch import (Note, Sheet, SymbolCache, _effects, esc, fmt, uid,  # noqa: E402
                       write_lib_tables, write_project, write_sheet,
                       emit_title_block, emit_note, SCH_HEADER)
from draw import Draw, G  # noqa: E402
from kicad_symlib import upsert  # noqa: E402
import footprints  # noqa: E402

PROJECT = "lna-915"
ROOTDIR = HERE.parent.parent
DESIGN = ROOTDIR / "design"
LIB = "lna915"
ROOT_UUID = uid("root/lna-915")
REV = "A"
COMPANY = "lna-915"
VALUES = json.loads((ROOTDIR / "design_values.json").read_text())


def bfp740f_symbol() -> str:
    """NPN with two emitter pins (TSFP-4-1: 1=B 2=E 3=C 4=E), drawn from
    KiCad's Q_NPN_BCEC with the extra lead moved to the emitter side."""
    def pin(name, num, x, y, ang, kind="passive"):
        return (f"\t\t\t(pin {kind} line\n\t\t\t\t(at {x} {y} {ang})\n\t\t\t\t(length 2.54)\n"
                f'\t\t\t\t(name "{name}"\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n'
                f'\t\t\t\t(number "{num}"\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)\n')

    def poly(pts, width=0, fill="none"):
        xy = " ".join(f"(xy {x} {y})" for x, y in pts)
        return (f"\t\t\t(polyline\n\t\t\t\t(pts\n\t\t\t\t\t{xy}\n\t\t\t\t)\n\t\t\t\t(stroke\n\t\t\t\t\t(width {width})\n"
                f"\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type {fill})\n\t\t\t\t)\n\t\t\t)\n")

    def prop(name, val, x, y, hide=False, just="left"):
        h = "\t\t\t(hide yes)\n" if hide else ""
        j = f"\t\t\t\t(justify {just})\n" if just else ""
        return (f'\t\t(property "{name}" "{val}"\n\t\t\t(at {x} {y} 0)\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n{h}'
                f"\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n{j}\t\t\t)\n\t\t)\n")

    s = '\t(symbol "BFP740F"\n\t\t(pin_names\n\t\t\t(offset 0)\n\t\t\t(hide yes)\n\t\t)\n'
    s += "\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(in_pos_files yes)\n"
    s += "\t\t(duplicate_pin_numbers_are_jumpers no)\n"
    s += prop("Reference", "Q", 6.35, 1.27)
    s += prop("Value", "BFP740F", 6.35, -1.27)
    s += prop("Footprint", f"{LIB}:Infineon_TSFP-4-1", 6.35, 3.81, True, None)
    s += prop("Datasheet", "https://www.infineon.com/assets/row/public/documents/30/49/infineon-bfp740f-datasheet-en.pdf", 0, 0, True, None)
    s += prop("Description", "SiGe:C NPN RF transistor, fT 45 GHz, TSFP-4-1 (1=B 2=E 3=C 4=E)", 0, 0, True, None)
    s += '\t\t(symbol "BFP740F_0_1"\n'
    s += poly([(-2.54, 0), (0.635, 0)])
    s += poly([(0.635, 1.905), (0.635, -1.905)], 0.508)
    s += ("\t\t\t(circle\n\t\t\t\t(center 1.27 0)\n\t\t\t\t(radius 2.8194)\n\t\t\t\t(stroke\n\t\t\t\t\t(width 0.254)\n"
          "\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type none)\n\t\t\t\t)\n\t\t\t)\n")
    s += poly([(2.54, -2.54), (5.08, -2.54)])
    s += "\t\t)\n"
    s += '\t\t(symbol "BFP740F_1_1"\n'
    s += poly([(0.635, 0.635), (2.54, 2.54)])
    s += poly([(0.635, -0.635), (2.54, -2.54)])
    s += poly([(1.27, -1.778), (1.778, -1.27), (2.286, -2.286), (1.27, -1.778)], 0, "outline")
    s += pin("B", "1", -5.08, 0, 0, "input")
    s += pin("C", "3", 2.54, 5.08, 270)
    s += pin("E", "2", 2.54, -5.08, 90)
    s += pin("E", "4", 5.08, -5.08, 90)
    s += "\t\t)\n\t\t(embedded_fonts no)\n\t)\n"
    return s


def V(ref):
    return VALUES["refs"][ref]


def props(ref):
    v = V(ref)
    out = {"Footprint": v["fp"]}
    for k in ("mpn", "mfr", "lcsc", "note", "sim"):
        if v.get(k):
            out[{"mpn": "MPN", "mfr": "Manufacturer", "lcsc": "LCSC", "note": "Note",
                 "sim": "Sim_Model"}[k]] = v[k]
    return out


def place(d, ref, lib, x, y, rot=0):
    return d.add(ref, lib, V(ref)["value"], x, y, rot, dnp=V(ref).get("dnp", False), **props(ref))


def build(cache) -> Sheet:
    s = Sheet("lna.kicad_sch", "LNA", "2", paper="A3",
              title="915 MHz BFP740F LNA: RF path, active bias, supply")
    d = Draw(s, cache)
    y_rf = G * 50                      # RF signal row
    # ---------------------------------------------------------------- input
    xj1 = G * 14
    d.add("J1", "Connector:Conn_Coaxial", V("J1")["value"], xj1, y_rf, 0, **props("J1"))
    j1c, j1g = d.P("J1", "1"), d.P("J1", "2")
    d.gnd(j1g)
    a = (j1c[0] + G * 3, y_rf)
    d.wire(j1c, a)
    d.label("RF_IN", (j1c[0] + G * 1, y_rf))
    x11 = a[0] + G * 2
    d.wire(a, (x11, y_rf))
    d.shunt("C11", "Device:C", V("C11")["value"], (x11, y_rf), dnp=V("C11").get("dnp", False), **props("C11"))
    n = d.series("C1", "Device:C", V("C1")["value"], (x11, y_rf), length=G * 2, **props("C1"))
    x_nb0 = n[0] + G * 2
    d.wire(n, (x_nb0, y_rf))
    d.label("RF_NB0", (x_nb0, y_rf))
    # L1 rises from the base node to the bias-return node NBB
    y_nbb = y_rf - G * 10
    d.add("L1", "Device:L", V("L1")["value"], x_nb0, y_rf - G * 5, 0, **props("L1"))
    lt, lb = d.ends("L1")
    d.wire((x_nb0, y_rf), lb)
    d.wire(lt, (x_nb0, y_nbb))
    d.label("NBB", (x_nb0, y_nbb))
    # C3 RF bypass at NBB, R3 base feed up to the servo node NBS
    x_c3 = x_nb0 - G * 4
    d.wire((x_nb0, y_nbb), (x_c3, y_nbb))
    d.shunt("C3", "Device:C", V("C3")["value"], (x_c3, y_nbb), **props("C3"))
    y_nbs = y_nbb - G * 10
    d.add("R3", "Device:R", V("R3")["value"], x_nb0, y_nbb - G * 5, 0, **props("R3"))
    rt, rb = d.ends("R3")
    d.wire((x_nb0, y_nbb), rb)
    d.wire(rt, (x_nb0, y_nbs))
    d.label("NBS", (x_nb0, y_nbs))
    x_c7 = x_nb0 - G * 4
    d.wire((x_nb0, y_nbs), (x_c7, y_nbs))
    d.shunt("C7", "Device:C", V("C7")["value"], (x_c7, y_nbs), **props("C7"))

    # ----------------------------------------------------------- transistor
    xq = x_nb0 + G * 10
    d.add("Q1", f"{LIB}:BFP740F", V("Q1")["value"], xq, y_rf, 0, **props("Q1"))
    b = d.P("Q1", "1")
    d.wire((x_nb0, y_rf), b)
    e1, e2, c = d.P("Q1", "2"), d.P("Q1", "4"), d.P("Q1", "3")
    for ref, e, dx in (("L3", e1, -G * 2), ("L4", e2, G * 2)):
        x = e[0] + dx
        d.add(ref, "Device:L", V(ref)["value"], x, e[1] + G * 4, 0, **props(ref))
        t, bt = d.ends(ref)
        d.wire(e, (e[0], e[1] + G), (x, e[1] + G), t)
        d.gnd(bt)
    # collector up, then right along the output row
    y_out = y_rf - G * 4
    d.wire(c, (c[0], y_out))
    x_nc0 = c[0] + G * 8
    if "R7" in VALUES["refs"]:
        # series collector resistor (HF stability above 10 GHz, see Design_Report)
        n = d.series("R7", "Device:R", V("R7")["value"], (c[0], y_out), length=G * 2, **props("R7"))
        d.wire(n, (x_nc0, y_out))
    else:
        d.wire((c[0], y_out), (x_nc0, y_out))
    d.label("RF_NC0", (x_nc0, y_out))
    # L2 rises from NC0 to the collector-feed node NCC
    y_ncc = y_nbb
    d.add("L2", "Device:L", V("L2")["value"], x_nc0, y_out - G * 3, 0, **props("L2"))
    lt, lb = d.ends("L2")
    d.wire((x_nc0, y_out), lb)
    d.wire(lt, (x_nc0, y_ncc))
    d.label("NCC", (x_nc0, y_ncc))
    x_c4 = x_nc0 + G * 4
    d.wire((x_nc0, y_ncc), (x_c4, y_ncc))
    d.shunt("C4", "Device:C", V("C4")["value"], (x_c4, y_ncc), **props("C4"))
    # R4 sense resistor up to +3V3
    y_v = y_nbs - G * 6
    d.add("R4", "Device:R", V("R4")["value"], x_nc0, y_ncc - G * 5, 0, **props("R4"))
    rt, rb = d.ends("R4")
    d.wire((x_nc0, y_ncc), rb)
    d.wire(rt, (x_nc0, y_v))
    d.rail("+3V3", (x_nc0, y_v))

    # snubber R2 + C6 from NC0 down to GND
    x_sn = x_nc0 + G * 4
    d.wire((x_nc0, y_out), (x_sn, y_out))
    bot = d.vpart("R2", "Device:R", V("R2")["value"], (x_sn, y_out), **props("R2"))
    d.shunt("C6", "Device:C", V("C6")["value"], bot, **props("C6"))

    # output series C2, tuning C12, J2
    n = d.series("C2", "Device:C", V("C2")["value"], (x_sn, y_out), length=G * 2, **props("C2"))
    x12 = n[0] + G * 2
    d.wire(n, (x12, y_out))
    d.shunt("C12", "Device:C", V("C12")["value"], (x12, y_out), dnp=V("C12").get("dnp", False), **props("C12"))
    xj2 = x12 + G * 8
    d.add("J2", "Connector:Conn_Coaxial", V("J2")["value"], xj2, y_out, 180, **props("J2"))
    j2c, j2g = d.P("J2", "1"), d.P("J2", "2")
    d.wire((x12, y_out), j2c)
    d.label("RF_OUT", (j2c[0] - G * 2, y_out))
    d.gnd(j2g)

    # feedback R1 + C5: NC0 -> down below Q1 -> back to NB0
    y_fb = y_rf + G * 14
    x_fb = x_nc0 - G * 2
    d.wire((x_nc0, y_out), (x_nc0, y_out + G * 2), (x_fb, y_out + G * 2))
    d.add("R1", "Device:R", V("R1")["value"], x_fb, y_rf + G * 6, 0, **props("R1"))
    rt, rb = d.ends("R1")
    d.wire((x_fb, y_out + G * 2), rt)
    d.wire(rb, (x_fb, y_fb))
    d.add("C5", "Device:C", V("C5")["value"], (x_fb + x_nb0) / 2, y_fb, 90, **props("C5"))
    cl, cr = d.ends("C5")
    d.wire((x_fb, y_fb), cr)
    d.wire(cl, (x_nb0 - G * 2, y_fb), (x_nb0 - G * 2, y_rf))
    d.note("Feedback R1+C5: Rf at the collector node, C5 at the base node,\n"
           "~7 mm route around L3 on the PCB (modelled).", x_fb - G * 20, y_fb + G * 3, 1.27)

    # ------------------------------------------------------------- bias
    # Q2 = BCM857BS matched PNP pair, drawn as its own block (nets by label).
    # Unit 1 (B1/C1/E1 = pins 2/6/1): servo. Emitter senses NCC (collector
    # side of R4), collector drives the base feed NBS.
    # Unit 2 (B2/C2/E2 = pins 5/3/4): diode-connected reference, R5 from
    # +3V3 to its emitter, R6 from NREF to GND sets I_ref.
    xb, yb = G * 100, G * 30
    d.add("Q2", "Transistor_BJT:BC857BS", V("Q2")["value"], xb, yb, 0, unit=1, **props("Q2"))
    d.add("Q2", "Transistor_BJT:BC857BS", V("Q2")["value"], xb + G * 16, yb, 0, mirror="y", unit=2, **props("Q2"))
    w = d.w
    for pin, name in (("1", "NCC"), ("6", "NBS"), ("2", "NREF")):
        ex, ey, rot = w.stub("Q2", pin, G * 2, 1)
        d.label(name, (ex, ey), rot)
    for pin in ("5", "3"):
        ex, ey, rot = w.stub("Q2", pin, G * 2, 2)
        d.label("NREF", (ex, ey), rot)
    ex, ey, rot = w.stub("Q2", "4", G * 1, 2)
    # R5 from the reference emitter to +3V3, continuing in the stub direction
    sgn = 1 if rot == 270 else -1          # 270 = stub points down
    d.add("R5", "Device:R", V("R5")["value"], ex, ey + sgn * G * 3, 0, **props("R5"))
    rt, rb = d.ends("R5")
    near, far = (rt, rb) if sgn > 0 else (rb, rt)
    d.wire((ex, ey), near)
    d.wire(far, (far[0], far[1] + sgn * G))
    d.rail("+3V3", (far[0], far[1] + sgn * G), rot=180 if sgn > 0 else 0)
    # R6 NREF -> GND, to the right of the pair
    x6 = xb + G * 26
    d.label("NREF", (x6, yb), 0)
    bot = d.vpart("R6", "Device:R", V("R6")["value"], (x6, yb), **props("R6"))
    d.gnd(bot)
    d.note("Active bias (BCM857BS matched PNP pair):\n"
           "  I_ref = (3.3 V - V_EB) / (R5 + R6);  matched V_EB => V(R4) = I_ref * R5\n"
           "  Ic(Q1) = I_ref * R5 / R4 - Ib(Q1).   Measure: Ic = (V(TP1) - V(TP2)) / R4.",
           xb - G * 6, yb - G * 12, 1.27)

    # ----------------------------------------------------------- supply in
    xs, ys = G * 14, G * 16
    d.add("J3", "Connector_Generic:Conn_01x02", V("J3")["value"], xs, ys, 0, mirror="y", **props("J3"))
    p1, p2 = d.P("J3", "1"), d.P("J3", "2")
    g = (p2[0] + G * 4, p2[1] + G * 3)
    d.wire(p2, (g[0], p2[1]), g)
    d.gnd(g)
    d.flag((g[0], p2[1]))
    a = (p1[0] + G * 6, p1[1])
    d.wire(p1, a)
    d.label("VIN_3V3", (p1[0] + G * 1, p1[1]))
    n = d.series("FB1", "Device:FerriteBead_Small", V("FB1")["value"], a, length=G * 2, **props("FB1"))
    x = n[0]
    for ref in ("C10", "C9", "C8"):
        x += G * 5
        d.wire((x - G * 5, p1[1]), (x, p1[1]))
        d.shunt(ref, "Device:C", V(ref)["value"], (x, p1[1]), **props(ref))
    xr = x + G * 5
    d.wire((x, p1[1]), (xr, p1[1]))
    d.rail("+3V3", (xr, p1[1]), rot=0)
    d.flag((xr, p1[1] + 0))
    # test points
    d.add("TP1", "Connector:TestPoint", V("TP1")["value"], xr + G * 5, p1[1], 0, **props("TP1"))
    d.wire((xr, p1[1]), d.P("TP1", "1"))
    d.add("TP2", "Connector:TestPoint", V("TP2")["value"], x_c4 + G * 4, y_ncc, 0, **props("TP2"))
    d.wire((x_c4, y_ncc), d.P("TP2", "1"))
    d.add("TP3", "Connector:TestPoint", V("TP3")["value"], xr + G * 10, p1[1] + G * 2, 0, **props("TP3"))
    d.gnd(d.P("TP3", "1"))
    d.note("Supply: +3.3 V in on J3 -> FB1 -> C10/C9/C8 -> +3V3.  TP1 = +3V3, TP2 = NCC, TP3 = GND.",
           xs - G * 4, ys - G * 6, 1.27)
    return d.finish()


def write_root(path: Path, lna: Sheet):
    out = [SCH_HEADER, f'\t(uuid "{ROOT_UUID}")\n', '\t(paper "A4")\n',
           emit_title_block("915 MHz discrete SiGe:C LNA (BFP740F)", REV, COMPANY,
                            ["Top sheet", "Bootstrapped by tools/bootstrap/gen_project.py; edit design/ in KiCad"])]
    out.append("\t(lib_symbols)\n")
    notes = [Note("915 MHz single-stage LNA, Infineon BFP740F SiGe:C HBT", G * 10, G * 10, 3.0, True),
             Note(VALUES.get("summary", ""), G * 10, G * 16, 1.5)]
    for i, n in enumerate(notes):
        out.append(emit_note(n, f"note/root/{i}"))
    x, y, w, h = G * 10, G * 44, G * 30, G * 12
    out.append("\t(sheet\n"
               f"\t\t(at {fmt(x)} {fmt(y)})\n\t\t(size {fmt(w)} {fmt(h)})\n"
               "\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n"
               "\t\t(dnp no)\n\t\t(fields_autoplaced yes)\n"
               "\t\t(stroke\n\t\t\t(width 0.1524)\n\t\t\t(type solid)\n\t\t)\n"
               "\t\t(fill\n\t\t\t(color 0 0 0 0.0000)\n\t\t)\n"
               f'\t\t(uuid "{lna.uuid}")\n'
               f'\t\t(property "Sheetname" "{esc(lna.name)}"\n'
               f"\t\t\t(at {fmt(x)} {fmt(y - 0.7)} 0)\n"
               + _effects("\t\t\t", justify="left bottom") + "\t\t)\n"
               f'\t\t(property "Sheetfile" "{esc(lna.filename)}"\n'
               f"\t\t\t(at {fmt(x)} {fmt(y + h + 0.6)} 0)\n"
               + _effects("\t\t\t", justify="left top") + "\t\t)\n"
               "\t\t(instances\n"
               f'\t\t\t(project "{PROJECT}"\n'
               f'\t\t\t\t(path "/{ROOT_UUID}"\n'
               f'\t\t\t\t\t(page "{lna.page}")\n'
               "\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n")
    out.append('\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n)\n')
    path.write_text("".join(out))


def main(force: bool = False) -> int:
    if list(DESIGN.glob("*.lck")) and not force:
        print("design/ is open in KiCad (lock file found) - close it first")
        return 1
    if (DESIGN / f"{PROJECT}.kicad_sch").exists() and not force:
        print("design/ already exists and is hand-editable now. Re-run with --force to overwrite.")
        return 1
    DESIGN.mkdir(exist_ok=True)
    footprints.write_all(DESIGN / "lib" / f"{LIB}.pretty")
    lib = DESIGN / "lib" / f"{LIB}.kicad_sym"
    if not lib.exists():
        lib.write_text("(kicad_symbol_lib\n\t(version 20251024)\n\t(generator \"lna915_bootstrap\")\n"
                       "\t(generator_version \"10.0\")\n)\n")
    upsert(lib, bfp740f_symbol(), "BFP740F")
    cache = SymbolCache({LIB: lib})
    lna = build(cache)
    if cache.missing:
        print("missing symbols:\n  " + "\n  ".join(cache.missing))
        return 1
    counters = {"#PWR": 0, "#FLG": 0}
    write_sheet(DESIGN / lna.filename, lna, cache, PROJECT, ROOT_UUID, REV, COMPANY, counters)
    write_root(DESIGN / f"{PROJECT}.kicad_sch", lna)
    ks.NET_CLASSES = [
        ("Default", 0.2, 0.15, 0.2, 0.2),
        ("Power", 0.4, 0.2, 0.3, 0.2),
        # 50 ohm GCPW on JLC04161H-7628, L1 over L2: w 0.30 mm, gap 0.20 mm (sim/design_gcpw.py)
        ("RF50", 0.30, 0.20, 0.3, 0.2),
    ]
    ks.NETCLASS_PATTERNS = [
        ("RF50", "*RF_*"),
        ("Power", "+3V3"), ("Power", "*VIN_3V3"),
    ]
    write_project(DESIGN / f"{PROJECT}.kicad_pro", PROJECT, [lna], ROOT_UUID)
    write_lib_tables(DESIGN, [(LIB, f"${{KIPRJMOD}}/lib/{LIB}.kicad_sym", "project symbols")],
                     [(LIB, f"${{KIPRJMOD}}/lib/{LIB}.pretty", "project footprints")])
    print(f"wrote {DESIGN}")
    return 0


if __name__ == "__main__":
    sys.exit(main(force="--force" in sys.argv))
