# 915 MHz single-stage discrete LNA, v2: design report

**Device:** Mini-Circuits SAV-551+ (GaAs E-pHEMT, SOT-343 / MMM1362). It replaces v1's end-of-life Infineon BFP740F.
**Topology:** common source with inductive source degeneration, resistive D-G feedback, drain RC snubber, series drain resistor, high-pass L-section matching, PNP active bias with a gate load resistor. This is the v1 topology with one added part, R8.
**Supply:** 3.3 V, 15.24 mA (50.3 mW)
**PCB:** the v1 board (24 × 24 mm, 4 layers, JLCPCB JLC04161H-7628, edge SMA), re-worked around Q1

The v1 report (BFP740F) is in git history on `main`. v1-only scripts and results are kept in `sim/v1_bfp740f/` and `plots/v1_bfp740f/`.

Every number is labelled:

| Label | Meaning |
|---|---|
| **[DS]** | Manufacturer datasheet (Mini-Circuits SAV-551+ REV. F unless stated) |
| **[MF]** | Manufacturer measured data file: the Mini-Circuits/Modelithics SAV-551+ S-parameters with noise parameters, and Murata s2p for the passives |
| **[CALC]** | Hand calculation, or a formula evaluated in this repository |
| **[SIM]** | Simulated. **Small-signal:** the `sim/` nodal solver with measured device and passive data. **DC:** ngspice with a behavioural Q1 fit (Bias_Calculations.md §4). **There is no nonlinear RF simulation in v2**: no SPICE-class model of the SAV-551+ exists outside Keysight ADS. |
| **EXTRAPOLATED** | Device data outside the measured 0.1-18 GHz, as described in §5 |
| **[MEAS]** | Measured on hardware. **There are none yet.** Hardware_Validation.md is the plan. |

## 1. Results against the specification

| Requirement | Target | Result | Label / source | Margin |
|---|---|---|---|---|
| Band | 902-928 MHz | — | — | — |
| Impedance | 50 Ω in/out | — | — | — |
| Supply | 3.3 V or 5 V | 3.3 V, 15.24 mA, 50.3 mW | SIM (ngspice DC) | 5 V rejected, §3 |
| Gain | 15-20 dB | **16.69-16.82 dB** | SIM `RF_Simulation.py` | 1.69 dB to the lower limit, 3.18 dB to the upper |
| NF | < 2 dB | **0.66 dB** max in band (0.65 dB at 915 MHz) | SIM, Mini-Circuits noise parameters [MF] | 1.34 dB |
| S11 | < −15 dB | **−20.3 dB** | SIM | 5.3 dB |
| S22 | < −15 dB | **−19.8 dB** | SIM | 4.8 dB |
| OP1dB | > +5 dBm | **+6.9 dBm** nominal, **≈ +5.4 dBm** at the lowest-current bias corner. Datasheet +17.2 dBm at fixed bias on its test board [DS], not comparable (§8). | **CALC** class-A load-line proxy, not a simulation | 1.9 dB nominal, 0.4 dB worst |
| OIP3 | — | +22.4 dBm [DS, test board]; not simulated | DS | — |
| Unconditional stability | over the model's frequency range | μ ≥ 1.002, μ′ ≥ 1.024, K ≥ 1.088, 30 MHz-20 GHz. Measured device data covers 0.1-18 GHz; the rest is EXTRAPOLATED (§5). Device-plane loop ≤ 0.60. | SIM | §6 |
| Tolerance yield | — | 300-sample Monte Carlo: **100 %** on S21, S11, S22, NF, μ > 1 to 20 GHz and the loop check | SIM | §7 |
| Bias spread | — | ID 12.67-18.37 mA over 27 corners (threshold × temperature × supply); the RF specs still hold with the 10 mA and 20 mA device files | SIM | §7.3 |
| Minimum power | — | 15 mA: the lowest current at which the OP1dB proxy stays above +5 dBm at the lowest-current corner | CALC | §3, conflict 4 |
| **Part lifecycle** | not end-of-life (v2 requirement) | SAV-551+ **Active** at DigiKey, 8,860 in stock (2026-12-28); listed and not marked obsolete at LCSC C3289605 (2026-12-29) | WEB, §4 | — |

v1 → v2 at a glance (both SIM, except where marked):

