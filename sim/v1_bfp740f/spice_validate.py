"""Validate the Infineon BFP740F Gummel-Poon SPICE model (AWR kit .mdl,
SPICE 2G6 syntax) against Infineon's measured S-parameter files.

For each bias point (VCE, IC) that has a measured .s2p:
  1. DC: find VBE that gives the target IC (ngspice .dc sweep, interpolate).
  2. AC: Y-parameters from two AC runs (1 V AC on base, then on collector,
     the other port AC-shorted by its DC source), emitter pins grounded.
  3. Convert to S (50 ohm) and compare with the measured file.
Junction temperature follows the model header: TEMP = 25 + VCE*IC*300 K/W
(RthJS only; the measurement fixture's RthSA is unknown, so it is left out).

Usage: python sim/spice_validate.py [VCE IC_mA ...]
"""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys
import tempfile

import numpy as np
import skrf as rf

ROOT = pathlib.Path(__file__).resolve().parents[1]
MDL = ROOT / "models/raw/infineon/BFP740F/spice/BFP740F.mdl"
S2P = ROOT / "models/raw/infineon/BFP740F/s2p"
RTH_JS = 300.0


def model_text() -> str:
    # the .mdl is Latin-1 (degree signs in comments); ngspice wants plain ASCII
    return MDL.read_bytes().decode("latin-1").encode("ascii", "replace").decode()


def run_ngspice(deck: str) -> str:
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "deck.cir"
        p.write_text(deck)
        r = subprocess.run(["ngspice", "-b", str(p)], capture_output=True, text=True, cwd=d)
        out = r.stdout + r.stderr
        if r.returncode != 0 or "error" in out.lower() and "no error" not in out.lower():
            if "Error" in out:
                raise RuntimeError(out[-3000:])
        return out


