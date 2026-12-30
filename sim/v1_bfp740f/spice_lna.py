"""ngspice netlist of the complete LNA (RF path + active bias) built on the
Infineon BFP740F Gummel-Poon model (validated against measured S-parameters
by spice_validate.py) and the NXP BC857B model (stand-in for each half of the
BCM857BS matched pair).

Passive parts are equivalent circuits fitted to the Murata measured data:
  inductor:  (L + R) || Cp     L from 50-100 MHz, R from Re Z at 915 MHz,
                               Cp from the first self-resonance
  capacitor: C + ESL + ESR     C from the lowest frequency, ESL from SRF
  resistor:  KOA RK73 0402 (R + 0.7 nH) || 30 fF
Lines are lumped LC ladders with the solved GCPW Z0 / eps_eff.

Analyses used by RF_Simulation.py:
  dc(...)        operating point vs temperature / hFE spread / supply
  ac_s(...)      S-parameters from AC runs (consistency with the Python model)
  pout_tone(...) single-tone transient -> output fundamental (P1dB sweep)
  two_tone(...)  two-tone transient -> IM3 (OIP3)
  startup(...)   supply ramp with 50 ohm ports and no RF -> spectrum
"""
from __future__ import annotations

import functools
import pathlib
import re
import subprocess
import tempfile

import numpy as np

from lna import (C_PAD, L_VIA, LINE, LINE_E, LINE_FB, LINE_RF32_MASK, LINE_RF32_OPEN, LAUNCH, LAUNCH_LEN,
                 DEFAULT, mm, _ls)
from parts import z_capacitor, z_inductor

ROOT = pathlib.Path(__file__).resolve().parents[1]
BFP_MDL = ROOT / "models/raw/infineon/BFP740F/spice/BFP740F.mdl"
PNP_LIB = ROOT / "models/raw/ltspice_lib/BC857B_NXP.lib"
C_LIGHT = 299792458.0
RTH_JS = 300.0          # K/W, BFP740F datasheet
RTH_SA = 150.0          # K/W, ASSUMED solder point -> ambient for a small 4-layer board

BIAS_DEFAULT = dict(Vcc=3.3, R1=10.0e3, R2=43.2e3, Rsense=43.0, Rbf=62.0)


@functools.lru_cache(maxsize=None)
def fit_inductor(L_nH, series="80"):
    f = np.geomspace(50e6, 20e9, 4000)
    z = z_inductor(L_nH, f, series)
    L = z[0].imag / (2 * np.pi * f[0])
    i915 = np.argmin(abs(f - 915e6))
    R = z[i915].real
    # first sign change of Im Z = self-resonance
    k = np.where(np.diff(np.sign(z.imag)) < 0)[0]
    srf = f[k[0]] if len(k) else 20e9
    Cp = 1 / ((2 * np.pi * srf) ** 2 * L)
    return L, R, Cp, srf


@functools.lru_cache(maxsize=None)
def fit_capacitor(C_pF):
    f = np.geomspace(100e6, 20e9, 4000)
    z = z_capacitor(C_pF, f)
    C = -1 / (2 * np.pi * f[0] * z[0].imag)
    i915 = np.argmin(abs(f - 915e6))
    esr = z[i915].real
    k = np.where(np.diff(np.sign(z.imag)) > 0)[0]
    srf = f[k[0]] if len(k) else 20e9
    esl = 1 / ((2 * np.pi * srf) ** 2 * C)
    return C, esl, esr, srf


def model_text(dtemp=0.0):
    t = BFP_MDL.read_bytes().decode("latin-1").encode("ascii", "replace").decode()
    if dtemp:
        t = re.sub(r"^(Q1 11 22 33 55 M_BFP740F)", rf"\1 dtemp={dtemp:.3f}", t, flags=re.M)
    return t


F_LOSS = 15e9


