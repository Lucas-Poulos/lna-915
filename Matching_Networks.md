# Matching networks: 915 MHz BFP740F LNA

Labels:
* **[CALC]** hand calculation, shown here
* **[SIM]** simulated: nodal solver `sim/` using Infineon measured S-parameters and noise parameters for the BFP740F, Murata measured S-parameters for every RF capacitor and inductor, and the PCB line lengths measured on the generated board. Script `sim/matching_numbers.py` → `sim/matching_result.json`
* **[MF]** manufacturer measured data (Touchstone files)
* **[DS]** datasheet

Nothing here has been measured on hardware. Hardware_Validation.md covers that.

All values are the final, frozen design (`design_values.json`, source `sim/opt/refined_fbsrs_15_robust.json`).

## 1. Circuit and reference planes

```
 J1 ─ launch ─ 2.76 mm ─ C1 ─ 0.72 mm ─┬─ 0.80 mm ─ B ┐                 ┌ C ─ R7 ─┬─ 1.0 mm ─┬─ 0.92 mm ─ C2 ─ 2.27 mm ─ launch ─ J2
 50 Ω         GCPW    6.9 pF │   (nB0)      │   Q1 BFP740F    │   27 Ω  │ (nC0)    │                5.6 pF   GCPW
                             L1 18 nH       │  E ─ L3 ║ L4    │         L2 16 nH   R2 2.4 Ω
                             │              │       1.3 nH    │         │          C6 0.9 pF
                       (NBB) ┼─ C3 9.4 pF ─ GND    each       │   (NCC) ┼─ C4 7.2 pF ─ GND
                             R3 51 Ω  → servo (Q2A)           │         R4 33 Ω → +3.3 V
                             └───────── C5 1.6 pF ─ R1 510 Ω ─┴─ (feedback nB0 ← nC0, 8.83 mm 0.20 mm trace)
```

* **Planes.** The base pad (B) and collector pad (C) of Q1. The "device" is Q1 plus everything that is not part of an input or output network: the emitter inductors L3/L4 with their 0.40 mm lines and vias, and the C-B feedback R1/C5.
* **Source and load.** What the input network (J1 → B) and the output network (C → J2, including R7 and the R2/C6 snubber) present to those pads with 50 Ω on the far ports.
* **Device-side impedances.** Taken from the driving-point admittance of the whole amplifier at each pad minus the network's own admittance. So they include the feedback exactly as it is wired, from nC0 to nB0.

## 2. What the networks have to do

### 2.1 Where the device lands at 915 MHz [SIM]

The bias point is 2.37 V / 15 mA. The 2.5 V / 15 mA Infineon file is used; VCE barely matters, see Bias_Calculations.md §1.

| Device configuration at the pads | S11 | S22 | S21 | Γopt | Zopt (Ω) | NFmin | Rn |
|---|---|---|---|---|---|---|---|
| Bare: emitter to vias, no feedback | 0.08 − j0.72 | 0.44 − j0.56 | 28.0 dB | 0.10 + j0.03 | 60.4 + j3.6 | 0.59 dB | 11.8 Ω |
| + inductive degeneration (L3 ∥ L4) | 0.33 − j0.27 | 0.58 − j0.25 | 23.8 dB | 0.10 + j0.01 | 60.6 + j0.7 | 0.59 dB | 11.7 Ω |
| + R1/C5 feedback (as built) | −0.11 + j0.14 | 0.02 + j0.21 | 19.4 dB | 0.01 + j0.02 | 51.1 + j1.6 | 1.04 dB | 11.8 Ω |

What the rows show:
1. At 915 MHz the BFP740F's noise match is already close to 50 Ω: Zopt ≈ 60 Ω. Rn = 11.8 Ω is small, so NF is insensitive to source mismatch.
   * NF − NFmin = 4·Rn/Z0 · |Γs − Γopt|² / ((1 − |Γs|²)·|1 + Γopt|²)
   * A Γs error of 0.2 costs only 0.15 dB [CALC].
2. Degeneration (2 × 1.3 nH ∥, ≈ 0.65 nH plus the 0.40 mm lines and vias) is the classic simultaneous-match device. It adds a real part to Zin, which moves S11 toward Γopt*, without adding noise: NFmin is unchanged at 0.59 dB.
3. The R1/C5 feedback moves S11 and S22 close to 0 and pulls Γopt to 50 Ω. It costs 0.45 dB of NFmin (thermal noise of 510 Ω) and about 4 dB of gain. It is there for gain control and stability, not mainly for matching. With degeneration alone the gain is 23.4 dB and μ is 0.33 below 10 GHz. The feedback is not enough on its own, though: without the snubber the circuit oscillates at 4.4 GHz (Design_Report.md §4). That it also does most of the matching is the useful side effect.

