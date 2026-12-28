"""Quick SPICE stability probe to 30 GHz with netlist text transforms."""
import sys, json
sys.path.insert(0, __import__("os").path.dirname(__file__))
import numpy as np
import spice_lna as SL
from rfmetrics import mu, mu_prime

_orig = SL.netlist


def ac_mu(p, b, op, tf=None, f=None):
    f = np.linspace(0.2e9, 30e9, 299) if f is None else f
    SL.netlist = (lambda *a, **k: tf(_orig(*a, **k))) if tf else _orig
    try:
        f, S = SL.ac_s(p, f, bias=b, op=op)
    finally:
        SL.netlist = _orig
    m = np.minimum(mu(S), mu_prime(S))
    return f, S, m


def report(tag, f, S, m):
    hf = f > 1.5e9
    i = np.argmin(np.where(hf, m, 9))
    s21 = 20 * np.log10(abs(S[:, 1, 0]))
    k = np.argmin(abs(f - 0.915e9))
    print(f"{tag:28s} min mu(>1.5G) {m[i]:6.3f} @ {f[i]/1e9:5.1f} GHz | max|S11| {abs(S[hf,0,0]).max():.2f} "
          f"max|S22| {abs(S[hf,1,1]).max():.2f} | 915: S21 {s21[k]:.2f} S11 {20*np.log10(abs(S[k,0,0])):.1f} "
          f"S22 {20*np.log10(abs(S[k,1,1])):.1f}")


def load(path):
    dv = json.load(open(path))
    p = dict(dv["params"]); p["bias"] = tuple(p["bias"])
    b = {k: dv["bias"][k] for k in ("Rsense", "R1", "R2")}
    p["Rsense"] = b["Rsense"]
    return p, b
