#!/usr/bin/env python3
"""Nonlinear-model check against the datasheet (SIMULATED vs MANUFACTURER):
bare BFP740F Gummel-Poon model in the datasheet's linearity conditions,
Table 7: VCE = 3 V, IC = 15 mA, f = 900 MHz, ZS = ZL = 50 ohm
-> OP1dB 8 dBm typ, OIP3 23 dBm typ [DS].

The datasheet does not say how the test fixture biases the base, and that
matters under compression (Ic self-biases upward with a stiff VBE, not with a
stiff IB). Both bounds are simulated. Ideal bias tees (100 nH / 100 pF).
Writes sim/spice_datasheet_check.json."""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from spice_validate import model_text, find_vbe, RTH_JS  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
VCE, IC, F = 3.0, 15e-3, 900e6
TEMP = 25 + VCE * IC * 1e3 * RTH_JS / 1e3


def deck(src, base, tstop, tstart, tstep=2e-12):
    return f"""* BFP740F datasheet linearity fixture
{model_text()}
.temp {TEMP}
{src}
RSRC src in 50
CIN in b 100p
{base}
VC vc 0 DC {VCE}
LC vc c 100n
COUT c out 100p
RL out 0 50
X1 c b 0 0 BFP740F
.options method=gear maxord=2 reltol=1e-4 abstol=1e-12 vntol=1e-7
.control
tran {tstep:.3e} {tstop:.4e} {tstart:.4e} {tstep:.3e}
linearize v(out) i(VC)
wrdata tr.txt v(out) i(VC)
.endc
.end
"""


def run(d):
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td) / "deck.cir"
        p.write_text(d)
        r = subprocess.run(["ngspice", "-b", str(p)], capture_output=True, text=True, cwd=td)
        f = pathlib.Path(td) / "tr.txt"
        if not f.exists():
            raise RuntimeError((r.stdout + r.stderr)[-2000:])
        return np.loadtxt(f)


def amp(t, v, f):
    T = 1 / f
    n = int((t[-1] - t[0]) / T)
    m = t >= t[-1] - n * T
    return 2 * np.trapezoid(v[m] * np.exp(-2j * np.pi * f * t[m]), t[m]) / (t[m][-1] - t[m][0])


def base_net(mode, vbe, ib):
    if mode == "stiff VBE":
        return f"VB vb 0 DC {vbe:.6f}\nLB vb b 100n"
    return f"IB 0 b DC {ib:.6e}"


def dbm(a):
    return 10 * np.log10(abs(a) ** 2 / (2 * 50) / 1e-3 + 1e-30)


def p1db(mode, vbe, ib):
    rows = []
    for pin in np.arange(-30, 6, 1.0):
        a = np.sqrt(8 * 50 * 10 ** (pin / 10) * 1e-3)
        tr = run(deck(f"VS src 0 SIN(0 {a:.6e} {F})", base_net(mode, vbe, ib), 60e-9, 40e-9))
        t, vo, ic = tr[:, 0], tr[:, 1], -tr[:, 3]
        rows.append((pin, dbm(amp(t, vo, F)), float(np.mean(ic)) * 1e3))
    a = np.array(rows)
    g = a[:, 1] - a[:, 0]
    dg = g - g[0]
    k = np.argmax(dg < -1.0)
    x = np.interp(-1.0, [dg[k], dg[k - 1]], [a[k, 0], a[k - 1, 0]])
    op = float(np.interp(x, a[:, 0], a[:, 1]))
    return dict(gain_ss=float(g[0]), IP1dB=float(x), OP1dB=op, rows=a.tolist())


def oip3(mode, vbe, ib, pin=-30.0, df=5e6):
    a = np.sqrt(8 * 50 * 10 ** (pin / 10) * 1e-3)
    f1, f2 = F - df / 2, F + df / 2
    src = f"VS1 s1 0 SIN(0 {a:.6e} {f1})\nVS2 src s1 SIN(0 {a:.6e} {f2})"
    tr = run(deck(src, base_net(mode, vbe, ib), 40e-9 + 1 / df, 40e-9, 4e-12))
    t, vo = tr[:, 0], tr[:, 1]
    pf = dbm(amp(t, vo, f1)); pi = dbm(amp(t, vo, 2 * f1 - f2))
    return dict(P_fund=float(pf), P_im3=float(pi), OIP3=float(pf + (pf - pi) / 2))


if __name__ == "__main__":
    vbe = find_vbe(VCE, IC, TEMP)
    out = dict(conditions=dict(VCE=VCE, IC_mA=IC * 1e3, f_MHz=F / 1e6, Tj=TEMP, vbe=vbe),
               datasheet=dict(OP1dB=8.0, OIP3=23.0, source="Infineon BFP740F datasheet Table 7, typ."))
    # base current from the model at this VBE: small DC run
    d = f"""* ib
{model_text()}
.temp {TEMP}
VB b 0 DC {vbe:.6f}
VC c 0 DC {VCE}
X1 c b 0 0 BFP740F
.op
.control
op
let ibq = -i(VB)
let icq = -i(VC)
print ibq
print icq
.endc
.end
"""
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td) / "d.cir"; p.write_text(d)
        txt = subprocess.run(["ngspice", "-b", str(p)], capture_output=True, text=True, cwd=td).stdout
    vals = [float(l.split("=")[1]) for l in txt.splitlines() if l.strip().startswith(("ibq", "icq"))]
    ib, icq = vals[0], vals[1]
    out["conditions"].update(ib_uA=ib * 1e6, ic_check_mA=icq * 1e3)
    for mode in ("stiff VBE", "stiff IB"):
        r = p1db(mode, vbe, ib)
        r.update(oip3(mode, vbe, ib))
        out[mode] = r
        print(f"{mode:10s} gain {r['gain_ss']:.2f} dB  OP1dB {r['OP1dB']:+.2f} dBm  OIP3 {r['OIP3']:+.2f} dBm", flush=True)
    print("datasheet: |S21|^2 28 dB, OP1dB +8 dBm, OIP3 +23 dBm (typ.)")
    (ROOT / "sim/spice_datasheet_check.json").write_text(json.dumps(out, indent=1))
