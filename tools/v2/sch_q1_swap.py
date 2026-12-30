#!/usr/bin/env python3
"""v2, one-off: schematic edits for the SAV-551+ swap (design/lna.kicad_sch is
hand-edited; this script edits the text in place, it does not regenerate).

* lib symbol lna915:BFP740F -> lna915:SAV-551+ (n-channel E-pHEMT, SOT-343).
  Pins keep the v1 positions so no wire moves:
    (-5.08, 0)    gate    pin 3  (was B, pin 1)
    (2.54, 5.08)  drain   pin 1  (was C, pin 3)
    (2.54, -5.08) source  pin 4  (was E, pin 2) -> L3
    (5.08, -5.08) source  pin 2  (was E, pin 4) -> L4
* Q1 fields: value, footprint, MPN, maker, datasheet, note, sim model.
* new R8 4.7 k (Q2A collector to GND): a FET gate draws no DC current, so the
  servo transistor needs a load to turn its collector current into V_GS.
"""
import re, sys, uuid, pathlib

SCH = pathlib.Path(sys.argv[1])
LIB = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
s = SCH.read_text()
assert "lna915:BFP740F" in s, "already converted?"

def font(indent):
    t = "\t" * indent
    return f"{t}(effects\n{t}\t(font\n{t}\t\t(size 1.27 1.27)\n{t}\t)\n{t})"

def poly(pts, ind, width=0, fill="none"):
    t = "\t" * ind
    xy = " ".join(f"(xy {x} {y})" for x, y in pts)
    return (f"{t}(polyline\n{t}\t(pts\n{t}\t\t{xy}\n{t}\t)\n{t}\t(stroke\n{t}\t\t(width {width})\n"
            f"{t}\t\t(type default)\n{t}\t)\n{t}\t(fill\n{t}\t\t(type {fill})\n{t}\t)\n{t})")

def pin(kind, x, y, ang, name, num, ind):
    t = "\t" * ind
    return (f"{t}(pin {kind} line\n{t}\t(at {x} {y} {ang})\n{t}\t(length 2.54)\n"
            f"{t}\t(name \"{name}\"\n{font(ind + 2)}\n{t}\t)\n{t}\t(number \"{num}\"\n{font(ind + 2)}\n{t}\t)\n{t})")

def prop(name, val, at, ind, hide=False, justify=None):
    t = "\t" * ind
    h = f"{t}\t(hide yes)\n" if hide else ""
    j = f"\n{t}\t\t(justify {justify})" if justify else ""
    return (f"{t}(property \"{name}\" \"{val}\"\n{t}\t(at {at})\n{t}\t(show_name no)\n{t}\t(do_not_autoplace no)\n{h}"
            f"{t}\t(effects\n{t}\t\t(font\n{t}\t\t\t(size 1.27 1.27)\n{t}\t\t){j}\n{t}\t)\n{t})")

DS = "https://www.minicircuits.com/pdfs/SAV-551+.pdf"
DESC = "GaAs E-pHEMT, 0.045-6 GHz, SOT-343 (1=D 2=S 3=G 4=S)"
FP = "lna915:MiniCircuits_MMM1362_SOT-343"   # made by tools/v2/pcb_q1_fixups.py

def symbol(name, ind):
    t = "\t" * ind
    g = [
        poly([(-2.54, 0), (0, 0)], ind + 2),                       # gate lead
        poly([(0, 1.905), (0, -1.905)], ind + 2, 0.254),            # gate plate
        poly([(0.762, 2.286), (0.762, 1.016)], ind + 2, 0.508),     # channel: 3 segments
        poly([(0.762, 0.635), (0.762, -0.635)], ind + 2, 0.508),    #  = enhancement mode
        poly([(0.762, -1.016), (0.762, -2.286)], ind + 2, 0.508),
        poly([(0.762, 1.651), (2.54, 1.651), (2.54, 2.54)], ind + 2),     # drain
        poly([(0.762, -1.651), (2.54, -1.651), (2.54, -2.54)], ind + 2),  # source
        poly([(0.762, 0), (2.54, 0), (2.54, -1.651)], ind + 2),           # body to source
        poly([(1.016, 0), (1.778, 0.381), (1.778, -0.381), (1.016, 0)], ind + 2, 0, "outline"),  # n-channel arrow
        poly([(2.54, -2.54), (5.08, -2.54)], ind + 2),              # second source lead
        f"{t}\t\t(circle\n{t}\t\t\t(center 1.27 0)\n{t}\t\t\t(radius 2.8194)\n{t}\t\t\t(stroke\n{t}\t\t\t\t(width 0.254)\n"
        f"{t}\t\t\t\t(type default)\n{t}\t\t\t)\n{t}\t\t\t(fill\n{t}\t\t\t\t(type none)\n{t}\t\t\t)\n{t}\t\t)",
    ]
    pins = [pin("input", -5.08, 0, 0, "G", "3", ind + 2), pin("passive", 2.54, 5.08, 270, "D", "1", ind + 2),
            pin("passive", 2.54, -5.08, 90, "S", "4", ind + 2), pin("passive", 5.08, -5.08, 90, "S", "2", ind + 2)]
    base = name.split(":")[-1]
    return "\n".join([
        f"{t}(symbol \"{name}\"", f"{t}\t(pin_names\n{t}\t\t(offset 0)\n{t}\t\t(hide yes)\n{t}\t)",
        f"{t}\t(exclude_from_sim no)", f"{t}\t(in_bom yes)", f"{t}\t(on_board yes)", f"{t}\t(in_pos_files yes)",
        f"{t}\t(duplicate_pin_numbers_are_jumpers no)",
        prop("Reference", "Q", "6.35 1.27 0", ind + 1, justify="left"),
        prop("Value", "SAV-551+", "6.35 -1.27 0", ind + 1, justify="left"),
        prop("Footprint", FP, "6.35 3.81 0", ind + 1, hide=True),
        prop("Datasheet", DS, "0 0 0", ind + 1, hide=True),
        prop("Description", DESC, "0 0 0", ind + 1, hide=True),
        f"{t}\t(symbol \"{base}_0_1\"", *g, f"{t}\t)",
        f"{t}\t(symbol \"{base}_1_1\"", *pins, f"{t}\t)",
        f"{t}\t(embedded_fonts no)", f"{t})"])