class Net:
    def __init__(self):
        self.lines = []
        self.n = 0

    def uid(self, p):
        self.n += 1
        return f"{p}{self.n}"

    def L(self, a, b, L_nH, series="80"):
        L, R, Cp, _ = fit_inductor(L_nH, series)
        m = self.uid("x")
        self.lines += [f"L{m} {a} {m} {L:.6e}", f"R{m} {m} {b} {R:.5f}", f"C{m} {a} {b} {Cp:.4e}"]

    def C(self, a, b, C_pF):
        C, esl, esr, _ = fit_capacitor(C_pF)
        m = self.uid("y")
        self.lines += [f"C{m} {a} {m}a {C:.5e}", f"L{m} {m}a {m}b {esl:.4e}", f"R{m} {m}b {b} {esr:.5f}"]

    def Cideal(self, a, b, C, esl=0.5e-9, esr=0.05):
        m = self.uid("d")
        self.lines += [f"C{m} {a} {m}a {C:.4e}", f"L{m} {m}a {m}b {esl:.3e}", f"R{m} {m}b {b} {esr}"]

    def R(self, a, b, R):
        m = self.uid("r")
        self.lines += [f"R{m} {a} {m} {R}", f"L{m} {m} {b} 0.7n", f"C{m} {a} {b} 30f"]

    def via(self, a, n):
        m = self.uid("v")
        self.lines.append(f"L{m} {a} 0 {L_VIA / n:.4e}")

    def pad(self, a, n=1):
        m = self.uid("p")
        self.lines.append(f"C{m} {a} 0 {C_PAD * n:.4e}")

    def tl(self, a, b, length_mm, line=None):
        """GCPW as a ladder of lumped T sections (<= 0.5 mm each, L = Z0 TD,
        C = TD / Z0). ngspice's ideal T element with ps delays stalls the
        transient solver; at 915 MHz these lines are < lambda/30, so the
        ladder is accurate (checked against the Python TL model in ac_s)."""
        if length_mm <= 0:
            m = self.uid("s")
            self.lines.append(f"R{m} {a} {b} 1e-4")
            return
        line = line or LINE
        nsec = max(1, int(np.ceil(length_mm / 0.5)))
        td = length_mm / nsec * mm * np.sqrt(line.eeff) / C_LIGHT
        Ls, Cs = line.z0 * td, td / line.z0
        prev = a
        for k in range(nsec):
            m = self.uid("t")
            nxt = b if k == nsec - 1 else f"{m}o"
            # dielectric loss: series R on the shunt C gives tan(delta) = w R C,
            # equal to the laminate's 0.02 at F_LOSS and proportionally less
            # below (under-estimates loss at 915 MHz, which is negligible
            # there). Without it the ladders are lossless and form artificial
            # high-Q resonances above 10 GHz (see Design_Report, stability).
            rl = line.tand / (2 * np.pi * F_LOSS * Cs)
            self.lines += [f"L{m}a {prev} {m}m {Ls / 2:.4e}", f"C{m} {m}m {m}g {Cs:.4e}",
                           f"R{m}g {m}g 0 {rl:.4f}", f"L{m}b {m}m {nxt} {Ls / 2:.4e}"]
            prev = nxt


