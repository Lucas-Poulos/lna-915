"""SMA launch: Samtec SMA-J-P-X-ST-EM1 centre pad (1.27 mm x 4.20 mm, Samtec
print Rev G 'Recommended PCB layout') with L2/L3 voided under it, so the pad is
a CPW over L4 (1.586 - 0.035 = 1.551 mm down). Dielectric: prepreg 0.2104 (4.4)
+ core 1.065 (4.6) + prepreg 0.2104 (4.4) -> thickness-weighted Er 4.54 (an
approximation: the FD solver takes one dielectric under the strip).
Also: the same pad with L2 left solid underneath, to show why the void matters."""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gcpw import gcpw_fd
mm = 1e-3
er = (0.2104 * 4.4 + 1.065 * 4.6 + 0.2104 * 4.4) / (0.2104 * 2 + 1.065)
gap = (4.30 - 1.27) / 2
MASK = dict(mask_t=15.2e-6, mask_gap_t=30.5e-6, mask_er=3.8)
z_void, e_void = gcpw_fd(1.27 * mm, gap * mm, 1.551 * mm, er, 35e-6, dx=17.5e-6,
                         side_gnd=3 * mm, top_air=8 * mm, **MASK)
z_solid, e_solid = gcpw_fd(1.27 * mm, gap * mm, 0.2104 * mm, 4.4, 35e-6, dx=17.5e-6,
                           side_gnd=3 * mm, top_air=6 * mm, **MASK)
out = dict(er_eff_stack=er, z0_void=z_void, eeff_void=e_void, z0_solid=z_solid, eeff_solid=e_solid,
           pad_len_mm=4.20)
print(json.dumps(out, indent=1))
(pathlib.Path(__file__).parent / "launch_result.json").write_text(json.dumps(out, indent=1))
