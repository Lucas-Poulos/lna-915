"""Size the 50 ohm GCPW for JLC04161H-7628 (L1 signal over L2 ground).
Stackup numbers from https://jlcpcb.com/impedance (research/REPORT_stackup_passives.md s.1.2):
prepreg 7628 0.2104 mm, Er 4.4; outer Cu 35 um; solder mask Er 3.8,
0.6 mil (15.2 um) over traces, 1.2 mil (30.5 um) over bare laminate."""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gcpw import gcpw_fd, gcpw_closed_form
from scipy.optimize import brentq
mm = 1e-3
H, ER, T = 0.2104 * mm, 4.4, 35e-6
MASK = dict(mask_t=15.2e-6, mask_gap_t=30.5e-6, mask_er=3.8)
DX = 7e-6
out = {}
for s in (0.15 * mm, 0.20 * mm, 0.25 * mm):
    fn = lambda w: gcpw_fd(w, s, H, ER, T, dx=DX, **MASK)[0] - 50
    w = brentq(fn, 0.20 * mm, 0.45 * mm, xtol=2e-6)
    z, e = gcpw_fd(w, s, H, ER, T, dx=DX, **MASK)
    z_nm, e_nm = gcpw_fd(w, s, H, ER, T, dx=DX)
    zcf, ecf = gcpw_closed_form(w, s, H, ER, 0)
    out[f"{s/mm:.2f}"] = dict(w_mm=w / mm, z0_mask=z, eeff_mask=e, z0_nomask=z_nm, z0_cf_t0=zcf)
    print(f"gap {s/mm:.2f} mm: w = {w/mm:.4f} mm  Z0(mask) {z:.2f}  eeff {e:.3f}  | no mask {z_nm:.2f} | closed-form t=0 {zcf:.2f}", flush=True)
json.dump(out, open(pathlib.Path(__file__).parents[1] / "sim/gcpw_result.json", "w"), indent=1)