| | v1 BFP740F | v2 SAV-551+ |
|---|---|---|
| Gain | 19.5 dB (0.48 dB under the 20 dB ceiling) | 16.7-16.8 dB (centred in 15-20) |
| NF | 1.17 dB | **0.66 dB** |
| S11 / S22 | −18.1 / −20.9 dB | −20.3 / −19.8 dB |
| OP1dB | +6.2 dBm, nonlinear SIM (ngspice GP model) | +6.9 dBm, CALC proxy only |
| Min μ to 20 GHz | 1.004 | 1.002 |
| Output efficiency η | 0.53 | 0.873 |
| Bias spread | ±11 % | −17 / +21 % |
| VCE / VDS | 2.37 V | 3.10 V |
| Supply current | 15.17 mA | 15.24 mA |
| Lifecycle | EOL, last-time buy 2027-05-15 | Active |

## 2. What changed from v1

| Area | Change | Where |
|---|---|---|
| Q1 | BFP740F (TSFP-4) → SAV-551+ (SOT-343). Pinout 1 D, 2 S, 3 G, 4 S. New symbol lna915:SAV-551+, new footprint `lna915:MiniCircuits_MMM1362_SOT-343` (KiCad's SOT-343 geometry with the silkscreen removed, because the body sits between 0402 pads) | `tools/v2/sch_q1_swap.py`, `tools/v2/pcb_q1_swap.py`, `tools/v2/pcb_q1_fixups.py` |
| Bias | **R8 13.7 kΩ added** from the servo node NG to GND. A FET gate draws no current, so Q2A needs a load (Bias_Calculations.md §2). R4 33 → 10 Ω, R5 9.76 k → 5.9 k, R6 43.2 k → 102 k (I_ref 51 → 25.8 µA, to keep the drain-open gate fault current under 2 mA). | Bias_Calculations.md |
| RF values | All re-optimised on the v2 device data and v2 layout lengths: C1 8 pF, C2 6.2 pF, C3 11 pF, C4 30 pF, C5 1.6 pF, C6 0.4 pF, L1 14 nH, L2 16 nH, L3/L4 1.5 nH, R1 560 Ω, R2 24 Ω, R3 200 Ω, **R7 27 → 1 Ω** | §7.1, Matching_Networks.md |
| Layout | L3/L4 moved 0.3 mm outward, source tracks redrawn (0.40 mm), two GND vias moved, R8 placed beside C7 with its own GND via. Q1's DRC courtyard rule added. Silk "LNA-915 v2 / SAV-551+". | §9 |
| Simulation | `sim/device.py` rewritten for the Mini-Circuits files, with labelled extrapolation below 0.1 GHz and above 18 GHz. `sim/v2_bias.py` new. Global optimiser re-run on v2 data. | §5, §7 |
| Removed | v1's nonlinear SPICE analyses (large-signal, two-tone, impulse stability test, SPICE cross-check). They need a SPICE model of Q1, and none exists for the SAV-551+. | `sim/v1_bfp740f/README.md` |

The SAV-551+ dropped into the v1 circuit unchanged was already stable (min μ 1.002), but it failed S11: S21 15.1 dB, S11 −11.4 dB, S22 −15.7 dB, NF 0.81 dB, VDS 2.71 V [SIM]. The re-optimisation (§7.1) started from there.

## 3. Conflicting requirements and how each was resolved

1. **"Not end-of-life" vs "validated nonlinear model".**
   * The SAV-5x1+ family is the only active discrete LNA transistor family found with comparable performance (Transistor_Comparison.md §2, §6).
   * Its nonlinear model exists only as a Keysight ADS EEHEMT kit. Nothing in this repository can run it, and **no model was invented** to replace it.
   * Resolution, as the user chose:
     * OP1dB is given as a clearly labelled CALC proxy plus the datasheet value (§8);
     * OIP3 as the datasheet value;
     * both are first-board measurements (Hardware_Validation.md §6-7);
     * the DC bias uses a behavioural fit to the datasheet I-V table, labelled as such.
2. **5 V supply vs VDS(max) = 5 V [DS].** If Q1 is ever off (start-up, drain path open, ESD damage), D-S sees the whole rail. On 5 V that is exactly the absolute maximum. 3.3 V leaves 1.7 V margin. Resolution: 3.3 V only, as in v1.
3. **Minimum NF vs S11 < −15 dB.**
   * The bare device's Zopt (71.5 + j47.3 Ω) and Zin (9.3 − j41.1 Ω) are far apart at 915 MHz (Matching_Networks.md §2.1).
   * Degeneration and feedback bring them together, at a cost of 0.46 dB in NFmin (0.14 → 0.60 dB at the device plane).
   * Resolution: accepted. NF is still 0.66 dB against 2 dB.
4. **"Minimum power" vs OP1dB > +5 dBm.**
   * The active bias holds the average drain current. That makes ID insensitive to the ±0.12 V threshold spread, and it also removes the drive-dependent current rise that lets the datasheet reach +17.2 dBm (§8).
   * The bias was therefore set by the CALC proxy at the lowest-current corner: 12.67 mA gives about +5.4 dBm. 10 mA would give +3.35 dBm nominal and S11 −16.2 dB [SIM].
   * The proxy has no nonlinear model behind it, so this margin is the least certain number in the report.
   * Resolution: 15 mA, the datasheet characterisation point.
5. **Unconditional stability to 20 GHz vs device data to 18 GHz.**
   * The bare SAV-551+ has K < 1 below about 4.5 GHz and again at about 11-18 GHz [MF, DER]. The second region runs into the end of the data.
   * Resolution: the check is run to 20 GHz with a labelled extrapolation, and a sensitivity run shows how far the extrapolation can be wrong before μ drops below 1 (§6.3). It is a bench priority (Hardware_Validation.md §3).
6. **Bias spread vs RF specs.**
   * A FET servo with a 0.15 V sense drop is more supply- and temperature-sensitive than v1's BJT servo: −17 / +21 % against ±11 %.
   * Raising the sense drop would raise the gate fault current (conflict 7).
   * Resolution: the RF performance was checked at the measured 3 V / 10 mA and 3 V / 20 mA device files, which bracket the corners. All specs hold (§7.3).
7. **Gate protection vs bias accuracy.**
   * With the drain path open, the servo pushes all of Q2A's current into the gate diode. IGS(max) = 2 mA [DS].
   * Doubling I_ref to 50 µA (better matching between the PNPs) gives 2.26 mA, and a 15 Ω R4 gives 2.39 mA [SIM]. Both exceed the rating.
   * Resolution: I_ref 25 µA, fault IG 1.35 mA [SIM]. The cost is ±1.3 % ID error from the PNP V_EB mismatch (v1: ±0.4 %).

## 4. Transistor selection and lifecycle (summary)

Full comparison: Transistor_Comparison.md (v1 sections 1-5, v2 decision §6).

**Lifecycle evidence for the SAV-551+:**

| Source | Date | Result |
|---|---|---|
| DigiKey product page | 2026-12-28 | "Active", 8,860 in stock, 16-week standard lead time, EUR 1.74 at 1 pc |
| LCSC C3289605 (jlcsearch API) | 2026-12-29 | listed, not marked obsolete, 0 in stock, USD 1.89 |
| Mini-Circuits, DigiKey and Mouser pages | 2026-12-29 | refused automated reads (HTTP 403 / timeout); not re-verified on the day |

* Mini-Circuits publishes no longevity commitment that could be read. Before a production order, re-check the DigiKey page and ask Mini-Circuits sales.
* The SAV-541+ and SAV-581+ share the package and active status. They are the fall-backs, but they need a new design pass.

**Why this device suits the job:**
* Measured S-parameters at 10 bias points (2-4 V, 10-30 mA) from 0.1 to 18 GHz, with noise parameters at 0.5-6 GHz in the same files [MF].
* Fmin 0.135 dB at 0.9 GHz [MF].
* VDS rating 5 V, so the 3.3 V rail is safe across D-S.
* Enhancement mode: off at VGS = 0, so no negative supply and no sequencing.

**What it costs:**
* no runnable nonlinear model;
* a second potentially unstable region at 11-18 GHz;
* ESD class 1A (250 V HBM) [DS];
* a wider bias spread.

## 5. Device data and extrapolation

`sim/device.py` loads the Mini-Circuits/Modelithics 2008 files:
* TRL-calibrated, reference plane at the package leads;
* 0.1-18 GHz S-parameters;
* noise parameters 0.5-6 GHz in a commented `!BEGIN NDATA` block;
* the bias VGS stated in each header.

The design uses the 3 V / 15 mA file. The stability check needs 30 MHz to 20 GHz, so the data is extended at both ends. Both extensions are labelled EXTRAPOLATED in every plot (grey bands in `plots/s_parameters.png` and `plots/stability.png`).

| Range | Method | Why it is reasonable | How it is checked |
|---|---|---|---|
| 30-100 MHz | Y-parameter low-frequency form of a FET: Re Y = a + b·f², Im Y = ω(c + d·f²). Least squares over the measured 0.1-0.3 GHz (f in GHz), with Re Y11 and Re Y22 clamped ≥ 0. | At these frequencies a FET is a set of capacitances and a transconductance, which is exactly this form. | The amplifier's μ in this range is set by R3/R4 loading and the C1/C5 roll-off, not by the device; K ≥ 6.1 there [SIM]. |
| 18-20 GHz | Straight-line fit of \|S\| in dB and of unwrapped phase over 15-18 GHz | The data is smooth over 15-18 GHz. | Sensitivity run: S21 and S12 raised by 3 and 6 dB above the extrapolation (§6.3). |
| Noise outside 0.5-6 GHz | End values held | NF is only evaluated in band. The wide-band runs need a finite noise matrix, nothing more. | — |

## 6. Stability

### 6.1 Method
The method is unchanged from v1: two-port μ, μ′, K and |Δ| of the whole amplifier from 30 MHz to 20 GHz. The inputs are:
* the device data of §5;
* Murata measured data to 20 GHz for every L and C;
* GCPW lines from the FD solver, with loss (FR-4 tanδ = 0.02 ASSUMED);
* 0402 pads, via inductance, and the SMA launch;
* the line lengths measured on the v2 board (`analysis/pcb_lengths.json`).

Port factors do not see an oscillation that is internal to the network. So a **device-plane loop check** is added: |Γs·Γin| and |Γl·Γout| at Q1's pads, with the networks as built.

**The v1 time-domain impulse test was not repeated.** It needs a nonlinear SPICE model of Q1 (§3, conflict 1). The bench oscillation check (Hardware_Validation.md §3) is the remaining independent test.

### 6.2 Margins by band [SIM] (`plots/stability.png`)

| Band | min μ (or μ′) | Where | Comment |
|---|---|---|---|
| 0.03-0.1 GHz (EXTRAPOLATED) | 1.002 | 30 MHz | flat, set by R3/R4 loading and the C1/C5 high-pass; K ≥ 6.1 |
| 0.1-1 GHz | 1.017 | — | — |
| 1-6 GHz | **1.029** | 4.1 GHz | K = 1.088 at 3.97 GHz. The end of the bare device's low-frequency K < 1 region (4.5 GHz). **The thinnest margin on measured data.** |
| 6-12 GHz | 1.173 | 8.7 GHz | — |
| 12-18 GHz | 1.209 | 15.0 GHz | bare device K < 1 at 11-18 GHz, damped by the snubber and feedback |
| 18-20 GHz (EXTRAPOLATED) | 1.30 | 18.0 GHz | §6.3 |

* Max |Δ| is 0.974.
* The device-plane loop maximum is 0.60, at 30 MHz on the input side (|Γs·Γin|), and 0.59 near 20 GHz on the output side. Both are below 1 everywhere.
* The robust refinement's worst tolerance corner gives loop 0.653 and μ 1.002 (§7.1).

### 6.3 Dependence on the 18-20 GHz extrapolation [SIM] (`RF_Simulation.py`, `hf_sensitivity`)

| Device S21 and S12 above 18 GHz | min μ, 18-20 GHz | max loop, 18-20 GHz |
|---|---|---|
| as extrapolated | 1.30 | 0.59 |
| +3 dB | 1.21 | 0.61 |
| +6 dB | **0.66** | 0.64 |

The margin survives the device having 3 dB more gain and feedback than the straight-line extrapolation, but not 6 dB. The measured |S21| is falling at 15-18 GHz. To be 6 dB above the line at 19 GHz it would have to turn around and rise, which the trend does not suggest. That is not proof. The bench spectrum check to 20-26.5 GHz closes it.

### 6.4 Bench fall-back [SIM]
R7 is fitted as 1 Ω. A larger value is the first fix if hardware oscillates near 4 GHz or at 11-18 GHz:

| R7 | min μ 1-6 GHz | 6-12 GHz | S21 | S11 / S22 | VDS |
|---|---|---|---|---|---|
| 1 Ω (as built) | 1.029 | 1.173 | 16.69-16.82 dB | −20.3 / −19.8 dB | 3.10 V |
| 10 Ω | 1.083 | 1.208 | 16.30-16.44 dB | −18.3 / −19.2 dB | 2.97 V |
| 22 Ω | 1.123 | 1.249 | 15.79-15.94 dB | −16.3 / −17.3 dB | 2.79 V |

The snubber resistor R2 is not a useful lever: 12-47 Ω moves μ by about ±0.01 [SIM].

## 7. Tolerances, refinement and bias spread

### 7.1 Optimisation and robust refinement
1. **Start.** The v1 values with the v2 device dropped in. Stable, but S11 −11.4 dB (§2).
2. **Refine** (`sim/refine.py`, `LNA_LAYOUT=1`; cost includes stability to 20 GHz, the loop check, VDS ≥ 2.9 V, and real catalogue values). Result: S21 16.2-16.4 dB, S11 −20.0 dB, NF 0.65 dB, loop max 0.78 → `sim/opt_v2/refined_v1start.json`.
3. **Robust refine** (`LNA_ROBUST=1`: 16 tolerance corners of pad capacitance ±30 %, L3/L4 ±0.2 nH, via inductance × 0.7/2, line Z0 ±7 %). Loop max fell 0.78 → 0.60, K min rose 1.03 → 1.09, and S21 rose 0.45 dB → `sim/opt_v2/robust_v1start.json`, frozen in `design_values.json`.

| Part | v1 | Refined | Robust (final) |
|---|---|---|---|
| R7 (Rs) | 27 Ω | 3.6 Ω | **1 Ω** |
| R1 (Rf) | 510 Ω | 560 Ω | 560 Ω |
| R2 (Rh) | 2.4 Ω | 3.9 Ω | **24 Ω** |
| C6 (Ch) | 0.9 pF | 0.4 pF | 0.4 pF |
| C1 | 6.9 pF | 7.5 pF | 8 pF |
| L1 | 18 nH | 14 nH | 14 nH |
| C3 | 9.4 pF | 11 pF | 11 pF |
| L3/L4 (Le) | 1.3 nH | 1.5 nH | 1.5 nH |
| L2 | 16 nH | 16 nH | 16 nH |
| C2 | 5.6 pF | 5.6 pF | 6.2 pF |
| C4 | 7.2 pF | 9.6 pF | **30 pF** |
| R3 (Rbf) | 51 Ω | 430 Ω | 200 Ω |
| C5 (Cf) | 1.6 pF | 1.7 pF | 1.6 pF |

The robust step traded a series drain resistor for a stronger snubber (R2 24 Ω) and a lower-impedance RF ground at NCC (C4 30 pF). This is what raised the output efficiency to 0.873.

**Global search.** A differential-evolution search over the alternative topologies of v1 (`sim/optimize.py`, v2 device data, layout lengths) was also run. Topologies needing parts that are not on the board were dropped: the board exists, and v2 keeps its footprint set. The three remaining runs (same topology as the board) were re-evaluated on the v2 layout lengths [SIM]:

| Run | S21 (dB) | S11 / S22 (dB) | NF (dB) | min μ | loop | P1dB proxy (CALC) | Verdict |
|---|---|---|---|---|---|---|---|
| frozen design (15 mA) | 16.69-16.82 | −20.3 / −19.8 | 0.66 | 1.002 | 0.60 | +6.9 dBm | kept |
| DE, 15 mA | 17.54-17.68 | −18.7 / −20.2 | 0.72 | 1.004 | 0.60 | +7.0 dBm | worse NF and S11, no gain |
| DE, 10 mA | 16.31-16.55 | −20.0 / −19.7 | 0.57 | 1.001 | 0.71 | +6.7 dBm | candidate for lower power (Rf 3 kΩ, larger drain load); not robust-refined, bias not redesigned |
| DE, 15 mA, no Le | 18.33-18.44 | −17.8 / −20.5 | 2.04 | 1.002 | 0.54 | — | fails NF |

The 10 mA result would cut Q1's power by a third. Its P1dB proxy relies on a higher drain load resistance, which makes the class-A estimate more optimistic, and at the low bias corner (about 8.4 mA) it would fall to about +5.2 dBm. It was not adopted.

### 7.2 Monte Carlo, 300 samples [SIM] (`plots/monte_carlo.png`)
The tolerance model is the same as v1: C ±0.05 pF (W) or ±1 % (F); L1/L2 ±2 %; L3/L4 ±0.2 nH; R ±1 %; via × 0.7-2.0; pad capacitance ±30 %; line Z0 ±7 %; uniform and independent.

| Metric | Mean | 1st percentile | 99th percentile | Yield |
|---|---|---|---|---|
| S21 min / max (dB) | 16.69 / 16.81 | 16.46 | 17.01 | 100 % (15-20 dB) |
| S11 max (dB) | −20.4 | — | −18.1 | 100 % |
| S22 max (dB) | −19.8 | — | −17.8 | 100 % |
| NF max (dB) | 0.655 | — | 0.669 | 100 % |
| min μ to 20 GHz | 1.0024 | 1.0022 | — | 100 % |
| max loop | 0.603 | — | 0.638 | 100 % |

### 7.3 Bias corners [SIM]
The DC corners (Bias_Calculations.md §5) span ID 12.67-18.37 mA. The amplifier was re-run with each measured device file that brackets them (`RF_Simulation.py`, `bias_corners`):

| Device file | S21 (dB) | S11 / S22 (dB) | NF (dB) | min μ | P1dB proxy (dBm, CALC) |
|---|---|---|---|---|---|
| 3 V / 10 mA | 15.96-16.10 | −16.2 / −15.8 | 0.70 | 1.002 | +3.35 |
| **3 V / 15 mA (design)** | 16.69-16.82 | −20.3 / −19.8 | 0.66 | 1.002 | +6.89 |
| 3 V / 20 mA | 17.09-17.22 | −22.9 / −23.5 | 0.64 | 1.002 | +9.40 |
| 2 V / 15 mA | 16.63-16.75 | −19.7 / −20.3 | 0.67 | 1.002 | — |
| 4 V / 15 mA | 16.71-16.83 | −20.5 / −19.3 | 0.66 | 1.002 | — |

* 10 mA lies below the lowest DC corner (12.67 mA), so it is a pessimistic bound. Every small-signal spec still holds there.
* The P1dB proxy at 10 mA (+3.35 dBm) fails, but the circuit never runs at 10 mA. At 12.67 mA the proxy is about +5.4 dBm.
* VDS (2.92-3.27 V across the corners) barely matters: the 2 V and 4 V files are within 0.1 dB of nominal.

## 8. Large-signal performance (no nonlinear model)

What is available and what it means:

| Quantity | Value | Label | What it represents |
|---|---|---|---|
| OP1dB proxy, nominal | **+6.9 dBm** | CALC | Class-A load line at Q1's drain, current-limited: ½·ID²·RL with ID = 15 mA and RL = 50.1 Ω (the simulated load at the drain), times η = 0.873. `sim/evaluate.py`. The voltage limit (VDS − 0.5 V knee = 2.6 V) is far from binding. |
| OP1dB proxy, lowest-current corner | **≈ +5.4 dBm** | CALC | the same, scaled by (12.67/15)² |
| P1dB, datasheet | +17.2 dBm | DS | 0.9 GHz, 3 V / 15 mA, TB-471+ test board, 50 Ω |
| OIP3, datasheet | +22.4 dBm | DS | same conditions |

**Why the datasheet P1dB is not this design's P1dB [CALC].**
* +17.2 dBm is 52 mW of RF output from a quiescent DC input of 3 V × 15 mA = 45 mW. So in the datasheet test, the drain current must rise substantially under drive; the fixed-gate fixture allows this.
* This board's servo holds the *average* drain current, with a 42 µs time constant (Bias_Calculations.md §7). For CW signals it removes that rise, so expect the CW OP1dB near the class-A estimate.
* For bursts much shorter than 42 µs, the gate voltage is effectively frozen and the device should compress higher, toward the datasheet behaviour.
* This is the same mechanism as v1's CW vs pulsed P1dB, but with no nonlinear model to put a number on it.

**What would make the proxy wrong.**
* *Optimistic:* the real compression is soft and starts below the hard class-A limit. A pHEMT's gm also compresses at high current.
* *Pessimistic:* the servo pulling VGS down under drive moves the device toward class AB. That can deliver more than the class-A limit at the same average current.

The bench measurement (Hardware_Validation.md §6) decides it. If CW OP1dB comes in under +5 dBm, the first fix is R5 5.9 k → 6.8 k (ID ≈ 17.3 mA, about +1.2 dB on the proxy). It costs about 7 mW, and the gate fault current must be re-checked.

## 9. PCB implementation

### 9.1 Unchanged from v1
These items are as described in the v1 report:
* stackup (JLC04161H-7628);
* 50 Ω GCPW lines (w 0.32 mm on RF_IN/RF_OUT, gap 0.20 mm, over L2), with mask opened over 1.54 / 1.05 mm of them;
* via fences at 1.0 mm pitch;
* edge SMA launches with In1/In2 voided;
* the 8.83 mm feedback route;
* tuning pads C11/C12;
* rounded outline, M2 holes H1-H4;
* the hand-drawn F.Mask openings along the RF path.

**The board is hand-edited. Never run `tools/bootstrap/gen_project.py` or `tools/pcb/gen_pcb.py`: they would overwrite it.**

### 9.2 v2 changes (one-off scripts in `tools/v2/`, run once on the hand-edited board; the backup `design/lna-915.kicad_pcb.v1bak` is git-ignored)
* **Q1 footprint.** `lna915:MiniCircuits_MMM1362_SOT-343`, at (110.8, 108.0) rotated 270°.
  * Pads: 1 D (111.45, 107.175), 2 S (110.15, 107.175), 3 G (110.15, 108.825), 4 S (111.45, 108.825).
  * The net Net-(Q1-C) is renamed Net-(Q1-D).
  * The footprint carries no silkscreen. The SOT-343 body sits between 0402 pads, where any outline would be clipped. The F.Fab outline shows it on the assembly drawing.
* **Source grounding.** L4 moved 0.3 mm up, to (110.3, 105.77), and L3 0.3 mm down, to (111.3, 110.23), each with its GND track and via pair. The source tracks were redrawn at 0.40 mm.
  * Measured lengths (`analysis/pcb_lengths.json`, `note_v2`): source pad edge to inductor 0.095 mm (v1 0.295); RF_NB0 junction to gate pad 0.625 mm (v1 0.80); drain pad to R7 0.125 mm (v1 0.30).
  * Two GND vias moved to clear the new pads.
* **R8.** At (108.25, 115.1), rotated 180°, beside C7. A short track to C7 pad 1 (node NG), and its own GND via at (107.25, 115.45).
* **Courtyard rule** in `design/lna-915.kicad_dru`: `Q1 RF neighbours`. For Q1 against C5, L1, L3, L4 and R7, courtyard clearance down to −1 mm is allowed.
  * Keeping the RF neighbours tight is what the stability model assumes. The SOT-343 courtyard is larger than TSFP's.
  * Actual body-to-body gaps: C5 0.25 mm, L1 0.58 mm, L3/L4 1.10 mm, R7 0.28 mm. That is enough for reflow and for rework with fine tweezers. It is not enough for a hand iron on R7 or C5 with Q1 fitted.
* **Silk.** "LNA-915 v2 / SAV-551+". Fab and assembly fields (MPN, Manufacturer, Note, Sim_Model) were added to Q1 and R8.
* **Assembly drawing.** `fab/assembly_top.pdf` was regenerated (F.Fab, Edge.Cuts, F.Courtyard).

### 9.3 Verification of the KiCad output (`tools/check.py`)
* **ERC:** 0 violations.
* **DRC** (zones refilled, schematic parity): 0 unconnected, parity clean, **one error**: `solder_mask_bridge` at the hand-drawn F.Mask rectangle over the gate node (108.17-110.67 × 108.17-109.02 mm). It exposes 0.07 mm² of GND pour next to RF_NB0. It was there in v1 (v1 report §8.5) and is left as drawn. Trimming the rectangle to the trace width plus 0.05 mm per side clears it.
* **Values and parts.** Every value, MPN and footprint matches `design_values.json`, which both the simulation and BOM read. Netlist topology matches the simulated circuit, including R8. Netclass patterns match real nets.
* `tools/check.py`: everything passes except the DRC error above.

## 10. Bias (summary)
Full derivation: Bias_Calculations.md.

* **Servo.** The BCM857BS matched pair holds V(R4) = I_ref·R5 = 0.152 V.
  * I_ref = (3.3 − 0.52)/(R5 + R6) = 25.8 µA [CALC].
  * R8 = 13.7 kΩ converts Q2A's collector current into V_GS. It is chosen so that I_C(Q2A) ≈ I_ref at the typical V_GS.
* **Operating point** [SIM]: ID 15.19 mA, VDS 3.102 V, VGS 0.340 V; total 15.24 mA, 50.3 mW.
* **Over 27 corners** (V_GS 0.22/0.34/0.46 V × −40/25/85 °C × Vcc ± 5 %): ID 12.67-18.37 mA (−16.6 / +20.9 %), VDS 2.92-3.27 V [SIM].
  * Supply ±6.8 %; temperature −5.7 / +5.5 %; threshold spread +7.2 / −5.2 %.
* **Drain-open fault:** IG 1.35 mA, under the 2 mA rating [SIM].
* **Power-up:** monotonic, VGS max 0.339 V, no overshoot [SIM].
* **Loop:** gain about 33, single pole at 116 Hz, crossover about 3.8 kHz [CALC].

## 11. Limitations and open items

| # | Item | Effect | What closes it |
|---|---|---|---|
| 1 | No hardware measurement | All performance is SIM/CALC/DS | Hardware_Validation.md |
| 2 | **No nonlinear model of the SAV-551+** | OP1dB is a CALC proxy (+6.9 / +5.4 dBm); OIP3 only from the DS; no time-domain stability test | Bench §6-7, §3. A Keysight ADS licence would allow the Mini-Circuits EEHEMT kit to be run. |
| 3 | Device data ends at 18 GHz (EXTRAPOLATED to 20 GHz) and starts at 0.1 GHz (EXTRAPOLATED to 30 MHz) | The 18-20 GHz margin fails if the device has 6 dB more S21/S12 than extrapolated (§6.3) | Bench spectrum check to 20-26.5 GHz under mismatched terminations |
| 4 | μ = 1.029 at 4.1 GHz | Thinnest margin on measured data | Bench §3; R7 → 10 Ω gives 1.083 (§6.4) |
| 5 | OP1dB margin at the lowest-current corner is 0.4 dB, on a proxy | Could fail on hardware | Bench §6.6; R5 → 6.8 k (§8) |
| 6 | Q1 DC model is a fit (8 % RMS) with no temperature coefficient | Corner currents approximate; threshold drift assumed covered by the ±0.12 V sweep | Bench §2, §9 (V_GS vs temperature) |
| 7 | Gate diode parameters ASSUMED (1 mA at 0.75 V) | Fault current 1.35 mA estimated | Bench §2 diagnosis (drain-open signature) |
| 8 | ESD class 1A | Assembly and test handling | ESD-safe handling, Hardware_Validation.md header |
| 9 | FR-4 tanδ = 0.02 ASSUMED | HF loss helps stability | Thru-line coupon measurement |
| 10 | BCM857BS simulated with BC857B models | ±1.3 % ID from V_EB mismatch, not simulated | Diodes model (manual download) |
| 11 | One DRC error (user's mask rectangle over the gate node) | Exposed GND next to RF_NB0; possible solder bridge | Trim the rectangle (§9.3) |
| 12 | Lifecycle checked through distributors only | "Active" is not a longevity commitment | Mini-Circuits sales before a production order |
| 13 | Murata data cannot be redistributed; Mini-Circuits files are downloaded separately | Reproducing needs the downloads | models/README.md |
| 14 | A 10 mA variant (§7.1) may meet the specs at two-thirds of the power | Not explored further: needs a robust refine, a bias redesign and more trust in the P1dB proxy | `LNA_LAYOUT=1 LNA_ROBUST=1 sim/refine.py sim/opt_v2/fb_snub_rs_ic10_s1_hf.json …`, then `sim/v2_bias.py` |

## 12. Reproducing

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt     # + ngspice, pdftotext, KiCad 10
# models/raw/: see models/README.md (Mini-Circuits SAV-551+ s2p and datasheet, Murata, Diodes, NXP BC857B)
.venv/bin/python RF_Simulation.py --mc 300 --spice     # all plots, Monte Carlo, bias corners, HF sensitivity, DC bias -> sim/results.json
.venv/bin/python sim/v2_bias.py 10 5900 102000 13700 1 200   # DC bias corners, fault, power-up -> sim/v2_bias_result.json
.venv/bin/python sim/matching_numbers.py               # Matching_Networks.md numbers -> sim/matching_result.json
LNA_LAYOUT=1 .venv/bin/python sim/refine.py sim/opt_v2/start_v1vals.json sim/opt_v2/refined_v1start.json
LNA_LAYOUT=1 LNA_ROBUST=1 .venv/bin/python sim/refine.py sim/opt_v2/refined_v1start.json sim/opt_v2/robust_v1start.json
.venv/bin/python tools/freeze_values.py sim/opt_v2/robust_v1start.json sim/v2_bias_result.json
.venv/bin/python tools/v2/apply_values.py --write      # design_values.json -> schematic + PCB fields
# design/ is hand-edited. gen_project.py / gen_pcb.py only made the first v1 board: running them overwrites it.
python3 tools/check.py                                 # ERC/DRC/parity/values
.venv/bin/python tools/make_bom.py                     # BOM.csv
```

## Plots (SIMULATED unless marked)

| File | Content |
|---|---|
| plots/device_gain_stability.png | Bare SAV-551+ MSG/MAG, K, μ, 0.1-18 GHz [MF] |
| plots/circles_915MHz.png | Noise and available-gain circles at the device plane, with the Γs/Γl the networks present |
| plots/s_parameters.png | S11, S21, S12, S22, 30 MHz-20 GHz and the band; extrapolated ranges shaded |
| plots/smith_s11_s22.png | S11/S22 on the Smith chart |
| plots/zin_zout.png | Zin, Zout vs frequency |
| plots/noise_figure.png | NF and NFmin in and around the band |
| plots/stability.png | μ, μ′, K, \|Δ\| and the device-plane loop, 30 MHz-20 GHz, extrapolated ranges shaded |
| plots/monte_carlo.png | 300-sample tolerance histograms |
| plots/v1_bfp740f/ | v1 plots that have no v2 equivalent (large-signal, impulse test, GP model validation) |
