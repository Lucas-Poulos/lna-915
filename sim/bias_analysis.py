#!/usr/bin/env python3
"""DC bias robustness of the active-bias network (SPICE, ngspice).

    bias_analysis.py design_values.json   -> sim/bias_result.json + table on stdout

Sweeps (all SIMULATED with the Infineon BFP740F Gummel-Poon model and the
NXP BC857B model standing in for each half of the BCM857BS):
  * ambient temperature  -40 / 25 / 85 C   (Q1 self-heating iterated)
  * Q1 hFE spread         x0.64 / x1 / x1.6 (BF scaled, ISE inversely;
                          datasheet hFE 160-400, typ 250)
  * supply                3.135 / 3.3 / 3.465 V (+-5 %)
The PNP pair's VBE mismatch is not modelled (same model for both halves);
its effect is computed analytically in Bias_Calculations.md.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))

from spice_lna import dc  # noqa: E402


def main(path):
    dv = json.loads(Path(path).read_text())
    p = dict(dv["params"])
    p["bias"] = tuple(p["bias"])
    b = {k: dv["bias"][k] for k in ("Rsense", "R1", "R2")}
    p["Rsense"] = b["Rsense"]
    rows = []
    for temp, hs, vcc in itertools.product((-40.0, 25.0, 85.0), (0.64, 1.0, 1.6),
                                           (3.135, 3.3, 3.465)):
        op = dc(p, bias=b, hfe_scale=hs, temp=temp, vcc=vcc)
        rows.append(dict(temp=temp, hfe_scale=hs, vcc=vcc,
                         **{k: round(float(op[k]), 4) for k in
                            ("Ic_mA", "Ib_uA", "hFE", "VCE", "P_mW", "Tj", "I_total_mA", "I1_uA")}))
        r = rows[-1]
        print(f"T {temp:5.0f}  hFEx {hs:4.2f}  Vcc {vcc:5.3f}:  Ic {r['Ic_mA']:6.2f} mA  "
              f"VCE {r['VCE']:5.3f} V  hFE {r['hFE']:5.0f}  Tj {r['Tj']:5.1f} C  Itot {r['I_total_mA']:6.2f} mA")
    nom = next(r for r in rows if r["temp"] == 25 and r["hfe_scale"] == 1 and r["vcc"] == 3.3)
    ic = [r["Ic_mA"] for r in rows]
    vce = [r["VCE"] for r in rows]
    summ = dict(nominal=nom, ic_min=min(ic), ic_max=max(ic),
                ic_dev_pct=[100 * (min(ic) / nom["Ic_mA"] - 1), 100 * (max(ic) / nom["Ic_mA"] - 1)],
                vce_min=min(vce), vce_max=max(vce))
    for name, key, vals in (("temp", "temp", (-40.0, 85.0)), ("hfe", "hfe_scale", (0.64, 1.6)),
                            ("vcc", "vcc", (3.135, 3.465))):
        sel = {v: next(r for r in rows if r[key] == v and all(
            r[k2] == nom[k2] for k2 in ("temp", "hfe_scale", "vcc") if k2 != key)) for v in vals}
        summ[f"sens_{name}"] = {str(v): round(100 * (s["Ic_mA"] / nom["Ic_mA"] - 1), 3) for v, s in sel.items()}
    out = dict(design=str(Path(path).name), bias=b, rows=rows, summary=summ)
    (ROOT / "sim" / "bias_result.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "design_values.json")
