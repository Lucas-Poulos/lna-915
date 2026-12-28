"""Load Infineon BFP740F measured S-parameter + noise files at a bias point."""
import pathlib, re
import numpy as np
import skrf as rf

ROOT = pathlib.Path(__file__).resolve().parents[1]
S2P = ROOT / "models/raw/infineon/BFP740F/s2p"


def bias_points():
    out = []
    for p in sorted(S2P.glob("BFP740F_w_noise_*.s2p")):
        m = re.search(r"VCE_([\d.]+)V_IC_([\d.]+)mA", p.name)
        out.append((float(m.group(1)), float(m.group(2)), p))
    return out


def load(vce, ic_ma):
    for v, i, p in bias_points():
        if abs(v - vce) < 1e-6 and abs(i - ic_ma) < 1e-6:
            n = rf.Network(str(p))
            assert n.noisy, f"{p.name} has no noise block"
            return n, p
    raise FileNotFoundError((vce, ic_ma))


def noise_table(path):
    """Raw noise block of a Touchstone v1 2-port file: rows (f Hz, NFmin dB,
    |Gopt|, angle deg, Rn/Z0) after the S-parameter rows (frequency restarts)."""
    unit = 1e9
    rows = []
    for line in pathlib.Path(path).read_text(errors="replace").splitlines():
        line = line.split("!")[0].strip()
        if not line:
            continue
        if line.startswith("#"):
            u = line.split()[1].lower()
            unit = {"hz": 1, "khz": 1e3, "mhz": 1e6, "ghz": 1e9}[u]
            continue
        v = [float(x) for x in line.split()]
        if len(v) == 5:
            rows.append(v)
    a = np.array(rows)
    a[:, 0] *= unit
    return a


def noise_at(path, f, z0=50.0):
    """NFmin (dB), Gamma_opt, Rn (ohm) linearly interpolated onto f."""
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
# Infineon's measured S-parameters stop at 10 GHz. For stability analysis to
# 20 GHz the device is continued with Infineon's Gummel-Poon model (SPICE,
# ngspice) at the same bias. The model agrees with the measured S-parameters
# within 0.3 dB / 0.05 in |S11|,|S22| from 1 to 10 GHz (spice_validate.py),
# but Infineon states validity only to 10 GHz: results above 10 GHz are an
# EXTRAPOLATION of a manufacturer model, not data. Noise above 10 GHz is not used.
F_GP = np.linspace(9.5e9, 20e9, 106)


def gp_s(vce, ic_ma):

    cache = pathlib.Path(__file__).resolve().parent / "cache"
    cache.mkdir(exist_ok=True)
    fn = cache / f"gp_{vce:.2f}V_{ic_ma:.2f}mA.npz"
    if not fn.exists():
        from spice_validate import spice_s
        fs, S, *_ = spice_s(vce, ic_ma * 1e-3, F_GP)
        np.savez(fn, f=fs, S=S)
    d = np.load(fn)
    return d["f"], d["S"]


def s_at_ext(n, f, vce, ic_ma):
    """Measured S inside the file's range, GP model above it."""
    f = np.asarray(f, float)
    S = s_at(n, np.minimum(f, n.f[-1]))
    hi = f > n.f[-1]
    if np.any(hi):
        fg, Sg = gp_s(vce, ic_ma)
        for i in range(2):
            for j in range(2):
                S[hi, i, j] = (np.interp(f[hi], fg, Sg[:, i, j].real)
                               + 1j * np.interp(f[hi], fg, Sg[:, i, j].imag))
    return S
