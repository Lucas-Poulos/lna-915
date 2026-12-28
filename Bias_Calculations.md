# Bias calculations: BFP740F active bias

Labels used throughout:
* **[CALC]** hand calculation, shown here
* **[SIM]** ngspice with the Infineon BFP740F Gummel-Poon model and the NXP BC857B model (one per half of the BCM857BS), script `sim/bias_analysis.py`, results in `sim/bias_result.json`
* **[DS]** datasheet

Nothing in this document has been measured yet. Hardware_Validation.md §2 is the bench check.

Schematic references:

| Ref | Part | Role |
|---|---|---|
| Q1 | BFP740F | RF device |
| Q2 | BCM857BS matched PNP pair | Q2A = unit 1, servo; Q2B = unit 2, reference |
| R4 | 33 Ω | Rsense |
| R5 | 9.76 kΩ | reference emitter resistor |
| R6 | 43.2 kΩ | reference to GND |
| R3 | 51 Ω | base feed |
| R7 | 27 Ω | series collector resistor |
| L1 | 18 nH | base feed choke / shunt match |
| L2 | 16 nH | collector feed choke / shunt match |
| C7 | 100 nF | servo node |

## 1. Operating point

| Quantity | Target | Why |
|---|---|---|
| Ic | 15 mA | Lowest current that meets OP1dB > +5 dBm after the stabilising losses. Simulated servo-settled CW OP1dB is +6.2 dBm at 15 mA, +5.34 dBm at the worst bias corner (Design_Report.md §7). At 12 mA an earlier iteration gave only +3.6 dBm [SIM]. Datasheet OP1dB is +8 dBm at 15 mA, 3 V, 50 Ω [DS]. |
| VCE | ≈ 2.37 V | VCEO(max) = 4.0 V [DS], about 40 % margin. S21 and NFmin change very little between VCE 2 and 3 V (|S21| 20.83 dB at 2 V/10 mA vs 22.96 dB at 3 V/12 mA is mostly the current [MF]). The 3.3 V rail has no room for more. |
| Supply | 3.3 V | 5 V was rejected. If Q1 is ever cut off (servo start-up, ESD event, open emitter), C-E sees the full rail. At 5 V that exceeds VCEO = 4 V; at 3.3 V it cannot. |

### Voltage budget along the collector path [CALC]
VCE = Vcc − Ic·R4 − Ic·R7 − Ic·R_DC(L2)
= 3.3 − 0.015·33 − 0.015·27 − 0.015·1.7
= 3.3 − 0.495 − 0.405 − 0.026 = **2.37 V**

SIM gives 2.367 V at 15.06 mA. R_DC(L2) is about 1.7 Ω, taken from Re Z at low frequency in the Murata data.

Power: 3.3 V × 15.17 mA = **50.1 mW** total.
* Q1 dissipates 2.37 V × 15.06 mA = 35.7 mW.
* The reference branch draws 51 µA [SIM].

## 2. Why active bias

A BJT biased from a resistor divider holds VBE, and Ic depends on hFE (160-400 [DS]) and on VBE(T) at −2 mV/K. Ic then varies by more than ±40 % over hFE and temperature.

The datasheet hFE spread alone moves a constant-base-current design by a factor of 2.5. An emitter resistor large enough to stabilise it would have to be RF-bypassed, and on a 3.3 V rail it costs VCE headroom.

The servo here measures Ic directly, as the drop across R4, and holds that drop constant. Q1's hFE then only enters through its base current.

## 3. How the servo sets Ic [CALC]

Reference (Q2B, diode connected, emitter via R5 to +3.3 V, base = collector = NREF, R6 to GND):

I_ref = (Vcc − V_EB) / (R5 + R6) = (3.3 − 0.62) / (9.76 k + 43.2 k) = **50.6 µA**

SIM gives 51.4 µA. V(R5) = I_ref · R5 = 50.6 µA × 9.76 kΩ = 0.494 V.

