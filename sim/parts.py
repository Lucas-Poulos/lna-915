"""Component and PCB parasitic models used by the LNA simulation.

Sources (see Design_Report.md for the full table):
  * Murata LQW15AN wirewound inductors and GJM15 high-Q C0G capacitors:
    manufacturer-measured S-parameters (series-mode fixture, 50 or 100 MHz
    to 20 GHz). The component impedance is Z = 2 Z0 (1 - S21) / S21.
    Below the first measured point the part is extended with an equivalent
    circuit fitted to the lowest measured points (L+R, or C+ESR+ESL).
  * Resistors: KOA RK73 0402. KOA technical note KDST_TN-010_v0100-EN
    ("High-frequency characteristics", Table 1) gives 0.7 nH series
    inductance and 30 fF parallel capacitance for the 0402 size.
  * Vias, pads and GCPW lines: calculated from the JLC04161H-7628 stackup.
"""
from __future__ import annotations

import functools
import pathlib
import re

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
MUR = ROOT / "models/raw/murata"
Z0 = 50.0
MU0 = 4e-7 * np.pi
EPS0 = 8.8541878128e-12


# ----------------------------------------------------------------- Murata
def _read_series_s2p(path):
    a = []
    for line in pathlib.Path(path).read_text(errors="replace").splitlines():
        line = line.split("!")[0].strip()
        if not line or line.startswith("#"):
            continue
        a.append([float(x) for x in line.split()])
    a = np.array(a)
    f = a[:, 0]
    s21 = a[:, 3] + 1j * a[:, 4]
    z = 2 * Z0 * (1 - s21) / s21
    return f, z


def _code_to_value(code: str) -> float:
    """Murata value codes: '1N5'->1.5, '10N'->10, 'R10'->100 (nH) for LQW;
    '8R0'->8.0, '100'->10, 'R50'->0.5 (pF) for GJM."""
    if "N" in code:
        a, b = code.split("N")
        return float(f"{a or 0}.{b or 0}")
    if code.startswith("R"):          # LQW 'R10' = 0.10 uH
        return float("0." + code[1:]) * 1000
    raise ValueError(code)


@functools.lru_cache(maxsize=None)
def lqw15an_catalog(series: str = "80"):
    """{L_nH: path}; one file per value, preferring the tightest tolerance."""
    order = "BCDGHJ"
    out = {}
    for p in (MUR / "LQW15AN" / f"lqw15an-{series}").glob("*.s2p"):
        m = re.match(r"LQW15AN(\w+?)([BCDGHJ])" + series + r"\.s2p", p.name)
        if not m:
            continue
        v = _code_to_value(m.group(1))
        if v not in out or order.index(m.group(2)) < order.index(out[v][1]):
            out[v] = (p, m.group(2))
    return {k: v for k, v in sorted(out.items())}


@functools.lru_cache(maxsize=None)
def gjm15_catalog():
    """{C_pF: path} for GJM1555C1H (C0G, 50 V)."""
    order = "WBCDFGJ"
    out = {}
    for p in (MUR / "GJM15").rglob("GJM1555C1H*.s2p"):
        m = re.match(r"GJM1555C1H(\w{3})([WBCDFGJ])B01\.s2p", p.name)
        if not m:
            continue
        code = m.group(1)
        if "R" in code:
            v = float(code.replace("R", "."))
        else:
            v = int(code[:2]) * 10 ** int(code[2])
        if v not in out or order.index(m.group(2)) < order.index(out[v][1]):
            out[v] = (p, m.group(2))
    return {k: v for k, v in sorted(out.items())}


def _fit_rlc(f_pts, z_pts, kind):
    """Equivalent circuit fitted to a few measured points.
    L: R + jwL.  C: ESR + j(w ESL - 1/(w C)), columns normalised before the
    least-squares solve (raw columns differ by ~1e20 in scale)."""
    w = 2 * np.pi * f_pts
    esr = np.mean(z_pts.real)
    if kind == "L":
        return ("L", esr, np.mean(z_pts.imag / w))
    A = np.vstack([w, -1 / w]).T
    sc = np.abs(A).max(axis=0)
    x = np.linalg.lstsq(A / sc, z_pts.imag, rcond=None)[0] / sc
    return ("C", esr, x[0], 1 / x[1])


def _eval_rlc(m, f):
    w = 2 * np.pi * f
    if m[0] == "L":
        return m[1] + 1j * w * m[2]
    _, esr, esl, c = m
    return esr + 1j * (w * esl - 1 / (w * c))


