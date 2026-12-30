#!/usr/bin/env python3
"""Read-only design checks for lna-915. Run after every edit in KiCad.

    python3 tools/check.py

1. ERC: 0 errors, 0 warnings.
2. Netlist topology = the circuit that sim/lna.py simulates (ERC cannot see
   a wrong-but-legal connection).
3. Every schematic value / MPN matches design_values.json (the simulated set).
4. Net classes applied: RF_* nets are RF50, +3V3 is Power (KiCad netclass
   patterns are wildcards; a pattern that matches nothing fails silently).
5. DRC on a scratch copy with zones refilled and schematic parity: 0
   violations, 0 unconnected.
Exit status 0 = all pass.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESIGN = ROOT / "design"
SCH = DESIGN / "lna-915.kicad_sch"
PCB = DESIGN / "lna-915.kicad_pcb"
sys.path.insert(0, str(ROOT / "tools" / "pcb"))
from netlist import read as read_netlist  # noqa: E402

# (net-name suffix or None, [ref.pad, ...]) that must share one net
SAME_NET = [
    ("RF_IN", ["J1.1", "C1.1", "C11.1"]),
    # v2: Q1 = SAV-551+ (SOT-343: 1 = D, 2 = S, 3 = G, 4 = S)
    ("RF_NB0", ["C1.2", "L1.2", "Q1.3", "C5.1"]),            # gate node: L1 feed, Cf
    ("NBB", ["L1.1", "C3.1", "R3.2"]),                        # gate bias return, C3 bypass
    (None, ["R3.1", "C7.1", "Q2.6", "R8.1"]),                 # servo collector (C1), gate load R8
    (None, ["Q1.4", "L3.1"]), (None, ["Q1.2", "L4.1"]),       # source inductors
    (None, ["Q1.1", "R7.1"]),                                 # drain -> Rs
    ("RF_NC0", ["R7.2", "L2.2", "R1.1", "R2.1", "C2.1"]),
    ("NCC", ["L2.1", "C4.1", "R4.2", "Q2.1", "TP2.1"]),       # Rsense low side, servo E1
    (None, ["R1.2", "C5.2"]),                                 # feedback Rf - Cf
    (None, ["R2.2", "C6.1"]),                                 # snubber Rh - Ch
    ("RF_OUT", ["C2.2", "C12.1", "J2.1"]),
    ("NREF", ["Q2.2", "Q2.3", "Q2.5", "R6.1"]),               # B1, C2, B2
    (None, ["Q2.4", "R5.1"]),                                 # E2 -> R5
    ("+3V3", ["R4.1", "R5.2", "FB1.2", "C8.1", "C9.1", "C10.1"]),
    ("VIN_3V3", ["J3.1", "FB1.1"]),
]
GND = ["J1.2", "J2.2", "J3.2", "L3.2", "L4.2", "C3.2", "C4.2", "C6.2", "C7.2",
       "C8.2", "C9.2", "C10.2", "C11.2", "C12.2", "R6.2", "R8.2", "H1.1", "H2.1", "H3.1", "H4.1"]
# schematic ref -> design_values.json params key (sim/lna.py name)
SIM_KEY = {"C1": "C1", "C2": "C2", "C3": "C3", "C4": "C4", "C5": "Cf", "C6": "Ch",
           "L1": "L1", "L2": "L2", "L3": "Le", "L4": "Le", "R1": "Rf", "R2": "Rh",
           "R3": "Rbf", "R7": "Rs"}

fails = []


def check(ok, msg):
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        fails.append(msg)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def erc():
    with tempfile.TemporaryDirectory() as d:
        rpt = Path(d) / "erc.rpt"
        run(["kicad-cli", "sch", "erc", "--severity-all", "-o", str(rpt), str(SCH)])
        t = rpt.read_text()
    n = len(re.findall(r"^\[", t, re.M))
    check(n == 0, f"ERC: {n} violations")
    for m in re.findall(r"^\[.*$", t, re.M)[:10]:
        print("      " + m)


def netlist():
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "n.net"
        run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(out), str(SCH)])
        return read_netlist(out, DESIGN)


def topology(nl):
    where = {}
    for name, nodes in nl.nets.items():
        for r, p in nodes:
            where[f"{r}.{p}"] = name
    for suffix, pins in SAME_NET:
        nets = {where.get(p, "<unconnected>") for p in pins}
        ok = len(nets) == 1 and (suffix is None or next(iter(nets)).endswith(suffix))
        check(ok, f"net {suffix or '(unnamed)'}: {', '.join(pins)}" + ("" if ok else f" -> {sorted(nets)}"))
        if ok and suffix is None:
            extra = [f"{r}.{p}" for r, p in nl.nets[next(iter(nets))]]
            check(sorted(extra) == sorted(pins), f"  ... and nothing else ({extra})")
    gnd = {where.get(p) for p in GND}
    check(gnd == {"GND"}, f"GND pins on GND ({len(GND)} pins)" + ("" if gnd == {"GND"} else f" -> {gnd}"))


def values(nl):
    dv = json.loads((ROOT / "design_values.json").read_text())
    for ref, v in sorted(dv["refs"].items()):
        c = nl.comps.get(ref)
        if c is None:
            check(False, f"{ref} in design_values.json but not in the schematic")
            continue
        ok = c.value == v["value"] and (not v.get("mpn") or c.props.get("MPN") == v["mpn"]) \
            and c.footprint == v["fp"]
        if not ok:
            check(False, f"{ref}: schematic {c.value}/{c.props.get('MPN')}/{c.footprint} "
                         f"!= {v['value']}/{v.get('mpn')}/{v['fp']}")
    extra = sorted(set(nl.comps) - set(dv["refs"]) - {r for r in nl.comps if r.startswith("#")})
    check(not extra, f"every schematic part is in design_values.json {extra if extra else ''}")
    # simulated values: the schematic value must equal the params used in sim
    p = dv["params"]
    for ref, key in SIM_KEY.items():
        if ref not in dv["refs"]:
            continue
        num = float(re.match(r"[\d.]+", dv["refs"][ref]["value"]).group())
        mult = 1000 if dv["refs"][ref]["value"].endswith("k") else 1
        check(abs(num * mult - float(p[key])) < 1e-6, f"{ref} value = simulated {key} ({p[key]})")
    check(len([r for r in nl.comps if not r.startswith("#")]) == len(dv["refs"]),
          f"part count {len(dv['refs'])}")


def netclasses():
    pro = json.loads((DESIGN / "lna-915.kicad_pro").read_text())
    pats = pro["net_settings"].get("netclass_patterns", [])
    import fnmatch
    nl_names = [n for n in netlist().nets]

    def cls(net):
        bare = net.rsplit("/", 1)[-1]
        for pp in pats:
            if fnmatch.fnmatchcase(net, pp["pattern"]) or fnmatch.fnmatchcase(bare, pp["pattern"]):
                return pp["netclass"]
        return "Default"
    for n in nl_names:
        bare = n.rsplit("/", 1)[-1]
        if bare.startswith("RF_"):
            check(cls(n) == "RF50", f"{n} is RF50")
    check(cls("+3V3") == "Power", "+3V3 is Power")
    for pp in pats:
        hit = any(fnmatch.fnmatchcase(n, pp["pattern"]) or fnmatch.fnmatchcase(n.rsplit("/", 1)[-1], pp["pattern"])
                  for n in nl_names)
        check(hit, f"pattern {pp['pattern']!r} matches at least one net")


def drc():
    if not PCB.exists():
        check(False, "no PCB")
        return
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for f in DESIGN.iterdir():
            if f.suffix in (".kicad_pcb", ".kicad_pro", ".kicad_sch", ".kicad_dru") or f.name.endswith("-lib-table"):
                shutil.copy(f, d / f.name)
        shutil.copytree(DESIGN / "lib", d / "lib")
        rpt = d / "drc.rpt"
        run(["kicad-cli", "pcb", "drc", "--refill-zones", "--schematic-parity", "--severity-all",
             "-o", str(rpt), str(d / PCB.name)])
        t = rpt.read_text()
    n = len(re.findall(r"^\[", t, re.M))
    m = re.search(r"\*\* Found (\d+) unconnected", t)
    unc = int(m.group(1)) if m else -1
    check(n == 0 and unc == 0, f"DRC (zones refilled, schematic parity): {n} violations, {unc} unconnected")
    for line in re.findall(r"^\[.*$", t, re.M)[:12]:
        print("      " + line)


def main():
    erc()
    nl = netlist()
    topology(nl)
    values(nl)
    netclasses()
    drc()
    print(f"\n{'ALL PASS' if not fails else f'{len(fails)} FAILED'}")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
