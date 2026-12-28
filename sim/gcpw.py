"""Grounded coplanar waveguide (conductor-backed CPW) impedance.

Two independent methods:
  1. closed form, conformal mapping (Wadell, "Transmission Line Design
     Handbook", 1991, sec. 3.4.3; Ghione & Naldi 1984) with the Gupta
     thickness correction. Ignores solder mask.
  2. quasi-static 2D finite-difference Laplace solution of the actual cross
     section (strip, coplanar grounds, ground plane below, copper thickness,
     optional solder mask). Z0 = 1 / (c * sqrt(C * C_air)), eps_eff = C/C_air.
Agreement between the two (mask off) is the check on both.
"""
from __future__ import annotations

import numpy as np
from scipy.special import ellipk
import scipy.sparse as sp
import scipy.sparse.linalg as spla

C0 = 299792458.0
EPS0 = 8.8541878128e-12


def _kk(k):
    """K(k)/K(k'), modulus convention (scipy ellipk takes m = k^2)."""
    return ellipk(k ** 2) / ellipk(1 - k ** 2)


def gcpw_closed_form(w, s, h, er, t=0.0):
    """w strip width, s gap, h dielectric height to ground plane, t copper (m)."""
    if t > 0:
        d = 1.25 * t / np.pi * (1 + np.log(4 * np.pi * w / t))
        w, s = w + d, s - d
    k = w / (w + 2 * s)
    k1 = np.tanh(np.pi * w / (4 * h)) / np.tanh(np.pi * (w + 2 * s) / (4 * h))
    a = _kk(k)          # K(k)/K(k')
    b = _kk(k1)         # K(k1)/K(k1')
    q = b / a           # (K(k')/K(k)) * (K(k1)/K(k1'))
    eeff = (1 + er * q) / (1 + q)
    z0 = 60 * np.pi / np.sqrt(eeff) / (a + b)
    return z0, eeff


