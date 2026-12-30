#!/usr/bin/env python3
"""Time-domain oscillation check (SPICE, nonlinear model).

    stability_transient.py design_values.json  -> sim/stability_transient.json, plots/

Small-signal mu > 1 says no passive termination can make the linear 2-port
oscillate. This complements it with the nonlinear model at the real bias:
the amplifier starts from its DC operating point, a 20 ps current impulse
is injected at the base and at the collector node, and the ringing must decay.
Five terminations are tried (50/50, open or short at either port), because a
bench amplifier is often powered with a port unconnected.
Pass criterion: RMS of v(b) and v(rfout-side node) in the last 5 ns is
< 1e-3 of the RMS in the first 5 ns after the kick (60 dB decay in ~40 ns).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))

from spice_lna import dc, netlist, run  # noqa: E402

CASES = {  # name: (source termination, load termination)
    "50-50": ("RSRC rfin 0 50", "RL rfout 0 50"),
    "open_in": ("RSRC rfin 0 1e9", "RL rfout 0 50"),
    "open_out": ("RSRC rfin 0 50", "RL rfout 0 1e9"),
    "short_in": ("RSRC rfin 0 1e-3", "RL rfout 0 50"),
    "short_out": ("RSRC rfin 0 50", "RL rfout 0 1e-3"),
    "open_both": ("RSRC rfin 0 1e9", "RL rfout 0 1e9"),
}
TKICK, TSTOP, TSTEP = 1e-9, 45e-9, 4e-12


def case(p, b, op, src, load):
    kick = ("IK1 0 b PULSE(0 2m 1n 10p 10p 20p 1)\n"
            "IK2 0 nc0 PULSE(0 2m 1.5n 10p 10p 20p 1)\n")
    deck = netlist(p, bias=b, src=src, supply="DC 3.3", dtemp=op["Tj"] - 25, extra=kick)
    deck = deck.replace("RL rfout 0 50", load)
    deck += f""".options method=gear maxord=2 reltol=1e-4 abstol=1e-12 vntol=1e-7
.control
tran {TSTEP:.3e} {TSTOP:.4e} 0 {TSTEP:.3e}
linearize v(b) v(nc0)
wrdata tr.txt v(b) v(nc0)
.endc
.end
"""
    out = run(deck, files=["tr.txt"])
    a = out["tr.txt"]
    if a is None:
        raise RuntimeError(out["log"][-1500:])
    t, vb, vc = a[:, 0], a[:, 1], a[:, 3]
    res = {}
    for name, v in (("b", vb), ("nc0", vc)):
        v = v - np.median(v[(t > TSTOP - 5e-9)])
        early = np.sqrt(np.mean(v[(t > 1.6e-9) & (t < 6.6e-9)] ** 2))
        late = np.sqrt(np.mean(v[t > TSTOP - 5e-9] ** 2))
        m = t > TSTOP - 20e-9
        tu = np.linspace(t[m][0], t[m][-1], 8192)
        vu = np.interp(tu, t[m], v[m]) * np.hanning(tu.size)
        spec = np.abs(np.fft.rfft(vu)); fr = np.fft.rfftfreq(tu.size, tu[1] - tu[0])
        res[name] = dict(early_mV=1e3 * early, late_mV=1e3 * late,
                         decay_dB=20 * np.log10(late / early + 1e-30),
                         f_peak_GHz=float(fr[1 + np.argmax(spec[1:])] / 1e9))
    return t, vb, vc, res


def main(path):
    dv = json.loads(Path(path).read_text())
    p = dict(dv["params"]); p["bias"] = tuple(p["bias"])
    b = {k: dv["bias"][k] for k in ("Rsense", "R1", "R2")}
    p["Rsense"] = b["Rsense"]
    op = dc(p, bias=b)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(len(CASES), 1, figsize=(8, 2.0 * len(CASES)), sharex=True)
    allres, ok = {}, True
    for ax, (name, (src, load)) in zip(axs, CASES.items()):
        t, vb, vc, res = case(p, b, op, src, load)
        passed = all(r["decay_dB"] < -60 for r in res.values())
        ok &= passed
        allres[name] = dict(res, passed=passed)
        print(f"{name:10s}  b: {res['b']['decay_dB']:7.1f} dB   nc0: {res['nc0']['decay_dB']:7.1f} dB   "
              f"{'PASS' if passed else 'FAIL'}   f_peak {res['b']['f_peak_GHz']:.2f} / {res['nc0']['f_peak_GHz']:.2f} GHz")
        ax.plot(t * 1e9, 1e3 * (vb - vb[-1]), lw=0.7, label="v(b)")
        ax.plot(t * 1e9, 1e3 * (vc - vc[-1]), lw=0.7, label="v(nc0)")
        ax.set_ylabel("mV"); ax.set_title(f"{name}: {'decays' if passed else 'DOES NOT DECAY'}", fontsize=9)
        ax.grid(alpha=0.3)
    axs[0].legend(fontsize=8); axs[-1].set_xlabel("time (ns)")
    fig.suptitle("SIMULATED (ngspice, BFP740F GP model): impulse response from the DC operating point", fontsize=10)
    fig.tight_layout()
    (ROOT / "plots").mkdir(exist_ok=True)
    fig.savefig(ROOT / "plots" / "stability_transient.png", dpi=130)
    (ROOT / "sim" / "stability_transient.json").write_text(json.dumps(dict(cases=allres, all_pass=ok), indent=1))
    print("ALL PASS" if ok else "FAILURES")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "design_values.json")
