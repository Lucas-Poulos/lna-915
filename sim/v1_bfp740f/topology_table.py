"""Topology comparison on one basis (SIMULATED, hybrid model, stability to
19.9 GHz). Each row is the best parameter set the optimiser/refiner found for
that topology (sim/opt/*.json), or the final design with parts removed.
Writes sim/topology_table.json."""
import json, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from evaluate import evaluate, F_BAND

ROOT = pathlib.Path(__file__).resolve().parents[1]
F20 = np.unique(np.concatenate([np.geomspace(30e6, 19.9e9, 320), F_BAND]))
dv = json.loads((ROOT / "design_values.json").read_text())
fin = dict(dv["params"]); fin["bias"] = tuple(fin["bias"]); fin["Rsense"] = dv["bias"]["Rsense"]


def ld(name):
    d = json.loads((ROOT / "sim/opt" / name).read_text())
    d = d.get("snapped", d); d["bias"] = tuple(d["bias"]); d["cont"] = False
    return d


rows = [
    ("CE, emitter grounded, no stabilisation", dict(fin, Le=None, Rf=None, Rh=None, Rs=0.0)),
    ("CE + inductive degeneration only", dict(fin, Rf=None, Rh=None, Rs=0.0)),
    ("+ resistive C-B feedback (Rf/Cf)", dict(fin, Rh=None, Rs=0.0)),
    ("+ feedback + collector snubber (opt., no Rs)", ld("refined_fb_snub_15.json")),
    ("Rp across L2 + Rs||Ls (opt.)", ld("rp_rsls_ic15_s1.json")),
    ("feedback + Rs||Ls (opt.)", ld("fb_rsls_ic15_s1.json")),
    ("all loss elements (opt.)", ld("all_ic15_s1.json")),
    ("FINAL: Le + Rf + snubber + Rs (robust)", fin),
]
out = []
for tag, p in rows:
    r = evaluate(p, f_wide=F20)
    m, f = r["mu_w"], r["f_w"]
    lo = f <= 10e9
    row = dict(topology=tag, s21=[round(float(r["s21"].min()), 2), round(float(r["s21"].max()), 2)],
               s11=round(float(r["s11"].max()), 1), s22=round(float(r["s22"].max()), 1),
               nf=round(float(r["nf"].max()), 2), mu10=round(float(m[lo].min()), 3),
               mu20=round(float(m.min()), 3), f_mu20=round(float(f[np.argmin(m)] / 1e9), 2),
               loop=round(float(max(r["loop_in"].max(), r["loop_out"].max())), 2),
               eta=round(float(r["eta"].min()), 2), p1db_proxy=round(float(r["p1db_proxy"].min()), 1),
               ic=p["bias"][1])
    out.append(row)
    print(f"{tag:46s} S21 {row['s21'][0]:5.1f} S11 {row['s11']:6.1f} S22 {row['s22']:6.1f} NF {row['nf']:.2f} "
          f"mu10 {row['mu10']:.3f} mu20 {row['mu20']:.3f}@{row['f_mu20']:5.2f} loop {row['loop']:.2f} eta {row['eta']:.2f} P1 {row['p1db_proxy']:.1f}")
(ROOT / "sim/topology_table.json").write_text(json.dumps(out, indent=1))