def gcpw_fd(w, s, h, er, t, mask_t=0.0, mask_er=3.8, mask_gap_t=None, side_gnd=None, top_air=None,
            dx=None, return_grid=False, mask_open=None):
    """2D FD Laplace on a uniform grid. Coplanar grounds extend `side_gnd` each
    side (default 4(w+2s)); box walls are grounded far away (Dirichlet 0), which
    models a shielded line - keep the box big. Units: metres.
    mask_open: half-width of a solder-mask opening centred on the strip (None =
    mask everywhere); cells with |x| <= mask_open get no mask."""
    if dx is None:
        dx = min(w, s, t if t > 0 else w) / 6
    side_gnd = side_gnd or 4 * (w + 2 * s)
    top_air = top_air or 8 * (w + 2 * s)
    width = w + 2 * s + 2 * side_gnd
    nx = int(round(width / dx)) + 1
    nt = max(int(round(t / dx)), 1) if t > 0 else 0
    nh = int(round(h / dx))
    nm = int(round(mask_t / dx))
    ng = int(round((mask_t if mask_gap_t is None else mask_gap_t) / dx))
    ny = nh + nt + int(round(top_air / dx)) + 1
    x = np.arange(nx) * dx - width / 2
    # permittivity on cell centres (nx-1, ny-1); y=0 is the ground plane
    eps = np.ones((nx - 1, ny - 1))
    eps[:, :nh] = er
    # conductor masks on nodes
    fixed = np.zeros((nx, ny), bool)
    val = np.zeros((nx, ny))
    fixed[:, 0] = True                                  # ground plane
    fixed[0, :] = fixed[-1, :] = fixed[:, -1] = True    # far box
    strip = np.abs(x) <= w / 2 + 1e-15
    gnd = np.abs(x) >= w / 2 + s - 1e-15
    j0, j1 = nh, nh + max(nt, 0)
    for j in range(j0, j1 + 1):
        fixed[strip, j] = True; val[strip, j] = 1.0
        fixed[gnd, j] = True
    if nm > 0 or ng > 0:
        xc = (x[:-1] + x[1:]) / 2
        # mask conforms: over metal it sits on top, in the gap it fills down to the laminate
        over_metal = (np.abs(xc) <= w / 2) | (np.abs(xc) >= w / 2 + s)
        for i in range(nx - 1):
            if mask_open is not None and abs(xc[i]) <= mask_open:
                continue
            top = j1 + nm if over_metal[i] else j0 + ng
            eps[i, j0:top] = np.where(eps[i, j0:top] == 1.0, mask_er, eps[i, j0:top])

    def solve(epsc):
        n = nx * ny
        idx = np.arange(n).reshape(nx, ny)
        rows, cols, data = [], [], []
        b = np.zeros(n)
        diag = np.zeros(n)
        # explicit assembly (vectorised)
        I, J = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
        free = ~fixed
        def edge_coef(i, j, di, dj):
            # permittivity of the edge from node (i,j) to (i+di,j+dj): mean of the 2 adjacent cells
            if di != 0:
                ic = np.minimum(i, i + di)
                c1 = epsc[np.clip(ic, 0, nx - 2), np.clip(j - 1, 0, ny - 2)]
                c2 = epsc[np.clip(ic, 0, nx - 2), np.clip(j, 0, ny - 2)]
            else:
                jc = np.minimum(j, j + dj)
                c1 = epsc[np.clip(i - 1, 0, nx - 2), np.clip(jc, 0, ny - 2)]
                c2 = epsc[np.clip(i, 0, nx - 2), np.clip(jc, 0, ny - 2)]
            return 0.5 * (c1 + c2)
        fi, fj = I[free], J[free]
        fk = idx[free]
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = fi + di, fj + dj
            c = edge_coef(fi, fj, di, dj)
            diag[fk] += c
            nk = idx[ni, nj]
            nb_fixed = fixed[ni, nj]
            rows.append(fk[~nb_fixed]); cols.append(nk[~nb_fixed]); data.append(-c[~nb_fixed])
            np.add.at(b, fk[nb_fixed], c[nb_fixed] * val[ni[nb_fixed], nj[nb_fixed]])
        rows.append(fk); cols.append(fk); data.append(diag[fk])
        A = sp.csr_matrix((np.concatenate(data), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
        A = A[fk][:, fk]
        phi = val.copy().ravel()
        phi[fk] = spla.spsolve(A.tocsc(), b[fk])
        phi = phi.reshape(nx, ny)
        # charge on the strip = energy method: C = sum eps (grad phi)^2 (per unit length, V=1)
        gx = np.diff(phi, axis=0)  # (nx-1, ny)
        gy = np.diff(phi, axis=1)  # (nx, ny-1)
        ecx = 0.5 * (np.pad(epsc, ((0, 0), (1, 0)), mode="edge") + np.pad(epsc, ((0, 0), (0, 1)), mode="edge"))
        ecy = 0.5 * (np.pad(epsc, ((1, 0), (0, 0)), mode="edge") + np.pad(epsc, ((0, 1), (0, 0)), mode="edge"))
        W = np.sum(ecx * gx ** 2) + np.sum(ecy * gy ** 2)
        return EPS0 * W, phi

    C, phi = solve(eps)
    Ca, _ = solve(np.ones_like(eps))
    z0 = 1 / (C0 * np.sqrt(C * Ca))
    out = (z0, C / Ca)
    return (out + (x, phi)) if return_grid else out


def solve_width(z_target, s, h, er, t, method="cf", **kw):
    from scipy.optimize import brentq
    if method == "cf":
        fn = lambda w: gcpw_closed_form(w, s, h, er, t)[0] - z_target
    else:
        fn = lambda w: gcpw_fd(w, s, h, er, t, **kw)[0] - z_target
    return brentq(fn, 0.05e-3, 2e-3, xtol=1e-7)


if __name__ == "__main__":
    # sanity: microstrip-like wide-gap limit and a textbook CPW
    mm = 1e-3
    for w, s, h, er, t in [(0.35 * mm, 0.2 * mm, 0.2104 * mm, 4.4, 35e-6)]:
        print("closed form", gcpw_closed_form(w, s, h, er, t))
        print("FD (no mask)", gcpw_fd(w, s, h, er, t))
        print("FD (mask)", gcpw_fd(w, s, h, er, t, mask_t=15e-6, mask_er=3.8))
