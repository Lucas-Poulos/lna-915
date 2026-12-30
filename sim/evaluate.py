"""Evaluate an LNA parameter set: in-band and wide-band figures."""
import numpy as np
from lna import build, device_yc, DEFAULT
from circuit import element_powers, terminal_vi
from rfmetrics import mu, mu_prime, rollet_k, delta, gamma_in, gamma_out

F_BAND = np.linspace(902e6, 928e6, 5)
F_WIDE = np.unique(np.concatenate([np.geomspace(30e6, 10e9, 260), F_BAND]))
_dev_cache = {}


def dev(f, bias):
    key = (f[0], f[-1], len(f), bias)
    if key not in _dev_cache:
        _dev_cache[key] = device_yc(f, bias)
    return _dev_cache[key]


R_DC_L2 = 2.0      # ohm, ASSUMED upper bound on LQW15AN DCR for 10-27 nH (v1 used 1.7 ohm at 16 nH)


def vds_dc(p):
    """Drain-source DC voltage [CALC]: +3.3 V minus the drops in Rsense, the
    series drain resistor (only if no inductor bypasses it) and L2."""
    pp = dict(DEFAULT, **p)
    i = pp["bias"][1] * 1e-3
    rs = 0.0 if (not pp.get("Rs") or pp.get("Ls")) else pp["Rs"]
    return 3.3 - i * (pp["Rsense"] + rs + R_DC_L2)


def evaluate(p, f_wide=F_WIDE, f_band=F_BAND):
    bias = dict(DEFAULT, **p)["bias"]
    cb, _ = build(f_band, p, device=dev(f_band, bias))
    tb = cb.solve()
    pw, pload = element_powers(cb)
    lost = sum(pw.get(k, 0) for k in ("Rs", "Rp", "Rf", "Rh"))
    eta = pload / (pload + lost)
    # class-A load-line P1dB proxy (current or voltage limited), at the pins of Q1
    v, i = terminal_vi(cb, "Q1")               # terminals B, C, E
    zl = -(v[:, 1] - v[:, 2]) / i[:, 1]        # load seen by the collector
    pp = dict(DEFAULT, **p)
    ic = pp["bias"][1] * 1e-3
    # v2 (SAV-551+): VDS - knee. Knee 0.5 V read from the datasheet I-V table
    # (SAV-551+_VIEW.pdf: at VGS 0.4 V, ID reaches 90 % of its 3 V value by
    # VDS ~0.4 V); 0.5 V is used for margin. CALCULATED proxy, not a nonlinear sim.
    vsw = vds_dc(pp) - 0.5
    rl = np.maximum(zl.real, 1e-3)
    pdev = np.minimum(0.5 * ic ** 2 * rl, 0.5 * vsw ** 2 / rl)
    p1db_proxy = 10 * np.log10(eta * pdev / 1e-3)
    S = tb.s
    dw = dev(f_wide, bias)
    cw, _ = build(f_wide, p, device=dw)
    Sw = cw.solve().s
    # device-plane loop check: Q1 + emitter network vs. the embedding it sees
    Sd = build(f_wide, p, device=dw, mode="device")[0].solve().s
    Se = build(f_wide, p, device=dw, mode="embed")[0].solve().s
    gs, gl = Se[:, 0, 0], Se[:, 1, 1]
    loop_in = abs(gs * gamma_in(Sd, gl))
    loop_out = abs(gl * gamma_out(Sd, gs))
    D = (1 - Sd[:, 0, 0] * gs) * (1 - Sd[:, 1, 1] * gl) - Sd[:, 0, 1] * Sd[:, 1, 0] * gs * gl
    return dict(
        s11=20 * np.log10(abs(S[:, 0, 0])), s22=20 * np.log10(abs(S[:, 1, 1])),
        s21=20 * np.log10(abs(S[:, 1, 0])), s12=20 * np.log10(abs(S[:, 0, 1])),
        nf=tb.nf50_db(), nfmin=10 * np.log10(tb.noise_params()[0]),
        mu_w=np.minimum(mu(Sw), mu_prime(Sw)), k_w=rollet_k(Sw), d_w=abs(delta(Sw)),
        eta=eta, zl=zl, p1db_proxy=p1db_proxy, f_w=f_wide, Sw=Sw, S=S, loop_in=loop_in, loop_out=loop_out, D=D,
        s21_w=20 * np.log10(abs(Sw[:, 1, 0])), vds=vds_dc(p),
    )


def summary(r):
    i = np.argmin(r["mu_w"])
    return (f"S21 {r['s21'].min():.2f}..{r['s21'].max():.2f} dB | S11 max {r['s11'].max():.1f} | "
            f"S22 max {r['s22'].max():.1f} | NF max {r['nf'].max():.2f} dB | "
            f"min mu {r['mu_w'][i]:.3f} @ {r['f_w'][i]/1e9:.3f} GHz | min K {r['k_w'].min():.3f} | "
            f"loop max {max(r['loop_in'].max(), r['loop_out'].max()):.3f} | min|D| {abs(r['D']).min():.3f} "
            f"| D phase net {np.ptp(np.unwrap(np.angle(r['D']))):.2f} rad | VDS {r['vds']:.2f}")