Servo (Q2A): base on NREF, emitter on NCC (the collector side of R4), collector drives the base feed NBS → R3 → L1 → Q1 base.
* Q2A conducts just enough to hold V_EB(Q2A) = V_EB(Q2B). The emitters then sit at the same voltage, so V(R4) = V(R5) = 0.494 V.
* R4 carries Q1's collector current plus Q2A's emitter current, which is Q1's base current:

Ic = V(R5)/R4 − Ib(1 + 1/β_Q2) ≈ 0.494/33 − 0.060 mA = **14.9 mA**

SIM: 15.06 mA (the residual is the ΔV_EB term in §4).

Design rule used by `sim/spice_lna.design_bias()`:
1. V(R4) ≈ 0.5 V, so R4 = 0.5 V / 15 mA = 33 Ω (E24).
2. R6 sets I_ref ≈ 50 µA.
3. R5 (E96) is picked by SPICE so that Ic lands closest to 15 mA.

## 4. Sensitivities [CALC] vs [SIM]

### Q1 hFE
Q2A's V_EB depends on its own current, which equals Ib(Q1). Relative to the reference:
ΔV_EB = V_T · ln(Ib(Q1)/I_ref)

At nominal, Ib = 60 µA vs I_ref = 51 µA, so ΔV_EB = 4.2 mV.

If hFE drops from 250 to 160, Ib rises to 94 µA:
* ΔV_EB rises by V_T · ln(94/60) = 11.7 mV
* ΔIc = 11.7 mV / 33 Ω = **0.35 mA (2.4 %)**

The direct Ib term adds −0.034 mA. [SIM]: hFE ×0.64 → −2.5 %, ×1.6 → +2.5 %.

For comparison, with no servo Ic would follow hFE at −36 % / +60 %.

### Q2 V_EB mismatch
2 mV maximum [DS, Diodes DS37299 at 2 mA]. ΔIc/Ic = 2 mV / 0.494 V = **±0.4 %**. Not modelled in SPICE, since both halves use the same model.

### Temperature
* The matched pair cancels V_EB(T) to first order.
* What remains:
  * ΔV_EB from the hFE term, which scales with V_T ∝ T, and the BFP740F hFE itself changes with temperature;
  * thick-film R4/R5 tempco (KOA RK73, ±100-200 ppm/K, mostly common mode between R4 and R5).

[SIM] over −40 / +85 °C ambient (Q1 self-heating included, below): **−2.8 % / +2.4 %**. The BFP740F model's hFE rises at low temperature (389 at −40 °C vs 251 at 25 °C). That is consistent with SiGe HBT behaviour and is the manufacturer model's XTB.

### Supply
I_ref ∝ (Vcc − V_EB), so ΔIc/Ic = ΔVcc/(Vcc − V_EB) = 5 % × 3.3/2.68 = **±6.2 %** for ±5 %. [SIM]: ±5.9 %.

This is the largest sensitivity. It is accepted because:
1. The rail comes from a regulator on the host board.
2. A regulated reference (TL431-class) would add a part and about 100 µA for an error that is not a spec problem at 15 mA.

### All corners together [SIM]

Ambient −40/25/85 °C × hFE ×0.64/1/1.6 × Vcc 3.135/3.3/3.465 V: 27 runs. Selected rows:

| T (°C) | hFE scale | Vcc (V) | Ic (mA) | VCE (V) | hFE | Tj (°C) | I_total (mA) |
|---|---|---|---|---|---|---|---|
| −40 | 0.64 | 3.135 | 13.46 | 2.302 | 259 | −26.1 | 13.56 |
| −40 | 1.0 | 3.3 | 14.64 | 2.394 | 390 | −24.2 | 14.73 |
| −40 | 1.6 | 3.465 | 15.83 | 2.486 | 602 | −22.3 | 15.91 |
| 25 | 0.64 | 3.3 | 14.68 | 2.390 | 162 | 40.8 | 14.83 |
| 25 | 1.0 | 3.135 | 14.18 | 2.257 | 257 | 39.4 | 14.28 |
| **25** | **1.0** | **3.3** | **15.06** | **2.367** | **251** | **41.0** | **15.17** |
| 25 | 1.0 | 3.465 | 15.95 | 2.477 | 245 | 42.8 | 16.07 |
| 25 | 1.6 | 3.3 | 15.44 | 2.344 | 398 | 41.3 | 15.53 |
| 85 | 0.64 | 3.135 | 14.08 | 2.261 | 120 | 99.3 | 14.25 |
| 85 | 1.0 | 3.3 | 15.42 | 2.344 | 182 | 101.3 | 15.56 |
| 85 | 1.6 | 3.465 | 16.77 | 2.427 | 282 | 103.3 | 16.88 |