def netlist(p, bias=None, hfe_scale=1.0, temp=25.0, src="", extra="", supply="DC", dtemp=0.0):
    """Return the netlist body. `src` drives node rfin through 50 ohm."""
    p = dict(DEFAULT, **p)
    b = dict(BIAS_DEFAULT, **(bias or {}))
    n = Net()

    def rf_line(a, b_, length_mm, open_mm):
        # connector line; with p['rf32'] 0.32 mm, mask opened over open_mm (as lna.py)
        if not p.get("rf32"):
            return n.tl(a, b_, length_mm)
        m = a + "_rfm"
        n.tl(a, m, max(length_mm - open_mm, 1e-3), LINE_RF32_MASK)
        n.tl(m, b_, open_mm, LINE_RF32_OPEN)
    # ---- input
    if p.get("launch", True):
        n.tl("rfin", "lin", LAUNCH_LEN, LAUNCH)
        rf_line("lin", "c1a", p["len_in"], p.get("len_in_open", 0))
    else:
        rf_line("rfin", "c1a", p["len_in"], p.get("len_in_open", 0))
    n.pad("c1a")
    n.C("c1a", "c1b", p["C1"]); n.pad("c1b")
    n.tl("c1b", "nb0", _ls(p, "len_short_a"))
    l1a = "nb0"
    if p.get("stub_l1"):
        l1a = "l1s"; n.tl("nb0", l1a, p["stub_l1"])
    n.L(l1a, "l1g", p["L1"]); n.pad(l1a); n.pad("l1g")
    n.tl("l1g", "nbb", 0.4)
    n.C("nbb", "c3g", p["C3"]); n.pad("nbb"); n.via("c3g", p["vias_shunt"])
    n.R("nbb", "nbs", p["Rbf"])
    n.Cideal("nbs", "0", 100e-9)
    n.tl("nb0", "b", _ls(p, "len_short_b"))
    # ---- transistor (pins C B E1 E2) and emitter network
    n.lines.append("XQ1 c b e e BFP740F")
    if p["Le"] in (0, None):
        n.via("e", 2 * p["vias_emitter"])
    else:
        for k in range(p["Le_n"]):
            ek = "e"
            if p.get("len_e"):
                ek = f"el{k}"; n.tl("e", ek, p["len_e"], LINE_E)
            n.L(ek, f"e{k}", p["Le"]); n.pad(f"e{k}"); n.via(f"e{k}", p["vias_emitter"])
    # ---- output
    if p["Rs"]:
        if p.get("Ls"):
            n.L("c", "nc0", p["Ls"])          # inductor across Rs
        ca, cb = "c", "nc0"
        if p.get("len_c_rs"):
            ca = "crs"; n.tl("c", ca, p["len_c_rs"])
        if p.get("len_rs_nc0"):
            cb = "rsn"; n.tl(cb, "nc0", p["len_rs_nc0"])
        n.R(ca, cb, p["Rs"]); n.pad(ca); n.pad(cb)
    else:
        n.tl("c", "nc0", 0)
    l2a = "nc0"
    if p.get("stub_l2"):
        l2a = "l2s"; n.tl("nc0", l2a, p["stub_l2"])
    n.L(l2a, "l2g", p["L2"]); n.pad(l2a); n.pad("l2g")
    if p["Rp"]:
        n.R("nc0", "l2g", p["Rp"])
    n.tl("l2g", "ncc", 0.4)
    n.C("ncc", "c4g", p["C4"]); n.pad("ncc"); n.via("c4g", p["vias_shunt"])
    n.R("ncc", "vcc", p["Rsense"])
    n.Cideal("vcc", "0", 100e-9); n.Cideal("vcc", "0", 1e-6, 0.6e-9, 0.02)
    if p.get("Rh"):
        sn = "nc0"
        if p.get("len_snub"):
            sn = "snt"; n.tl("nc0", sn, p["len_snub"])
        if p.get("stub_rh"):
            n.tl(sn, "snr", p["stub_rh"]); sn = "snr"
        n.R(sn, "snm", p["Rh"]); n.pad(sn); n.pad("snm")
        n.C("snm", "snv", p["Ch"]); n.via("snv", 1)
    if p.get("Rf"):
        n.tl("nc0", "fb0", p["len_fb_a"]); n.pad("fb0")
        n.R("fb0", "fb1", p["Rf"]); n.pad("fb1")
        n.tl("fb1", "fb2", p["len_fb_b"], LINE_FB); n.pad("fb2")
        n.C("fb2", "fb3", p["Cf"]); n.pad("fb3")
        n.tl("fb3", "nb0", p["len_fb_c"])
    if p.get("Rh") and p.get("len_snub"):
        n.tl("snt", "c2a", max(_ls(p, "len_short_out") - p["len_snub"], 0.0))
    else:
        n.tl("nc0", "c2a", _ls(p, "len_short_out"))
    n.C("c2a", "c2b", p["C2"]); n.pad("c2a"); n.pad("c2b")
    if p.get("launch", True):
        rf_line("c2b", "lout", p["len_out"], p.get("len_out_open", 0))
        n.tl("lout", "rfout", LAUNCH_LEN, LAUNCH)
    else:
        rf_line("c2b", "rfout", p["len_out"], p.get("len_out_open", 0))
    n.lines.append("RL rfout 0 50")
    # ---- active bias: Q2A diode-connected reference, Q2B servo (BCM857BS)
    n.lines += [
        f"VSUP vsup 0 {supply}",
        "RFILT vsup vcc 0.1",                  # supply filter element (ferrite DC resistance)
        f"R1 vcc e2a {b['R1']}",
        "Q2A r r e2a BC857B",
        f"R2 r 0 {b['R2']}",
        "Q2B nbs r ncc BC857B",                # collector drives the base feed (C5 node)
    ]
    # the servo's emitter connects at ncc (collector side of Rsense) -> senses Ic
    body = "\n".join(n.lines)
    # hFE spread of Q1: scale BF up and ISE down by the same factor
    mdl = model_text(dtemp)
    if hfe_scale != 1.0:
        mdl = re.sub(r"(\+\s*BF\s*=\s*)([\d.Ee+-]+)", lambda m: f"{m.group(1)}{float(m.group(2)) * hfe_scale:.5g}", mdl)
        mdl = re.sub(r"(\+\s*ISE\s*=\s*)([\d.Ee+-]+)", lambda m: f"{m.group(1)}{float(m.group(2)) / hfe_scale:.5g}", mdl)
    return f"""* 915 MHz BFP740F LNA
{mdl}
.include {PNP_LIB}
.temp {temp}
{body}
{src or "RSRC rfin 0 50"}
{extra}
"""


