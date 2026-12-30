"""Discrete refinement on real catalogue values (Murata LQW15AN_80, GJM15,
E24 resistors): coordinate search over neighbouring values with the full cost
plus a robust stability margin. Usage: refine.py start.json out.json"""
import json, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from evaluate import evaluate as _evaluate, summary, F_BAND

# stability is checked to 19.9 GHz (SAV-551+ data to 18 GHz, straight-line
# extrapolation above: device.s_at_ext)
F20 = np.unique(np.concatenate([np.geomspace(30e6, 19.9e9, 320), F_BAND]))


import os
LAYOUT = os.environ.get("LNA_LAYOUT") == "1"
if LAYOUT:
    from lna import layout_lengths
    _LL = layout_lengths()


def evaluate(p):
    # LNA_LAYOUT=1: line lengths measured from the generated PCB
    return _evaluate(dict(p, **_LL) if LAYOUT else p, f_wide=F20)
from parts import lqw15an_catalog, gjm15_catalog

E24 = [10, 11, 12, 13, 15, 16, 18, 20, 22, 24, 27, 30, 33, 36, 39, 43, 47, 51, 56, 62, 68, 75, 82, 91]
RES = sorted({v * 10 ** k / 10 for v in E24 for k in range(0, 5)})
LCAT = list(lqw15an_catalog("80"))
CCAT = list(gjm15_catalog())
CAT = {"L1": LCAT, "L2": LCAT, "Le": LCAT, "Ls": LCAT,
       "C1": CCAT, "C2": CCAT, "C3": CCAT, "C4": CCAT, "Cf": CCAT, "Ch": CCAT,
       "Rf": RES, "Rh": RES, "Rbf": RES, "Rp": RES, "Rs": RES}


GMAX = float(os.environ.get("LNA_GMAX", "19.5"))   # upper edge of the S21 window in the cost (dB)


def cost(r):
    c = 0.0
    c += 10 * np.sum(np.maximum(r["s11"] + 20, 0) ** 2)
    c += 10 * np.sum(np.maximum(r["s22"] + 20, 0) ** 2)
    c += 10 * np.sum(np.maximum(17.0 - r["s21"], 0) ** 2 + np.maximum(r["s21"] - GMAX, 0) ** 2)
    c += 10 * np.max(r["nf"])
    gain = r["s21_w"] > 0
    c += 1000 * np.sum(np.maximum(1.02 - r["mu_w"], 0) ** 2)
    c += 1000 * np.sum(np.maximum(1.05 - r["mu_w"][gain], 0) ** 2)
    c += 1000 * np.sum(np.maximum(np.maximum(r["loop_in"], r["loop_out"]) - 0.8, 0) ** 2)
    c += 200 * np.sum(np.maximum(0.8 - r["eta"], 0) ** 2)
    # P1dB: class-A load-line proxy (matches the servo-settled SPICE result to 0.1 dB
    # on three designs); aim 2 dB above the +5 dBm target
    c += 50 * np.sum(np.maximum(7.0 - r["p1db_proxy"], 0) ** 2)
    # v2: keep VDS >= 2.9 V so the bias stays near the 3 V / 15 mA data set
    c += 1000 * max(2.9 - r["vds"], 0) ** 2
    return c


# LNA_ROBUST=1: stability must also hold at the tolerance corners Monte Carlo
# showed to matter (pad capacitance, emitter inductor +-0.2 nH, via L, line Z0)
ROBUST = os.environ.get("LNA_ROBUST") == "1"


def corners(p):
    le = p["Le"]
    out = []
    for pad in (0.7, 1.3):
        for dle in ((-0.2, 0.2) if le else (0.0,)):
            for via in (0.7, 2.0):
                for z0 in (0.93, 1.07):
                    k = (le + dle) / le if le else 1.0
                    out.append({"pad": pad, "Le0": k, "Le1": k, "via": via, "z0": z0})
    return out


def corner_cost(p):
    c = 0.0
    for t in corners(p):
        r = evaluate(dict(p, tol=t))
        c += 1000 * np.sum(np.maximum(1.01 - r["mu_w"], 0) ** 2)
        c += 1000 * np.sum(np.maximum(np.maximum(r["loop_in"], r["loop_out"]) - 0.95, 0) ** 2)
    return c


def total(p):
    return cost(evaluate(p)) + (corner_cost(p) if ROBUST else 0.0)


def refine(p, names, sweeps=12, span=2):
    p = dict(p, cont=False)
    best = total(p)
    for sw in range(sweeps):
        improved = False
        for n in names:
            cat = CAT[n]
            i = int(np.argmin([abs(v - p[n]) for v in cat]))
            for d in [k for k in range(-span, span + 1) if k]:
                j = i + d
                if not 0 <= j < len(cat):
                    continue
                q = dict(p, **{n: float(cat[j])})
                try:
                    cq = total(q)
                except Exception:
                    continue
                if cq < best - 1e-9:
                    best, p, improved = cq, q, True
        print(f"sweep {sw}: cost {best:.4f}", flush=True)
        if not improved:
            break
    return p, best


if __name__ == "__main__":
    start = json.load(open(sys.argv[1]))
    p = start.get("snapped", start)
    p["bias"] = tuple(p["bias"])
    names = [n for n in CAT if p.get(n) not in (None, 0, 0.0)]
    print("start:", summary(evaluate(dict(p, cont=False))), "cost", round(cost(evaluate(dict(p, cont=False))), 3))
    p, c = refine(p, names)
    r = evaluate(p)
    print("final:", {k: v for k, v in p.items() if k in names})
    print("  ", summary(r), "eta", r["eta"].min().round(3), "cost", round(c, 4))
    if ROBUST:
        w = [(evaluate(dict(p, tol=t)), t) for t in corners(p)]
        print("   corners: worst mu", round(min(x["mu_w"].min() for x, _ in w), 3),
              "worst loop", round(max(max(x["loop_in"].max(), x["loop_out"].max()) for x, _ in w), 3))
    pathlib.Path(sys.argv[2]).write_text(json.dumps(p, indent=1))
