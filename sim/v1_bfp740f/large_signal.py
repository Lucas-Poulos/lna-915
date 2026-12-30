#!/usr/bin/env python3
"""Large-signal verification with the nonlinear model (SIMULATED, ngspice):
Infineon BFP740F Gummel-Poon v1.1 (validated against Infineon's measured
S-parameters, sim/spice_validate.py), NXP BC857B model for each half of the
BCM857BS bias pair, fitted Murata passives, layout line lengths.

    large_signal.py design.json [bias.json]  -> sim/large_signal_<name>.json

design.json: a refined parameter set (or design_values.json). Without a bias
file the active-bias resistors are designed for the set's Ic (design_bias).

* P1dB, servo-settled: the PNP servo keeps the average collector current at
  its quiescent value, as it does on the bench for a CW tone (its loop is
  ~us, far slower than RF). This is the conservative CW number.
* P1dB, frozen bias (servo node held at its quiescent voltage): what a
  pulse shorter than the servo time constant sees.
* OIP3 from two tones (915 MHz +/- 2.5 MHz) at -30 dBm per tone, servo frozen
  (the servo cannot follow a 5 MHz beat), extrapolated with the 3:1 rule;
  the slope is checked at -36 dBm.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))

from spice_lna import dc, design_bias, tone, two_tone  # noqa: E402


def load(path):
    d = json.loads(Path(path).read_text())
    if "params" in d:
        p, b = dict(d["params"]), {k: d["bias"][k] for k in ("Rsense", "R1", "R2")}
    else:
        p, b = dict(d.get("snapped", d)), None
        from lna import layout_lengths
        if (ROOT / "analysis/pcb_lengths.json").exists():
            p.update(layout_lengths())
    p["bias"] = tuple(p["bias"])
    return p, b


def p1db(p, b, op, servo, pins=(-40, -20, -16, -14, -12, -10, -8, -6, -4), **corner):
    rows, g0 = [], None
    for pin in pins:
        r = tone(p, pin, servo=servo, op=op, bias=b, **corner)
        g = r["P1f_dBm"] - pin
        g0 = g if g0 is None else g0
        rows.append(dict(pin=pin, pout=r["P1f_dBm"], gain=g, dg=g - g0, p2=r["P2f_dBm"], p3=r["P3f_dBm"],
                         irs_mA=r["Irs_mA"]))
        print(f"  {'servo' if servo else 'frozen'} Pin {pin:5.1f}  Pout {r['P1f_dBm']:6.2f}  dG {g - g0:6.2f}  "
              f"I(Rsense) {r['Irs_mA']:.2f} mA", flush=True)
        if g - g0 < -1.6:
            break
    # interpolate the -1 dB point (input-referred, then output)
    dg = np.array([r["dg"] for r in rows]); pin = np.array([r["pin"] for r in rows], float)
    k = np.where(dg <= -1.0)[0]
    if len(k) == 0:
        return rows, None, None
    i = k[0]
    x = np.interp(-1.0, [dg[i], dg[i - 1]], [pin[i], pin[i - 1]])
    return rows, float(x), float(x + rows[0]["gain"] - 1.0)


def main(path, bias_path=None):
    p, b = load(path)
    if bias_path:
        b = {k: json.loads(Path(bias_path).read_text())[k] for k in ("Rsense", "R1", "R2")}
    if b is None:
        b, op = design_bias(p, p["bias"][1])
        p["Rsense"] = b["Rsense"]
    else:
        p["Rsense"] = b["Rsense"]
        op = dc(p, bias=b)
    print("bias", b, {k: round(op[k], 3) for k in ("Ic_mA", "VCE", "Tj", "I_total_mA")}, flush=True)
    rs, ip1s, op1s = p1db(p, b, op, True)
    rf, ip1f, op1f = p1db(p, b, op, False)
    tt = {}
    for pin in (-36.0, -30.0):
        r = two_tone(p, pin, df=5e6, servo=True, op=op, bias=b)
        im3 = max(r["P_im3_lo"], r["P_im3_hi"])
        pf = 0.5 * (r["P_f1"] + r["P_f2"])
        tt[pin] = dict(P_fund=pf, P_im3=im3, OIP3=pf + (pf - im3) / 2)
        print(f"  two-tone {pin} dBm/tone: Pfund {pf:.2f}  IM3 {im3:.2f}  OIP3 {tt[pin]['OIP3']:.2f} dBm", flush=True)
    slope = (tt[-30.0]["P_im3"] - tt[-36.0]["P_im3"]) / 6.0
    # worst bias corner for compression: lowest Ic and VCE (bias_analysis.py)
    corner = dict(vcc=3.135, temp=-40.0, hfe_scale=0.64)
    opc = dc(p, bias=b, **corner)
    print("worst corner", corner, {k: round(opc[k], 3) for k in ("Ic_mA", "VCE")}, flush=True)
    rc, ip1c, op1c = p1db(p, b, opc, True, pins=(-40, -16, -14, -12, -10, -8), **corner)
    pth = Path(path).resolve()
    out = dict(design=str(pth.relative_to(ROOT)) if pth.is_relative_to(ROOT) else pth.name, bias=b, op={k: float(op[k]) for k in ("Ic_mA", "VCE", "Tj", "I_total_mA", "P_mW")},
               p1db_servo=dict(IP1dB=ip1s, OP1dB=op1s, rows=rs), p1db_frozen=dict(IP1dB=ip1f, OP1dB=op1f, rows=rf),
               two_tone={str(k): v for k, v in tt.items()}, im3_slope=slope, OIP3=tt[-30.0]["OIP3"],
               p1db_worst_corner=dict(corner=corner, Ic_mA=float(opc["Ic_mA"]), VCE=float(opc["VCE"]),
                                      IP1dB=ip1c, OP1dB=op1c, rows=rc))
    name = Path(path).stem
    (ROOT / "sim" / f"large_signal_{name}.json").write_text(json.dumps(out, indent=1))
    print(f"OP1dB servo {op1s} dBm | frozen {op1f} dBm | worst corner {op1c} dBm | "
          f"OIP3 {tt[-30.0]['OIP3']:.2f} dBm (IM3 slope {slope:.2f})")


if __name__ == "__main__":
    main(*sys.argv[1:3])
