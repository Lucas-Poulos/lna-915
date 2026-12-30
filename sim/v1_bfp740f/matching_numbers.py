"""Reference-plane numbers for Matching_Networks.md (SIMULATED, hybrid model:
Infineon measured s2p + noise, Murata measured passives, layout lines).
Writes sim/matching_result.json."""
import json, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lna
from lna import build, device_yc
from evaluate import evaluate, F_BAND

ROOT = pathlib.Path(__file__).resolve().parents[1]
dv = json.loads((ROOT / "design_values.json").read_text())
p = dict(dv["params"]); p["bias"] = tuple(p["bias"]); p["Rsense"] = dv["bias"]["Rsense"]
f0 = np.array([915e6])
dev = device_yc(f0, p["bias"])
z = lambda g: 50 * (1 + g) / (1 - g)
c = lambda x: [round(float(np.real(x)), 2), round(float(np.imag(x)), 2)]


def plane(q):
    Sd = build(f0, q, device=dev, mode="device")[0].solve()
    fmin, yopt, rn = Sd.noise_params()
    gopt = (1 - yopt[0] * 50) / (1 + yopt[0] * 50)
    S = Sd.s[0]
    return S, gopt, 10 * np.log10(fmin[0]), rn[0], Sd


out = {}
for tag, ov in [("bare (emitter to vias, no Rf)", dict(Le=None, Rf=None)),
                ("Le only", dict(Rf=None)),
                ("Le + Rf/Cf (as built)", {})]:
    S, gopt, nfmin, rn, _ = plane(dict(p, **ov))
    out[tag] = dict(S11=c(S[0, 0]), S21_dB=round(float(20 * np.log10(abs(S[1, 0]))), 2),
                    S22=c(S[1, 1]), Gopt=c(gopt), Zopt=c(z(gopt)), NFmin_dB=round(float(nfmin), 3),
                    Rn=round(float(rn), 2), Zin_50=c(z(S[0, 0])))

Se = build(f0, p, device=dev, mode="embed")[0].solve().s[0]
gs, gl = Se[0, 0], Se[1, 1]                 # input / output networks are decoupled (S12 = 0)
S, gopt, nfmin, rn, Sd = plane(p)
# What the matching networks see, exactly: driving-point admittance of the whole
# amplifier (IN/OUT terminated in 50 ohm) at the base / collector pads, minus
# the network's own admittance. Includes Rf/Cf, which is wired nC0 -> nB0.
ca = build(f0, p, device=dev)[0]
ca.add_z("IN", "0", np.full(1, 50 + 0j), T=None); ca.add_z("OUT", "0", np.full(1, 50 + 0j), T=None)
ca.ports = ["B", "C"]
Zt = np.linalg.inv(ca.solve().Y[0])
y = lambda g: (1 - g) / (1 + g) / 50
gam = lambda yy: (1 - 50 * yy) / (1 + 50 * yy)
gin = gam(1 / Zt[0, 0] - y(gs))
gout = gam(1 / Zt[1, 1] - y(gl))
F = 10 ** (nfmin / 10) + 4 * rn / 50 * abs(gs - gopt) ** 2 / ((1 - abs(gs) ** 2) * abs(1 + gopt) ** 2)
out["embedding"] = dict(Gs=c(gs), Zs=c(z(gs)), Gl=c(gl), Zl=c(z(gl)),
                        Gin_device=c(gin), Gin_conj=c(np.conj(gin)), Zin_device=c(z(gin)),
                        Gout_device=c(gout), Gout_conj=c(np.conj(gout)), Zout_device=c(z(gout)),
                        NF_at_Gs_dB=round(float(10 * np.log10(F)), 3),
                        mismatch_in=round(float(abs((gs - np.conj(gin)) / (1 - gs * gin))), 3),
                        mismatch_out=round(float(abs((gl - np.conj(gout)) / (1 - gl * gout))), 3))

# passive-loss contribution: same circuit with lossless (imag-only) L and C
r = evaluate(dict(p))
_zl, _zc = lna._zl, lna._zc
lna._zl = lambda v, f, q: 1j * np.imag(_zl(v, f, q))
lna._zc = lambda v, f, q: 1j * np.imag(_zc(v, f, q))
try:
    r0 = evaluate(dict(p))
finally:
    lna._zl, lna._zc = _zl, _zc
out["nf"] = dict(amp_band_max=round(float(r["nf"].max()), 3), amp_lossless_LC_band_max=round(float(r0["nf"].max()), 3),
                 s21_real=round(float(r["s21"].min()), 2), s21_lossless=round(float(r0["s21"].min()), 2))
(ROOT / "sim/matching_result.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
