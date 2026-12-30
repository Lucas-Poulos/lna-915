"""Optimise the LNA component values (continuous, parts interpolated between
real Murata catalogue values), then snap to catalogue values and re-check.

Objective (in band 902-928 MHz): S11, S22 <= -20 dB (5 dB margin on the -15 dB
spec), 16.5 dB <= S21 <= 19 dB, low NF; everywhere 30 MHz-10 GHz (the range of
the measured transistor data): min(mu, mu') >= 1.1.
"""
import json, os, sys, pathlib
import numpy as np
from scipy.optimize import differential_evolution
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from evaluate import evaluate, summary, F_WIDE, F_BAND

# LNA_HF=1: check stability to 19.9 GHz (measured device data to 10 GHz,
# v2: SAV-551+ data to 18 GHz, straight-line extrapolation above: device.s_at_ext)
HF = os.environ.get("LNA_HF") == "1"
F20 = np.unique(np.concatenate([np.geomspace(30e6, 19.9e9, 320), F_BAND]))
FW = F20 if HF else F_WIDE
from parts import lqw15an_catalog, gjm15_catalog

E24 = np.array([10,11,12,13,15,16,18,20,22,24,27,30,33,36,39,43,47,51,56,62,68,75,82,91])
BASE_VARS = [  # name, lo, hi, log?
    ("C1", 0.8, 10, False), ("L1", 3.0, 47, True), ("C3", 10, 47, False),
    ("Le", 1.3, 6.0, False), ("L2", 3.0, 47, True), ("C2", 0.8, 10, False),
    ("C4", 10, 47, False), ("Rbf", 10, 1000, True),
]
OPTIONAL = {
    "Rs": [("Rs", 2.0, 30.0, False)],
    "Ls": [("Ls", 1.3, 12.0, True)],
    "Rp": [("Rp", 100, 5000, True)],
    "Rf": [("Rf", 150, 3000, True), ("Cf", 2.0, 47, True)],
    "Rh": [("Rh", 10, 300, True), ("Ch", 0.3, 4.0, True)],
}
VARIANTS = {
    "fb_rsls": ["Rf", "Rs", "Ls"],
    "fb_snub": ["Rf", "Rh"],
    "fb_snub_rs": ["Rf", "Rh", "Rs"],
    "rp_rsls": ["Rp", "Rs", "Ls"],
    "all": ["Rf", "Rs", "Ls", "Rp", "Rh"],
}
VARS = list(BASE_VARS)
FIXED = {}


def to_params(x):
    p = {"cont": True, **FIXED}
    for (n, lo, hi, lg), v in zip(VARS, x):
        p[n] = float(np.exp(v)) if lg else float(v)
    return p


def bounds():
    return [(np.log(lo), np.log(hi)) if lg else (lo, hi) for n, lo, hi, lg in VARS]


def cost(r):
    c = 0.0
    c += 10 * np.sum(np.maximum(r["s11"] + 20, 0) ** 2)
    c += 10 * np.sum(np.maximum(r["s22"] + 20, 0) ** 2)
    c += 10 * np.sum(np.maximum(16.5 - r["s21"], 0) ** 2 + np.maximum(r["s21"] - 19.5, 0) ** 2)
    c += 10 * np.max(r["nf"])
    # port stability: strictly > 1 everywhere, >= 1.05 wherever the amp has gain
    gain = r["s21_w"] > 0
    c += 1000 * np.sum(np.maximum(1.02 - r["mu_w"], 0) ** 2)
    c += 1000 * np.sum(np.maximum(1.05 - r["mu_w"][gain], 0) ** 2)
    # device-plane loop margin
    c += 1000 * np.sum(np.maximum(np.maximum(r["loop_in"], r["loop_out"]) - 0.8, 0) ** 2)
    # output efficiency: share of RF output power reaching the load (P1dB proxy)
    c += 200 * np.sum(np.maximum(0.8 - r["eta"], 0) ** 2)
    # P1dB: class-A load-line proxy (matches the servo-settled SPICE result to 0.1 dB
    # on three designs); aim 2 dB above the +5 dBm target
    c += 50 * np.sum(np.maximum(7.0 - r["p1db_proxy"], 0) ** 2)
    # v2: keep VDS >= 2.9 V so the bias stays near the 3 V / 15 mA data set
    c += 1000 * max(2.9 - r["vds"], 0) ** 2
    return c


def f_obj(x):
    try:
        return cost(evaluate(to_params(x), f_wide=FW))
    except Exception:
        return 1e9


def snap(p):
    lcat = np.array(list(lqw15an_catalog("80")))
    ccat = np.array(list(gjm15_catalog()))
    q = dict(p, cont=False)
    for n in ("L1", "L2", "Le", "Ls"):
        if n not in p or not p[n]:
            continue
        q[n] = float(lcat[np.argmin(abs(lcat - p[n]))])
    for n in ("C1", "C2", "C3", "C4", "Cf", "Ch"):
        if n not in p or p[n] is None:
            continue
        q[n] = float(ccat[np.argmin(abs(ccat - p[n]))])
    for n in ("Rp", "Rbf", "Rs", "Rf", "Rh"):
        if n not in p or p[n] is None:
            continue
        if p[n] < 1.0:
            q[n] = 0.0
            continue
        dec = 10 ** np.floor(np.log10(p[n]))
        q[n] = float(E24[np.argmin(abs(E24 * dec / 10 - p[n]))] * dec / 10)
    return q


if __name__ == "__main__":
    variant, ic, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    for k in VARIANTS[variant]:
        VARS += OPTIONAL[k]
    FIXED.update(Le_n=2, bias=(3.0, ic), Rs=0.0, Ls=None, Rp=None, Rf=None, Rh=None, Rsense=10.0)
    if os.environ.get("LNA_NOLE") == "1":       # sources straight to the vias, no inductor
        VARS[:] = [v for v in VARS if v[0] != "Le"]
        FIXED.update(Le=0)
    if os.environ.get("LNA_LAYOUT") == "1":     # segment lengths of the existing (v1) board
        from lna import layout_lengths
        FIXED.update(layout_lengths())
    res = differential_evolution(f_obj, bounds(), seed=seed, popsize=15, maxiter=220,
                                 tol=1e-7, polish=True, workers=1, updating="immediate")
    p = to_params(res.x)
    r = evaluate(p, f_wide=FW)
    tag = f"{variant}_ic{ic:g}_s{seed}" + ("_hf" if HF else "") + ("_nole" if os.environ.get("LNA_NOLE") == "1" else "")
    print(tag, "continuous:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in p.items() if k != "cont"})
    print("  cost", round(res.fun, 4), summary(r), "eta", np.round(r["eta"].min(), 3))
    q = snap(p)
    rq = evaluate(q, f_wide=FW)
    print("snapped:", {k: v for k, v in q.items() if k != "cont"})
    print("  cost", round(cost(rq), 4), summary(rq), "eta", np.round(rq["eta"].min(), 3))
    out = pathlib.Path(__file__).parent / "opt_v2" / f"{tag}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(dict(continuous=p, snapped=q, cost_cont=res.fun, cost_snap=cost(rq)), indent=1))
