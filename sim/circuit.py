"""Small nodal (MNA, admittance-only) linear circuit solver with noise.

Why not plain scikit-rf cascading: an LNA with emitter degeneration is a
series-feedback circuit, not a cascade, and scikit-rf's noisy cascade treats
passive networks as noiseless. Here every element is stamped into a node
admittance matrix together with its noise-current correlation matrix, the
circuit is reduced to the two port nodes, and S-parameters and the full set of
noise parameters (Fmin, Yopt, Rn, F at 50 ohm) follow from that 2-port.

Conventions (one-sided spectral densities per Hz):
  * correlation matrix C = <i i^H>; a resistor R gives 4kT/R
  * passive N-port at temperature T (Bosma): C_Y = 2kT (Y + Y^H)
  * chain (ABCD) noise: input series voltage v and shunt current i,
        C_A = 4kT0 [[Rn, (Fmin-1)/2 - Rn Yopt*], [conj, Rn |Yopt|^2]]
Conversions between Y and ABCD noise representations follow
Hillbrand & Russer, IEEE Trans. CAS-23 (1976): C' = T C T^H.
"""
from __future__ import annotations

import numpy as np

K_B = 1.380649e-23
T0 = 290.0


class Circuit:
    def __init__(self, f: np.ndarray, z0: float = 50.0):
        self.f = np.asarray(f, dtype=float)
        self.w = 2 * np.pi * self.f
        self.z0 = z0
        self.nodes: dict[str, int] = {}
        self.stamps = []      # (node index list, Y[nf,n,n], C[nf,n,n] or None)
        self.ports: list[str] = []

    # ------------------------------------------------------------- nodes
    def _idx(self, name: str) -> int:
        if name in ("0", "gnd", "GND"):
            return -1
        if name not in self.nodes:
            self.nodes[name] = len(self.nodes)
        return self.nodes[name]

    # ------------------------------------------------------------ stamps
    def add_y(self, a: str, b: str, y, T: float | None = T0, label: str = ""):
        """Two-terminal admittance y(f) between nodes a and b.
        T=None makes it noiseless (ideal element); otherwise thermal noise
        4kT Re(y) at temperature T (valid for a passive one-port)."""
        y = np.broadcast_to(np.asarray(y, dtype=complex), self.f.shape)
        Y = np.zeros((len(self.f), 2, 2), complex)
        Y[:, 0, 0] = y
        Y[:, 1, 1] = y
        Y[:, 0, 1] = -y
        Y[:, 1, 0] = -y
        C = None if T is None else 2 * K_B * T * (Y + np.conj(np.transpose(Y, (0, 2, 1))))
        self.stamps.append(([self._idx(a), self._idx(b)], Y, C, label))

    def add_z(self, a: str, b: str, z, T: float | None = T0, label: str = ""):
        z = np.broadcast_to(np.asarray(z, dtype=complex), self.f.shape)
        self.add_y(a, b, 1.0 / z, T, label)

    def add_twoport_y(self, p1: str, p2: str, ref: str, Y2, CY2=None, label: str = ""):
        """2-port given by its Y matrix (ports p1-ref, p2-ref) and optional
        noise-current correlation matrix CY2 (None = noiseless). Stamped as a
        3-terminal indefinite admittance so `ref` need not be ground."""
        Y2 = np.asarray(Y2, complex)
        T = np.array([[1, 0], [0, 1], [-1, -1]], complex)
        Y3 = T @ Y2 @ T.T                                   # indefinite admittance
        C3 = None if CY2 is None else T @ np.asarray(CY2, complex) @ T.conj().T
        self.stamps.append(([self._idx(p1), self._idx(p2), self._idx(ref)], Y3, C3, label))

    def add_passive_twoport_y(self, p1, p2, ref, Y2, T=T0, label=""):
        Y2 = np.asarray(Y2, complex)
        C = 2 * K_B * T * (Y2 + np.conj(np.transpose(Y2, (0, 2, 1))))
        self.add_twoport_y(p1, p2, ref, Y2, C, label)

    def port(self, node: str):
        self._idx(node)
        self.ports.append(node)

    # ------------------------------------------------------------- solve
    def _assemble(self, skip_noise_labels=()):
        n = len(self.nodes)
        nf = len(self.f)
        Y = np.zeros((nf, n, n), complex)
        C = np.zeros((nf, n, n), complex)
        for idx, Ys, Cs, label in self.stamps:
            for a, ia in enumerate(idx):
                if ia < 0:
                    continue
                for b, ib in enumerate(idx):
                    if ib < 0:
                        continue
                    Y[:, ia, ib] += Ys[:, a, b]
                    if Cs is not None and label not in skip_noise_labels:
                        C[:, ia, ib] += Cs[:, a, b]
        return Y, C

    def solve(self, skip_noise_labels=()):
        """Return a TwoPort (Y, C_Y) seen at the declared ports."""
        assert len(self.ports) == 2, "exactly two ports"
        Y, C = self._assemble(skip_noise_labels)
        n = Y.shape[1]
        p = [self.nodes[x] for x in self.ports]
        q = [i for i in range(n) if i not in p]
        Ypp = Y[:, p][:, :, p]
        if q:
            Ypq = Y[:, p][:, :, q]
            Yqp = Y[:, q][:, :, p]
            Yqq = Y[:, q][:, :, q]
            X = np.linalg.solve(Yqq, np.concatenate([Yqp, np.eye(len(q))[None].repeat(len(self.f), 0)], axis=2))
            Yred = Ypp - Ypq @ X[:, :, :2]
            # noise currents referred to port nodes: i_p - Ypq Yqq^-1 i_q
            Tm = np.zeros((len(self.f), 2, n), complex)
            Tm[:, :, p] = np.eye(2)
            Tm[:, :, q] = -Ypq @ X[:, :, 2:]
            Cred = Tm @ C @ np.conj(np.transpose(Tm, (0, 2, 1)))
        else:
            Yred, Cred = Ypp, C[:, p][:, :, p]
        return TwoPort(self.f, Yred, Cred, self.z0)


