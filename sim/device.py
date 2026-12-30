"""Load Mini-Circuits SAV-551+ (GaAs E-pHEMT) measured S-parameter + noise files
at a bias point.

Data: Mini-Circuits SAV-551+_S2P.zip (Modelithics, June 2008), one Touchstone
file per bias, models/raw/minicircuits/SAV-551+/S2P/SAV_551_S2_{V}V_{I}mA.s2p.
  * S-parameters 0.1-18 GHz, TRL-calibrated, reference plane at the package
    leads (datasheet p.7, "Reference plane location"), sources grounded at the
    reference plane. The source-lead inductance and vias of the real board are
    therefore added by the circuit model (sim/lna.py), as for the v1 device.
  * Noise parameters 0.5-6 GHz, present in every file but COMMENTED OUT
    ('!' prefix, between !BEGIN NDATA and !END NDATA): rows are
    f(GHz) NFmin(dB) |Gopt| angle(deg) rn (= Rn/50). scikit-rf does not read
    them, so noise_table() parses the comment block.
"""
import pathlib, re
import numpy as np
import skrf as rf

ROOT = pathlib.Path(__file__).resolve().parents[1]
S2P = ROOT / "models/raw/minicircuits/SAV-551+/S2P"
DEVICE = "SAV-551+"
F_MEAS_MAX = 18e9


def bias_points():
    out = []
    for p in sorted(S2P.glob("SAV_551_S2_*V_*mA.s2p")):
        m = re.search(r"_([\d.]+)V_([\d.]+)mA", p.name)
        out.append((float(m.group(1)), float(m.group(2)), p))
    return out


def gate_voltage(path):
    """VGS the data set was taken at ('!VAR V_in=' header line), V."""
    m = re.search(r"!VAR V_in=\s*([\d.]+)", pathlib.Path(path).read_text(errors="replace"))
    return float(m.group(1))


def load(vds, id_ma):
    for v, i, p in bias_points():
        if abs(v - vds) < 1e-6 and abs(i - id_ma) < 1e-6:
            return rf.Network(str(p)), p
    raise FileNotFoundError((vds, id_ma))


def noise_table(path):
    """Commented noise block: rows (f Hz, NFmin dB, |Gopt|, angle deg, Rn/Z0)."""
    rows, inside = [], False
    for line in pathlib.Path(path).read_text(errors="replace").splitlines():
        s = line.strip()
        if s.upper().startswith("!BEGIN NDATA"):
            inside = True
            continue
        if s.upper().startswith("!END"):
            inside = False
            continue
        if not inside:
            continue
        s = s.lstrip("!").strip()
        if not s or s.startswith(("#", "%")) or s[0].isalpha():
            continue
        v = [float(x) for x in s.split()]
        if len(v) == 5:
            rows.append(v)
    a = np.array(rows)
    assert len(a) >= 5, f"no noise block in {path}"
    a[:, 0] *= 1e9
    return a


def noise_at(path, f, z0=50.0):
    """NFmin (dB), Gamma_opt, Rn (ohm) linearly interpolated onto f. Outside
    0.5-6 GHz the end values are held (only the 902-928 MHz band is used for
    NF; the wide-band runs need a finite noise matrix, nothing more)."""
    a = noise_table(path)
    fn = a[:, 0]
    g = a[:, 2] * np.exp(1j * np.deg2rad(a[:, 3]))
    nfmin = np.interp(f, fn, a[:, 1])
    gopt = np.interp(f, fn, g.real) + 1j * np.interp(f, fn, g.imag)
    rn = np.interp(f, fn, a[:, 4]) * z0
    return nfmin, gopt, rn


def s_at(n, f):
    S = np.empty((len(f), 2, 2), complex)
    for i in range(2):
        for j in range(2):
            m = np.interp(f, n.f, np.abs(n.s[:, i, j]))
            ph = np.interp(f, n.f, np.unwrap(np.angle(n.s[:, i, j])))
            S[:, i, j] = m * np.exp(1j * ph)
    return S


# ------------------------------------------------- above the measured range
# The measured S-parameters stop at 18 GHz and there is no SPICE model
# (Mini-Circuits ships an ADS-only EEHEMT kit). For the 18-20 GHz part of the
# stability check each S-parameter is continued with a straight-line fit of
# |S| (dB) and unwrapped phase over the last 3 GHz of data (15-18 GHz).
# Results above 18 GHz are an EXTRAPOLATION, not data. HF_DB adds a
# deliberate |S21|,|S12| increase above 18 GHz for the sensitivity check
# (sim/hf_sensitivity.py).
FIT_LO = 15e9
HF_DB = 0.0


# ------------------------------------------------- below the measured range
# The data start at 100 MHz; the stability check starts at 30 MHz. Below
# 100 MHz each Y-parameter is continued with the FET low-frequency form:
# Re Y = a + b f^2, Im Y = 2 pi f (c + d f^2), least-squares over 0.1-0.3 GHz
# (intrinsic FET: G11 ~ w^2 Cgs^2 Ri, G21 ~ gm, G22 ~ gds; susceptances ~ w C).
# Re Y11 and Re Y22 are clamped >= 0 (a passive-looking input/output at DC).
# EXTRAPOLATED, not data.
LF_FIT_HI = 0.3e9


def _y_lowfreq(n, f):
    from circuit import s_to_y
    sel = n.f <= LF_FIT_HI
    Y = s_to_y(n.s[sel])
    fs = n.f[sel] / 1e9                      # GHz: keeps the least-squares well conditioned
    w = 2 * np.pi * n.f[sel]
    fg = np.asarray(f) / 1e9
    A = np.stack([np.ones_like(fs), fs ** 2], axis=1)
    out = np.empty((len(f), 2, 2), complex)
    for i in range(2):
        for j in range(2):
            g = np.linalg.lstsq(A, Y[:, i, j].real, rcond=None)[0]
            c = np.linalg.lstsq(A, Y[:, i, j].imag / w, rcond=None)[0]
            re = g[0] + g[1] * fg ** 2
            if i == j:
                re = np.maximum(re, 0.0)
            out[:, i, j] = re + 1j * 2 * np.pi * np.asarray(f) * (c[0] + c[1] * fg ** 2)
    return out


def s_at_ext(n, f, vds=None, id_ma=None):
    f = np.asarray(f, float)
    S = s_at(n, np.clip(f, n.f[0], n.f[-1]))
    lo = f < n.f[0]
    if np.any(lo):
        Yl = _y_lowfreq(n, f[lo])
        I = np.eye(2)[None]
        S[lo] = (I - 50 * Yl) @ np.linalg.inv(I + 50 * Yl)
    hi = f > n.f[-1]
    if np.any(hi):
        sel = n.f >= FIT_LO
        for i in range(2):
            for j in range(2):
                s = n.s[sel, i, j]
                a = np.polyfit(n.f[sel], 20 * np.log10(abs(s)), 1)
                b = np.polyfit(n.f[sel], np.unwrap(np.angle(s)), 1)
                mdb = np.polyval(a, f[hi]) + (HF_DB if i != j else 0.0)
                S[hi, i, j] = 10 ** (mdb / 20) * np.exp(1j * np.polyval(b, f[hi]))
    return S
