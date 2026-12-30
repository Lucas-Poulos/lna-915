#!/usr/bin/env python3
"""Small-signal cross-check: ngspice (Gummel-Poon BFP740F, lumped GCPW ladders,
active bias at its true operating point) against the Python hybrid model
(Infineon measured S-parameters), both from design_values.json.
    .venv/bin/python sim/spice_vs_python.py   -> sim/spice_vs_python_final.json
SIMULATED. The Python numbers are the better estimate in band (measured device
data); SPICE is the independent bound (Design_Report.md §1, §7)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))

from evaluate import F_BAND, evaluate  # noqa: E402
from large_signal import load  # noqa: E402
from rfmetrics import mu, mu_prime  # noqa: E402
from spice_lna import ac_s, dc  # noqa: E402


def main():
    p, b = load(ROOT / "design_values.json")
    p["Rsense"] = b["Rsense"]
    op = dc(p, bias=b)
    # ngspice sweeps linearly (ac lin): one fine run over the band, one wide run for mu
    fb_, Sb = ac_s(p, np.linspace(F_BAND[0], F_BAND[-1], 27), bias=b, op=op)
    fw, Sw = ac_s(p, np.linspace(30e6, 19.9e9, 1328), bias=b, op=op)
    db = lambda x: 20 * np.log10(np.abs(x))
    m = np.minimum(mu(Sw), mu_prime(Sw))
    spice = dict(s21=[float(db(Sb[:, 1, 0]).min()), float(db(Sb[:, 1, 0]).max())],
                 s11=float(db(Sb[:, 0, 0]).max()), s22=float(db(Sb[:, 1, 1]).max()),
                 mu_min=float(m.min()), mu_min_f=float(fw[np.argmin(m)]))
    F20 = np.unique(np.concatenate([np.geomspace(30e6, 19.9e9, 400), F_BAND]))
    r = evaluate(p, f_wide=F20)
    py = dict(s21=[float(r["s21"].min()), float(r["s21"].max())], s11=float(r["s11"].max()),
              s22=float(r["s22"].max()), mu_min=float(r["mu_w"].min()))
    out = dict(spice=spice, py=py)
    (ROOT / "sim/spice_vs_python_final.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
