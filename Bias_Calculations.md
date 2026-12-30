# Bias calculations: SAV-551+ active bias (v2)

Labels used throughout:
* **[CALC]** hand calculation, shown here
* **[SIM]** ngspice DC and transient runs, script `sim/v2_bias.py`, results in `sim/v2_bias_result.json`. Models used:
  * **Q1: a behavioural DC fit made in this repository, not a vendor model.** Mini-Circuits supplies no SPICE model for the SAV-551+, only an ADS EEHEMT kit. The fit (below) reproduces the datasheet I-V table.
  * Q2: NXP BC857B Gummel-Poon, one per half of the BCM857BS. This is the same stand-in as v1, because the Diodes model could not be downloaded automatically.
* **[DS]** datasheet: Mini-Circuits SAV-551+ REV. F; Diodes BCM857BS.
* **[MF]** manufacturer data file: the Mini-Circuits/Modelithics S-parameter headers, which state the VGS used at each bias point.

Nothing in this document has been measured. Hardware_Validation.md §2 is the bench check. The v1 (BFP740F) version of this document is in git history on `main`.

Schematic references:

| Ref | Part | Role |
|---|---|---|
| Q1 | SAV-551+ (GaAs E-pHEMT, SOT-343: 1 D, 2 S, 3 G, 4 S) | RF device |
| Q2 | BCM857BS matched PNP pair | Q2A = unit 1, servo; Q2B = unit 2, reference |
| R4 | 10 Ω | ID sense |
| R5 | 5.9 kΩ | reference emitter resistor, sets ID |
| R6 | 102 kΩ | reference to GND, sets I_ref |
| **R8** | **13.7 kΩ** | **new in v2.** Servo load: converts Q2A's collector current into V_GS |
| R3 | 200 Ω | gate feed |
| R7 | 1 Ω | series drain resistor |
| L1 | 14 nH | gate feed choke and shunt arm of the input match |
| L2 | 16 nH | drain feed choke and shunt arm of the output match |
| C7 | 100 nF | servo node (NG), dominant pole |

## 1. Operating point

| Quantity | Value | Why |
|---|---|---|
| ID | **15.19 mA** [SIM] (target 15 mA) | The datasheet's characterisation point: 3 V / 15 mA [DS]. The Mini-Circuits S-parameter and noise files exist at 3 V / 10, 15, 20 mA [MF], so the design sits on measured data. 15 mA is also the lowest current at which the CALC P1dB proxy stays above +5 dBm at the lowest-current bias corner (12.7 mA → about +5.4 dBm; Design_Report.md §7). At 10 mA the proxy is +3.35 dBm and S11 is −16.2 dB [SIM]. |
| VDS | **3.10 V** [SIM] | Absolute maximum VDS 5 V [DS]. If Q1 is ever off (open drain path, start-up, ESD damage), the drain sees the full 3.3 V rail, still 1.7 V under the rating. |
| VGS | **0.340 V** [SIM] | Datasheet 0.22 / 0.34 / 0.46 V min / typ / max at 3 V / 15 mA [DS]. The S-parameter header gives 0.3354 V for the 3 V / 15 mA file [MF]. |
| Supply | 3.3 V, 15.24 mA, **50.3 mW** [SIM] | 5 V is not used. With Q1 off, VDS would equal the 5 V absolute maximum, which leaves no margin. |
| Q1 dissipation | 3.10 V × 15.19 mA = **47.1 mW** | 13 % of the 360 mW Pdiss rating [DS]. |

### Voltage budget along the drain path [CALC]
VDS = Vcc − (ID + I_Q2A)·R4 − ID·(R7 + R_DC(L2))
= 3.3 − 15.22 mA × 10 Ω − 15.19 mA × (1 + 2.0) Ω
= 3.3 − 0.152 − 0.046 = **3.102 V**

* SIM gives 3.102 V.
* R_DC(L2) = 2.0 Ω is an ASSUMED upper bound for the LQW15AN 10-27 nH parts. v1 used 1.7 Ω, read from the low-frequency Re Z of the Murata data for 16 nH.

Compared with v1, the budget is much easier. A BJT servo needed 0.5 V across Rsense and the stabiliser needed 27 Ω in series with the collector. v2 uses 0.15 V and 1 Ω, so VDS is 3.1 V against v1's VCE of 2.37 V.

## 2. Why the v1 servo needed a change

