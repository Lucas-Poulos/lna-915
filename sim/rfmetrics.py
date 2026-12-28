"""Standard 2-port figures of merit (Gonzalez, "Microwave Transistor
Amplifiers", 2nd ed., ch. 3-4; Edwards & Sinsky, IEEE T-MTT 40(12) 1992 for mu)."""
import numpy as np


def split(S):
    return S[:, 0, 0], S[:, 0, 1], S[:, 1, 0], S[:, 1, 1]


def delta(S):
    s11, s12, s21, s22 = split(S)
    return s11 * s22 - s12 * s21


def rollet_k(S):
    s11, s12, s21, s22 = split(S)
    d = delta(S)
    return (1 - abs(s11) ** 2 - abs(s22) ** 2 + abs(d) ** 2) / (2 * abs(s12 * s21))


def mu(S):
    """Edwards-Sinsky mu (load side): >1 alone is necessary and sufficient."""
    s11, s12, s21, s22 = split(S)
    d = delta(S)
    return (1 - abs(s11) ** 2) / (abs(s22 - d * np.conj(s11)) + abs(s12 * s21))


def mu_prime(S):
    s11, s12, s21, s22 = split(S)
    d = delta(S)
    return (1 - abs(s22) ** 2) / (abs(s11 - d * np.conj(s22)) + abs(s12 * s21))


def msg_db(S):
    return 10 * np.log10(abs(S[:, 1, 0] / S[:, 0, 1]))


def gmax_db(S):
    """MAG where K>1 (else MSG)."""
    k = rollet_k(S)
    s21, s12 = S[:, 1, 0], S[:, 0, 1]
    with np.errstate(invalid="ignore"):
        mag = abs(s21 / s12) * (k - np.sqrt(np.maximum(k ** 2 - 1, 0)))
    g = np.where(k > 1, mag, abs(s21 / s12))
    return 10 * np.log10(g)


def gamma_in(S, gl):
    s11, s12, s21, s22 = split(S)
    return s11 + s12 * s21 * gl / (1 - s22 * gl)


def gamma_out(S, gs):
    s11, s12, s21, s22 = split(S)
    return s22 + s12 * s21 * gs / (1 - s11 * gs)


def simultaneous_conjugate(S):
    """Gamma_MS, Gamma_ML for K>1 (Gonzalez eq. 3.6.x)."""
    s11, s12, s21, s22 = split(S)
    d = delta(S)
    B1 = 1 + abs(s11) ** 2 - abs(s22) ** 2 - abs(d) ** 2
    B2 = 1 + abs(s22) ** 2 - abs(s11) ** 2 - abs(d) ** 2
    C1 = s11 - d * np.conj(s22)
    C2 = s22 - d * np.conj(s11)
    gs = (B1 - np.sqrt(B1 ** 2 - 4 * abs(C1) ** 2 + 0j)) / (2 * C1)
    gl = (B2 - np.sqrt(B2 ** 2 - 4 * abs(C2) ** 2 + 0j)) / (2 * C2)
    return gs, gl


def transducer_gain(S, gs, gl):
    s11, s12, s21, s22 = split(S)
    gin = gamma_in(S, gl)
    return (1 - abs(gs) ** 2) * abs(s21) ** 2 * (1 - abs(gl) ** 2) / (
        abs(1 - gs * gin) ** 2 * abs(1 - s22 * gl) ** 2)


def available_gain_circle(S, ga_lin):
    """Source-plane circle of constant available gain Ga (Gonzalez 3.8)."""
    s11, s12, s21, s22 = split(S)
    d = delta(S)
    k = rollet_k(S)
    ga = ga_lin / abs(s21) ** 2
    C1 = s11 - d * np.conj(s22)
    denom = 1 + ga * (abs(s11) ** 2 - abs(d) ** 2)
    center = ga * np.conj(C1) / denom
    r = np.sqrt(np.maximum(1 - 2 * k * abs(s12 * s21) * ga + abs(s12 * s21) ** 2 * ga ** 2, 0)) / abs(denom)
    return center, r


def power_gain_circle(S, gp_lin):
    """Load-plane circle of constant operating power gain Gp."""
    s11, s12, s21, s22 = split(S)
    d = delta(S)
    k = rollet_k(S)
    gp = gp_lin / abs(s21) ** 2
    C2 = s22 - d * np.conj(s11)
    denom = 1 + gp * (abs(s22) ** 2 - abs(d) ** 2)
    center = gp * np.conj(C2) / denom
    r = np.sqrt(np.maximum(1 - 2 * k * abs(s12 * s21) * gp + abs(s12 * s21) ** 2 * gp ** 2, 0)) / abs(denom)
    return center, r


def noise_circle(fmin, gopt, rn, f_lin, z0=50.0):
    """Source-plane circle of constant noise factor F (Gonzalez 4.3)."""
    N = (f_lin - fmin) / (4 * rn / z0) * abs(1 + gopt) ** 2
    center = gopt / (1 + N)
    r = np.sqrt(np.maximum(N ** 2 + N * (1 - abs(gopt) ** 2), 0)) / (1 + N)
    return center, r


def stability_circles(S):
    """(center, radius) of the input (source-plane) and output (load-plane)
    stability circles."""
    s11, s12, s21, s22 = split(S)
    d = delta(S)
    cs = np.conj(s11 - d * np.conj(s22)) / (abs(s11) ** 2 - abs(d) ** 2)
    rs = abs(s12 * s21 / (abs(s11) ** 2 - abs(d) ** 2))
    cl = np.conj(s22 - d * np.conj(s11)) / (abs(s22) ** 2 - abs(d) ** 2)
    rl = abs(s12 * s21 / (abs(s22) ** 2 - abs(d) ** 2))
    return (cs, rs), (cl, rl)
