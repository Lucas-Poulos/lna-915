# Matching networks: 915 MHz SAV-551+ LNA (v2)

Labels:
* **[CALC]** hand calculation, shown here
* **[SIM]** simulated with the nodal solver in `sim/`. Inputs:
  * Mini-Circuits/Modelithics measured S-parameters and noise parameters for the SAV-551+ at 3 V / 15 mA;
  * Murata measured S-parameters for every RF capacitor and inductor;
  * the PCB line lengths measured on the v2 board.

  Script `sim/matching_numbers.py` → `sim/matching_result.json`.
* **[MF]** manufacturer measured data (Touchstone files)
* **[DS]** datasheet

Nothing here has been measured on hardware. Hardware_Validation.md covers that.

All values are the final, frozen design (`design_values.json`, source `sim/opt_v2/robust_v1start.json`). The v1 (BFP740F) version of this document is in git history on `main`.

## 1. Circuit and reference planes

```
 J1 ─ launch ─ 2.76 mm ─ C1 ─ 0.72 mm ─┬─ 0.625 mm ─ G ┐                ┌ D ─ R7 ─┬─ 1.0 mm ─┬─ 0.92 mm ─ C2 ─ 2.27 mm ─ launch ─ J2
 50 Ω         GCPW     8 pF  │   (nB0)       │   Q1 SAV-551+  │   1 Ω   │ (nC0)    │                6.2 pF   GCPW
                             L1 14 nH        │  S ─ L3 ║ L4   │         L2 16 nH   R2 24 Ω
                             │               │      1.5 nH    │         │          C6 0.4 pF
                       (NBB) ┼─ C3 11 pF ─ GND    each        │   (NCC) ┼─ C4 30 pF ─ GND
                             R3 200 Ω → NG (R8, C7, servo Q2A)│         R4 10 Ω → +3.3 V
                             └───────── C5 1.6 pF ─ R1 560 Ω ─┴─ (feedback nB0 ← nC0, 8.83 mm 0.20 mm trace)
```

* **Planes.** The gate pad (G, SOT-343 pin 3) and drain pad (D, pin 1) of Q1. The "device" is Q1 plus everything that is not part of an input or output network:
  * the source inductors L3/L4 on pins 4 and 2, with their 0.40 mm lines and vias;
  * the D-G feedback R1/C5.
* **Source and load.** What the input network (J1 → G) and the output network (D → J2, including R7 and the R2/C6 snubber) present to those pads, with 50 Ω on the far ports.
* **Device-side impedances.** Taken from the driving-point admittance of the whole amplifier at each pad, minus the network's own admittance. So they include the feedback exactly as it is wired, from nC0 to nB0.

The topology and node names are unchanged from v1. In the board's net names, "B/C/E" now mean gate/drain/source.

## 2. What the networks have to do

### 2.1 Where the device lands at 915 MHz [SIM]

Bias 3.10 V / 15.2 mA. The 3 V / 15 mA Mini-Circuits file is used.

| Device configuration at the pads | S11 | S22 | S21 | Γopt | Zopt (Ω) | NFmin | Rn |
|---|---|---|---|---|---|---|---|
| Bare: source to vias, no feedback | −0.14 − j0.79 | 0.20 − j0.40 | 21.1 dB | 0.29 + j0.28 | 71.5 + j47.3 | 0.14 dB | 3.0 Ω |
| + inductive degeneration (L3 ∥ L4) | 0.08 − j0.47 | 0.38 − j0.23 | 18.6 dB | 0.28 + j0.26 | 72.8 + j44.2 | 0.14 dB | 3.0 Ω |
| + R1/C5 feedback (as built) | −0.06 − j0.16 | 0.12 + j0.08 | 16.1 dB | −0.11 + j0.09 | 39.2 + j7.2 | 0.60 dB | 3.1 Ω |

What the rows show:
1. **The bare pHEMT has a very low NFmin and a very low Rn.** NFmin is 0.14 dB [MF, 0.135 dB in the file at 0.9 GHz] and Rn is 3.0 Ω, against the BFP740F's 0.59 dB and 11.8 Ω.
   * NF − NFmin = 4·Rn/Z0 · |Γs − Γopt|² / ((1 − |Γs|²)·|1 + Γopt|²)
   * With Rn = 3 Ω, a Γs error of 0.3 costs only about 0.06 dB [CALC]. NF is very insensitive to the source match.
   * The bare Zin (9.3 − j41 Ω) is far from Zopt* (71.5 − j47.3 Ω), so a noise match alone would leave S11 near −2 dB.