**Ic stays within 13.46-16.77 mA (−10.7 % / +11.3 %) at every corner, and VCE within 2.21-2.52 V.** OP1dB at the low-current corner is checked with the nonlinear model in Design_Report.md §7.

## 5. Self-heating [CALC]
Tj = Ta + P·(RthJS + RthSA) = 25 + 35.7 mW × (300 + 150) K/W = **41.1 °C**

* RthJS = 300 K/W [DS].
* RthSA = 150 K/W is ASSUMED for a small 4-layer board with GND pours; it has not been measured.

At 85 °C ambient, Tj ≈ 101 °C, far below the 150 °C maximum [DS]. The SIM iterates Tj and feeds it back into the model's temperature.

## 6. Servo loop stability [CALC]
* Loop gain T = gm(Q2A)·R4·β(Q1) = Ic·R4/V_T = 15 mA × 33 Ω / 25.9 mV = **19** (25.6 dB). This also gives the ≈1/20 suppression of the hFE error.
* Dominant pole at NBS: C7 = 100 nF against (R3 + rπ(Q1)), with rπ = β/gm = 250/(15 mA/25.9 mV) = 432 Ω.
  * f_p = 1/(2π · 483 Ω · 100 nF) = 3.3 kHz
  * unity-gain crossover ≈ 19 × 3.3 kHz ≈ **63 kHz**
* Next pole at NCC: R4 against C4 (7.8 pF effective) plus the decoupling, about 600 MHz.
* So the loop is single-pole with about 90° phase margin. The time-domain start-up and impulse runs (sim/stability_transient.py) include the servo and settle without ringing.
* Servo time constant ≈ 1/(2π · 63 kHz) ≈ 2.5 µs:
  * CW signals longer than about 10 µs see the **servo-settled** P1dB;
  * shorter bursts see the higher **frozen-bias** P1dB (Design_Report.md §7).

## 7. RF isolation of the bias feed
The bias parts are also part of the matching networks. The optimiser sized them together with the RF path, so they are not "transparent" chokes.

| Element | 915 MHz value (Murata measured data, interpolated) | Role |
|---|---|---|
| L1 18 nH (LQW15AN18NG80) | Z = 2.0 + j102.4 Ω, Q 50, SRF 6.4 GHz | base feed and shunt arm of the input L-match |
| C3 9.4 pF (GJM1555C1H9R4WB01) | Z = 0.10 − j16.7 Ω | completes the shunt arm (L1 + C3 = j85.7 Ω net) and returns RF to ground at NBB |
| R3 51 Ω | — | base feed; damps the NBB node, adding resistive loading at low frequency for μ > 1 down to 30 MHz |
| C7 100 nF | — | servo dominant pole; RF ground for R3 |
| L2 16 nH (LQW15AN16NG80) | Z = 1.7 + j89.4 Ω, Q 53, SRF 7.2 GHz | collector feed and shunt arm of the output L-match |
| C4 7.2 pF | Z = 0.10 − j22.2 Ω | completes the output shunt arm, RF ground at NCC |
| R4 33 Ω | — | Rsense; also damps NCC |
| C8 100 nF, C9 1 µF, C10 10 µF, FB1 BLM15PX601SN1D | — | supply filter. FB1 is 600 Ω at 100 MHz, 900 mA, 0.23 Ω max DCR [DS via DigiKey] |

R3 and R4 add some resistive loading at the base and collector. That is a deliberate part of the low-frequency stability: μ ≥ 1.004 at 30 MHz [SIM]. It costs about 0.1-0.2 dB of NF, included in the simulated NF of 1.17 dB.