def find_vbe(vce: float, ic: float, temp: float) -> float:
    deck = f"""* dc
{model_text()}
.temp {temp}
VC c 0 {vce}
VB b 0 0.8
X1 c b 0 0 BFP740F
.control
dc VB 0.70 1.00 0.0005
let ic = -i(VC)
wrdata dc.txt ic
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "deck.cir"
        p.write_text(deck)
        subprocess.run(["ngspice", "-b", str(p)], capture_output=True, text=True, cwd=d, check=True)
        a = np.loadtxt(pathlib.Path(d) / "dc.txt")
    vb, icv = a[:, 0], a[:, 1]
    return float(np.interp(ic, icv, vb))


def spice_s(vce: float, ic: float, f: np.ndarray):
    temp = 25 + vce * ic * RTH_JS
    vbe = find_vbe(vce, ic, temp)
    fstart, fstop, n = f[0], f[-1], len(f)
    ys = []
    with tempfile.TemporaryDirectory() as d:
        for drive in ("b", "c"):
            acb = "AC 1" if drive == "b" else ""
            acc = "AC 1" if drive == "c" else ""
            deck = f"""* ac
{model_text()}
.temp {temp}
VC c 0 DC {vce} {acc}
VB b 0 DC {vbe} {acb}
X1 c b 0 0 BFP740F
.control
op
let icq = -i(VC)
print icq
ac lin {n} {fstart} {fstop}
let i1 = -i(VB)
let i2 = -i(VC)
wrdata ac_{drive}.txt real(i1) imag(i1) real(i2) imag(i2)
.endc
.end
"""
            p = pathlib.Path(d) / f"{drive}.cir"
            p.write_text(deck)
            r = subprocess.run(["ngspice", "-b", str(p)], capture_output=True, text=True, cwd=d)
            m = re.search(r"icq = ([-0-9.e+]+)", r.stdout)
            icq = float(m.group(1)) if m else float("nan")
            a = np.loadtxt(pathlib.Path(d) / f"ac_{drive}.txt")
            fs = a[:, 0]
            i1 = a[:, 1] + 1j * a[:, 3]
            i2 = a[:, 5] + 1j * a[:, 7]
            ys.append((i1, i2))
    Y = np.zeros((len(fs), 2, 2), complex)
    Y[:, 0, 0], Y[:, 1, 0] = ys[0]
    Y[:, 0, 1], Y[:, 1, 1] = ys[1]
    z0 = 50.0
    I = np.eye(2)[None]
    S = (I - z0 * Y) @ np.linalg.inv(I + z0 * Y)
    return fs, S, vbe, icq, temp


def measured(vce, ic_ma):
    cands = sorted(S2P.glob(f"BFP740F*_VCE_{vce:.1f}V_IC_{ic_ma:g}*mA.s2p"))
    cands = [c for c in cands if re.search(rf"_IC_{ic_ma:g}(\.0)?mA", c.name)]
    if not cands:
        raise FileNotFoundError(f"no s2p for {vce} V {ic_ma} mA")
    return rf.Network(str(cands[0])), cands[0].name


def compare(vce, ic_ma, plot_dir=None):
    net, name = measured(vce, ic_ma)
    keep = net.f <= 10.0e9
    fm, sm = net.f[keep], net.s[keep]
    fl = np.linspace(fm[0], fm[-1], 400)
    fl_, Sl, vbe, icq, temp = spice_s(vce, ic_ma * 1e-3, fl)
    S = np.empty_like(sm)
    for i in range(2):
        for j in range(2):
            S[:, i, j] = np.interp(fm, fl_, Sl[:, i, j].real) + 1j * np.interp(fm, fl_, Sl[:, i, j].imag)
    fs = fm

    class _M:  # measured data restricted to <= 10 GHz
        s = sm
    net = _M
    out = {"file": name, "vbe": vbe, "icq_mA": icq * 1e3, "tj": temp}
    k915 = np.argmin(abs(fs - 0.915e9))
    for (i, j), lab in (((0, 0), "S11"), ((1, 0), "S21"), ((0, 1), "S12"), ((1, 1), "S22")):
        m, s = net.s[:, i, j], S[:, i, j]
        err = np.abs(s - m)
        out[lab] = dict(meas_915=m[k915], spice_915=s[k915],
                        maxerr_to3G=err[fs <= 3e9].max(), maxerr_to10G=err.max())
    if plot_dir:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(2, 2, figsize=(10, 7))
        for a, ((i, j), lab) in zip(ax.flat, (((0, 0), "S11"), ((1, 0), "S21"), ((0, 1), "S12"), ((1, 1), "S22"))):
            a.plot(fs / 1e9, 20 * np.log10(abs(net.s[:, i, j])), "k.", ms=3, label="measured (Infineon .s2p)")
            a.plot(fs / 1e9, 20 * np.log10(abs(S[:, i, j])), "r-", label="SPICE model (ngspice)")
            a2 = a.twinx()
            a2.plot(fs / 1e9, np.angle(net.s[:, i, j], deg=True), "b.", ms=2)
            a2.plot(fs / 1e9, np.angle(S[:, i, j], deg=True), "c-", lw=0.8)
            a2.set_ylabel("phase (deg, blue=meas, cyan=model)")
            a.set_title(f"{lab}  VCE={vce} V, IC={ic_ma} mA"); a.set_xlabel("GHz"); a.set_ylabel("dB")
            a.axvline(0.915, color="g", lw=0.5); a.grid(alpha=0.3)
        ax[0, 0].legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(pathlib.Path(plot_dir) / f"model_validation_{vce:.1f}V_{ic_ma:g}mA.png", dpi=110)
        plt.close(fig)
    return out


if __name__ == "__main__":
    args = sys.argv[1:] or ["3.0", "12", "2.0", "10", "3.0", "20", "2.5", "15"]
    pts = [(float(args[i]), float(args[i + 1])) for i in range(0, len(args), 2)]
    for vce, ic in pts:
        r = compare(vce, ic, plot_dir=ROOT / "plots")
        print(f"\n{r['file']}: VBE={r['vbe']:.4f} V, IC(op)={r['icq_mA']:.2f} mA, Tj={r['tj']:.1f} C")
        for lab in ("S11", "S21", "S12", "S22"):
            d = r[lab]
            print(f"  {lab}: meas {abs(d['meas_915']):.3f}<{np.angle(d['meas_915'],deg=True):7.1f}  "
                  f"spice {abs(d['spice_915']):.3f}<{np.angle(d['spice_915'],deg=True):7.1f}  "
                  f"max|err| <=3G {d['maxerr_to3G']:.3f}  <=10G {d['maxerr_to10G']:.3f}")