class TwoPort:
    """Linear noisy 2-port: Y matrix and noise-current correlation matrix C_Y."""

    def __init__(self, f, Y, CY, z0=50.0):
        self.f, self.Y, self.CY, self.z0 = np.asarray(f), Y, CY, z0

    @property
    def s(self):
        I = np.eye(2)[None]
        zy = self.z0 * self.Y
        return (I - zy) @ np.linalg.inv(I + zy)

    @property
    def abcd(self):
        Y = self.Y
        y21 = Y[:, 1, 0]
        A = np.empty_like(Y)
        A[:, 0, 0] = -Y[:, 1, 1] / y21
        A[:, 0, 1] = -1 / y21
        A[:, 1, 0] = -(Y[:, 0, 0] * Y[:, 1, 1] - Y[:, 0, 1] * Y[:, 1, 0]) / y21
        A[:, 1, 1] = -Y[:, 0, 0] / y21
        return A

    @property
    def CA(self):
        A = self.abcd
        T = np.zeros_like(A)
        T[:, 0, 1] = A[:, 0, 1]
        T[:, 1, 0] = 1
        T[:, 1, 1] = A[:, 1, 1]
        return T @ self.CY @ np.conj(np.transpose(T, (0, 2, 1)))

    def noise_params(self):
        """Return Fmin (linear), Yopt (S), Rn (ohm) from C_A."""
        CA = self.CA
        kt4 = 4 * K_B * T0
        rn = CA[:, 0, 0].real / kt4
        c12 = CA[:, 0, 1] / kt4          # <v i*>/4kT0
        c22 = CA[:, 1, 1].real / kt4
        # i = Yc v + iu ; Yc = <i v*>/<|v|^2> = conj(c12)/rn
        yc = np.conj(c12) / rn
        gu = c22 - np.abs(yc) ** 2 * rn
        gopt = np.sqrt(np.maximum(gu / rn + yc.real ** 2, 0))
        yopt = gopt - 1j * yc.imag
        fmin = 1 + 2 * rn * (yc.real + gopt)
        return fmin, yopt, rn

    def F(self, ys):
        """Noise factor for source admittance ys, straight from C_A
        (F = 1 + <|i + Ys v|^2> / (4kT0 Gs)); works even when Rn = 0."""
        CA = self.CA / (4 * K_B * T0)
        ys = np.asarray(ys, complex)
        num = CA[:, 1, 1].real + np.abs(ys) ** 2 * CA[:, 0, 0].real + 2 * np.real(ys * CA[:, 0, 1])
        return 1 + num / ys.real

    def nf50_db(self):
        return 10 * np.log10(self.F(1 / self.z0))


