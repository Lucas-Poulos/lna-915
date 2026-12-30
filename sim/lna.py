"""Linear RF model of the 915 MHz SAV-551+ LNA, v2 (schematic + layout parasitics).

v2: Q1 is the Mini-Circuits SAV-551+ GaAs E-pHEMT. B/C/E below read G/D/S
(gate, drain, source); Le1/Le2 are the two source-lead inductors (SOT-343
pins 2 and 4), Rbf the gate feed, Rsense the drain-current sense resistor.

Topology (see Design_Report.md, schematic sheet "RF"):

 RF_IN -TL_in- C1 -TL- nB0 -TL- B   [Q1 SAV-551+]   C -Rs- nC0 -TL- C2 -TL_out- RF_OUT
                        |                 |                   |
                       L1                 E                  L2 (|| Rp)
                        |            Le1 || Le2               |
                       nBB                |                  nCC --Rsense-- VCC
                   C3 to GND,          GND (vias)          C4 to GND       |
                   Rbf to bias (C5)                                     C6/C7 decoupling

L1 (input shunt L) returns the base bias; L2 (output shunt L) feeds the collector
through the active-bias sense resistor Rsense, which also terminates the collector
resistively below the band. Le1/Le2 are the two emitter-lead degeneration inductors
(the two emitter leads are tied inside the package, 1 mOhm in Infineon's model).
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

from circuit import Circuit, cy_from_ca, noise_ca_from_params, s_to_y
from device import load, noise_at, s_at, s_at_ext
from parts import (GCPW, pad_capacitance, via_inductance, z_capacitor,
                   z_inductor, z_resistor)

ROOT = pathlib.Path(__file__).resolve().parents[1]
mm = 1e-3

# ---- stackup / layout constants (JLC04161H-7628) -------------------------
H_PREPREG = 0.2104 * mm
ER = 4.4
TAND = 0.02            # ASSUMED: JLCPCB does not publish tan(delta); typical FR-4 at 1 GHz
_g = json.loads((ROOT / "sim/gcpw_result.json").read_text())["0.20"]
LINE = GCPW(z0=_g["z0_mask"], eeff=_g["eeff_mask"], er=ER, tand=TAND, w=0.30 * mm)
_l = json.loads((ROOT / "sim/launch_result.json").read_text())
LAUNCH = GCPW(z0=_l["z0_void"], eeff=_l["eeff_void"], er=4.54, tand=TAND, w=1.27 * mm)
LAUNCH_LEN = _l["pad_len_mm"]   # Samtec SMA-J-P-X-ST-EM1 centre pad, L2/L3 voided below
VIA_D = 0.30 * mm      # finished hole
VIA_H = H_PREPREG + 0.035 * mm
L_VIA = via_inductance(VIA_H, VIA_D)
_t = json.loads((ROOT / "sim/traces_result.json").read_text())
LINE_FB = GCPW(z0=_t["fb_0.20"]["z0"], eeff=_t["fb_0.20"]["eeff"], er=ER, tand=TAND, w=0.20 * mm)
LINE_E = GCPW(z0=_t["emitter_0.40"]["z0"], eeff=_t["emitter_0.40"]["eeff"], er=ER, tand=TAND, w=0.40 * mm)
# RF_IN / RF_OUT after tools/pcb/finish_rf.py: 0.32 mm wide, mask opened over
# part of the length (SIMULATED, sim/design_traces.py)
LINE_RF32_MASK = GCPW(z0=_t["rf_0.32_mask"]["z0"], eeff=_t["rf_0.32_mask"]["eeff"], er=ER, tand=TAND, w=0.32 * mm)
LINE_RF32_OPEN = GCPW(z0=_t["rf_0.32_open"]["z0"], eeff=_t["rf_0.32_open"]["eeff"], er=ER, tand=TAND, w=0.32 * mm)
PAD_0402 = 0.56 * mm * 0.62 * mm   # one 0402 pad area (footprint in design/lib)
C_PAD = pad_capacitance(PAD_0402, H_PREPREG, ER)


DEFAULT = dict(
    bias=(3.0, 15.0),            # VDS V, ID mA (measured file)
    C1=2.2, L1=12.0, C3=22.0,    # pF, nH, pF
    Le=2.2, Le_n=2,              # nH per emitter lead, number of emitter inductors
    Rs=0.0,                      # series collector resistor (ohm), 0 = absent
    Ls=None,                     # inductor across Rs (HF-only loss), None = absent
    Rf=None, Cf=10.0,            # C->B shunt feedback (ohm, pF), None = absent
    Rh=None, Ch=1.0,             # collector RC snubber, None = absent
    L2=12.0, Rp=None, C2=2.2, C4=22.0,
    Rsense=10.0, Rbf=1000.0,
    len_in=3.0, len_out=3.0, len_short=1.0,   # mm
    len_fb_a=0.8, len_fb_b=7.0, len_fb_c=0.8,  # mm, feedback route
    # layout-specific segments (None = len_short / 0); filled from
    # analysis/pcb_lengths.json by layout_lengths()
    len_short_a=None, len_short_b=None, len_short_out=None,
    len_c_rs=0.0, len_rs_nc0=0.0, len_snub=0.0, len_e=0.0,
    stub_l1=0.0, stub_l2=0.0, stub_rh=0.0,
    vias_shunt=2, vias_emitter=2,
    lc_series="80",
    cont=False,                  # True: interpolate parts between catalog values (optimiser)
)


def _zl(v, f, p):
    return z_inductor_any(v, f, p["lc_series"], p["cont"])


def _zc(v, f, p):
    return z_capacitor_any(v, f, p["cont"])


def z_inductor_any(L, f, series="80", cont=False):
    if not cont:
        return z_inductor(L, f, series)
    from parts import lqw15an_catalog
    ks = np.array(list(lqw15an_catalog(series)))
    L = float(np.clip(L, ks[0], ks[-1]))
    i = np.searchsorted(ks, L)
    if ks[min(i, len(ks) - 1)] == L:
        return z_inductor(float(ks[i]), f, series)
    a, b = ks[i - 1], ks[i]
    t = (L - a) / (b - a)
    return (1 - t) * z_inductor(float(a), f, series) + t * z_inductor(float(b), f, series)


def z_capacitor_any(C, f, cont=False):
    if not cont:
        return z_capacitor(C, f)
    from parts import gjm15_catalog
    ks = np.array(list(gjm15_catalog()))
    C = float(np.clip(C, ks[0], ks[-1]))
    i = np.searchsorted(ks, C)
    if ks[min(i, len(ks) - 1)] == C:
        return z_capacitor(float(ks[i]), f)
    a, b = ks[i - 1], ks[i]
    t = (C - a) / (b - a)
    # interpolate admittance (capacitive) rather than impedance
    ya, yb = 1 / z_capacitor(float(a), f), 1 / z_capacitor(float(b), f)
    return 1 / ((1 - t) * ya + t * yb)


def device_yc(f, bias):
    n, path = load(*bias)
    S = s_at_ext(n, f, *bias)
    Y = s_to_y(S)
    nfmin, gopt, rn = noise_at(path, f)
    CY = cy_from_ca(Y, noise_ca_from_params(nfmin, gopt, rn))
    return Y, CY


def _ls(p, k):
    return p["len_short"] if p.get(k) is None else p[k]


def layout_lengths():
    """Segment lengths (mm) measured from the generated PCB (tools/pcb/gen_pcb.py
    -> analysis/pcb_lengths.json), as parameter overrides for build()."""
    d = json.loads((ROOT / "analysis/pcb_lengths.json").read_text())
    L = d["lengths_mm"]
    x = d.get("exposed_rf")
    rf32 = dict(rf32=True, len_in_open=x["len_in_open"], len_out_open=x["len_out_open"]) if x else {}
    return dict(**rf32, len_in=L["len_in"], len_out=L["len_out"], len_short_a=L["len_short_in_a"],
                len_short_b=L["len_short_in_b"], len_short_out=L["len_short_out"],
                len_c_rs=L["len_c_to_rs"], len_rs_nc0=L["len_rs_to_nc0"], len_snub=L["snubber_offset"],
                len_fb_a=L["len_fb_a"], len_fb_b=L["len_fb_b"], len_fb_c=L["len_fb_c"], len_e=L["len_e"],
                stub_l1=L["stub_l1"], stub_l2=L["stub_l2"], stub_rh=L["stub_rh"])


def build(f, p=None, overrides=None, device=None, mode="amp"):
    """mode 'amp': whole amplifier, ports RF_IN/RF_OUT.
    mode 'device': Q1 + emitter network only, ports at base and collector pads.
    mode 'embed': everything except Q1 + emitter network, RF_IN/RF_OUT
    terminated in 50 ohm, ports at the base and collector pads (gives the
    source and load reflection the transistor actually sees)."""
    p = dict(DEFAULT, **(p or {}), **(overrides or {}))
    f = np.asarray(f, float)
    w = 2 * np.pi * f
    c = Circuit(f)
    tol = p.get("tol") or {}
    tf = lambda k: tol.get(k, 1.0)
    line_obj = LINE if tf("z0") == 1.0 else GCPW(LINE.z0 * tf("z0"), LINE.eeff, LINE.er, LINE.tand, LINE.w)
    Y, CY = device if device is not None else device_yc(f, p["bias"])

    def line(a, b, length_mm):
        if length_mm <= 0:
            c.add_z(a, b, np.full(f.shape, 1e-6 + 0j), T=None)
        else:
            c.add_passive_twoport_y(a, b, "0", line_obj.y2(f, length_mm * mm))

    def rf_line(a, b, length_mm, open_mm):
        """Connector line: 0.30 mm masked (generated layout) or, with p['rf32'],
        0.32 mm with the mask opened over open_mm of it (dams elsewhere)."""
        if not p.get("rf32"):
            return line(a, b, length_mm)
        k = tf("z0")
        lm = GCPW(LINE_RF32_MASK.z0 * k, LINE_RF32_MASK.eeff, ER, TAND, LINE_RF32_MASK.w)
        lo = GCPW(LINE_RF32_OPEN.z0 * k, LINE_RF32_OPEN.eeff, ER, TAND, LINE_RF32_OPEN.w)
        m = a + "_rfm"
        c.add_passive_twoport_y(a, m, "0", lm.y2(f, max(length_mm - open_mm, 1e-3) * mm))
        c.add_passive_twoport_y(m, b, "0", lo.y2(f, open_mm * mm))

    def gnd_vias(node, n):
        c.add_z(node, "0", 1j * w * L_VIA * tf("via") / n, T=None)

    def pad(node, n=1):
        c.add_y(node, "0", 1j * w * C_PAD * tf("pad") * n, T=None)

    if mode != "device":
        # ---- input
        if p.get("launch", True):
            c.add_passive_twoport_y("IN", "lin", "0", LAUNCH.y2(f, LAUNCH_LEN * mm))
            rf_line("lin", "c1a", p["len_in"], p.get("len_in_open", 0))
        else:
            rf_line("IN", "c1a", p["len_in"], p.get("len_in_open", 0))
        pad("c1a")
        c.add_z("c1a", "c1b", _zc(p["C1"], f, p) / tf("C1"), label="C1"); pad("c1b")
        line("c1b", "nB0", _ls(p, "len_short_a"))
        l1a = "nB0"
        if p.get("stub_l1"):
            l1a = "l1s"; line("nB0", l1a, p["stub_l1"])
        c.add_z(l1a, "l1g", _zl(p["L1"], f, p) * tf("L1"), label="L1"); pad(l1a); pad("l1g")
        line("l1g", "nBB", 0.4)       # short GCPW from L1 to C3/Rbf
        c.add_z("nBB", "c3g", _zc(p["C3"], f, p) / tf("C3"), label="C3"); pad("nBB")
        gnd_vias("c3g", p["vias_shunt"])
        c.add_z("nBB", "nBS", z_resistor(p["Rbf"] * tf("Rbf"), f), label="Rbf")
        # bias side of Rbf: 100 nF (ESL 0.5 nH, ESR 0.05 ohm, ASSUMED 0402 X7R) to ground
        c.add_z("nBS", "0", 0.05 + 1j * w * 0.5e-9 + 1 / (1j * w * 100e-9), label="C5")
        line("nB0", "B", _ls(p, "len_short_b"))

    if mode != "embed":
        # ---- device and emitter
        c.add_twoport_y("B", "C", "E", Y, CY, label="Q1")
        if p["Le"] in (0, None):
            gnd_vias("E", 2 * p["vias_emitter"])
        else:
            for k in range(p["Le_n"]):
                ek = "E"
                if p.get("len_e"):
                    ek = f"el{k}"
                    c.add_passive_twoport_y("E", ek, "0", LINE_E.y2(f, p["len_e"] * mm))
                c.add_z(ek, f"e{k}", _zl(p["Le"], f, p) * tf(f"Le{k}"), label=f"Le{k}")
                pad(f"e{k}")
                gnd_vias(f"e{k}", p["vias_emitter"])

    if mode != "device":
        # ---- output
        if p["Rs"]:
            zr = z_resistor(p["Rs"] * tf("Rs"), f)
            if p.get("Ls"):
                # inductor across Rs: Rs only acts well above the band
                zr = 1 / (1 / zr + 1 / (_zl(p["Ls"], f, p) * tf("Ls")))
            ca, cb = "C", "nC0"
            if p.get("len_c_rs"):
                ca = "crs"; line("C", ca, p["len_c_rs"])
            if p.get("len_rs_nc0"):
                cb = "rsn"; line(cb, "nC0", p["len_rs_nc0"])
            c.add_z(ca, cb, zr, label="Rs"); pad(ca); pad(cb)
        else:
            line("C", "nC0", 0.0)
        l2a = "nC0"
        if p.get("stub_l2"):
            l2a = "l2s"; line("nC0", l2a, p["stub_l2"])
        c.add_z(l2a, "l2g", _zl(p["L2"], f, p) * tf("L2"), label="L2"); pad(l2a); pad("l2g")
        if p["Rp"]:
            c.add_z("nC0", "l2g", z_resistor(p["Rp"] * tf("Rp"), f), label="Rp")
        line("l2g", "nCC", 0.4)
        c.add_z("nCC", "c4g", _zc(p["C4"], f, p) / tf("C4"), label="C4"); pad("nCC")
        gnd_vias("c4g", p["vias_shunt"])
        c.add_z("nCC", "VCC", z_resistor(p["Rsense"] * tf("Rsense"), f), label="Rsense")
        # supply decoupling: 1 uF + 100 nF (ASSUMED ESL 0.5 nH, ESR 0.02/0.05 ohm)
        c.add_z("VCC", "0", 0.05 + 1j * w * 0.5e-9 + 1 / (1j * w * 100e-9), label="C6")
        c.add_z("VCC", "0", 0.02 + 1j * w * 0.6e-9 + 1 / (1j * w * 1e-6), label="C7")
        if p.get("Rh"):
            # RC snubber at the collector: loads only well above the band
            sn = "nC0"
            if p.get("len_snub"):
                sn = "snt"; line("nC0", sn, p["len_snub"])
            if p.get("stub_rh"):
                line(sn, "snr", p["stub_rh"]); sn = "snr"
            c.add_z(sn, "snm", z_resistor(p["Rh"] * tf("Rh"), f), label="Rh"); pad(sn); pad("snm")
            c.add_z("snm", "snv", _zc(p["Ch"], f, p) / tf("Ch"), label="Ch")
            gnd_vias("snv", 1)
        if p.get("Rh") and p.get("len_snub"):
            line("snt", "c2a", max(_ls(p, "len_short_out") - p["len_snub"], 0.0))
        else:
            line("nC0", "c2a", _ls(p, "len_short_out"))
        c.add_z("c2a", "c2b", _zc(p["C2"], f, p) / tf("C2"), label="C2"); pad("c2a"); pad("c2b")
        if p.get("launch", True):
            rf_line("c2b", "lout", p["len_out"], p.get("len_out_open", 0))
            c.add_passive_twoport_y("lout", "OUT", "0", LAUNCH.y2(f, LAUNCH_LEN * mm))
        else:
            rf_line("c2b", "OUT", p["len_out"], p.get("len_out_open", 0))
    if p.get("Rf"):
        # shunt feedback collector -> base: Rf in series with DC-block Cf.
        # In 'device' mode it is part of the active 2-port (between the pads),
        # so the embedding seen by the loop check stays input/output separate.
        if mode == "amp":
            fa, fb = "nC0", "nB0"
        elif mode == "device":
            fa, fb = "C", "B"
        if mode != "embed":
            if mode == "amp":
                # layout: Rf at the collector node, ~7 mm GCPW-like run around
                # the emitter inductor, Cf at the base node (len_fb* in mm)
                line(fa, "fb0", p["len_fb_a"])
                c.add_z("fb0", "fb1", z_resistor(p["Rf"] * tf("Rf"), f), label="Rf"); pad("fb0"); pad("fb1")
                c.add_passive_twoport_y("fb1", "fb2", "0", LINE_FB.y2(f, p["len_fb_b"] * mm))
                c.add_z("fb2", "fb3", _zc(p["Cf"], f, p) / tf("Cf"), label="Cf"); pad("fb2"); pad("fb3")
                line("fb3", fb, p["len_fb_c"])
            else:
                c.add_z(fa, "fbm", z_resistor(p["Rf"] * tf("Rf"), f), label="Rf"); pad("fbm")
                c.add_z("fbm", fb, _zc(p["Cf"], f, p) / tf("Cf"), label="Cf")
    if mode == "amp":
        c.port("IN")
        c.port("OUT")
    else:
        if mode == "embed":
            c.add_z("IN", "0", np.full(f.shape, 50.0 + 0j), T=None)
            c.add_z("OUT", "0", np.full(f.shape, 50.0 + 0j), T=None)
        c.port("B")
        c.port("C")
    return c, p
