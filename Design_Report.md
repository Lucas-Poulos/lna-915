# 915 MHz single-stage discrete LNA: design report

**Device:** Infineon BFP740F (SiGe:C HBT, TSFP-4)
**Topology:** common emitter with inductive degeneration, resistive C-B feedback, collector series R and RC snubber, high-pass L-section matching, PNP active bias
**Supply:** 3.3 V, 15.2 mA (50 mW)
**PCB:** 24 × 24 mm, 4 layers, JLCPCB JLC04161H-7628, edge SMA

Every number is labelled:

| Label | Meaning |
|---|---|
| **[DS]** | Manufacturer datasheet |
| **[MF]** | Manufacturer measured data file (Infineon s2p with noise parameters, Murata s2p) |
| **[CALC]** | Hand calculation in this repository |
| **[SIM]** | Simulated with the scripts named. Two independent engines are used: (1) `sim/` nodal solver with measured device and passive data; (2) ngspice with the Infineon Gummel-Poon model. |
| **[MEAS]** | Measured on hardware. **There are none yet.** Hardware_Validation.md is the plan. |

## 1. Results against the specification

| Requirement | Target | Result | Label / source | Margin |
|---|---|---|---|---|
| Band | 902-928 MHz | — | — | — |
| Impedance | 50 Ω in/out | — | — | — |
| Supply | 3.3 V or 5 V | 3.3 V, 15.17 mA, 50.1 mW | SIM (ngspice DC) | 5 V rejected, §2 |
| Gain | 15-20 dB | **19.50-19.52 dB** (SPICE 19.84-19.91 dB) | SIM `RF_Simulation.py` / `sim/spice_vs_python.py` | 0.48 dB to the upper limit (0.09 dB in SPICE), §7.3 |
| NF | < 2 dB | **1.17 dB** max in band (1.15 dB at 915 MHz) | SIM, Infineon noise parameters [MF] | 0.83 dB |
| S11 | < −15 dB | **−18.1 dB** (SPICE −18.5 dB) | SIM | 3.1 dB |
| S22 | < −15 dB | **−20.9 dB** (SPICE −17.1 dB) | SIM | 5.9 dB (2.1 dB in SPICE) |
| OP1dB | > +5 dBm | **+6.2 dBm** CW, nominal; **+5.34 dBm** worst corner (3.135 V, −40 °C, hFE × 0.64); +9.5 dBm pulsed < 2.5 µs | SIM, ngspice transient, nonlinear GP model `sim/large_signal.py` | 1.2 dB nominal, 0.34 dB worst |
| OIP3 | — | +21.7 dBm (IM3 slope 3.02) | SIM, ngspice two-tone | — |
| Unconditional stability | over the model's frequency range | μ ≥ 1.004, μ′ ≥ 1.008, K ≥ 1.041 from 30 MHz to 19.9 GHz. ngspice: μ ≥ 1.002, at 17.7 GHz, and sensitive to the feedback route length (§5.3). Time-domain impulse test PASS under 6 terminations. | SIM | §4 |
| Tolerance yield | — | 300-sample Monte Carlo: **100 %** on S21, S11, S22, NF and μ > 1 to 20 GHz; 99.7 % on the internal loop check | SIM | §5 |
| Minimum power | — | 15 mA is the lowest bias that holds OP1dB > +5 dBm at the worst corner | SIM | §2, conflict 4 |

Deliverables:

| Item | File |
|---|---|
| Device selection | Transistor_Comparison.md |
| Bias derivations | Bias_Calculations.md |
| Matching derivations | Matching_Networks.md |
| Bench plan | Hardware_Validation.md |
| Simulation entry point | RF_Simulation.py |
| BOM | BOM.csv (from `tools/make_bom.py`) |
| KiCad project | design/lna-915.kicad_pro, .kicad_sch, .kicad_pcb (generated) |
| Plots | plots/ |

## 2. Conflicting requirements and how each was resolved