**Consequence.** Feedback plus degeneration does most of the matching. The external networks only:
* turn the bias chokes (L1, L2) and DC blocks (C1, C2) into a mild impedance transformation;
* absorb the SMA launch, line and pad parasitics;
* trim S22, which the feedback leaves at Zout ≈ 95 + j31 Ω (below).

### 2.2 Final source and load at the pads [SIM]

| Quantity | Value |
|---|---|
| Γs presented to B | 0.05 + j0.10 (Zs = 53.7 + j10.8 Ω) |
| Γin looking into B (device + feedback, real load) | 0.07 + j0.03 (Zin = 57.4 + j3.0 Ω) |
| Input mismatch at B, \|(Γs − Γin*)/(1 − Γs·Γin)\| | 0.128 (−17.9 dB, matches S11 = −18.1 dB at J1) |
| Γopt at B | 0.01 + j0.02 |
| NF at this Γs (device plane) | 1.065 dB, i.e. 0.026 dB above NFmin |
| Γl presented to C | 0.21 − j0.05 (Zl = 76.2 − j8.3 Ω) |
| Γout looking into C | 0.34 + j0.14 (Zout = 94.9 + j31.2 Ω) |
| Output mismatch at C | 0.171 (−15.3 dB). The port S22 is −20.9 dB because R7 and the snubber sit between this plane and J2. |

The noise match and the power match at the input are the same point within 0.03 dB of NF. The conflict between them (Design_Report.md §2) is resolved by the feedback, which brings Γopt and Γin* together, at the 0.45 dB NFmin cost shown in §2.1.

## 3. Input network: series C1, shunt L1 (+C3) to ground

### 3.1 Why this form
* The base needs a DC feed (servo current through R3 → L1) and a DC block toward J1.
* A **series-C / shunt-L high-pass L-section** uses exactly those two parts as the two matching elements. Nothing is added to the noise-critical path beyond the DC block itself.
* A low-pass form (series L, shunt C) would put an inductor's 2-4 Ω ESR in series with the 50 Ω source. That adds about 0.2-0.3 dB NF at Q ≈ 50 [CALC]. It would also need a separate choke and block.
* The high-pass form also rolls off gain below the band. That helps μ at low frequency, where the BFP740F is least stable (bare-device K < 1 below about 6 GHz [MF]).
* C3 is the RF ground at the cold end of L1 (node NBB). R3 (51 Ω) feeds the servo current and, together with C3, damps the L1 arm. At 915 MHz C3 is not a short:
  * Z(C3) = 0.10 − j16.7 Ω [MF], so it is part of the shunt arm;
  * net shunt reactance = j102.4 − j16.7 = **j85.7 Ω** (L1 Z = 2.03 + j102.4 Ω [MF]).
  * The optimiser sized L1 and C3 together.

### 3.2 Hand check [CALC]
The values below are from the Murata data at 915 MHz. Pads, lines, launch and R3 loading are ignored here.

1. Series C1 6.9 pF: Z = 0.11 − j23.4 Ω, so 50 Ω → 50.1 − j23.4 Ω.
2. Shunt arm j85.7 Ω across it:
   * Y = 1/(50.1 − j23.4) + 1/(j85.7) = (0.01638 + j0.00765) − j0.01167 = 0.01638 − j0.00402 S
   * **Zs ≈ 57.5 + j14.1 Ω** at nB0 (Γs ≈ 0.09 + j0.12)

The full simulation gives Zs = 53.6 + j10.9 Ω at the base pad. It includes:
* the SMA launch (70 Ω, In1/In2 voided);
* 2.76 mm of 50 Ω GCPW to C1;
* 0.80 mm from nB0 to the base pad;
* each 0402 pad's capacitance;
* the 0.215 mm stub to L1;
* R3/C5 loading at NBB.

The 4 Ω / 3 Ω difference is the parasitics. They are why the layout's measured lengths are fed back into the simulation (`analysis/pcb_lengths.json`, read by `lna.layout_lengths()`).

### 3.3 Element data at 915 MHz [MF, Murata measured S-parameters]