The v1 servo fed Q1's **base current** through R3 and L1. Q2A's collector current *was* Q1's base current, so the loop closed through the BJT's β.

A FET gate draws no DC current (gate leakage is in the nA range). Without a load, Q2A's collector would have nothing to sink into, and the gate voltage would be undefined. **R8 from NG to GND** gives Q2A a load:

V_GS ≈ V_NG = I_C(Q2A) · R8

(R3 drops nothing, since no gate current flows.) The servo now adjusts Q2A's collector current until R8 develops the V_GS that makes ID·R4 equal the reference drop.

The pHEMT still needs active bias, for a different reason from the BJT. Its threshold spread is wide: VGS at 15 mA is 0.22-0.46 V [DS], ±0.12 V, and gm = 251 mS [DS]. A fixed gate voltage would leave ID anywhere from 1.4 mA to 50 mA at VDS 3 V [CALC, from the fitted model of §4]. The servo removes that spread.

## 3. How the servo sets ID [CALC]

**Reference.** Q2B is diode-connected: emitter via R5 to +3.3 V, base = collector = NREF, and R6 from NREF to GND.

I_ref = (Vcc − V_EB) / (R5 + R6) = (3.3 − 0.52) / (5.9 k + 102 k) = **25.8 µA**

* V_EB = 0.52 V is the BC857B model's value at 26 µA [SIM]. That is lower than v1's 0.62 V because the current is half.
* The drop across R5 is V(R5) = I_ref·R5 = 25.8 µA × 5.9 kΩ = **0.152 V**.

**Servo.** Q2A has its base on NREF and its emitter on NCC (the drain side of R4). Its collector drives NG, which carries R8, C7, and R3 to the gate.
* Q2A conducts until V_EB(Q2A) = V_EB(Q2B) + V_T·ln(I_C2/I_ref).
* R4 carries ID plus Q2A's emitter current, so
  (ID + I_C2)·R4 = I_ref·R5 − V_T·ln(I_C2/I_ref).

**Choosing R8.** R8 is chosen so that I_C2 = I_ref at the typical V_GS. The log term is then zero at the nominal point:

R8 = V_GS(typ) / I_ref = 0.34 V / 25.8 µA ≈ 13.2 kΩ → **13.7 kΩ** (E96, picked in SPICE for ID closest to 15 mA)

ID = I_ref·R5/R4 − I_C2 = 0.152/10 − 0.025 mA = **15.2 mA**

SIM: 15.19 mA, VNCC = 3.148 V, V(R4) = 0.152 V, I_R8 = 24.8 µA.