def _extend_low(f_data, z_data, f, kind):
    """Measured data inside its range; fitted equivalent circuit outside it
    (3 lowest points below, 3 highest points above, capacitors only above)."""
    z = np.interp(f, f_data, z_data.real) + 1j * np.interp(f, f_data, z_data.imag)
    lo = f < f_data[0]
    if np.any(lo):
        z[lo] = _eval_rlc(_fit_rlc(f_data[:3], z_data[:3], kind), f[lo])
    hi = f > f_data[-1]
    if np.any(hi):
        if kind != "C":
            raise ValueError("frequency above inductor data")
        # above the measured range a large C is ESR + jwESL (C term negligible)
        w3 = 2 * np.pi * f_data[-3:]
        esl = np.mean(z_data[-3:].imag / w3)
        z[hi] = np.mean(z_data[-3:].real) + 1j * 2 * np.pi * f[hi] * esl
    return z


@functools.lru_cache(maxsize=None)
def _load(path):
    return _read_series_s2p(path)


def z_inductor(L_nH: float, f, series: str = "80"):
    cat = lqw15an_catalog(series)
    if L_nH not in cat:
        raise KeyError(f"LQW15AN{series} has no {L_nH} nH; nearest {nearest(L_nH, cat)}")
    fd, zd = _load(cat[L_nH][0])
    return _extend_low(fd, zd, np.asarray(f), "L")


def z_capacitor(C_pF: float, f):
    cat = gjm15_catalog()
    if C_pF not in cat:
        raise KeyError(f"GJM15 has no {C_pF} pF; nearest {nearest(C_pF, cat)}")
    fd, zd = _load(cat[C_pF][0])
    return _extend_low(fd, zd, np.asarray(f), "C")


def nearest(v, cat, n=3):
    ks = np.array(list(cat))
    return list(ks[np.argsort(abs(ks - v))[:n]])


def pn_inductor(L_nH, series="80"):
    p, tol = lqw15an_catalog(series)[L_nH]
    return p.stem, tol


def pn_capacitor(C_pF):
    p, tol = gjm15_catalog()[C_pF]
    return p.stem, tol


# -------------------------------------------------------------- resistors
R_ESL = 0.7e-9      # KOA KDST_TN-010 Table 1, RK73 0402
R_CP = 0.030e-12    # KOA KDST_TN-010 Table 1, RK73 0402


def z_resistor(R, f, esl=R_ESL, cp=R_CP):
    w = 2 * np.pi * np.asarray(f)
    zr = R + 1j * w * esl
    return 1 / (1 / zr + 1j * w * cp)


# ------------------------------------------------------------- PCB pieces
def via_inductance(h, d):
    """Goldfarb & Pucel, IEEE MGWL 1(6) 1991: L = (mu0/2pi)[h ln((h+sqrt(r^2+h^2))/r)
    + 1.5(r - sqrt(r^2+h^2))], h = via length to the reference plane, d = barrel dia."""
    r = d / 2
    s = np.sqrt(r * r + h * h)
    return MU0 / (2 * np.pi) * (h * np.log((h + s) / r) + 1.5 * (r - s))


def pad_capacitance(area, h, er):
    """Parallel-plate pad-to-plane capacitance (no fringing; fringing is
    covered by the +/-30% tolerance run)."""
    return EPS0 * er * area / h


class GCPW:
    """Lossy GCPW section; Z0 and eps_eff from the 2D field solution,
    attenuation from conductor (surface resistance, Wheeler-style current
    crowding factor folded into an effective width) and dielectric loss."""

    def __init__(self, z0, eeff, er, tand, w, t=35e-6, rough=1.3, sigma=5.8e7):
        self.z0, self.eeff, self.er, self.tand = z0, eeff, er, tand
        self.w, self.t, self.rough, self.sigma = w, t, rough, sigma

    def gamma(self, f):
        f = np.asarray(f)
        rs = np.sqrt(np.pi * f * MU0 / self.sigma) * self.rough
        # conductor loss: strip carries most current; coplanar grounds and plane
        # add roughly 40 %; alpha_c = Rs/(Z0 w) * 1.4 (estimate, Np/m)
        ac = rs / (self.z0 * self.w) * 1.4
        ad = np.pi * f / 299792458.0 * self.er * (self.eeff - 1) / (np.sqrt(self.eeff) * (self.er - 1)) * self.tand
        beta = 2 * np.pi * f * np.sqrt(self.eeff) / 299792458.0
        return ac + ad + 1j * beta

    def y2(self, f, length):
        g = self.gamma(f) * length
        z0 = self.z0
        ch, sh = np.cosh(g), np.sinh(g)
        Y = np.empty((len(np.atleast_1d(f)), 2, 2), complex)
        Y[:, 0, 0] = Y[:, 1, 1] = ch / (z0 * sh)
        Y[:, 0, 1] = Y[:, 1, 0] = -1 / (z0 * sh)
        return Y
