#!/usr/bin/env python3
"""915 MHz BFP740F LNA: RF simulation entry point. Regenerates every plot in
plots/ and the numbers quoted in Design_Report.md from design_values.json.

    .venv/bin/python RF_Simulation.py            # everything except the slow SPICE runs
    .venv/bin/python RF_Simulation.py --spice    # also P1dB / OIP3 / DC bias / transient (ngspice)
    .venv/bin/python RF_Simulation.py --mc 500   # Monte Carlo sample count (default 300)

What each result is (labels are repeated on every plot):
  MANUFACTURER DATA  Infineon BFP740F S-parameters + noise parameters (measured,
                     Touchstone, models/raw/infineon/BFP740F/s2p), Murata LQW15AN /
                     GJM15 S-parameters (measured, series mode), KOA RK73 parasitics.
  SIMULATED          nodal circuit solver (sim/circuit.py, noise-correlation
                     matrices) on those data plus PCB geometry (FD-solved GCPW,
                     via and pad models, line lengths measured from the PCB file);
                     nonlinear results from ngspice with the Infineon Gummel-Poon model.
  EXTRAPOLATED       10-20 GHz: the transistor is continued with Infineon's
                     Gummel-Poon model beyond the measured data (validated 0.03-10 GHz).
Nothing here is MEASURED. Hardware_Validation.md describes the measurements.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import skrf as rf  # noqa: E402

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "sim"))

from circuit import gamma_to_y  # noqa: E402,F401
from device import load as load_device, noise_at, s_at  # noqa: E402
from evaluate import evaluate, F_BAND  # noqa: E402
from lna import build, device_yc  # noqa: E402
from parts import pn_capacitor, pn_inductor  # noqa: E402
from rfmetrics import (available_gain_circle, delta, gamma_in, gamma_out, mu, mu_prime,  # noqa: E402
                       noise_circle, rollet_k, msg_db, stability_circles, gmax_db)

PLOTS = ROOT / "plots"
PLOTS.mkdir(exist_ok=True)
F20 = np.unique(np.concatenate([np.geomspace(30e6, 19.9e9, 400), F_BAND]))
FZ = np.linspace(800e6, 1050e6, 101)
F0 = 915e6
SRC = "SIMULATED (Infineon + Murata measured S-parameters, PCB geometry)"

# Murata tolerance codes (LQW15AN / GJM15 datasheets): absolute (nH, pF) or relative
TOL_L = {"B": ("abs", 0.1), "C": ("abs", 0.2), "D": ("abs", 0.5), "G": ("rel", 0.02),
         "H": ("rel", 0.03), "J": ("rel", 0.05)}
TOL_C = {"W": ("abs", 0.05), "B": ("abs", 0.1), "C": ("abs", 0.25), "D": ("abs", 0.5),
         "F": ("rel", 0.01), "G": ("rel", 0.02), "J": ("rel", 0.05)}


def design():
    dv = json.loads((ROOT / "design_values.json").read_text())
    p = dict(dv["params"])
    p["bias"] = tuple(p["bias"])
    p["Rsense"] = dv["bias"]["Rsense"]
    return dv, p


def db(x):
    return 20 * np.log10(np.abs(x))


def save(fig, name):
    fig.tight_layout()
    fig.savefig(PLOTS / name, dpi=140)
    plt.close(fig)
    print("  plots/" + name)


def shade_extrap(ax):
    ax.axvspan(10, 20, color="0.92", zorder=0)
    ax.text(10.3, ax.get_ylim()[0] + 0.04 * np.ptp(ax.get_ylim()), "10-20 GHz: GP model\nEXTRAPOLATED",
            fontsize=7, color="0.35")


def smith(ax):
    n = rf.Network(frequency=rf.Frequency(1, 2, 2, "GHz"), s=np.zeros((2, 1, 1)))
    n.plot_s_smith(ax=ax, draw_labels=True, show_legend=False, color="none", label="_nolegend_")


# ------------------------------------------------------------------ device level
def device_plots(p):
    """Transistor at the chosen bias (MANUFACTURER DATA): MSG/MAG, K, NFmin and
    the circles at 915 MHz with the source/load the network presents."""
    vce, ic = p["bias"]
    n, path = load_device(vce, ic)
    f = n.f[n.f <= 10e9]
    S = s_at(n, f)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].semilogx(f / 1e9, gmax_db(S), label="MSG / MAG")
    ax[0].semilogx(f / 1e9, db(S[:, 1, 0]), label="|S21|")
    ax[0].set_xlabel("GHz"); ax[0].set_ylabel("dB"); ax[0].grid(alpha=.3); ax[0].legend()
    ax[0].set_title(f"BFP740F {vce} V / {ic} mA: MANUFACTURER DATA (Infineon s2p)", fontsize=9)
    ax[1].semilogx(f / 1e9, rollet_k(S), label="K")
    ax[1].semilogx(f / 1e9, np.abs(delta(S)), label="|Delta|")
    ax[1].semilogx(f / 1e9, mu(S), label="mu")
    ax[1].axhline(1, color="k", lw=.6); ax[1].set_ylim(0, 2); ax[1].grid(alpha=.3); ax[1].legend()
    ax[1].set_xlabel("GHz"); ax[1].set_title("bare transistor: potentially unstable below ~6 GHz", fontsize=9)
    save(fig, "device_gain_stability.png")

    # circles at 915 MHz on the device plane (Q1 + emitter network as built)
    f0 = np.array([F0])
    dev = device_yc(f0, p["bias"])
    Sd = build(f0, p, device=dev, mode="device")[0].solve()
    Se = build(f0, p, device=dev, mode="embed")[0].solve().s
    gs, gl = Se[0, 0, 0], Se[0, 1, 1]
    fmin, yopt, rn = Sd.noise_params()
    gopt = (1 - yopt[0] * 50) / (1 + yopt[0] * 50)
    S0 = Sd.s
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    smith(ax)
    th = np.linspace(0, 2 * np.pi, 361)
    for nf_db in (np.round(10 * np.log10(fmin[0]), 2) + np.array([0.1, 0.25, 0.5, 1.0])):
        c, r = noise_circle(fmin[0], gopt, rn[0], 10 ** (nf_db / 10))
        ax.plot((c + r * np.exp(1j * th)).real, (c + r * np.exp(1j * th)).imag, "b", lw=.8)
        ax.text((c + r).real, c.imag, f"{nf_db:.2f}", color="b", fontsize=7)
    ga_max = 10 * np.log10(max(1e-9, abs(S0[0, 1, 0]) / abs(S0[0, 0, 1])))
    for ga in (ga_max - 1, ga_max - 3, ga_max - 6, 18.0):
        c, r = available_gain_circle(S0, 10 ** (ga / 10))
        c, r = c[0], r[0]
        if np.isfinite(r):
            ax.plot((c + r * np.exp(1j * th)).real, (c + r * np.exp(1j * th)).imag, "g", lw=.8)
            ax.text((c + r * np.exp(1j * 0.6)).real, (c + r * np.exp(1j * 0.6)).imag, f"Ga {ga:.1f}", color="g", fontsize=7)
    (cs, rs), (cl, rl) = stability_circles(S0)
    for c, r, col, lab in ((cs[0], rs[0], "r", "source stab."), (cl[0], rl[0], "m", "load stab.")):
        ax.plot((c + r * np.exp(1j * th)).real, (c + r * np.exp(1j * th)).imag, col + "--", lw=.8, label=lab)
    ax.plot(gopt.real, gopt.imag, "bo", label="Gamma_opt")
    ax.plot(gs.real, gs.imag, "ks", label="Gamma_S presented")
    ax.plot(gl.real, gl.imag, "k^", label="Gamma_L presented")
    ax.legend(fontsize=7, loc="lower left")
    ax.set_title("915 MHz, device plane (Q1 + L3||L4 + feedback):\nnoise (blue, dB) and available-gain (green, dB) circles - "
                 "SIMULATED", fontsize=8)
    save(fig, "circles_915MHz.png")
    return dict(nfmin_dev=float(10 * np.log10(fmin[0])), gopt=complex(gopt), gs=complex(gs), gl=complex(gl))


# ------------------------------------------------------------------ amplifier
def amp_plots(p):
    r = evaluate(p, f_wide=F20)
    f, S = r["f_w"], r["Sw"]
    fz = FZ
    cz = build(fz, p)[0].solve()
    Sz = cz.s
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    for (i, j), lab in (((1, 0), "S21"), ((0, 0), "S11"), ((1, 1), "S22"), ((0, 1), "S12")):
        ax[0].semilogx(f / 1e9, db(S[:, i, j]), label=lab)
        ax[1].plot(fz / 1e6, db(Sz[:, i, j]), label=lab)
    ax[0].set_ylim(-60, 25); ax[0].grid(alpha=.3, which="both"); ax[0].legend(fontsize=8); ax[0].set_xlabel("GHz")
    shade_extrap(ax[0])
    ax[0].set_title("S-parameters 30 MHz - 20 GHz: " + SRC, fontsize=8)
    ax[1].axvspan(902, 928, color="#dfe", zorder=0)
    ax[1].axhline(-15, color="r", lw=.7, ls="--"); ax[1].axhline(15, color="r", lw=.7, ls="--")
    ax[1].set_ylim(-40, 25); ax[1].grid(alpha=.3); ax[1].legend(fontsize=8); ax[1].set_xlabel("MHz")
    ax[1].set_title("800-1050 MHz (902-928 shaded; spec lines S21 > 15, S11/S22 < -15 dB)", fontsize=8)
    save(fig, "s_parameters.png")

    fig, ax = plt.subplots(1, 2, figsize=(11, 5.2))
    for k, (i, lab) in enumerate(((0, "S11 (input)"), (1, "S22 (output)"))):
        smith(ax[k])
        ax[k].plot(Sz[:, i, i].real, Sz[:, i, i].imag, lw=1.2, label="800-1050 MHz")
        m = (fz >= 902e6) & (fz <= 928e6)
        ax[k].plot(Sz[m, i, i].real, Sz[m, i, i].imag, "r", lw=3, label="902-928 MHz")
        ax[k].set_title(lab + " - SIMULATED", fontsize=9); ax[k].legend(fontsize=7, loc="lower left")
    save(fig, "smith_s11_s22.png")

    zin = 50 * (1 + Sz[:, 0, 0]) / (1 - Sz[:, 0, 0])
    zout = 50 * (1 + Sz[:, 1, 1]) / (1 - Sz[:, 1, 1])
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(fz / 1e6, zin.real, "C0", label="Re Zin"); ax.plot(fz / 1e6, zin.imag, "C0--", label="Im Zin")
    ax.plot(fz / 1e6, zout.real, "C1", label="Re Zout"); ax.plot(fz / 1e6, zout.imag, "C1--", label="Im Zout")
    ax.axvspan(902, 928, color="#dfe", zorder=0); ax.axhline(50, color="k", lw=.5)
    ax.set_xlabel("MHz"); ax.set_ylabel("ohm"); ax.grid(alpha=.3); ax.legend(fontsize=8)
    ax.set_title("Input / output impedance (other port in 50 ohm) - SIMULATED", fontsize=9)
    save(fig, "zin_zout.png")

    nf = cz.nf50_db()
    nfmin = 10 * np.log10(cz.noise_params()[0])
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(fz / 1e6, nf, label="NF (50 ohm source)")
    ax.plot(fz / 1e6, nfmin, "--", label="NFmin of the whole amplifier")
    ax.axvspan(902, 928, color="#dfe", zorder=0); ax.axhline(2.0, color="r", ls="--", lw=.7, label="spec 2 dB")
    ax.set_ylim(0, 3); ax.grid(alpha=.3); ax.legend(fontsize=8); ax.set_xlabel("MHz"); ax.set_ylabel("dB")
    ax.set_title("Noise figure - SIMULATED (Infineon noise parameters, lossy Murata parts, PCB)", fontsize=9)
    save(fig, "noise_figure.png")

    fig, ax = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    Sw = r["Sw"]
    ax[0].semilogx(f / 1e9, mu(Sw), label="mu (source)")
    ax[0].semilogx(f / 1e9, mu_prime(Sw), label="mu' (load)")
    ax[0].semilogx(f / 1e9, rollet_k(Sw), label="K", alpha=.7)
    ax[0].semilogx(f / 1e9, np.abs(delta(Sw)), label="|Delta|", alpha=.7)
    ax[0].axhline(1, color="k", lw=.7); ax[0].set_ylim(0, 3); ax[0].grid(alpha=.3, which="both")
    ax[0].legend(fontsize=8, ncol=4)
    ax[0].set_title(f"Port stability 30 MHz - 20 GHz: min mu {mu(Sw).min():.3f}, min mu' {mu_prime(Sw).min():.3f}, "
                    f"min K {rollet_k(Sw).min():.3f}, max |Delta| {np.abs(delta(Sw)).max():.3f} - SIMULATED", fontsize=8)
    shade_extrap(ax[0])
    ax[1].semilogx(f / 1e9, r["loop_in"], label="|Gamma_S Gamma_in| at Q1")
    ax[1].semilogx(f / 1e9, r["loop_out"], label="|Gamma_L Gamma_out| at Q1")
    ax[1].axhline(1, color="r", lw=.7); ax[1].set_ylim(0, 1.2); ax[1].grid(alpha=.3, which="both")
    ax[1].legend(fontsize=8); ax[1].set_xlabel("GHz")
    ax[1].set_title("Internal loop check at the transistor plane (< 1: no oscillation with the network as built)", fontsize=8)
    shade_extrap(ax[1])
    save(fig, "stability.png")
    k = np.argmin(np.abs(F_BAND - F0))
    return dict(
        s21_band=[float(r["s21"].min()), float(r["s21"].max())], s11_max=float(r["s11"].max()),
        s22_max=float(r["s22"].max()), s12_band=float(r["s12"].max()), nf_band_max=float(r["nf"].max()),
        nf_915=float(r["nf"][k]), mu_min=float(min(mu(Sw).min(), mu_prime(Sw).min())),
        mu_min_f_GHz=float(f[np.argmin(np.minimum(mu(Sw), mu_prime(Sw)))] / 1e9),
        mu_min_le10=float(np.minimum(mu(Sw), mu_prime(Sw))[f <= 10e9].min()),
        k_min=float(rollet_k(Sw).min()), delta_max=float(np.abs(delta(Sw)).max()),
        loop_max=float(max(r["loop_in"].max(), r["loop_out"].max())), eta_min=float(r["eta"].min()),
        p1db_proxy=float(r["p1db_proxy"].min()),
        zin_915=complex(zin[np.argmin(abs(fz - F0))]), zout_915=complex(zout[np.argmin(abs(fz - F0))]))


# ------------------------------------------------------------------ Monte Carlo
def tolerance_factors(dv, rng):
    t = {}
    refmap = {"C1": "C1", "C2": "C2", "C3": "C3", "C4": "C4", "C5": "Cf", "C6": "Ch",
              "L1": "L1", "L2": "L2", "L3": "Le0", "L4": "Le1"}
    p = dv["params"]
    for ref, lab in refmap.items():
        key = {"Le0": "Le", "Le1": "Le"}.get(lab, lab)
        v = float(p[key])
        code = dv["refs"][ref]["tol"]
        kind, x = (TOL_L if ref.startswith("L") else TOL_C)[code]
        dx = rng.uniform(-1, 1) * (x if kind == "abs" else x * v)
        t[lab] = (v + dx) / v
    for lab in ("Rf", "Rh", "Rbf", "Rs", "Rsense"):
        t[lab] = 1 + rng.uniform(-0.01, 0.01)
    t["via"] = rng.uniform(0.7, 2.0)          # via inductance: drill / plating / model
    t["pad"] = rng.uniform(0.7, 1.3)          # pad capacitance: mask, etch
    t["z0"] = rng.uniform(0.93, 1.07)         # JLC impedance tolerance +-7 % (FD +-RSS, sim/gcpw)
    return t


def monte_carlo(dv, p, n):
    rng = np.random.default_rng(915)
    fw = np.unique(np.concatenate([np.geomspace(30e6, 19.9e9, 160), F_BAND]))
    rows = []
    for i in range(n):
        t = tolerance_factors(dv, rng)
        r = evaluate(dict(p, tol=t), f_wide=fw)
        rows.append([r["s21"].min(), r["s21"].max(), r["s11"].max(), r["s22"].max(), r["nf"].max(),
                     np.minimum(r["mu_w"], 9).min(), max(r["loop_in"].max(), r["loop_out"].max())])
        if (i + 1) % 50 == 0:
            print(f"  Monte Carlo {i + 1}/{n}", flush=True)
    a = np.array(rows)
    names = ["S21 min", "S21 max", "S11 max", "S22 max", "NF max", "min mu (to 20 GHz)", "max loop"]
    specs = [(15, None), (None, 20), (None, -15), (None, -15), (None, 2.0), (1.0, None), (None, 1.0)]
    fig, axs = plt.subplots(2, 4, figsize=(14, 6))
    stats = {}
    for k, (ax, nm, (lo, hi)) in enumerate(zip(axs.flat, names, specs)):
        ax.hist(a[:, k], bins=30, color="C0")
        for v in (lo, hi):
            if v is not None:
                ax.axvline(v, color="r", ls="--")
        ok = np.ones(len(a), bool)
        if lo is not None:
            ok &= a[:, k] > lo
        if hi is not None:
            ok &= a[:, k] < hi
        stats[nm] = dict(mean=float(a[:, k].mean()), p1=float(np.percentile(a[:, k], 1)),
                         p99=float(np.percentile(a[:, k], 99)), yield_pct=float(100 * ok.mean()))
        ax.set_title(f"{nm}: yield {100 * ok.mean():.1f} %", fontsize=9)
    allok = (a[:, 0] > 15) & (a[:, 1] < 20) & (a[:, 2] < -15) & (a[:, 3] < -15) & (a[:, 4] < 2) & (a[:, 5] > 1)
    axs.flat[-1].axis("off")
    axs.flat[-1].text(0.05, 0.5, f"{n} samples, uniform within\nMurata tolerance codes,\nresistors 1 %, vias x0.7-2,\n"
                      f"pads +-30 %, Z0 +-7 %\n\nall specs met: {100 * allok.mean():.1f} %", fontsize=10)
    fig.suptitle("Monte Carlo tolerance analysis (902-928 MHz; stability to 20 GHz) - SIMULATED", fontsize=10)
    save(fig, "monte_carlo.png")
    stats["all_specs_yield_pct"] = float(100 * allok.mean())
    return stats


def sensitivity(dv, p):
    """One-at-a-time sensitivity: each part at its tolerance limit."""
    out = {}
    base = evaluate(p)
    for ref, lab in (("C1", "C1"), ("L1", "L1"), ("C2", "C2"), ("L2", "L2"), ("L3", "Le0"), ("C5", "Cf"),
                     ("C6", "Ch"), ("C3", "C3"), ("C4", "C4")):
        key = {"Le0": "Le"}.get(lab, lab)
        v = float(dv["params"][key]); code = dv["refs"][ref]["tol"]
        kind, x = (TOL_L if ref.startswith("L") else TOL_C)[code]
        d = x if kind == "abs" else x * v
        row = {}
        for sgn in (-1, 1):
            t = {lab: (v + sgn * d) / v}
            if lab == "Le0":
                t["Le1"] = t["Le0"]
            r = evaluate(dict(p, tol=t))
            row["+" if sgn > 0 else "-"] = dict(dS21=float(r["s21"].mean() - base["s21"].mean()),
                                                S11=float(r["s11"].max()), S22=float(r["s22"].max()),
                                                dNF=float(r["nf"].max() - base["nf"].max()))
        out[f"{ref} ({v:g} {code})"] = row
    return out


# ------------------------------------------------------------------ SPICE results
def spice_plots(dv):
    import subprocess
    py = sys.executable
    subprocess.run([py, str(ROOT / "sim/large_signal.py"), str(ROOT / "design_values.json")], check=True)
    subprocess.run([py, str(ROOT / "sim/bias_analysis.py"), str(ROOT / "design_values.json")], check=True)
    subprocess.run([py, str(ROOT / "sim/stability_transient.py"), str(ROOT / "design_values.json")], check=True)


def large_signal_plot():
    fn = ROOT / "sim/large_signal_design_values.json"
    if not fn.exists():
        return None
    d = json.loads(fn.read_text())
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for key, lab in (("p1db_servo", "servo-settled (CW)"), ("p1db_frozen", "bias frozen (pulsed)")):
        rows = d[key]["rows"]
        ax[0].plot([r["pin"] for r in rows], [r["pout"] for r in rows], "o-", label=f"{lab}: OP1dB {d[key]['OP1dB']:.2f} dBm"
                   if d[key]["OP1dB"] else lab)
        ax[1].plot([r["pin"] for r in rows], [r["dg"] for r in rows], "o-", label=lab)
    g0 = d["p1db_servo"]["rows"][0]["gain"]
    x = np.linspace(-40, -4, 10)
    ax[0].plot(x, x + g0, "k:", lw=.8, label="linear")
    ax[0].set_xlabel("Pin (dBm)"); ax[0].set_ylabel("Pout (dBm)"); ax[0].grid(alpha=.3); ax[0].legend(fontsize=8)
    ax[0].set_title("915 MHz compression - SIMULATED (ngspice, Infineon GP model, active bias)", fontsize=8)
    ax[1].axhline(-1, color="r", ls="--"); ax[1].set_xlabel("Pin (dBm)"); ax[1].set_ylabel("gain change (dB)")
    ax[1].grid(alpha=.3); ax[1].legend(fontsize=8)
    tt = d["two_tone"]
    ax[1].set_title(f"gain compression vs Pin (1 dB line dashed) | two-tone 915 +/- 2.5 MHz: "
                    f"OIP3 {d['OIP3']:.1f} dBm, IM3 slope {d['im3_slope']:.2f}", fontsize=8)
    save(fig, "large_signal.png")
    return dict(OP1dB_servo=d["p1db_servo"]["OP1dB"], OP1dB_frozen=d["p1db_frozen"]["OP1dB"],
                IP1dB_servo=d["p1db_servo"]["IP1dB"], OIP3=d["OIP3"], im3_slope=d["im3_slope"], op=d["op"], two_tone=tt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spice", action="store_true")
    ap.add_argument("--mc", type=int, default=300)
    a = ap.parse_args()
    dv, p = design()
    print("device plots")
    res = dict(device=device_plots(p))
    print("amplifier plots")
    res["amp"] = amp_plots(p)
    print("sensitivity")
    res["sensitivity"] = sensitivity(dv, p)
    print("Monte Carlo")
    res["monte_carlo"] = monte_carlo(dv, p, a.mc)
    if a.spice:
        print("SPICE (P1dB, OIP3, DC bias, transient stability)")
        spice_plots(dv)
    res["large_signal"] = large_signal_plot()
    for fn, key in (("sim/bias_result.json", "bias"), ("sim/stability_transient.json", "transient")):
        if (ROOT / fn).exists():
            res[key] = json.loads((ROOT / fn).read_text()).get("summary") or json.loads((ROOT / fn).read_text())
    (ROOT / "sim/results.json").write_text(json.dumps(res, indent=1, default=str))
    print("wrote sim/results.json")


if __name__ == "__main__":
    main()