2. **Degeneration** (2 × 1.5 nH ∥ plus the lines and vias) raises Re{Zin} from 9 to 36 Ω, toward Zopt, without changing NFmin (0.14 dB both rows).
3. **The R1/C5 feedback** does the rest of the matching:
   * S11 and S22 move near zero, and Γopt is pulled close to 50 Ω (39 + j7 Ω).
   * It costs 0.46 dB of NFmin, from the thermal noise of 560 Ω, and 2.5 dB of gain.
   * As in v1, the feedback is there for gain control and stability first. Without it, μ of the degenerated device is below 1 in band.

**Consequence.** As in v1, feedback plus degeneration does most of the matching. The external networks only:
* turn the bias chokes (L1, L2) and DC blocks (C1, C2) into a mild transformation;
* absorb the launch, line and pad parasitics.

### 2.2 Final source and load at the pads [SIM]

| Quantity | Value |
|---|---|
| Γs presented to G | 0.00 + j0.22 (Zs = 45.4 + j21.1 Ω) |
| Γin looking into G (device + feedback, real load) | −0.03 − j0.29 (Zin = 40.0 − j25.8 Ω) |
| Input mismatch at G, \|(Γs − Γin*)/(1 − Γs·Γin)\| | 0.083 (−21.6 dB; S11 at J1 is −20.3 dB) |
| Γopt at G | −0.11 + j0.09 |
| NF at this Γs (device plane) | **0.635 dB**, 0.04 dB above NFmin (0.598 dB) |
| Γl presented to D | 0.06 − j0.01 (Zl = 56.1 − j0.9 Ω) |
| Γout looking into D | 0.17 − j0.02 (Zout = 69.8 − j3.2 Ω) |
| Output mismatch at D | 0.113 (−18.9 dB; port S22 −19.8 dB) |

The noise match and the power match at the input are the same point to within 0.04 dB of NF.

## 3. Input network: series C1, shunt L1 (+C3) to ground

### 3.1 Why this form
The reasoning is the same as v1:
* The gate needs a DC feed (servo node NG → R3 → L1) and a DC block toward J1. A **series-C / shunt-L high-pass L-section** uses exactly those two parts as the matching elements.
* The high-pass form also rolls gain off below the band. That helps μ at low frequency, where the SAV-551+ is least stable (bare-device K = 0.27 at 915 MHz, K < 1 below about 4.5 GHz [MF]).
* C3 is the RF ground at L1's cold end (NBB). At 915 MHz it is still part of the shunt arm:
  * Z(C3) = 0.10 − j14.1 Ω;
  * net shunt reactance = j78.4 − j14.1 = **j64.3 Ω**.
* R3 is 200 Ω (51 Ω in v1). The gate draws no DC, so the larger value costs nothing, and it damps the NBB node harder.

### 3.2 Hand check [CALC]
From the Murata data at 915 MHz; pads, lines and launch are ignored.

1. Series C1 8 pF: Z = 0.10 − j19.9 Ω, so 50 Ω → 50.1 − j19.9 Ω.
2. Shunt arm 1.47 + j64.3 Ω across it: **Zs ≈ 45.7 + j22.6 Ω** (Γs ≈ 0.10 + j0.11).

The full simulation gives Zs = 45.4 + j21.1 Ω at the gate pad. The SOT-343 gate pad is closer to the input network than v1's TSFP base pad: the junction-to-pad line is 0.625 mm instead of 0.80 mm. That leaves fewer parasitics than in v1.

### 3.3 Element data at 915 MHz [MF, Murata measured S-parameters]

