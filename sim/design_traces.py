"""Z0 / eps_eff of the non-50-ohm traces the layout uses (FD solver, same
stackup and mask as design_gcpw.py): the 0.20 mm feedback trace and the
0.40 mm emitter leads, both with the 0.20 mm gap to the F.Cu GND fill."""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gcpw import gcpw_fd
mm = 1e-3
H, ER, T = 0.2104 * mm, 4.4, 35e-6
MASK = dict(mask_t=15.2e-6, mask_gap_t=30.5e-6, mask_er=3.8)
out = {}
for name, w in (("fb_0.20", 0.20 * mm), ("emitter_0.40", 0.40 * mm), ("rf_0.30", 0.30 * mm)):
    z, e = gcpw_fd(w, 0.20 * mm, H, ER, T, dx=7e-6, **MASK)
    out[name] = dict(w_mm=w / mm, gap_mm=0.20, z0=z, eeff=e)
    print(name, round(z, 2), round(e, 3), flush=True)
json.dump(out, open(pathlib.Path(__file__).parents[1] / "sim/traces_result.json", "w"), indent=1)