def run(deck, files=()):
    with tempfile.TemporaryDirectory() as d:
        pth = pathlib.Path(d) / "deck.cir"
        pth.write_text(deck)
        r = subprocess.run(["ngspice", "-b", str(pth)], capture_output=True, text=True, cwd=d)
        out = {"log": r.stdout + r.stderr}
        for fn in files:
            fp = pathlib.Path(d) / fn
            out[fn] = np.loadtxt(fp) if fp.exists() else None
        return out


def dc(p, bias=None, hfe_scale=1.0, temp=25.0, vcc=3.3, self_heat=True):
    """Operating point. Self-heating of Q1: Tj = Ta + P*(RthJS + RthSA), iterated."""
    p = dict(DEFAULT, **p)
    dtemp = 0.0
    for _ in range(4):
        deck = netlist(p, bias=bias, hfe_scale=hfe_scale, temp=temp,
                       supply=f"DC {vcc}", dtemp=dtemp)
        deck += """.control
op
print v(c) v(b) v(e) v(ncc) v(nbs) v(nbb) v(r) v(vcc) v(e2a)
.endc
.end
"""
        out = run(deck)
        v = {k.lower(): float(x) for k, x in re.findall(r"^(v\(\w+\)) = ([-\d.eE+]+)", out["log"], re.M)}
        if "v(c)" not in v:
            raise RuntimeError(out["log"][-2000:])
        b = dict(BIAS_DEFAULT, **(bias or {}))
        i_rs = (v["v(vcc)"] - v["v(ncc)"]) / p["Rsense"]
        ib = (v["v(nbs)"] - v["v(nbb)"]) / p["Rbf"]
        ic = i_rs - ib            # Q2B emitter current ~= its collector current = Ib(Q1)
        vce = v["v(c)"] - v["v(e)"]
        pdc = vce * ic
        new = pdc * (RTH_JS + RTH_SA) if self_heat else 0.0
        done = abs(new - dtemp) < 0.05
        dtemp = new
        if done:
            break
    i1 = (v["v(vcc)"] - v["v(e2a)"]) / b["R1"]
    return dict(v, Ic_mA=ic * 1e3, Ib_uA=ib * 1e6, hFE=ic / ib, I1_uA=i1 * 1e6,
                VCE=vce, P_mW=pdc * 1e3, Tj=temp + dtemp, I_total_mA=(i_rs + i1) * 1e3)


# ------------------------------------------------------------ large signal
F0 = 915e6


def _tran_deck(p, src, tstop, tstart, servo_vnbs=None, bias=None, extra_save="", dtemp=0.0, tstep=2e-12,
               vcc=3.3, temp=25.0, hfe_scale=1.0):
    deck = netlist(p, bias=bias, src=src, supply=f"DC {vcc}", dtemp=dtemp, temp=temp, hfe_scale=hfe_scale)
    if servo_vnbs is not None:
        # servo settled: replace Q2B's drive with a fixed source at its output node
        deck = deck.replace("Q2B nbs r ncc BC857B", f"VSERVO nbs 0 DC {servo_vnbs:.6f}")
    deck += f""".options method=gear maxord=2 reltol=1e-4 abstol=1e-12 vntol=1e-7
.control
tran {tstep:.3e} {tstop:.4e} {tstart:.4e} {tstep:.3e}
linearize v(rfout) v(vcc) v(ncc) {extra_save}
wrdata tr.txt v(rfout) v(vcc) v(ncc) {extra_save}
.endc
.end
"""
    return deck


