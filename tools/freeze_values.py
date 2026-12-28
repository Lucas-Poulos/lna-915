#!/usr/bin/env python3
"""Freeze the optimised component values into design_values.json, the single
source of component values / MPNs / footprints for the schematic generator,
BOM.csv and the reports.

Usage: freeze_values.py sim/opt/<refined>.json  (bias resistors from design_bias)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))

from parts import pn_capacitor, pn_inductor  # noqa: E402

C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
L0402 = "Inductor_SMD:L_0402_1005Metric"
R0402 = "Resistor_SMD:R_0402_1005Metric"
LIB = "lna915"


def koa(r: float) -> str:
    """KOA RK73H 0402 1 % ordering code: RK73H1ETTP + 4-character value + F."""
    if r < 100:
        whole, frac = int(r), int(round((r - int(r)) * 10))
        code = f"{whole}R{frac}" if r >= 10 else f"{whole}R{int(round((r - int(r)) * 100)):02d}"
    else:
        exp = 0
        m = r
        while m >= 1000:
            m /= 10
            exp += 1
        code = f"{int(round(m)):03d}{exp}"
    return f"RK73H1ETTP{code}F"


def fmt_r(r):
    if r >= 1000:
        return f"{r / 1000:g}k"
    return f"{r:g}"


def lq(v):
    pn, tol = pn_inductor(v, "80")
    return dict(value=f"{v:g}nH", mpn=pn + "D", mfr="Murata", fp=L0402,
                sim=f"Murata S-param {pn}.s2p", tol=tol)


def gj(v):
    pn, tol = pn_capacitor(v)
    return dict(value=f"{v:g}pF", mpn=pn + "D", mfr="Murata", fp=C0402,
                sim=f"Murata S-param {pn}.s2p", tol=tol)


def rr(v, note=""):
    return dict(value=fmt_r(v), mpn=koa(v), mfr="KOA", fp=R0402, note=note,
                sim="R + 0.7 nH || 30 fF (KOA KDST_TN-010)")


def main(src: str, bias_json: str):
    p = json.loads(Path(src).read_text())
    p = p.get("snapped", p)
    # line lengths as drawn on the generated PCB (tools/pcb/gen_pcb.py)
    if (ROOT / "analysis/pcb_lengths.json").exists():
        from lna import layout_lengths
        p.update(layout_lengths())
    b = json.loads(Path(bias_json).read_text())
    refs = {
        "J1": dict(value="SMA-J-P-H-ST-EM1", mpn="SMA-J-P-H-ST-EM1", mfr="Samtec", lcsc="C5199907",
                   fp=f"{LIB}:SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount_1.57mm", note="RF_IN"),
        "J2": dict(value="SMA-J-P-H-ST-EM1", mpn="SMA-J-P-H-ST-EM1", mfr="Samtec", lcsc="C5199907",
                   fp=f"{LIB}:SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount_1.57mm", note="RF_OUT"),
        "Q1": dict(value="BFP740F", mpn="BFP740FH6327XTSA1", mfr="Infineon",
                   fp=f"{LIB}:Infineon_TSFP-4-1", note="EOL (Infineon); DigiKey last-time-buy 2027-05-15",
                   sim="Infineon s2p + noise (VCE 2.5 V); Gummel-Poon BFP740F.mdl v1.1"),
        "Q2": dict(value="BCM857BS", mpn="BCM857BS-7-F", mfr="Diodes Inc.",
                   fp="Package_TO_SOT_SMD:SOT-363_SC-70-6", lcsc="C105896", note="matched PNP pair, active bias",
                   sim="NXP BC857B GP model (LTspice standard.bjt) per half"),
        "C1": gj(p["C1"]), "C2": gj(p["C2"]), "C3": gj(p["C3"]), "C4": gj(p["C4"]),
        "C5": gj(p["Cf"]), "C6": gj(p["Ch"]),
        "L1": lq(p["L1"]), "L2": lq(p["L2"]), "L3": lq(p["Le"]), "L4": lq(p["Le"]),
        "R1": rr(p["Rf"], "C-B feedback"), "R2": rr(p["Rh"], "collector RC snubber"),
        "R3": rr(p["Rbf"], "base feed"), "R4": rr(b["Rsense"], "Ic sense"),
        "R5": rr(b["R1"], "bias reference (sets Ic)"), "R6": rr(b["R2"], "bias reference"),
        **({"R7": rr(p["Rs"], "collector series R (HF stability)")} if p.get("Rs") else {}),
        "C7": dict(value="100nF", mpn="GRM155R71C104KA88D", mfr="Murata", fp=C0402, lcsc="C71629", note="servo node"),
        "C8": dict(value="100nF", mpn="GRM155R71C104KA88D", mfr="Murata", fp=C0402, lcsc="C71629"),
        "C9": dict(value="1uF", mpn="CL05A105KP5NNNC", mfr="Samsung", fp=C0402, lcsc="C14445",
                   note="GRM155R61A105KE15D obsolete (DigiKey)"),
        "C10": dict(value="10uF", mpn="GRM188R61A106KE69D", mfr="Murata", fp=C0603, lcsc="C77044",
                    note="alt Samsung CL10A106KP8NNNC (DigiKey)"),
        "FB1": dict(value="BLM15PX601SN1D", mpn="BLM15PX601SN1D", mfr="Murata",
                    fp="Inductor_SMD:L_0402_1005Metric", lcsc="C160977", note="supply filter, 900 mA, 0.23 ohm max"),
        "C11": dict(value="DNP", fp=C0402, dnp=True, note="input shunt tuning pad"),
        "C12": dict(value="DNP", fp=C0402, dnp=True, note="output shunt tuning pad"),
        "J3": dict(value="+3V3 GND", mpn="PH1-02-UA", mfr="Adam Tech", lcsc="C5828287",
                   fp="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"),
        "TP1": dict(value="+3V3", fp="TestPoint:TestPoint_Pad_D1.0mm"),
        "TP2": dict(value="NCC", fp="TestPoint:TestPoint_Pad_D1.0mm"),
        "TP3": dict(value="GND", fp="TestPoint:TestPoint_Pad_D1.0mm"),
    }
    out = dict(source=str(Path(src).resolve().relative_to(ROOT)), bias=b, params=p, refs=refs,
               summary=(f"Q1 BFP740F at VCE ~{b.get('VCE', 2.7):.2f} V, Ic {b['Ic_mA']:.1f} mA from +3.3 V "
                        f"(PNP active bias Q2).\nCE + inductive degeneration (L3||L4), C-B feedback R1/C5,\n"
                        f"collector snubber R2/C6{', series collector R7' if p.get('Rs') else ''}, high-pass L-match in (C1/L1) and out (C2/L2).\n"
                        "PCB: JLC04161H-7628, 50 ohm GCPW w 0.30 / gap 0.20 mm on L1 over L2."))
    (ROOT / "design_values.json").write_text(json.dumps(out, indent=1))
    print("wrote design_values.json")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