| Ref | Part | Z at 915 MHz (Ω) | Q | SRF (GHz) | Tolerance |
|---|---|---|---|---|---|
| C1 | GJM1555C1H8R0WB01D 8 pF C0G | 0.10 − j19.9 | 193 | 3.13 | W ±0.05 pF |
| L1 | LQW15AN14NG80D 14 nH wirewound | 1.47 + j78.4 | 53 | 7.28 | G ±2 % |
| C3 | GJM1555C1H110FB01D 11 pF C0G | 0.10 − j14.1 | 142 | 2.73 | F ±1 % |

The families are the same as v1: LQW15AN wirewound (Q ≈ 50) and the GJM high-Q C0G series. SRF is taken from the first zero crossing of Im Z in the Murata data up to 20 GHz. The stability analysis uses the measured data across the whole range, so C3 looking inductive above 2.7 GHz is included.

### 3.4 Loss and noise [SIM]
Replacing every L and C by its lossless reactance lowers the in-band NF from 0.655 to 0.551 dB and raises S21 by 0.18 dB. So **the passive losses cost 0.10 dB of NF**, mostly L1's ESR at the gate. Because the device is so quiet, this is now about 15 % of the total NF; in v1 it was 7 %.

## 4. Output network: series R7 + snubber, shunt L2 (+C4), series C2

### 4.1 Why this form
* Same high-pass L-section as the input, mirrored: L2 is the drain DC feed (from NCC via R4), C2 is the output DC block.
* C4 30 pF (0.07 − j4.07 Ω) is the RF ground at NCC. The net shunt arm is j89.4 − j4.1 = **j85.3 Ω**.
* Two loss elements sit at the drain:
  * **R7 1 Ω**, in series between the drain pad and nC0. In v1 this was 27 Ω and was the main stabiliser for 11-17 GHz. With the SAV-551+, the optimiser and the robust refinement drove it to the smallest value in the search. It is kept as a 0 Ω-class position so that a larger value can be fitted on the bench (§7).
  * **R2 24 Ω + C6 0.4 pF** to ground, 1.0 mm from nC0. C6 is −j434 Ω at 915 MHz, so the arm draws about 1 % of the signal current. Above its series resonance with pad and via inductance (C6 SRF 14.8 GHz), it is a 24 Ω resistive load. In v2 this snubber and the feedback do the high-frequency stabilising.

### 4.2 Hand check [CALC]
1. Series C2 6.2 pF from the 50 Ω side: 50.1 − j26.1 Ω.
2. Shunt arm 1.75 + j85.3 Ω: Z = 59.8 + j13.3 Ω at nC0.
3. Snubber 24.3 − j433.5 Ω in parallel: 61.9 + j4.8 Ω.
4. Plus R7 1 Ω: **Zl ≈ 62.9 + j4.8 Ω** at the drain.

The simulation gives 56.1 − j0.9 Ω. The difference comes from the 1.92 mm line from nC0 to C2 and the pads, which are ignored in the hand check.

### 4.3 Element data [MF]

| Ref | Part | Z at 915 MHz (Ω) | Q | SRF (GHz) | Tolerance |
|---|---|---|---|---|---|
| C2 | GJM1555C1H6R2WB01D 6.2 pF | 0.11 − j26.1 | 235 | 3.47 | W ±0.05 pF |
| L2 | LQW15AN16NG80D 16 nH | 1.68 + j89.4 | 53 | 7.15 | G ±2 % |
| C4 | GJM1555C1H300FB01D 30 pF | 0.07 − j4.07 | 55 | 1.66 | F ±1 % |
| C6 | GJM1555C1HR40WB01D 0.4 pF | 0.31 − j433.5 | 1381 | 14.8 | W ±0.05 pF |
| R7 | KOA RK73H1ETTP1R00F 1 Ω 1 % | — | — | — | ±1 % |
| R2 | KOA RK73H1ETTP24R0F 24 Ω 1 % | — | — | — | ±1 % |

The resistor, pad and via models are unchanged from v1:
* resistors are R + 0.7 nH, with 0.03 pF across them (KOA KDST_TN-010) [DS];
* each 0402 pad adds 0.064 pF;
* each via adds 0.021 nH [CALC].

**Output efficiency** η = P_load / (P_load + P_R7 + P_R2 + P_R1) = **0.873** [SIM]. In v1 it was 0.53. The pHEMT needs far less resistive loss at the output for stability, so less of the drain's RF power is burnt before J2 (Design_Report.md §7).

