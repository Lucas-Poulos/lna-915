#!/usr/bin/env python3
"""v2 DC bias of the SAV-551+ active-bias network (ngspice).

    python sim/v2_bias.py [R4 R5 R6 R8 Rs]     -> sim/v2_bias_result.json + table

Q1 model (DC ONLY, BEHAVIOURAL FIT, not a vendor model): Mini-Circuits supplies
no SPICE model for the SAV-551+ (ADS EEHEMT kit only). The drain current is a
smooth square-law/subthreshold expression fitted here to the datasheet I-V
table (SAV-551+_VIEW.pdf, ID vs VDS at VGS 0.2/0.3/0.4/0.5 V, 204 points) and
the bias VGS stated in the S-parameter headers:
    ID = K * (2 n VT ln(1 + exp((VGS - VTH + sig VDS) / (2 n VT))))^2 * tanh(a VDS) * (1 + lam VDS)
(sig: drain-induced threshold shift, needed to follow the table's rise of ID with VDS)
Gate: Schottky diode to source, IS 3.4e-14 A, N 1.2 (ASSUMED: 1 mA at 0.75 V,
consistent with the 0.7 V VGS rating), used only for the fault/start-up check.
Process spread: VTH shifted so that VGS(3 V, 15 mA) spans the datasheet
0.22 / 0.34 (typ) / 0.46 V. No temperature coefficient is modelled for Q1:
the servo holds ID against any VGS shift, which is what the VTH sweep covers.
Q2 (BCM857BS halves): NXP BC857B Gummel-Poon (same stand-in as v1).

Topology (schematic sheet LNA, v2):
  +3V3 -R4- NCC -L2(DCR)- RF_NC0 -R7- D [Q1] S=GND, G -L1- NBB -R3- NG
  Q2B reference: +3V3 -R5- E2, B=C=NREF, NREF -R6- GND
  Q2A servo: E=NCC, B=NREF, C=NG;  NG -R8- GND, NG -C7- GND
"""
from __future__ import annotations

import itertools
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
VIEW = ROOT / "models/raw/minicircuits/SAV-551+/SAV-551+_VIEW.txt"
PNP_LIB = ROOT / "models/raw/ltspice_lib/BC857B_NXP.lib"
VT = 0.025852
R_L2 = 2.0          # ohm, ASSUMED upper bound (sim/evaluate.R_DC_L2)
VGS_DS = (0.22, 0.34, 0.46)   # datasheet min / typ / max at 3 V, 15 mA


def iv_table():
    """(VDS, VGS, ID A) rows from the datasheet I-V table (pdftotext of VIEW.pdf)."""
    if not VIEW.exists():
        pdf = VIEW.with_suffix(".pdf")
        VIEW.write_text(subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True,
                                       text=True, check=True).stdout)
    rows = []
    for line in VIEW.read_text().splitlines():
        v = line.split()
        if len(v) == 5:
            try:
                x = [float(t) for t in v]
            except ValueError:
                continue
            if (rows and x[0] <= rows[-1][0]) or x[0] > 5.0:
                break                          # end of the first (I-V) table
            for vgs, i in zip((0.2, 0.3, 0.4, 0.5), x[1:]):
                rows.append((x[0], vgs, i * 1e-3))
    a = np.array(rows)
    assert len(a) >= 200, len(a)
    return a


def model(p, vgs, vds):
    K, vth, n, a, lam, sig = p
    x = (vgs - vth + sig * vds) / (2 * n * VT)
    sq = (2 * n * VT * np.logaddexp(0, x)) ** 2
    return K * sq * np.tanh(a * vds) * (1 + lam * vds)


def fit():
    t = iv_table()
    t = t[t[:, 0] >= 0.1]
    # S-parameter header bias points (3 V): weight them like the table
    hdr = np.array([(3, 0.2923, 10e-3), (3, 0.3190, 15e-3), (3, 0.3406, 20e-3), (3, 0.3772, 30e-3)])
    d = np.vstack([t, hdr])
    res = least_squares(lambda p: np.log(model(p, d[:, 1], d[:, 0]) + 1e-7) - np.log(d[:, 2] + 1e-7),
                        x0=[1.0, 0.3, 1.5, 8.0, 0.05, 0.02], bounds=([0, 0, 0.5, 0.5, 0, 0], [100, 0.8, 5, 100, 1, 0.2]))
    p = res.x
    err = model(p, d[:, 1], d[:, 0]) / d[:, 2] - 1
    sel = d[:, 2] > 2e-3
    return p, dict(rms_rel_err_above_2mA=float(np.sqrt(np.mean(err[sel] ** 2))),
                   max_rel_err_above_2mA=float(np.max(abs(err[sel]))))


def vgs_at(p, ids=15e-3, vds=3.0):
    lo, hi = 0.0, 1.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if model(p, m, vds) < ids else (lo, m)
    return (lo + hi) / 2