# 1. lib symbol inside the schematic
i0 = s.index('\t\t(symbol "lna915:BFP740F"\n')
i1 = s.index('\t\t(symbol "power:+3V3"', i0)
s = s[:i0] + symbol("lna915:SAV-551+", 2) + "\n" + s[i1:]

# 2. Q1 instance
q0 = s.index('\t\t(lib_id "lna915:BFP740F")')
q1 = s.index('\n\t)\n', q0)
q = s[q0:q1]
q = q.replace('(lib_id "lna915:BFP740F")', '(lib_id "lna915:SAV-551+")')
rep = {"Value": "SAV-551+", "Footprint": FP, "Datasheet": DS, "Description": DESC, "MPN": "SAV-551+",
       "Manufacturer": "Mini-Circuits", "Note": "Active part (DigiKey 2026-12-28); replaces EOL BFP740F. ESD HBM class 1A (250 V)",
       "Sim_Model": "Mini-Circuits/Modelithics s2p + noise, VDS 3 V / ID 15 mA (0.1-18 GHz)"}
for k, v in rep.items():
    q, n = re.subn(rf'\(property "{k}" "[^"]*"', f'(property "{k}" "{v}"', q)
    assert n == 1, k
s = s[:q0] + q + s[q1:]

# 3. title
s = s.replace('(title "915 MHz BFP740F LNA: RF path, active bias, supply")',
              '(title "915 MHz SAV-551+ LNA (v2): RF path, active bias, supply")')

# 4. R8 (copy of R3's block) + GND symbol (copy of C7's #PWR0004) + wire + junction
blocks = re.findall(r'\n\t\(symbol\n\t\t\(lib_id "[^"]+"\)\n.*?\n\t\)(?=\n)', s, re.S)
r3 = next(b for b in blocks if '(property "Reference" "R3"' in b)
gnd = next(b for b in blocks if '(property "Reference" "#PWR0004"' in b)

def newuuids(b):
    return re.sub(r'\(uuid "[^"]+"\)', lambda m: f'(uuid "{uuid.uuid4()}")', b)

def move(b, x0, y0, x1, y1):
    def f(m):
        x, y = float(m.group(1)), float(m.group(2))
        return f"(at {round(x - x0 + x1, 3):g} {round(y - y0 + y1, 3):g}"
    return re.sub(r"\(at ([\d.\-]+) ([\d.\-]+)", f, b)

r8 = newuuids(move(r3, 63.5, 88.9, 43.18, 80.01))
r8_uuid = re.search(r'\n\t\t\(uuid "([^"]+)"\)', r8).group(1)
for k, v in {"Reference": "R8", "Value": "4.7k", "MPN": "RK73H1ETTP4701F",
             "Note": "servo load: Q2A collector current -> V_GS (FET gate draws no DC)",
             "Sim_Model": "DC only"}.items():
    r8 = re.sub(rf'\(property "{k}" "[^"]*"', f'(property "{k}" "{v}"', r8)
r8 = r8.replace('(reference "R3")', '(reference "R8")')
# reference/value text to the left of the body (the right side is C7's)
r8 = r8.replace("(at 45.72 78.74 0)", "(at 40.64 78.74 0)").replace("(at 45.72 81.28 0)", "(at 40.64 81.28 0)")
r8 = r8.replace("(justify left)", "(justify right)")
g = newuuids(move(gnd, 53.34, 85.09, 43.18, 83.82))
g = g.replace('"#PWR0004"', '"#PWR0023"')
wire = (f'\n\t(wire\n\t\t(pts\n\t\t\t(xy 53.34 76.2) (xy 43.18 76.2)\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n'
        f'\t\t\t(type default)\n\t\t)\n\t\t(uuid "{uuid.uuid4()}")\n\t)')
junc = (f'\n\t(junction\n\t\t(at 53.34 76.2)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "{uuid.uuid4()}")\n\t)')
k = s.rindex("\n\t(sheet_instances") if "\n\t(sheet_instances" in s else s.rindex("\n\t(embedded_fonts")
s = s[:k] + junc + wire + r8 + g + s[k:]
SCH.write_text(s)
print("R8 uuid", r8_uuid)

# 5. project symbol library: add SAV-551+ next to BFP740F
if LIB:
    L = LIB.read_text()
    if '(symbol "SAV-551+"' not in L:
        k = L.rindex("\n)")
        L = L[:k] + "\n" + symbol("SAV-551+", 1) + L[k:]
        LIB.write_text(L)