def gamma_to_y(g, z0=50.0):
    return (1 - g) / (1 + g) / z0


def y_to_gamma(y, z0=50.0):
    return (1 - y * z0) / (1 + y * z0)


def noise_ca_from_params(nfmin_db, gopt, rn_ohm, z0=50.0):
    """C_A (4kT0-scaled to absolute) from Touchstone noise parameters."""
    fmin = 10 ** (np.asarray(nfmin_db) / 10)
    yopt = gamma_to_y(np.asarray(gopt), z0)
    rn = np.asarray(rn_ohm)
    kt4 = 4 * K_B * T0
    CA = np.zeros((len(fmin), 2, 2), complex)
    CA[:, 0, 0] = rn
    CA[:, 0, 1] = (fmin - 1) / 2 - rn * np.conj(yopt)
    CA[:, 1, 0] = np.conj(CA[:, 0, 1])
    CA[:, 1, 1] = rn * np.abs(yopt) ** 2
    return kt4 * CA


def cy_from_ca(Y, CA):
    """C_Y = T C_A T^H, T = [[-Y11, 1], [-Y21, 0]]."""
    T = np.zeros_like(Y)
    T[:, 0, 0] = -Y[:, 0, 0]
    T[:, 0, 1] = 1
    T[:, 1, 0] = -Y[:, 1, 0]
    return T @ CA @ np.conj(np.transpose(T, (0, 2, 1)))


def s_to_y(S, z0=50.0):
    I = np.eye(2)[None]
    return np.linalg.inv(I + S) @ (I - S) / z0


def element_powers(c: "Circuit", drive: int = 0):
    """Drive port `drive` from a 50-ohm source (available power 1 W), terminate
    the other port in 50 ohm, and return ({label: dissipated power}, P_load).
    Uses the stamps' own admittances: P = 0.5 Re(v^H Y v)."""
    Y, _ = c._assemble()
    nf, n, _ = Y.shape
    p = [c.nodes[x] for x in c.ports]
    Yt = Y.copy()
    for k in p:
        Yt[:, k, k] += 1 / c.z0
    I = np.zeros((nf, n), complex)
    vs = np.sqrt(8 * c.z0)                    # 1 W available
    I[:, p[drive]] = vs / c.z0
    V = np.linalg.solve(Yt, I[..., None])[..., 0]
    out = {}
    for idx, Ys, Cs, label in c.stamps:
        if not label:
            continue
        v = np.stack([V[:, i] if i >= 0 else np.zeros(nf) for i in idx], axis=1)
        i_ = np.einsum("fab,fb->fa", Ys, v)
        out[label] = out.get(label, 0) + 0.5 * np.real(np.einsum("fa,fa->f", np.conj(v), i_))
    other = p[1 - drive]
    pload = 0.5 * abs(V[:, other]) ** 2 / c.z0
    c._last_V = V
    return out, pload


def terminal_vi(c: "Circuit", label: str, drive: int = 0):
    """After element_powers(): (terminal voltages, currents into terminals)
    of the stamp `label` (e.g. the transistor)."""
    V = c._last_V
    nf = V.shape[0]
    for idx, Ys, Cs, lab in c.stamps:
        if lab == label:
            v = np.stack([V[:, i] if i >= 0 else np.zeros(nf) for i in idx], axis=1)
            return v, np.einsum("fab,fb->fa", Ys, v)
    raise KeyError(label)
