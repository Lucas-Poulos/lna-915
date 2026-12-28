"""Checks of sim/circuit.py against closed-form answers and scikit-rf."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "sim"))
import numpy as np, skrf as rf
from circuit import *

f = np.array([0.5e9, 0.915e9, 2e9])

def test_shunt_resistor():
    for R in (25.0, 200.0):
        c = Circuit(f); c.add_z("a", "0", R); c.add_z("a", "b", 1e-9, T=None); c.port("a"); c.port("b")
        # tiny noiseless series link keeps 2 nodes; F = 1 + Z0/R
        assert np.allclose(c.solve().F(1/50), 1 + 50/R, rtol=1e-6)

def test_attenuator_nf_equals_loss():
    # 6 dB matched pi pad: Rshunt=150.48, Rseries=37.35
    c = Circuit(f); c.add_z("a","0",150.476); c.add_z("b","0",150.476); c.add_z("a","b",37.352)
    c.port("a"); c.port("b"); tp = c.solve()
    s21 = 20*np.log10(abs(tp.s[:,1,0])); assert np.allclose(s21, -6.0, atol=0.01)
    assert np.allclose(tp.nf50_db(), 6.0, atol=0.01)
    assert np.all(abs(tp.s[:,0,0]) < 1e-3)

def test_noise_param_roundtrip_and_skrf():
    # arbitrary active 2-port with noise params; compare with scikit-rf's nf()
    S = np.array([[[0.6*np.exp(-1j*1.0), 0.05*np.exp(1j*0.8)],[6*np.exp(1j*2.0), 0.5*np.exp(-1j*0.6)]]]*3)
    nfmin = np.array([0.4, 0.5, 0.7]); gopt = 0.3*np.exp(1j*np.array([0.2,0.4,0.8])); rn = np.array([8., 7., 6.])
    Y = s_to_y(S); CA = noise_ca_from_params(nfmin, gopt, rn); CY = cy_from_ca(Y, CA)
    c = Circuit(f); c.add_twoport_y("i","o","0",Y,CY); c.port("i"); c.port("o"); tp = c.solve()
    fm, yo, r = tp.noise_params()
    assert np.allclose(10*np.log10(fm), nfmin, atol=1e-9)
    assert np.allclose(y_to_gamma(yo), gopt, atol=1e-9)
    assert np.allclose(r, rn, rtol=1e-9)
    assert np.allclose(tp.s, S, atol=1e-12)
    n = rf.Network(frequency=rf.Frequency.from_f(f, unit="hz"), s=S, z0=50)
    n.set_noise_a(n.frequency, nfmin_db=nfmin, gamma_opt=gopt, rn=rn)
    for zs in (50, 30+20j):
        assert np.allclose(10*np.log10(tp.F(1/zs)), 10*np.log10(n.nf(zs)), atol=1e-6)
    # Friis: 3 dB matched pad in front of the device, then compare with skrf cascade
    pad = Circuit(f); pad.add_z("a","0",292.4); pad.add_z("b","0",292.4); pad.add_z("a","b",17.61); pad.port("a"); pad.port("b"); pt = pad.solve()
    c2 = Circuit(f); c2.add_z("a","0",292.4); c2.add_z("m","0",292.4); c2.add_z("a","m",17.61)
    c2.add_twoport_y("m","o","0",Y,CY); c2.port("a"); c2.port("o"); t2 = c2.solve()
    pn = rf.Network(frequency=n.frequency, s=pt.s, z0=50)
    pn.set_noise_a(pn.frequency, nfmin_db=10*np.log10(pt.noise_params()[0]), gamma_opt=y_to_gamma(pt.noise_params()[1]), rn=pt.noise_params()[2])
    casc = pn ** n
    assert np.allclose(t2.s, casc.s, atol=1e-9)
    assert np.allclose(10*np.log10(t2.F(1/50)), 10*np.log10(casc.nf(50)), atol=1e-6)

def test_series_feedback_ref_not_ground():
    # device stamped with ref node 'e' and a 0-ohm-ish noiseless link to ground == grounded device
    S = np.array([[[0.6, 0.05],[6, 0.5]]]*3, complex); Y = s_to_y(S)
    c = Circuit(f); c.add_twoport_y("i","o","e",Y); c.add_z("e","0",1e-12,T=None); c.port("i"); c.port("o")
    assert np.allclose(c.solve().s, S, atol=1e-9)

if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"): v(); print("PASS", k)