def deck(p, r, vcc=3.3, temp=25.0, analysis=".op", fault_open_drain=False, ramp=False):
    K, vth, n, a, lam, sig = p
    expr = (f"{K}*pow(2*{n}*{VT}*ln(1+exp((v(g)-{vth}+{sig}*max(v(d),0))/(2*{n}*{VT}))),2)"
            f"*tanh({a}*max(v(d),0))*(1+{lam}*max(v(d),0))")
    src = f"VCC vcc 0 PWL(0 0 10u {vcc})" if ramp else f"VCC vcc 0 DC {vcc}"
    rs = r["Rs"] if r["Rs"] else 1e-3
    drain = "R7 nd0 d 1e12" if fault_open_drain else f"R7 nd0 d {rs}"
    return f"""* v2 SAV-551+ active bias (DC behavioural Q1)
.include {PNP_LIB}
.temp {temp}
.model DGATE D(IS=3.4e-14 N=1.2)
{src}
R4 vcc ncc {r['R4']}
RL2 ncc nd0 {R_L2}
{drain}
VMD d dq 0
BQ1 dq 0 I={expr}
VMG g gq 0
DG gq 0 DGATE
RL1 nbb g 0.5
R3 ng nbb {r['R3']}
R8 ng 0 {r['R8']}
C7 ng 0 100n
C4 ncc 0 10n
R5 vcc e2 {r['R5']}
Q2B nref nref e2 BC857B
R6 nref 0 {r['R6']}
Q2A ng nref ncc BC857B
.options gmin=1e-15 reltol=1e-5
.control
{analysis}
.endc
.end
"""


def run(text):
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "b.cir"
        f.write_text(text)
        out = subprocess.run(["ngspice", "-b", str(f)], capture_output=True, text=True, timeout=120)
    return out.stdout


def op(p, r, **kw):
    a = "op\nprint v(d) v(g) v(ng) v(ncc) v(nref) i(VCC) i(VMD) i(VMG)\n"
    s = run(deck(p, r, analysis=a, **kw))
    val = {}
    for line in s.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            try:
                val[k.strip()] = float(v.split()[0])
            except ValueError:
                pass
    ids = val["i(vmd)"]
    return dict(ID_mA=1e3 * ids, VDS=val["v(d)"], VGS=val["v(g)"], VNCC=val["v(ncc)"],
                I_total_mA=-1e3 * val["i(vcc)"], I_R8_uA=1e6 * val["v(ng)"] / r["R8"], IG_uA=1e6 * val["i(vmg)"],
                P_Q1_mW=ids * val["v(d)"] * 1e3)


def main(argv):
    r = dict(R4=10.0, R5=3010.0, R6=51100.0, R8=6800.0, Rs=0.0, R3=51.0)
    for k, v in zip(("R4", "R5", "R6", "R8", "Rs", "R3"), argv):
        r[k] = float(v)
    p0, ferr = fit()
    print("FET fit:", np.round(p0, 4).tolist(), ferr, "VGS(3V,15mA) =", round(vgs_at(p0), 4))
    shifts = {f"VGS15={v}": v - vgs_at(p0) for v in VGS_DS}
    rows = []
    for (name, dv), temp, vcc in itertools.product(shifts.items(), (-40.0, 25.0, 85.0), (3.135, 3.3, 3.465)):
        p = p0.copy(); p[1] += dv
        o = op(p, r, vcc=vcc, temp=temp)
        rows.append(dict(corner=name, temp=temp, vcc=vcc, **{k: round(v, 4) for k, v in o.items()}))
        print(f"{name:11s} T {temp:4.0f} Vcc {vcc:5.3f}: ID {o['ID_mA']:6.2f} mA VDS {o['VDS']:5.3f} "
              f"VGS {o['VGS']:5.3f} Itot {o['I_total_mA']:6.2f} mA")
    nom = next(x for x in rows if x["corner"] == "VGS15=0.34" and x["temp"] == 25 and x["vcc"] == 3.3)
    ids = [x["ID_mA"] for x in rows]
    # drain-open fault: servo saturates and drives the gate; gate current must stay < 2 mA (IGS max)
    p = p0.copy(); p[1] += shifts["VGS15=0.34"]
    fault = op(p, r, fault_open_drain=True)
    print("drain-open fault:", {k: round(v, 3) for k, v in fault.items()})
    # power-up transient: VGS overshoot and peak gate current
    s = run(deck(p, r, ramp=True, analysis="tran 20n 400u\nmeas tran vgsmax MAX v(g)\n"
                                             "meas tran igmax MAX i(VMG)\nmeas tran idmax MAX i(VMD)\n"
                                             "meas tran idmin MIN i(VMD)\n"))
    tr = {}
    for line in s.splitlines():
        for k in ("vgsmax", "igmax", "idmax", "idmin"):
            if line.strip().startswith(k) and "=" in line:
                tr[k] = float(line.split("=")[1].split()[0])
    tr["id_peak_mA"] = 1e3 * max(abs(tr.get("idmax", 0)), abs(tr.get("idmin", 0)))
    print("power-up:", tr)
    out = dict(resistors=r, fet_fit=dict(K=p0[0], VTH=p0[1], n=p0[2], a=p0[3], lam=p0[4], sig=p0[5], **ferr,
               source="datasheet I-V table (SAV-551+_VIEW.pdf) + s2p header VGS; DC only"),
               rows=rows, nominal=nom, id_min=min(ids), id_max=max(ids),
               id_dev_pct=[100 * (min(ids) / nom["ID_mA"] - 1), 100 * (max(ids) / nom["ID_mA"] - 1)],
               vds_min=min(x["VDS"] for x in rows), vds_max=max(x["VDS"] for x in rows),
               fault_open_drain=fault, power_up=tr)
    (ROOT / "sim/v2_bias_result.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("nominal", "id_min", "id_max", "id_dev_pct", "vds_min", "vds_max")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