## 5. Feedback network R1 + C5

| Ref | Part | Role |
|---|---|---|
| R1 | 560 Ω 1 % | Sets the gain. In the infinite-loop-gain limit, S21 → (Z0 − Rf)/Z0 = −10.2, i.e. 20.2 dB [CALC]. The SIM gives 16.7 dB, because the degenerated pHEMT's loop gain (gm,eff·RL) is only a few, not ≫ 1. Rf was picked by the optimiser for S11 and stability with gain in range. |
| C5 | GJM1555C1H1R6WB01D 1.6 pF (0.21 − j106.8 Ω at 915 MHz, Q 498, SRF 6.7 GHz) | DC block, so gate and drain biases stay separate. It rolls the feedback off below the band, which helps μ near 30 MHz. |
| Route | 8.83 mm of 0.20 mm trace (59.4 Ω, εeff 3.08), unchanged from the v1 board | Modelled as a line. |

## 6. Source degeneration L3 ∥ L4

| Item | Value |
|---|---|
| Part | 2 × LQW15AN1N5C80D, 1.5 nH ±0.2 nH (C), one from each source pin (SOT-343 pins 2 and 4) to its own via pair |
| Z at 915 MHz | 0.12 + j6.87 Ω each [MF], Q 58, no SRF below 20 GHz |
| Lines | 0.095 mm of 0.40 mm trace from each source pad edge to its inductor (v1: 0.295 mm; the SOT-343 source pads reach further out than TSFP's) |
| Effect | Adds Re{Zin} ≈ ωT·Le. Moves Re{Zin} from 9 to 36 Ω (§2.1 rows 1 → 2) and lowers gain by 2.5 dB. |
| Tolerance | 1.5 nH is made only in C tolerance (±0.2 nH = ±13 %). It is the one part that matters in band (§8). The final values were refined against tolerance corners (Design_Report.md §6). |

L4 and L3 were moved 0.3 mm outward to clear the SOT-343 body (`tools/v2/pcb_q1_swap.py`). The measured lengths are in `analysis/pcb_lengths.json` (`note_v2`).

## 7. Optional tuning positions

| Ref | Where | Use |
|---|---|---|
| C11 (DNP) | 0402 shunt to GND on the input line, about 3 mm from C1 | Shunt C trim of S11 if the launch or board εr differs from the model |
| C12 (DNP) | 0402 shunt to GND near J2 | Same for S22 |
| R7 (1 Ω fitted) | in series with the drain | If hardware shows a spurious tone at 11-18 GHz (Hardware_Validation.md §3), fit 10-27 Ω. This is the v1 stabiliser value range. It costs gain and VDS, and has not been re-simulated for v2 as a fix. |
| L1, L2, C1, C2 | normal 0402 | Change in the catalogue steps. The sensitivity table in `sim/results.json` gives the S11/S22/NF change per step. |

## 8. Sensitivity summary [SIM]

One element at a time, moved to the edge of its tolerance (`sim/results.json`, key `sensitivity`):

| Element | ΔS21 (dB) | S11 range (dB) | S22 range (dB) | ΔNF (dB) |
|---|---|---|---|---|
| L3/L4 (1.5 nH ±0.2) | +0.26 / −0.25 | −17.9 / −23.2 | −20.2 / −19.1 | ±0.001 |
| L1 (14 nH ±2 %) | ±0.003 | −21.2 / −19.5 | −19.6 / −20.1 | ±0.005 |
| L2 (16 nH ±2 %) | ±0.002 | −20.0 / −20.6 | −20.4 / −19.3 | < 0.001 |
| C5 (1.6 pF ±0.05) | ±0.017 | −20.2 / −20.4 | −19.6 / −20.1 | ±0.005 |
| C6 (0.4 pF ±0.05) | ±0.017 | −19.9 / −20.7 | −20.5 / −19.2 | < 0.001 |
| C1, C2, C3, C4 | ≤ 0.001 | ±0.1 | ±0.1 | < 0.002 |

The source inductors are the only parts that matter in band, mainly through S11 and gain. The 300-sample Monte Carlo with all tolerances at once is in Design_Report.md §6: 100 % yield on every in-band spec.
