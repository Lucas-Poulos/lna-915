#!/usr/bin/env python3
"""v2: write design_values.json (value, MPN, maker, note, sim model) into the
hand-edited schematic symbols and PCB footprints, as a text edit (no
regeneration, no pcbnew Save). Prints every change.

    python tools/v2/apply_values.py            # dry run
    python tools/v2/apply_values.py --write
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCH = ROOT / "design/lna.kicad_sch"
PCB = ROOT / "design/lna-915.kicad_pcb"
FIELDS = {"value": "Value", "mpn": "MPN", "mfr": "Manufacturer", "note": "Note", "sim": "Sim_Model"}
SKIP = {"J1", "J2", "J3", "TP2", "C11", "C12", "H1", "H2", "H3", "H4", "FB1", "C8", "C9", "C10", "Q2", "C7"}


def blocks(text, head):
    """(start, end) spans of top-level blocks starting with `head` (one tab indent)."""
    out = []
    for m in re.finditer(rf"\n\t\({head}\b", text):
        i = m.start() + 1
        depth = 0
        j = i
        while True:
            c = text[j]
            if c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    out.append((i, j + 1))
                    break
            elif c == '"':
                j += 1
                while text[j] != '"':
                    j += 2 if text[j] == "\\" else 1
            j += 1
    return out


def set_prop(block, name, val, template_name="Value"):
    pat = rf'(\(property "{re.escape(name)}" )"((?:[^"\\]|\\.)*)"'
    m = re.search(pat, block)
    if m:
        if m.group(2) == val:
            return block, None
        return block[:m.start()] + f'{m.group(1)}"{val}"' + block[m.end():], (m.group(2), val)
    return block, ("<missing>", val)


def apply(path, head, refs, write):
    text = path.read_text()
    spans = blocks(text, head)
    changes = []
    for a, b in reversed(spans):
        blk = text[a:b]
        m = re.search(r'\(property "Reference" "([^"]+)"', blk)
        if not m or m.group(1) not in refs or m.group(1) in SKIP:
            continue
        ref = m.group(1)
        r = refs[ref]
        for key, prop in FIELDS.items():
            if key not in r:
                continue
            blk, ch = set_prop(blk, prop, str(r[key]))
            if ch and ch[0] != "<missing>":
                changes.append(f"{path.name} {ref}.{prop}: {ch[0]!r} -> {ch[1]!r}")
            elif ch:
                changes.append(f"{path.name} {ref}.{prop}: MISSING (not added), want {ch[1]!r}")
        text = text[:a] + blk + text[b:]
    for c in reversed(changes):
        print(c)
    if write:
        path.write_text(text)
    return changes


def main():
    write = "--write" in sys.argv
    refs = json.loads((ROOT / "design_values.json").read_text())["refs"]
    apply(SCH, "symbol", refs, write)
    apply(PCB, "footprint", refs, write)
    print("written" if write else "dry run (use --write)")


if __name__ == "__main__":
    main()
