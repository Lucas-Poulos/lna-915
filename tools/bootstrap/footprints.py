"""Project footprints for lna-915 (KiCad 10 format).

Infineon_TSFP-4-1
    BFP740F package. Land pattern from the BFP740F datasheet v3.0
    (2018-09-26) Figure 23 "Foot print": four 0.4 x 0.4 mm pads, 1.0 mm
    pitch across, 1.3 mm pitch along (0.5 + 0.5, 0.65 + 0.65). Pin order per
    Table "Pin configuration" 1=B 2=E 3=C 4=E, pin 1 bottom-left, numbered
    counter-clockwise seen from the top (Figure 22 / tape Figure 25 index).
    Body 1.2 x 0.8 mm (Figure 22).

SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount_1.57mm
    Samtec print SMA-J-P-X-ST-EM1 Rev G, "Recommended PCB layout, board
    thickness 1.57 mm": centre pad 1.27 x 4.20 mm, ground pads 1.35 mm wide,
    4.30 mm apart (7.00 mm outside), ground pads 0.50 mm longer than the
    centre pad, all pads start 0.10 mm in from the board edge. Ground pads on
    F.Cu and B.Cu. The KiCad 10 library footprint of the same part has 3.2 /
    3.7 mm pad lengths, 1 mm shorter than this drawing, so it is not used.
    Origin: board edge on the connector axis; the board is at +x.
"""
from __future__ import annotations

from pathlib import Path


def _prop(name, val, x, y, layer, hide=False):
    h = "\t\t(hide yes)\n" if hide else ""
    return (f'\t(property "{name}" "{val}"\n\t\t(at {x} {y} 0)\n\t\t(layer "{layer}")\n{h}'
            "\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 0.6 0.6)\n\t\t\t\t(thickness 0.1)\n\t\t\t)\n\t\t)\n\t)\n")


def _line(x1, y1, x2, y2, layer, w=0.1):
    return (f"\t(fp_line\n\t\t(start {x1:.4f} {y1:.4f})\n\t\t(end {x2:.4f} {y2:.4f})\n"
            f"\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n\t\t(layer \"{layer}\")\n\t)\n")


def _rect(x1, y1, x2, y2, layer, w=0.05):
    return (_line(x1, y1, x2, y1, layer, w) + _line(x2, y1, x2, y2, layer, w)
            + _line(x2, y2, x1, y2, layer, w) + _line(x1, y2, x1, y1, layer, w))


def _pad(num, x, y, w, h, layers, shape="roundrect", rr=0.15):
    lay = " ".join(f'"{l}"' for l in layers)
    extra = f"\t\t(roundrect_rratio {rr})\n" if shape == "roundrect" else ""
    return (f'\t(pad "{num}" smd {shape}\n\t\t(at {x:.4f} {y:.4f})\n\t\t(size {w:.4f} {h:.4f})\n'
            f"\t\t(layers {lay})\n{extra}\t)\n")


def _head(name, descr, tags):
    return (f'(footprint "{name}"\n\t(version 20260206)\n\t(generator "lna915_bootstrap")\n'
            f'\t(layer "F.Cu")\n\t(descr "{descr}")\n\t(tags "{tags}")\n')


def tsfp4() -> str:
    name = "Infineon_TSFP-4-1"
    s = _head(name, "Infineon TSFP-4-1 (BFP740F datasheet v3.0 Fig. 22/23), 1=B 2=E 3=C 4=E",
              "TSFP-4 TSFP-4-1 Infineon RF transistor")
    s += _prop("Reference", "REF**", 0, -1.4, "F.SilkS")
    s += _prop("Value", name, 0, 1.4, "F.Fab")
    s += "\t(attr smd)\n\t(duplicate_pad_numbers_are_jumpers no)\n"
    # body (fab) 1.2 x 0.8, pin-1 mark
    s += _rect(-0.6, -0.4, 0.6, 0.4, "F.Fab", 0.1)
    s += _line(-0.6, 0.25, -0.45, 0.4, "F.Fab", 0.1)
    # silk: pin-1 dot left of pad 1
    s += _line(-0.95, 0.65, -0.95, 0.66, "F.SilkS", 0.2)
    # IPC-7351 least density (0.10 mm beyond pads), so the emitter and collector
    # passives can sit at the pins (RF parasitics) without courtyard overlap
    s += _rect(-0.80, -0.95, 0.80, 0.95, "F.CrtYd", 0.05)
    lay = ["F.Cu", "F.Paste", "F.Mask"]
    for num, x, y in (("1", -0.5, 0.65), ("2", 0.5, 0.65), ("3", 0.5, -0.65), ("4", -0.5, -0.65)):
        s += _pad(num, x, y, 0.4, 0.4, lay, rr=0.1)
    s += "\t(embedded_fonts no)\n)\n"
    return s


def sma_samtec_157() -> str:
    name = "SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount_1.57mm"
    s = _head(name, "Samtec SMA-J-P-H-ST-EM1 edge mount, recommended layout for 1.57 mm board "
                    "(Samtec print SMA-J-P-X-ST-EM1 Rev G). Origin = board edge. Void L2/L3 under pad 1.",
              "SMA edge launch Samtec 50 ohm")
    s += _prop("Reference", "REF**", 2.4, -4.3, "F.SilkS")
    s += _prop("Value", name, 2.4, 4.3, "F.Fab")
    s += "\t(attr smd)\n\t(duplicate_pad_numbers_are_jumpers no)\n"
    # connector body outline (6.35 square flange, outside the board) on fab
    s += _rect(-6.35, -3.175, 0, 3.175, "F.Fab", 0.1)
    s += _line(0, -3.6, 0, 3.6, "Dwgs.User", 0.1)        # board edge reference
    s += _rect(-6.6, -3.75, 5.1, 3.75, "F.CrtYd", 0.05)
    # centre pad 1.27 x 4.20 starting 0.10 from edge
    s += _pad("1", 0.10 + 4.20 / 2, 0, 4.20, 1.27, ["F.Cu", "F.Mask"], rr=0.0)
    # ground pads 1.35 wide, 4.70 long, centred at y = +/-(2.15 + 0.675)
    yg = 4.30 / 2 + 1.35 / 2
    for y in (-yg, yg):
        for side in (["F.Cu", "F.Mask"], ["B.Cu", "B.Mask"]):
            s += _pad("2", 0.10 + 4.70 / 2, y, 4.70, 1.35, side, rr=0.0)
    s += "\t(embedded_fonts no)\n)\n"
    return s


def write_all(pretty: Path):
    pretty.mkdir(parents=True, exist_ok=True)
    (pretty / "Infineon_TSFP-4-1.kicad_mod").write_text(tsfp4())
    (pretty / "SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount_1.57mm.kicad_mod").write_text(sma_samtec_157())


if __name__ == "__main__":
    write_all(Path(__file__).resolve().parents[2] / "design/lib/lna915.pretty")