1. **"Prefer SiGe" vs availability.**
   * Every discrete SiGe RF transistor from Infineon and NXP is end-of-life. The BFP740F EOL notice is dated 2026-06-03; DigiKey's last-time-buy is 2027-05-15, with about 11 k in stock.
   * The only active discrete family with the needed performance is Mini-Circuits' SAV-5x1+ E-pHEMT. Its nonlinear model exists only for Keysight ADS, so the "validated nonlinear model" requirement could not be met with it here.
   * Resolution: BFP740F (user's choice). SAV-551+ is documented as the migration path, with what is missing (Transistor_Comparison.md).
2. **5 V supply vs VCEO = 4.0 V [DS].**
   * If Q1 is ever cut off (start-up, open emitter, ESD), C-E sees the whole rail.
   * 3.3 V keeps that below VCEO. 5 V would need a series element that drops ≥ 1 V permanently, which wastes about 30 % of the DC power for nothing.
   * Resolution: 3.3 V only.
3. **Minimum NF vs S11 < −15 dB.**
   * The bare device's Γopt (Zopt ≈ 60 Ω) and its Γin* (Zin ≈ 17 − j52 Ω) are far apart at 915 MHz (Matching_Networks.md §2.1). A noise match alone would leave S11 around −3 dB.
   * Inductive degeneration moves Γin* toward Γopt without adding noise. Resistive feedback finishes the job, at a cost of 0.45 dB in NFmin.
   * The design's Γs sits 0.026 dB in NF from Γopt and gives S11 = −18.1 dB.
   * Resolution: the 0.45 dB NFmin cost is accepted. NF is 1.17 dB against a 2 dB limit, so the margin was traded for match and stability.
4. **"Minimum power" vs OP1dB > +5 dBm, with constant-current bias.**
   * The active bias holds the average collector current. That is what makes the design temperature- and hFE-proof (Ic within ±11 % at all 27 corners). It also stops the self-bias current rise that normally lifts a BJT's P1dB, so CW OP1dB is about 3 dB below the frozen-bias value.
   * Ic was therefore set by the worst-corner CW OP1dB, not by the gain or NF. Those are already met at 12 mA: S21 19.1 dB, NF 1.12 dB [SIM].
   * Bias candidates:

     | Bias | Simulated result |
     |---|---|
     | 12 mA | +3.6 dBm, an earlier iteration [SIM]: fails |
     | 15 mA | +5.34 dBm worst corner |
     | 20 mA | more margin, but +33 % power; with the same network μ at 20 GHz drops to 0.98 and S21 to 20.0 dB [SIM] |

   * Resolution: 15 mA.
5. **Unconditional stability to 20 GHz vs NF and OP1dB.**
   * The BFP740F has Gms = 29 dB at 900 MHz [DS] and gain well beyond 10 GHz (fT = 45 GHz at 3 V / 25 mA [DS]).
   * Holding μ > 1 to 20 GHz needed four resistive elements: R1 feedback, R7 series, R2/C6 snubber, plus R3/R4 loading at low frequency.
   * Together they dissipate 47 % of the output RF power (η = 0.53, Matching_Networks.md §4.3) and cost about 0.5 dB of NF.
   * Resolution: accepted; no other route met stability.
6. **Gain 15-20 dB vs device capability.** The device has about 9 dB more gain than wanted. The feedback that removes it is also what makes gain insensitive to the device (§7.3). Not a real conflict, but it fixes the feedback value: Rf between about 330 and 550 Ω.
7. **"Unconditionally stable across the model frequency range" vs what is known about the model.**
   * Infineon's measured data ends at 10 GHz. Above that, the device is the Gummel-Poon model, which reproduces S21/S12 to 10 GHz within 0.3 dB but S11/S22 only within about 1.5 dB at 6-9 GHz.
   * FR-4 loss tangent is not published by JLCPCB; 0.02 is ASSUMED.
   * The stability margin from 10 to 20 GHz therefore rests on extrapolated data. It is labelled as such and is a bench test priority (Hardware_Validation.md §3).

## 3. Transistor selection (summary)

Full comparison: Transistor_Comparison.md, 8 candidates.

| Candidate | Result |
|---|---|
| BFP740F | Scored highest (39/45) |
| BFP760 | Higher OP1dB, but needs about 30 mA for it; also EOL |
| BFU550 | Si, 12 V VCEO; 0.3-0.5 dB more NF, less gain; also EOL |
| SAV-551+ | Active, ADS-only model |

What decided it:
* Infineon publishes measured S-parameters **with noise parameters** at many bias points (136 files [MF]), and a Gummel-Poon model with package parasitics.
* That model was checked against both:
  * the measured S-parameters: S21 within about 0.3 dB to 10 GHz (`plots/model_validation_*.png`, 4 bias points);
  * the datasheet's nonlinear numbers (`sim/spice_datasheet_check.py`, below).

Nonlinear model check against the datasheet (Table 7: 900 MHz, VCE 3 V, IC 15 mA, ZS = ZL = 50 Ω):

| Quantity | DS typ. | SIM, base held by current source | SIM, base held by voltage source |
|---|---|---|---|
| Transducer gain | 28 dB | 27.7 dB | 28.1 dB |
| OP1dB | +8 dBm | **+7.4 dBm** | +15.4 dBm (self-bias current rise) |
| OIP3 | +23 dBm | +16.9 dBm (high baseband impedance) | **+21.3 dBm** |

The datasheet does not state the fixture's bias method, and that method dominates large-signal results in a BJT. The model brackets both datasheet values. For the bias condition that matches each measurement, it lands within 0.6 dB (OP1dB) and 1.7 dB (OIP3), on the pessimistic side.

The LNA's servo holds average Ic, like the current-source row. So the +6.2 dBm design OP1dB is the conservative reading.

## 4. Topology evaluation

All rows use one basis (`sim/topology_table.py` → `sim/topology_table.json`):
* the same device data, 15 mA;
* stability to 19.9 GHz;
* rows marked "opt." are the optimiser's best for that topology;
* the first three rows are the final design with parts removed.

| Topology | S21 (dB) | S11 | S22 | NF | min μ ≤ 10 GHz | min μ ≤ 20 GHz (at) | Out. eff. η | Verdict |
|---|---|---|---|---|---|---|---|---|
| CE, emitter grounded, no stabilisation | 28.2 | −2.9 | −5.2 | 0.93 | 0.27 | 0.27 (0.94 GHz) | 1.00 | unstable in band, unmatched |
| CE + inductive degeneration only | 23.4 | −10.1 | −7.7 | 0.95 | 0.33 | −0.25 (16.6 GHz) | 1.00 | unstable, gain too high |
| + resistive C-B feedback | 19.8 | −21.2 | −12.2 | 1.16 | −0.97 | −0.97 (4.4 GHz) | 0.89 | **oscillates at 4.4 GHz** |
| + feedback + collector RC snubber (opt., no series R) | 19.5 | −17.8 | −19.1 | 1.28 | 1.005 | **−1.00 (13.5 GHz)** | 0.72 | passes to 10 GHz, unstable at 11-13.5 GHz |
| Shunt R across L2 + series R ∥ L (opt.) | 19.2 | −16.8 | −18.7 | **1.63** | 1.002 | 1.002 | 0.61 | stable, NF and P1dB poor |
| Feedback + series R ∥ L (opt.) | **21.1** | −26.7 | −17.5 | 1.41 | 1.003 | 1.003 | 0.73 | gain over 20 dB |
| All loss elements (opt.) | 20.1 | −15.1 | −15.6 | 1.12 | 1.006 | 1.006 | 0.72 | gain and match at the limit, 9 parts |
| **Final: degeneration + feedback + snubber + series R (robust)** | **19.5** | **−18.1** | **−20.9** | **1.17** | **1.004** | **1.004** | 0.53 | **all specs, robust to tolerances** |

* **Plain CE.** Fails everything except NF.
* **Inductive degeneration.** Is the right noise/match device but cannot make a BJT with 28 dB of gain unconditionally stable on its own.
* **Resistive feedback.** Gives the match and the gain value, but here it oscillates at 4.4 GHz. The 9.95 mm feedback route of the generated layout is 0.26 λg at 4.4 GHz; the extra phase from that delay is the likely reason the feedback stops being degenerative there.
* The snubber cures that; the series collector resistor R7 cures what is left at 11-17 GHz.
* The "opt." rows above the final one were optimised before the board existed, without layout line lengths. The final row uses the lengths measured from the hand-edited PCB (§8.4).

**Cascode was not simulated.** Reasons:
1. **Headroom.** The voltage budget on 3.3 V is:
   * 0.50 V across Rsense (needed by the servo);
   * 0.40 V across R7 (needed for stability);
   * about 2.4 V left for the transistors.

   A cascode splits that into two VCEs of about 1.2 V each. At VCE = 1.2 V the output device's swing is knee-limited:
   * the class-A voltage limit ½·(VCE − Vknee)²/RL, with Vknee ≈ 0.45 V and RL ≈ 76 Ω, gives +5.7 dBm at the device [CALC];
   * after the stabilising losses (η ≈ 0.5) that is about +2.7 dBm at the connector, below the +5 dBm spec.

   Raising the current to compensate defeats "minimum power".
2. **Gain.** A cascode's benefit is higher reverse isolation and gain (MSG > 35 dB). This design already throws away 9 dB of a single device's gain to land at 15-20 dB. More gain means more stabilising loss.
3. **Stability.** The common-base device's base must be an RF short to well above fT. With TSFP base inductance and a via, that is the classic cause of cascode oscillation at 10-20 GHz, exactly where this design's margin is thinnest.
4. **A second EOL device** with its own tolerance and stock risk.

Cascode remains the right choice on 5 V with an MMIC-class device, which the specification excludes.

## 5. Stability

### 5.1 Method
Two-port factors from the whole amplifier, 30 MHz-19.9 GHz:
* μ (source) and μ′ (load), the single-number necessary-and-sufficient test;
* K and |Δ| for reference.

They are computed from:
* the device's measured S and noise data [MF] up to 10 GHz, then Infineon's Gummel-Poon model above (`device.s_at_ext`);
* Murata measured data to 20 GHz for every L and C;
* GCPW lines (FD solver, `sim/gcpw.py`) with conductor and dielectric loss;
* 0402 pads, via inductance (Goldfarb-Pucel), the SMA launch (70 Ω, In1/In2 voided under the pad);
* the line lengths measured on the generated PCB (`analysis/pcb_lengths.json`).

Port factors do not see an oscillation that is internal to the network. So two more checks were run:
1. **Device-plane loop check.** |Γs·Γin| and |Γl·Γout| at Q1's pads with the networks as built; max 0.86 (< 1).
2. **Time-domain test** (`sim/stability_transient.py`, ngspice, full nonlinear model with active bias):
   * the circuit starts from its DC operating point;
   * current impulses are injected at the base and the collector node;
   * this is repeated for 50/50 Ω, open and short on either port, and both open;
   * the ringing must decay.

   Result: all six PASS. The ringing falls 100-113 dB between the first 5 ns after the kick and the last 5 ns of a 45 ns run. The residual spectral peaks (0.05 GHz, and 1.35 GHz with both ports open) are decaying bias and match transients, not growing tones (`plots/stability_transient.png`).

### 5.2 What the first designs got wrong (and why the range matters)
* The optimiser originally checked stability only to 10 GHz, the end of Infineon's measured data. Its best design (row 4 of §4) met everything there.
* Extending the device with the Gummel-Poon model to 20 GHz showed μ = −1.0 at 13.5 GHz. The instability is at the collector side:
  * it moved with the collector-side pad and line parasitics;
  * shunt loading in band did not remove it;
  * resistance in series with the collector did.
* The fix is a **series collector resistor** (R7) between the device and the output network, plus a **low-value snubber** (R2 2.4 Ω + C6 0.9 pF). Together they damp the 11-17 GHz region and barely touch the band.

**Cross-check, and a modelling trap found on the way.**
* At first ngspice reported instability at 12-14 GHz that the nodal solver did not.
* Changing R7, R2 or C6 had no effect on it, which pointed at the model, not the circuit.
* The cause was the SPICE line model: lossless LC ladders, which have an artificial cutoff with sharp resonances near it.
* After adding the dielectric loss (series R on each ladder capacitor, tanδ = 0.02 at 15 GHz), both engines agree. Final design: SPICE min μ 1.003, nodal solver 1.004.

### 5.3 Final margins [SIM] (`plots/stability.png`)

| Range | min μ | min μ′ | Where |
|---|---|---|---|
| 30 MHz-1 GHz | 1.004 | 1.008 | 30 MHz (R3/R4 loading sets this; C1/C5 roll-off) |
| 1-10 GHz | 1.050 (1.7 GHz) | 1.115 (1.5 GHz) | — |
| 10-20 GHz (model EXTRAPOLATED) | 1.141 (16.4 GHz) | 1.326 (17.2 GHz) | — |

The low-frequency margin is small (μ = 1.004) but flat. It comes from resistive loading, not from a resonance, and it held in every Monte Carlo sample.

**ngspice cross-check at 17.7 GHz.** The hybrid model above gives μ ≥ 1.14 above 10 GHz, and that value barely moves with the feedback route length. The ngspice model, with the GP device, fitted passive models and lossy line ladders, has a narrow dip near 17.7 GHz that deepens as the route gets shorter (`sim/spice_vs_python.py`, swept by hand):

| len_fb_b (mm) | ngspice min μ, 15-20 GHz |
|---|---|
| 9.95 (generated layout) | 1.043 (16.9 GHz) |
| 9.0 | 1.012 |
| **8.83 (as hand-routed, the board)** | **1.002 (17.7 GHz)** |
| 8.69 (if its corners were filleted) | 0.911, μ < 1 over 17.57-17.93 GHz |
| 8.5 | 0.712 |

The two models disagree in the extrapolated region, so neither is conclusive. Because of this, the feedback trace is the one route left with sharp corners (§8.4). Lengthening the route to 9.3 mm would restore an ngspice margin of about 1.03 (1.027 simulated).

## 6. Tolerances and robust refinement

### 6.1 Monte Carlo model (`RF_Simulation.py --mc 300`)

| Item | Spread |
|---|---|
| Capacitors | Murata codes: W ±0.05 pF |
| L1/L2 | G ±2 % |
| L3/L4 | C ±0.2 nH |
| Resistors | ±1 % |
| Via inductance | × 0.7-2.0 |
| 0402 pad capacitance | ±30 % |
| Line Z0 | ±7 %, JLCPCB's impedance tolerance (RSS of εr, h, etch, track width from the FD solver) |

Draws are uniform and independent.

### 6.2 What it found
The first frozen design had:
* 100 % yield on the RF specs, but **μ > 1 to 20 GHz in only 83 %** of samples;
* the internal loop at 1.0 in 1.3 %.

Every failure sat at 15-20 GHz. Correlation over 150 samples pointed to:
* **pad capacitance:** r = −0.55 with min μ;
* **L3/L4 tolerance:** r = +0.55 / +0.49 with the loop;
* line Z0: r = −0.33.

L3/L4 is 1.3 nH. In the LQW15AN family that value exists only as C (±0.2 nH, ±15 %) or D; ±0.1 nH (B) starts at 2.2 nH in the _80 series (checked against Murata's file set).

### 6.3 Fix
* `sim/refine.py` with `LNA_ROBUST=1` adds the stability terms at 16 tolerance corners (pad ±30 % × L3/L4 ±0.2 nH × via × 0.7/2 × Z0 ±7 %) to the cost, and searches the real catalogue values again.
* Changes:

  | Part | From | To |
  |---|---|---|
  | R7 | 22 Ω | 27 Ω |
  | R2 | 4.3 Ω | 2.4 Ω |
  | C6 | 0.8 pF | 0.9 pF |
  | R3 | 39 Ω | 51 Ω |
  | C1 | 6.8 pF | 6.9 pF |
  | C3 | 8.8 pF | 9.4 pF |

* NF improved (1.23 → 1.16 dB). OP1dB fell 0.17 dB, mostly from the extra 75 mV across R7.

### 6.4 Final Monte Carlo, 300 samples [SIM] (`plots/monte_carlo.png`)

| Metric | Mean | 1st percentile | 99th percentile | Yield |
|---|---|---|---|---|
| S21 min / max (dB) | 19.49 / 19.52 | 19.18 | 19.78 | 100 % (15-20 dB) |
| S11 max (dB) | −18.1 | — | −17.1 | 100 % |
| S22 max (dB) | −20.8 | — | −18.6 | 100 % |
| NF max (dB) | 1.166 | — | 1.183 | 100 % |
| min μ to 20 GHz | 1.0044 | 1.0042 | — | 100 % |
| max internal loop | 0.86 | — | 0.96 | 99.7 % (1 of 300 at 1.03, at 15 GHz) |

* The one loop excursion is in the extrapolated region.
* A loop magnitude above 1 is necessary for oscillation but not sufficient: the phase must also line up.
* It is listed rather than hidden. The bench test that settles it is Hardware_Validation.md §3.
* An option if hardware shows trouble at 15 GHz: R7 33 Ω. That lowers the loop maximum from 0.86 to 0.82 and S21 by 0.14 dB [SIM]. The extra 90 mV drop costs roughly 0.2 dB of OP1dB, scaled from the 22 → 27 Ω step.

## 7. Large-signal performance (nonlinear model)

`sim/large_signal.py` → `sim/large_signal_design_values.json`, `plots/large_signal.png`.

Full circuit in ngspice:
* BFP740F Gummel-Poon model, checked in §3;
* BCM857BS as two NXP BC857B models: the Diodes model could not be downloaded automatically, so this is a stand-in;
* fitted Murata passives and the layout's lines;
* active bias.

Single tone at 915 MHz, Pin swept −40 → −10 dBm. Two-tone at 912.5/917.5 MHz.

### 7.1 Results [SIM]

| Quantity | Value |
|---|---|
| Small-signal gain (Pin −40 dBm) | 19.6 dB |
| **OP1dB, CW (servo-settled)** | **+6.19 dBm** (IP1dB −12.4 dBm) |
| OP1dB, worst bias corner (3.135 V, −40 °C, hFE × 0.64 → Ic 13.46 mA) | **+5.34 dBm** |
| OP1dB, bias frozen (pulses < 2.5 µs) | +9.47 dBm |
| OIP3 (−30 dBm/tone; slope 3.02 checked at −36 dBm) | +21.7 dBm |
| Average supply current at P1dB | 15.1 mA (servo holds it) |

### 7.2 Why the CW and pulsed values differ
The servo's loop crossover is about 63 kHz (Bias_Calculations.md §6). For a CW tone it removes the average-current rise that a driven BJT shows; for a burst shorter than about 2.5 µs it cannot. Both numbers are reported. The spec is met by the conservative one.

### 7.3 Gain margin to the 20 dB ceiling
* The measured-device simulation gives 19.5 dB; the Gummel-Poon SPICE gives 19.9 dB. S21 differs because the GP model's S11/S22 at 915 MHz differ slightly from the measured file (§3); the measured-data result is the better estimate.
* The gain is set mainly by R1 (S21 ≈ (Z0 − Rf)/Z0 → 19.3 dB [CALC]). The device enters only through the loop gain. Replacing the 15 mA device file by the 12 mA or 20 mA one (gm −20 % / +33 %) moves S21 by −0.45 / +0.44 dB [SIM].
* The active bias keeps Ic within −11/+11 %, which corresponds to about ±0.2 dB.
* Lowering the gain target in the robust refinement (`LNA_GMAX` 18.8 and 18.3) only reached 19.5 dB. It cost efficiency, because 1.3 nH is the only emitter inductor value that keeps stability, and Rf is pinned by S11.
* **This is the tightest margin in the design.** If a built board exceeds 20 dB, the fixes in order are:
  1. Raise R7: 33 Ω → −0.14 dB, 39 Ω → −0.28 dB [SIM]. Both also improve the loop margin (0.82 / 0.79). S22 stays below −18 dB and NF moves by < 0.003 dB.
  2. For more, an inline SMA 1 dB attenuator at J2. It costs about 1 dB of OP1dB at the connector and no NF.
  3. A board change: an on-board resistive pad.

## 8. PCB implementation

### 8.1 Stackup
JLCPCB JLC04161H-7628, 1.6 mm, read from jlcpcb.com/impedance:

| Layer | Use | Thickness to next |
|---|---|---|
| L1 F.Cu 35 µm | RF, all parts, GND pour | prepreg 7628 0.2104 mm, εr 4.4 |
| L2 In1.Cu | **Solid GND**, the reference for every RF line | core 1.065 mm, εr 4.6 |
| L3 In2.Cu | GND above y = 11.6 mm (RF region); **+3.3 V pour** below, for the bias area | prepreg 0.2104 mm |
| L4 B.Cu | GND pour, silk text | — |

### 8.2 Lines [SIM, 2-D finite-difference solver, `sim/gcpw.py`, `sim/design_traces.py`]

| Line | Geometry (gap 0.20 mm, over L2) | Z0 | εeff | Use |
|---|---|---|---|---|
| RF 50 Ω GCPW, mask opened | w 0.32 mm, mask opening 0.42 mm (0.05 mm past each trace edge; GND edge stays covered) | **49.96 Ω** | 2.98 | J1 → C1: 1.54 mm of 2.76 mm; C2 → J2: 1.05 mm of 2.27 mm |
| RF 50 Ω GCPW, masked | w 0.32 mm, mask on (the 0.15 mm dams beside each pad) | 48.45 Ω | 3.17 | the rest of the same two lines |
| Feedback | w 0.20 mm | 59.4 Ω | 3.08 | R1/C5 route, 8.83 mm as hand-routed (corners left sharp, §5.3) |
| Emitter | w 0.40 mm | 43.5 Ω | 3.22 | Q1 emitter pins → L3/L4, 0.295 mm |
| SMA centre pad | 1.27 × 4.20 mm, L2/L3 voided under it | 69.9 Ω | 3.07 | Launch. With L2 solid it would be 21.6 Ω. Both are in `sim/launch_result.json`. |

### 8.3 Layout features (`tools/pcb/gen_pcb.py`, then hand-edited in KiCad)
* **Edge-mount SMA.** Samtec SMA-J-P-H-ST-EM1, 1.57 mm board version; pads run to the board edge with a dedicated DRC rule. Rule-area keepouts on In1/In2 under the centre pad.
* **Via fences** along every RF line at 1.0 mm pitch. That is λg/10 at 18 GHz: chosen because stability was simulated to 20 GHz, not because of the 915 MHz band. Plus a 1.5 mm stitching grid over all GND pours.
  * Totals: 99 vias, 94 of them GND. The generated board had 112; 19 stitching vias were removed under the mounting-hole pads and under silk text (§8.4).
* **Emitter grounding.**
  1. Each emitter pin (TSFP pins 2, 4) has its own 0.40 mm × 0.295 mm line to its own 1.3 nH inductor.
  2. Each inductor goes to its own pair of 0.30 mm vias to L2. No shared emitter copper.
  3. The degeneration inductance is the part, not the layout.
* **Isolation.** The bias network (Q2, R4-R6, C7-C10, FB1) sits in the lower region, over the L3 power pour. The RF path runs along the upper part. NCC reaches the RF area through R4/C4 and L2/C4 only.
* **Tuning footprints.** C11 (input) and C12 (output) are 0402 shunt pads, not fitted (Matching_Networks.md §7).
* **Test point.** TP2 (NCC): Ic = (V(+3V3) − V(TP2))/33 Ω, with +3V3 taken at J3 pin 1. TP1 (+3V3) and TP3 (GND) were deleted in the hand edit.
* **Line lengths from the board.** Every RF line length is measured from the routed copper and fed back into the simulation (`analysis/pcb_lengths.json`), and the final values were refined with them.

### 8.4 Hand edits and finishing pass
The generated board was then edited by hand in KiCad, and `design/` is now the source of truth. **Do not re-run `gen_project.py` or `gen_pcb.py`: they would overwrite these edits.**
* **By hand.** Bias block moved; feedback and NCC routes redrawn with 45° bends; C4/R4/TP2 moved; TP1/TP3 deleted; GND vias added.
* **`tools/pcb/finish_rf.py`.** A one-off pass on the hand-edited board. It is not re-runnable, because it edits the board in place.
  * **J2.** The schematic wire ran past J2's pin, so RF_OUT never reached the connector. The wire is split at the pin and J2 pad 1 is on RF_OUT.
  * **+3V3 stub.** The dangling stub and via left by TP1 are removed.
  * **Corners.** Track corners are rounded with tangent arcs, R ≤ 0.8 mm. The radius is reduced wherever the arc would come within 0.20 mm of other-net copper. 10 corners are rounded. The R1/C5 feedback route keeps its sharp corners, because arcs shorten it, and the ngspice stability margin falls below 1 when it gets shorter (§5.3).
  * **RF solder mask.** RF_IN and RF_OUT are widened to 0.32 mm, and the mask is opened over the trace (table §8.2). Mask dams of 0.15 mm are kept beside every pad on the line, so solder stays on the SMA, C1, C2, C11 and C12 joints; that leaves 1.0-1.5 mm of bare line per side. Order ENIG, so the bare copper does not oxidise.
  * **Silkscreen.** Designators go on F.SilkS (0.8 mm, 0.15 mm stroke) only where they clear pads, drills, mask openings and other silk, and sit clearly nearest their own part: C6, C8, J3, L4, Q2 and the TP2/NCC label. The other 22 stay on F.Fab, for an assembly drawing. The board is 0402-dense, and a 0.8 mm legend does not fit beside most parts.
* **Board outline and mounting holes** (`tools/pcb/add_mounting_holes.py`, a one-off pass like `finish_rf.py`):
  * Corners are rounded to R 1.0 mm. A larger radius would cut J3's courtyard in the bottom-left corner.
  * H1-H4 are M2 holes: 2.2 mm plated, with a 3.5 mm pad on GND sized for an ISO 7380 button head. Each has a MountingHole_Pad symbol on the schematic, so the board stays in parity.
  * Positions: H1 (102.05, 102.05), H2 (117.5, 102.05), H3 (108.6, 121.95), H4 (121.95, 121.95), in mm. H2 is moved in from the corner: there, its pad would sit 0.05 mm from J2's ground pad, under the SMA's ground leg. H3 sits beside J3 on the bottom edge, because J3 fills that corner.
  * The GND stitching vias under each pad were removed, since the plated barrel stitches the layers. So were 12 under the moved silk text ("IN", the two-line title, and the B.Silkscreen notes), because the fab clips silk at every drill. All of these were 4.6 mm or more from any RF track, so no via-fence via was removed.
* **Mask openings added by hand** after the finishing pass run along the whole RF path, beyond the two 50 Ω lines: across the base node and over the collector/output node to J2. The model still uses the opened lengths in `analysis/pcb_lengths.json` (1.54 / 1.05 mm), so it does not yet include this extra bare copper. The opening at the base node also exposes the GND pour next to the 0.3 mm trace, and DRC flags that (§8.5).
* The model takes the new line geometry and the 8.83 mm feedback length from `analysis/pcb_lengths.json` (`rf32`, `len_*_open` in `design_values.json`). Every number in this report is from that model.

### 8.5 Verification of the KiCad output (`tools/check.py`)
* DRC (zones refilled, schematic parity): 0 unconnected, parity clean. One error: `solder_mask_bridge` at the hand-drawn mask opening over the base node (RF_NB0 trace and the GND pour both exposed). There is also one `silk_over_copper` warning from the same opening clipping Q1's outline. Narrowing that opening to the trace width plus 0.05 mm per side clears both.
* ERC: 0 errors (PWR_FLAGs on GND and +3V3).
* `tools/check.py` fails 8 checks. One is the DRC error above. The other 7 are record-keeping after the hand edits: TP1/TP3 are still listed in `design_values.json`, and H1-H4 are not yet; the NBS net is now unnamed (`Net-(Q2A-C1)`, same pins); the GND/+3V3 pin checks that include TP1/TP3; and the part count.
* Netlist topology matches the simulated circuit, node by node.
* Every value, MPN and footprint matches `design_values.json`, the file both the simulation and the generators read.
* Netclass patterns match real nets.

## 9. Bias (summary)
Full derivation: Bias_Calculations.md.

* **Servo.** BCM857BS matched PNP pair. It senses Ic across R4 (33 Ω) and holds V(R4) equal to the drop across R5 (9.76 kΩ) set by the reference current. I_ref = (3.3 − 0.62)/(R5 + R6) = 50.6 µA [CALC], 51.4 µA [SIM].
* **Operating point.** Ic = 15.06 mA, VCE = 2.37 V [SIM].
* **Over 27 corners** (−40/25/85 °C, hFE × 0.64/1/1.6, Vcc ± 5 %): Ic 13.46-16.77 mA (−10.7/+11.3 %).
  * The supply is the largest single term (±5.9 %).
  * hFE contributes ±2.5 %.
* **Loop.** Gain 19, single-pole, crossover about 63 kHz.
* **Self-heating.** Tj = 41 °C at 25 °C ambient (RthSA ASSUMED 150 K/W).

## 10. Limitations and open items

| # | Item | Effect | What closes it |
|---|---|---|---|
| 1 | No hardware measurement | All performance is SIM/CALC | Hardware_Validation.md |
| 2 | Device data above 10 GHz is the GP model (EXTRAPOLATED) | Stability margin at 10-20 GHz uncertain | §3 of the validation plan: spectrum to 20-26.5 GHz under mismatched terminations |
| 3 | FR-4 tanδ = 0.02 ASSUMED | HF loss helps stability; lower real loss reduces margin | Measure a thru line on the panel coupon, or ask JLCPCB for the 7628 data |
| 4 | BCM857BS simulated with BC857B models | ±0.4 % Ic from V_EB mismatch [CALC from DS] is not simulated | Diodes SPICE model (their site refuses automated download; it can be fetched by hand) |
| 5 | Gain margin 0.48 dB to 20 dB | Device spread could exceed it | Output pad option, §7.3 |
| 6 | BFP740F EOL, LTB 2027-05-15 | Supply risk | Buy lifetime stock, or migrate to SAV-551+ (Transistor_Comparison.md §5) |
| 7 | RthSA ASSUMED 150 K/W | Tj estimate | Hardware_Validation.md 2.9 |
| 8 | Murata data cannot be redistributed | Reproducing needs the downloads | models/README.md lists the sources |
| 9 | ngspice μ = 1.002 at 17.7 GHz on the hand-routed 8.83 mm feedback route (hybrid model: 1.14) | Thin margin in one of the two models, in the extrapolated region | Lengthen the feedback route to about 9.3 mm (ngspice 1.027), or rely on the validation plan's 20-26.5 GHz spectrum check (§5.3) |

## 11. Reproducing

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt     # + ngspice, KiCad 10
# models/raw/: see models/README.md
.venv/bin/python RF_Simulation.py --mc 300 --spice     # all small-signal plots, Monte Carlo, SPICE checks -> sim/results.json
.venv/bin/python sim/topology_table.py                 # §4 table
.venv/bin/python sim/matching_numbers.py               # Matching_Networks.md numbers
.venv/bin/python sim/spice_datasheet_check.py          # §3 nonlinear model check
LNA_LAYOUT=1 LNA_ROBUST=1 .venv/bin/python sim/refine.py sim/opt/refined_fbsrs_15_manual_layout.json out.json   # §6.3
.venv/bin/python tools/freeze_values.py sim/opt/refined_fbsrs_15_robust.json sim/opt/bias_15mA.json
.venv/bin/python sim/design_traces.py                  # §8.2 line impedances (incl. the 0.32 mm mask-opened lines)
.venv/bin/python sim/spice_vs_python.py                # ngspice vs hybrid small-signal -> sim/spice_vs_python_final.json
# design/ is hand-edited (§8.4). gen_project.py / gen_pcb.py only made the first version: running them overwrites the board.
python3 tools/check.py                                 # ERC/DRC/parity
.venv/bin/python tools/make_bom.py                     # BOM.csv
```

## Plots (all SIMULATED)

| File | Content |
|---|---|
| plots/device_gain_stability.png | Bare BFP740F MSG/MAG, K, μ from Infineon data [MF] |
| plots/circles_915MHz.png | Noise and available-gain circles at the device plane, with the Γs/Γl the networks present |
| plots/s_parameters.png | S11, S21, S12, S22, 0.03-6 GHz and the band |
| plots/smith_s11_s22.png | S11/S22 on the Smith chart |
| plots/zin_zout.png | Zin, Zout vs frequency |
| plots/noise_figure.png | NF and NFmin in and around the band |
| plots/stability.png | μ, μ′, K, \|Δ\| and the device-plane loop, 30 MHz-20 GHz, extrapolated region shaded |
| plots/monte_carlo.png | 300-sample tolerance histograms |
| plots/large_signal.png | Pout and gain vs Pin, CW and frozen bias, IM3 |
| plots/stability_transient.png | Impulse responses under 6 terminations |
| plots/model_validation_*.png | GP model vs Infineon measured S-parameters, 4 bias points |