| Ref | Part | Z at 915 MHz (Ω) | Q | SRF (GHz) | Tolerance |
|---|---|---|---|---|---|
| C1 | GJM1555C1H6R9WB01D 6.9 pF C0G | 0.11 − j23.4 | 221 | 3.33 | W ±0.05 pF |
| L1 | LQW15AN18NG80D 18 nH wirewound | 2.03 + j102.4 | 50 | 6.31 | G ±2 % |
| C3 | GJM1555C1H9R4WB01D 9.4 pF C0G | 0.10 − j16.7 | 176 | 2.94 | W ±0.05 pF |

* **Inductor family.** LQW15AN (wirewound, Q ≈ 50) was chosen over multilayer types (Q ≈ 15-25 at 1 GHz).
* **Capacitor family.** GJM is Murata's high-Q C0G series. It has 0.05 pF tolerance codes, which is why the tolerance spread hardly moves S11 (sensitivity, `sim/results.json`).
* **SRF.** Every SRF is at least 3× the band. C3's SRF of 2.9 GHz means C3 looks inductive above 3 GHz; the stability analysis uses the measured data to 20 GHz, so this is included.

### 3.4 Loss and noise [SIM]
Replacing every L and C by its lossless reactance lowers NF from 1.166 to 1.088 dB and raises S21 by 0.17 dB. So all the passive losses together cost 0.08 dB of NF, and most of that is L1's ESR at the base.

## 4. Output network: series R7 + snubber, shunt L2 (+C4), series C2

### 4.1 Why this form
* Same high-pass L-section reasoning as the input, mirrored: L2 is the collector DC feed (from NCC via R4), C2 is the output DC block.
* C4 (Z = 0.10 − j22.2 Ω) is the RF ground at NCC. The net shunt arm is j89.4 − j22.2 = **j67.1 Ω**.
* Two loss elements sit at the collector. Neither is a matching element; both are stabilising (Design_Report.md §5):
  * **R7 27 Ω**, in series between the collector pad and nC0. It lowers the Q of the collector node at the 11-17 GHz resonances that made the first design unstable. It costs 0.4 V of VCE (Bias_Calculations.md §1) and is the main reason the output efficiency η is 0.53 (§4.3).
  * **R2 2.4 Ω + C6 0.9 pF** to ground, 1.0 mm from nC0. C6 is −j191 Ω at 915 MHz, so the arm draws only 2 % of the signal current. Above its series resonance with the pad and via inductance it becomes a low-impedance resistive load.

### 4.2 Hand check [CALC]
1. Series C2 5.6 pF from the 50 Ω side: 50 − j29.2 Ω.
2. Shunt arm j67.1 Ω:
   * Y = (0.01491 + j0.00871) − j0.01490 = 0.01491 − j0.00619 S
   * Z = 57.2 + j23.8 Ω at nC0
3. Snubber 2.4 − j191.4 Ω in parallel: Z = 66.5 + j4.3 Ω.
4. Plus R7 27 Ω: **Zl ≈ 93.5 + j4.3 Ω** at the collector.

The simulation gives 76.2 − j8.2 Ω. Here the difference is bigger than at the input, for two reasons:
* there are more pads and lines on the collector side;
* the 1.92 mm between nC0 and C2 is about 0.010 λg, which rotates the 57 Ω point noticeably.

The hand check is good enough to show the shape. The simulated value is the one the design uses.

### 4.3 Element data [MF]

| Ref | Part | Z at 915 MHz (Ω) | Q | SRF (GHz) | Tolerance |
|---|---|---|---|---|---|
| C2 | GJM1555C1H5R6WB01D 5.6 pF | 0.12 − j29.2 | 253 | 3.68 | W ±0.05 pF |
| L2 | LQW15AN16NG80D 16 nH | 1.68 + j89.4 | 53 | 7.11 | G ±2 % |
| C4 | GJM1555C1H7R2WB01D 7.2 pF | 0.10 − j22.2 | 216 | 3.18 | W ±0.05 pF |
| C6 | GJM1555C1HR90WB01D 0.9 pF | 0.31 − j191.4 | 627 | 8.96 | W ±0.05 pF |
| R7 | KOA RK73H1ETTP27R0F 27 Ω 1 % | — | — | — | ±1 % |
| R2 | KOA RK73H1ETTP2R40F 2.4 Ω 1 % | — | — | — | ±1 % |

Resistors are modelled as R + 0.7 nH series L, with 0.03 pF across them (KOA technical note KDST_TN-010 Table 1, RK73 0402) [DS]. Each 0402 pad adds 0.064 pF to ground and each via to In1 adds 0.021 nH (Goldfarb-Pucel, 0.30 mm drill through 0.245 mm) [CALC]. The Monte Carlo spreads these by ±30 % and ×0.7-2.

