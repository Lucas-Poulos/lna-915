"""Stability to 19.9 GHz for parameter variants (hybrid model)."""
import sys, json
sys.path.insert(0, __import__("os").path.dirname(__file__))
import numpy as np
from evaluate import evaluate, F_BAND

F20 = np.unique(np.concatenate([np.geomspace(30e6, 19.9e9, 320), F_BAND]))


def line(tag, r):
    f, m, S = r["f_w"], r["mu_w"], r["Sw"]
    hf = f > 1.5e9
    i = np.argmin(np.where(hf, m, 9))
    print(f"{tag:26s} min mu>1.5G {m[i]:6.3f} @{f[i]/1e9:5.2f} | lf min {m[~hf].min():.3f} | max|S11| {abs(S[hf,0,0]).max():.2f} "
          f"|S22| {abs(S[hf,1,1]).max():.2f} | S21 {r['s21'].min():.2f} S11 {r['s11'].max():.1f} S22 {r['s22'].max():.1f} "
          f"NF {r['nf'].max():.2f} P1 {r['p1db_proxy'].min():.1f} eta {r['eta'].min():.2f}", flush=True)


if __name__ == "__main__":
    p = json.load(open(sys.argv[1]))
    p = p.get("snapped", p); p["bias"] = tuple(p["bias"])
    for tag, ov in eval(sys.argv[2]).items():
        line(tag, evaluate(dict(p, **ov), f_wide=F20))