### Why I_ref is 25 µA and not 50 µA: the gate fault
Suppose the drain path opens (L2, R7 or Q1's drain joint). ID drops to zero, and the servo drives Q2A hard to try to raise it. With no drain current, the only place Q2A's collector current can go besides R8 is the **gate diode**. Rating: IGS ≤ 2 mA [DS].

How hard Q2A can be driven is set by how much V_EB headroom it gains when ID·R4 disappears, which is I_ref·R5 = V(R4). So the fault current scales with I_ref.

| Option | Fault I_G [SIM] | Result |
|---|---|---|
| R4 10 Ω, I_ref 25 µA, R8 13.7 k (chosen) | **1.35 mA** (VGS 0.76 V) | under the 2 mA rating |
| R4 10 Ω, I_ref 50 µA, R8 6.8 k | 2.26 mA | **exceeds** IGS |
| R4 15 Ω (V(R4) 0.23 V) | 2.39 mA | **exceeds** IGS |

R3 (200 Ω) is in series with the gate and adds to the limit; the SIM includes it.

The gate diode model (IS 3.4·10⁻¹⁴ A, N 1.2, so 1 mA at 0.75 V) is ASSUMED, chosen to be consistent with the 0.7 V V_GS rating. The fault current depends on it only weakly, because Q2A's drive is the limit.

## 4. The Q1 DC model (behavioural fit, not a vendor model)

`sim/v2_bias.py` fits the datasheet I-V table: ID vs VDS 0-5 V at VGS 0.2/0.3/0.4/0.5 V, 204 points, extracted from SAV-551+_VIEW.pdf with pdftotext. The fitted form is

ID = K·(2nV_T·ln(1 + exp((V_GS − V_TH + σ·V_DS)/(2nV_T))))² · tanh(a·V_DS) · (1 + λ·V_DS)

| Parameter | K | V_TH | n | a | λ | σ |
|---|---|---|---|---|---|---|
| Fit | 0.602 A/V² | 0.2235 V | 0.871 | 8.19 /V | 0.0668 /V | 0.0101 |

* Fit error: 8 % RMS above 2 mA (66 % worst case, near the knee at low current).
* The model gives V_GS(3 V, 15 mA) = 0.3354 V. The S-parameter header gives 0.3354 V [MF], and the datasheet 0.34 V typ [DS].
* **Process spread** is modelled by shifting V_TH so that V_GS(3 V, 15 mA) spans the datasheet 0.22 / 0.34 / 0.46 V.
* **No temperature coefficient is modelled for Q1.** The servo holds ID against any V_GS shift, whatever its cause, and the V_TH sweep (±0.12 V) is wider than the threshold drift of a pHEMT over −40 to 85 °C (typically about −1 mV/K, so about ±0.06 V; this figure is not from the SAV-551+ datasheet).
* The model is used only for DC and start-up. RF uses the measured S-parameters [MF].

## 5. Sensitivities [CALC] vs [SIM]

### Q1 threshold spread
From §3, a V_GS change ΔV moves I_C2 = V_GS/R8, and the log term shifts the servo point:

ΔID ≈ −V_T·ln(V_GS/V_GS,typ)/R4 − ΔI_C2

| V_GS at 15 mA | I_C2 | CALC ΔID | SIM ID | SIM Δ |
|---|---|---|---|---|
| 0.22 V (min) | 16.4 µA | +1.08 mA (+7.1 %) | 16.28 mA | +7.2 % |
| 0.34 V (typ) | 24.8 µA | — | 15.19 mA | — |
| 0.46 V (max) | 33.2 µA | −0.76 mA (−5.0 %) | 14.40 mA | −5.2 % |

Without the servo, a fixed V_GS would move ID by about gm·ΔV = 251 mS × 0.12 V ≈ ±30 mA to first order (the fitted model gives 1.4-50 mA, §2). The loop gain (§7) is about 33.

### Q2 V_EB mismatch
2 mV maximum [DS, Diodes DS37299 at 2 mA]. ΔID/ID = 2 mV / 0.152 V = **±1.3 %**. That is three times v1's ±0.4 %, because V(R4) is a third of v1's. It is not modelled in SPICE, since both halves use the same model.

### Temperature
* The matched pair cancels V_EB(T) between Q2A and Q2B.
* What remains is I_ref ∝ (Vcc − V_EB(T)). V_EB falls by about 2 mV/K, so from 25 to 85 °C I_ref rises by 0.12 V / 2.78 V = +4.3 % [CALC], plus the V_T·ln term.
* [SIM] −40 / +85 °C at typical V_GS: **−5.7 % / +5.5 %**.
* The resistor tempco (KOA RK73, ±100-200 ppm/K) is mostly common-mode between R4 and R5.

This is larger than v1's −2.8 / +2.4 %. There, the BJT's rising hFE at low temperature partly cancelled it; a FET has no such term.

### Supply
I_ref ∝ (Vcc − V_EB), so ΔID/ID = ΔVcc/(Vcc − V_EB) = 5 % × 3.3/2.78 = **±5.9 %** for ±5 % [CALC]. [SIM]: −6.9 % / +6.8 %.

This is still the largest single term. It is accepted for the same reason as in v1: the rail comes from a regulator on the host board.

### All corners together [SIM]

V_GS(15 mA) 0.22/0.34/0.46 V × ambient −40/25/85 °C × Vcc 3.135/3.3/3.465 V: 27 runs. Selected rows:

| V_GS15 | T (°C) | Vcc (V) | ID (mA) | VDS (V) | VGS (V) | I_total (mA) |
|---|---|---|---|---|---|---|
| 0.46 | −40 | 3.135 | **12.67** (min) | 2.970 | 0.448 | 12.72 |
| 0.46 | 25 | 3.3 | 14.40 | 3.113 | 0.455 | 14.45 |
| 0.34 | −40 | 3.3 | 14.32 | 3.114 | 0.335 | 14.37 |
| 0.34 | 25 | 3.135 | 14.15 | 2.951 | 0.336 | 14.20 |
| **0.34** | **25** | **3.3** | **15.19** | **3.102** | **0.339** | **15.24** |
| 0.34 | 25 | 3.465 | 16.22 | 3.254 | 0.342 | 16.27 |
| 0.34 | 85 | 3.3 | 16.02 | 3.091 | 0.344 | 16.08 |
| 0.22 | 25 | 3.3 | 16.28 | 3.088 | 0.225 | 16.33 |
| 0.22 | 85 | 3.135 | 16.28 | 2.923 (min) | 0.227 | 16.32 |
| 0.22 | 85 | 3.465 | **18.37** (max) | 3.226 | 0.233 | 18.41 |

**ID stays within 12.67-18.37 mA (−16.6 % / +20.9 %) at every corner, and VDS within 2.92-3.27 V.**

This spread is wider than v1's ±11 %, because three terms add: V_TH spread, temperature and supply. Its RF effect is bracketed in Design_Report.md §6.5 by re-running the amplifier with the measured 3 V / 10 mA and 3 V / 20 mA device files:
* S21 15.96-17.22 dB;
* S11 and S22 better than −15.8 dB;
* NF ≤ 0.70 dB.

All of those stay in spec.

## 6. Start-up [SIM]
A power-up transient, with the supply ramped from 0, is part of `sim/v2_bias.py`:
* V_GS rises monotonically to 0.339 V with **no overshoot**;
* the gate current peak is 1.6 nA;
* ID settles at 15.19 mA without exceeding it.

Because Q1 is an enhancement device, it is off (ID = 0) at V_GS = 0. There is no negative-gate supply and no sequencing problem. A depletion pHEMT would need both.

## 7. Servo loop [CALC]
* The loop runs: ID up → V(R4) up → V_EB(Q2A) down → I_C2 down → V_GS down → ID down.
* Loop gain:
  T = R4 · gm(Q2A) · R8 · gm(Q1)
  = 10 Ω × (24.8 µA / 25.9 mV) × 13.7 kΩ × 251 mS
  = 10 × 0.958 mS × 13.7 k × 0.251 = **33** (30 dB)
  * gm(Q1) = 251 mS is the datasheet value at 3 V / 15 mA [DS].
  * The threshold spread is suppressed by about 1/(1 + T). This matches §5: ±30 mA open-loop shrinks to about ±0.9 mA.
* Dominant pole at NG: C7 = 100 nF against R8 = 13.7 kΩ (the gate is an open circuit at DC, and R8 dominates Q2A's output resistance):
  * f_p = 1/(2π · 13.7 kΩ · 100 nF) = **116 Hz**
  * unity-gain crossover ≈ 33 × 116 Hz ≈ **3.8 kHz**
* Next pole at NCC: R4 (10 Ω) against C4 (30 pF) and the supply decoupling, about 500 MHz. The loop is single-pole with about 90° phase margin, which is consistent with the clean start-up transient.
* Servo time constant ≈ 1/(2π · 3.8 kHz) ≈ **42 µs**, about 17 times slower than v1's 2.5 µs. The servo holds the average drain current, against slow drift and against large-signal rectification. RF bursts much shorter than 40 µs see Q1 with its gate voltage frozen.

## 8. RF isolation of the bias feed
The bias parts are also part of the matching networks. The optimiser sized them together with the RF path. Values at 915 MHz are from Murata measured S-parameters [MF], interpolated:

| Element | Z at 915 MHz | Role |
|---|---|---|
| L1 14 nH (LQW15AN14NG80D) | 1.47 + j78.4 Ω | gate feed and shunt arm of the input L-match |
| C3 11 pF (GJM1555C1H110FB01D) | 0.10 − j14.1 Ω | completes the shunt arm (L1 + C3 = j64.3 Ω net) and returns RF to ground at NBB |
| R3 200 Ω | — | gate feed. Damps the NBB node; resistive loading at low frequency for μ > 1 down to 30 MHz |
| R8 13.7 kΩ, C7 100 nF | — | servo load and dominant pole; C7 is the RF ground for R3 |
| L2 16 nH (LQW15AN16NG80D) | 1.68 + j89.4 Ω | drain feed and shunt arm of the output L-match |
| C4 30 pF (GJM1555C1H300FB01D) | 0.07 − j4.07 Ω | completes the output shunt arm, RF ground at NCC |
| R4 10 Ω | — | ID sense; also damps NCC |
| C8 100 nF, C9 1 µF, C10 10 µF, FB1 BLM15PX601SN1D | — | supply filter (unchanged from v1) |

R3 is 200 Ω in v2 (51 Ω in v1). There is no gate current, so a large feed resistor costs no headroom. At low frequency it adds damping on the gate side, which is where the bare pHEMT's μ is lowest.