def _fund(t, v, f):
    """Complex amplitude at f by projection over an integer number of periods."""
    T = 1 / f
    n = int((t[-1] - t[0]) / T)
    m = t >= t[-1] - n * T
    tt, vv = t[m], v[m]
    return 2 * np.trapezoid(vv * np.exp(-2j * np.pi * f * tt), tt) / (tt[-1] - tt[0])


def tone(p, pin_dbm, servo=False, op=None, bias=None, f=F0, vcc=3.3, temp=25.0, hfe_scale=1.0):
    """Single tone; returns Pout (dBm) at f, 2f, 3f and the average Rsense current."""
    amp = np.sqrt(8 * 50 * 10 ** (pin_dbm / 10) * 1e-3)
    src = f"VS src 0 SIN(0 {amp:.6e} {f})\nRSRC src rfin 50"
    op = op or dc(p, bias=bias, vcc=vcc, temp=temp, hfe_scale=hfe_scale)
    tstart, tstop = 30e-9, 50e-9
    rs = p.get("Rsense", DEFAULT["Rsense"])

    def sim(vnbs):
        out = run(_tran_deck(p, src, tstop, tstart, vnbs, bias, dtemp=op["Tj"] - temp, vcc=vcc, temp=temp,
                             hfe_scale=hfe_scale), files=["tr.txt"])
        a = out["tr.txt"]
        if a is None:
            raise RuntimeError(out["log"][-1500:])
        t = a[:, 0]
        vo, v_cc, v_ncc = a[:, 1], a[:, 3], a[:, 5]
        T = 1 / f
        n = int((t[-1] - t[0]) / T); m = t >= t[-1] - n * T
        irs = np.trapezoid((v_cc[m] - v_ncc[m]) / rs, t[m]) / (t[m][-1] - t[m][0])
        return t, vo, irs

    if not servo:
        t, vo, irs = sim(None)
    else:
        target = (op["v(vcc)"] - op["v(ncc)"]) / rs
        v0 = op["v(nbs)"]
        x = [v0, v0 - 0.01]
        y = []
        for xi in x:
            y.append(sim(xi)[2] - target)
        for _ in range(6):
            if abs(y[-1]) < 2e-5:
                break
            xn = x[-1] - y[-1] * (x[-1] - x[-2]) / (y[-1] - y[-2])
            x.append(xn)
            y.append(sim(xn)[2] - target)
        t, vo, irs = sim(x[-1])
    res = {}
    for k in (1, 2, 3):
        a = _fund(t, vo, k * f)
        res[f"P{k}f_dBm"] = 10 * np.log10(abs(a) ** 2 / (2 * 50) / 1e-3 + 1e-30)
    res["Irs_mA"] = irs * 1e3
    return res


def two_tone(p, pin_dbm_each, df=5e6, servo=False, op=None, bias=None):
    """Two equal tones at F0 -/+ df/2; returns Pout of a fundamental and the IM3 products."""
    f1, f2 = F0 - df / 2, F0 + df / 2
    amp = np.sqrt(8 * 50 * 10 ** (pin_dbm_each / 10) * 1e-3)
    src = (f"VS1 s1 0 SIN(0 {amp:.6e} {f1})\nVS2 src s1 SIN(0 {amp:.6e} {f2})\nRSRC src rfin 50")
    op = op or dc(p, bias=bias)
    T = 1 / df
    tstart = 30e-9
    tstop = tstart + T
    out = run(_tran_deck(p, src, tstop, tstart, op["v(nbs)"] if servo else None, bias,
                         dtemp=op["Tj"] - 25, tstep=4e-12), files=["tr.txt"])
    a = out["tr.txt"]
    if a is None:
        raise RuntimeError(out["log"][-1500:])
    t, vo = a[:, 0], a[:, 1]
    def P(fx):
        T = (t[-1] - t[0])
        amp_ = 2 * np.trapezoid(vo * np.exp(-2j * np.pi * fx * t), t) / T
        return 10 * np.log10(abs(amp_) ** 2 / 100 / 1e-3 + 1e-30)
    return dict(P_f1=P(f1), P_f2=P(f2), P_im3_lo=P(2 * f1 - f2), P_im3_hi=P(2 * f2 - f1))


