#!/usr/bin/env python3
"""BOM.csv from design_values.json (the same source the schematic generator uses)."""
import csv, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
dv = json.loads((ROOT / "design_values.json").read_text())
groups = {}
for ref, r in dv["refs"].items():
    key = (r.get("mpn") or f"DNP:{r.get('fp')}" if r.get("dnp") else r.get("mpn") or f"-{ref}", r.get("value"))
    if ref.startswith("TP"):
        key = ("TP", r.get("fp"))
    if r.get("hole"):
        continue                      # plated mounting holes: no part to buy or place
    groups.setdefault(key, []).append((ref, r))


def nat(ref):
    m = re.match(r"([A-Z]+)(\d+)", ref)
    return (m.group(1), int(m.group(2)))


rows = []
for (mpn, _), items in groups.items():
    refs = sorted((i[0] for i in items), key=nat)
    r = items[0][1]
    if refs[0].startswith("TP"):
        rows.append(dict(Refs=" ".join(refs), Qty=len(refs), Value="test pad", Manufacturer="", MPN="", LCSC="",
                         Footprint=r["fp"], Tolerance="", DNP="", Notes="bare copper pad, not populated / not in BOM"))
        continue
    tol = r.get("tol", "")
    tol = {"W": "±0.05 pF", "C": "±0.2 nH" if refs[0].startswith("L") else "±0.25 pF", "B": "±0.1 nH",
           "G": "±2 %", "F": "±1 %", "J": "±5 %", "D": "±0.5 pF"}.get(tol, "±1 %" if refs[0].startswith("R") else tol)
    rows.append(dict(Refs=" ".join(refs), Qty=len(refs), Value=r.get("value") if not r.get("dnp") else "DNP",
                     Manufacturer=r.get("mfr") or "", MPN=r.get("mpn") or "", LCSC=r.get("lcsc", ""),
                     Footprint=r["fp"], Tolerance=tol if not r.get("dnp") else "", DNP="yes" if r.get("dnp") else "",
                     Notes=" / ".join(dict.fromkeys(f"{i[0]}: {i[1]['note']}" if len(items) > 1 and len({j[1].get('note') for j in items}) > 1 else i[1].get("note", "") for i in items if i[1].get("note")))))
rows.sort(key=lambda x: nat(x["Refs"].split()[0]))
with open(ROOT / "BOM.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(f"wrote BOM.csv ({len(rows)} lines, {sum(r['Qty'] for r in rows if not r['DNP'] and r['Value'] != 'test pad')} placed parts)")