**Output efficiency** η = P_load / (P_load + P_R7 + P_R2 + P_R1) = **0.53** [SIM]. Almost half the RF power at the collector is burnt in the stabilising resistors. This is the cost recorded in Design_Report.md §2 (stability vs P1dB). The nonlinear simulation includes it: OP1dB +6.2 dBm (+5.34 dBm worst corner).

## 5. Feedback network R1 + C5

| Ref | Part | Role |
|---|---|---|
| R1 | 510 Ω 1 % | Sets the gain. For a shunt-feedback stage with large loop gain, S21 ≈ (Z0 − Rf)/Z0 = −9.2, i.e. **19.3 dB** [CALC]; SIM gives 19.5 dB. Gain within 15-20 dB pins Rf to roughly 330-550 Ω. |
| C5 | GJM1555C1H1R6WB01D 1.6 pF (−j106.8 Ω at 915 MHz, Q 420, SRF 6.7 GHz) | DC block, so the base and collector biases stay separate. Its reactance is deliberately not small: it rolls the feedback off below the band, which helps μ near 30 MHz. |
| Route | 8.83 mm of 0.20 mm trace (59.4 Ω, εeff 3.08, FD solver), as hand-routed | Modelled as a line. At 15 GHz it is 0.8 λg, which is why the feedback alone does not stabilise the high band and R7 plus the snubber are needed. |

## 6. Emitter degeneration L3 ∥ L4

| Item | Value |
|---|---|
| Part | 2 × LQW15AN1N3C80D, 1.3 nH ±0.2 nH (C), one from each emitter pin (TSFP-4 pins 2 and 4) to its own via pair |
| Z at 915 MHz | 0.05 + j5.46 Ω each [MF], Q 110, no SRF below 20 GHz |
| Lines | 0.295 mm of 0.40 mm trace (43.5 Ω) from each pin to its inductor |
| Effect | Adds Re{Zin} ≈ gm·Le/Cπ ≈ ωT·Le. Moves Γin* toward Γopt (§2.1 rows 1 → 2) and lowers gain by 4 dB. Row 2 → 3 shows the feedback then does the rest. |
| Tolerance | 1.3 nH is only made in C tolerance (±0.2 nH = ±15 %). Monte Carlo showed it, together with pad capacitance, decides the 15-20 GHz stability margin. The final values were therefore refined against tolerance corners (Design_Report.md §6). |

Why two inductors? A single inductor from a common emitter node would need a trace joining pins 2 and 4 around the device. That adds uncontrolled inductance and a loop. Two parallel 1.3 nH parts give 0.65 nH with a defined current path and halve the via inductance per path.

## 7. Optional tuning footprints

| Ref | Where | Use |
|---|---|---|
| C11 (DNP) | 0402 shunt to GND at x = 5.6 mm on the input line, about 3 mm from C1 | Shunt C trim of S11 on the bench if the launch or board εr differs from the model. 0.2-0.5 pF moves Γs by about 0.05-0.1. |
| C12 (DNP) | 0402 shunt to GND near J2 | Same for S22 |
| L1, L2, C1, C2 | normal 0402 | Change in the 0.1 pF / 1 nH steps given by the Murata catalogue. The sensitivity table in `sim/results.json` gives the S11/S22/NF change per step. |

## 8. Sensitivity summary [SIM]

One element at a time, moved to the edge of its tolerance (`sim/results.json`, key `sensitivity`):

| Element | ΔS21 (dB) | S11 range (dB) | S22 range (dB) | ΔNF (dB) |
|---|---|---|---|---|
| L3/L4 (1.3 nH ±0.2) | ±0.30 | −17.7 / −17.7 | −24.0 / −18.7 | < 0.001 |
| L1 (18 nH ±2 %) | ±0.017 | −17.7 / −18.6 | −21.3 / −20.6 | ±0.009 |
| L2 (16 nH ±2 %) | ±0.03 | −18.4 / −17.9 | −20.9 / −20.9 | < 0.001 |
| C5 (1.6 pF ±0.05) | ±0.018 | −18.4 / −17.9 | −21.0 / −20.8 | ±0.006 |
| every other C (±0.05 pF) | < 0.006 | ±0.2 | ±0.2 | < 0.002 |

The emitter inductors are the only parts that matter in band, and they mainly move S22. The 300-sample Monte Carlo with all tolerances at once is in Design_Report.md §6: 100 % yield on every in-band spec.