def ac_s(p, f, bias=None, op=None):
    """2-port S-parameters (50 ohm) from two AC runs around the true operating
    point (servo active). Port 1 = rfin, port 2 = rfout."""
    op = op or dc(p, bias=bias)
    S = np.zeros((len(f), 2, 2), complex)
    for drive in (1, 2):
        if drive == 1:
            src = "VS src 0 DC 0 AC 1\nRSRC src rfin 50"
            deck = netlist(p, bias=bias, src=src, supply="DC 3.3", dtemp=op["Tj"] - 25)
        else:
            deck = netlist(p, bias=bias, src="RSRC rfin 0 50", supply="DC 3.3", dtemp=op["Tj"] - 25)
            deck = deck.replace("RL rfout 0 50", "VS2 src2 0 DC 0 AC 1\nRL src2 rfout 50")
        deck += f""".control
ac lin {len(f)} {f[0]} {f[-1]}
wrdata ac.txt v(rfin) v(rfout)
.endc
.end
"""
        out = run(deck, files=["ac.txt"])
        a = out["ac.txt"]
        if a is None:
            raise RuntimeError(out["log"][-1500:])
        vin = a[:, 1] + 1j * a[:, 2]
        vout = a[:, 4] + 1j * a[:, 5]
        if drive == 1:
            S[:, 0, 0] = 2 * vin - 1
            S[:, 1, 0] = 2 * vout
        else:
            S[:, 1, 1] = 2 * vout - 1
            S[:, 0, 1] = 2 * vin
    return np.linspace(f[0], f[-1], len(f)), S


E24 = [10, 11, 12, 13, 15, 16, 18, 20, 22, 24, 27, 30, 33, 36, 39, 43, 47, 51, 56, 62, 68, 75, 82, 91]
E96 = [100, 102, 105, 107, 110, 113, 115, 118, 121, 124, 127, 130, 133, 137, 140, 143, 147, 150, 154,
       158, 162, 165, 169, 174, 178, 182, 187, 191, 196, 200, 205, 210, 215, 221, 226, 232, 237, 243,
       249, 255, 261, 267, 274, 280, 287, 294, 301, 309, 316, 324, 332, 340, 348, 357, 365, 374, 383,
       392, 402, 412, 422, 432, 442, 453, 464, 475, 487, 499, 511, 523, 536, 549, 562, 576, 590, 604,
       619, 634, 649, 665, 681, 698, 715, 732, 750, 768, 787, 806, 825, 845, 866, 887, 909, 931, 953, 976]


def eseries(v, series):
    dec = 10 ** np.floor(np.log10(v))
    vals = np.array(series, float) / (10 if len(series) == 24 else 100)
    return float(vals[np.argmin(abs(vals * dec - v))] * dec)


def design_bias(p, ic_target_mA, v_rs=0.5, i1=50e-6, vcc=3.3):
    """Pick Rsense (E24) for ~v_rs drop, R2 (E96) for ~i1 reference current,
    then R1 (E96) by SPICE so that Ic(Q1) lands closest to the target."""
    ic = ic_target_mA * 1e-3
    rs = eseries(v_rs / ic, E24)
    r2 = eseries((vcc - 0.62 - ic * rs) / i1, E96)
    q = dict(p, Rsense=rs)
    best = None
    r1_0 = ic * rs / i1
    for r1 in sorted({eseries(r1_0 * k, E96) for k in np.linspace(0.85, 1.15, 13)}):
        op = dc(q, bias=dict(R1=r1, R2=r2, Rsense=rs))
        err = abs(op["Ic_mA"] - ic_target_mA)
        if best is None or err < best[0]:
            best = (err, r1, op)
    return dict(Rsense=rs, R1=best[1], R2=r2), best[2]
