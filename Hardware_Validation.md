# Hardware validation plan: 915 MHz SAV-551+ LNA (v2)

Nothing on this board has been measured yet. Every expected value below is **[SIM]**, **[CALC]** or **[DS]**, with its source. The **Measured** columns are for the bench results. A design claim becomes a measured claim only when this document's tables are filled in.

Order matters:
1. DC first.
2. Then the oscillation check.
3. Then small-signal.
4. Then large-signal and noise.

An LNA that oscillates gives plausible-looking but wrong S-parameters, compression and NF numbers. Do not skip §3. The SAV-551+ has more gain at high frequency than v1's BJT, and the bare device is potentially unstable below 4.5 GHz and from 11 to 18 GHz [MF]. §3 matters more for v2 than it did for v1.

**ESD: the SAV-551+ is HBM class 1A (250 V) [DS].** Handle the board, and especially J1, only at a grounded ESD-safe bench with a wrist strap. Fit 50 Ω terminations or a grounded cable to J1/J2 before picking the board up. An 8 pF DC block (C1) passes the fast part of an ESD pulse straight to the gate. A damaged pHEMT typically shows up as a raised gate leakage, a shifted VGS (2.5) or a few dB more NF.

## 0. Equipment

| Item | Minimum | Notes |
|---|---|---|
| Bench supply | 3.3 V, current limit settable to 25 mA, readback to 0.1 mA | The design draws 15.24 mA. |
| DMM | 4½ digit, 0.1 mV resolution | V(R4) is only 0.152 V. |
| ESD-safe bench | wrist strap, grounded mat, ionizer preferred | Q1 is class 1A. |
| Spectrum analyser | 9 kHz to ≥ 20 GHz (26.5 GHz preferred) | Stability was simulated to 20 GHz. The device data ends at 18 GHz; the 18-20 GHz and < 100 MHz results are extrapolated (Design_Report.md §5). |
| VNA, 2-port | 10 MHz to ≥ 20 GHz, SOLT or TOSM 3.5 mm/SMA cal kit | A 6 GHz VNA covers the band, but not the 11-18 GHz region. |
| Signal generators | 2 at 915 MHz, ≥ +20 dBm available (with a driver amplifier if needed), low harmonics | The datasheet P1dB is +17.2 dBm [DS]. The design estimate is much lower (§6), so the drive range must cover both. |
| Power meter + sensor | CW sensor; peak sensor for pulsed P1dB | |
| Combiner | 2-way, ≥ 20 dB port isolation | |
| Noise source | ENR ≈ 5-6 dB (346A class), calibrated ENR table | |
| NF analyser | or a spectrum analyser with an NF personality and preamp | The expected NF is 0.65 dB, so the measurement uncertainty (§8) is a large fraction of the reading. |
| Attenuators | 10 dB, 20 dB SMA, characterised | |
| Shielded enclosure / screen room | — | **902-928 MHz is a busy ISM band.** Ambient signals land in the NF and spectrum measurements. |
| Thermal chamber (optional) | −40 to +85 °C | §9 |

## 1. Before power

| # | Check | Expected | Measured | Pass |
|---|---|---|---|---|
| 1.1 | Visual: Q1 orientation. SOT-343 (Mini-Circuits MMM1362): **pin 1 = drain**, pin 2 = source, pin 3 = gate, pin 4 = source. On this board Q1 is rotated 270°. The drain pad (pin 1) is at the upper right, toward R7 and J2; the gate pad (pin 3) is at the lower left, toward C1/L1 and J1. Check against `fab/assembly_top.pdf` and the package marking. | as on fab drawing | | |
| 1.2 | L3 and L4 present (1.5 nH, unmarked 0402). Each source pin has its own inductor to GND. | continuity source pin → GND < 1 Ω | | |
| 1.3 | R8 (13.7 kΩ) fitted, NG node to GND. **New in v2.** If R8 is missing, the gate voltage is undefined and the servo drives the gate diode. | 13.7 kΩ ±1 % from the C7 pad to GND (C7 in parallel, so read after it charges) | | |
| 1.4 | +3V3 (J3 pin 1) to GND | > 10 kΩ after the caps charge | | |
| 1.5 | RF_IN centre pin to GND | open (C1 blocks DC) | | |
| 1.6 | RF_OUT centre pin to GND | open (C2 blocks DC) | | |
| 1.7 | C11, C12 not fitted | DNP | | |

## 2. DC bias

* Supply 3.300 V, current limit 25 mA. RF ports terminated in 50 Ω loads.
* Ramp from 0 V while watching the current. It should rise smoothly with no overshoot (SIM: monotonic, Bias_Calculations.md §6). A step or hysteresis points to oscillation (§3).

| # | Quantity | Where | Expected | Source | Measured | Pass |
|---|---|---|---|---|---|---|
| 2.1 | Total current | supply readback | 15.24 mA (12.72-18.41 mA over all 27 corners) | SIM, Bias_Calculations.md §5 | | 12.5-18.5 mA |
| 2.2 | V(NCC) | TP2 | **3.148 V** | SIM | | 3.12-3.17 V |
| 2.3 | V(R4) = +3V3 − TP2 | J3 pin 1 − TP2 | **0.152 V** (ID = V/10 Ω − 0.025 mA) | SIM; CALC I_ref·R5 = 0.152 V | | 0.125-0.185 V |
| 2.4 | ID(Q1) | (2.3)/10 Ω − 0.025 mA | 15.2 mA | CALC | | 12.5-18.4 mA |
| 2.5 | V_GS | C7 / R8 pad (NG); R3 and L1 carry no DC, so NG = gate | 0.340 V typ.; **0.22-0.46 V** is the datasheet spread at 15 mA | SIM; DS | | 0.20-0.48 V |
| 2.6 | V(drain) | drain-side pad of R7 | 3.10 V (= VDS) | SIM | | 2.95-3.25 V |
| 2.7 | Reference current | V across R6 / 102 kΩ | 25.8 µA (V(R6) ≈ 2.63 V) | CALC | | 23-29 µA |
| 2.8 | Q2A collector current | V(NG) / 13.7 kΩ | 24.8 µA | SIM | | 15-35 µA |
| 2.9 | Supply sensitivity | 2.1 at 3.135 and 3.465 V | −6.9 % / +6.8 % | SIM | | ±9 % |
| 2.10 | Q1 case temperature after 5 min (thermocouple or IR) | top of Q1 | a few °C above ambient (47 mW). No thermal resistance figure is used in this design. | — | | < 50 °C at 25 °C ambient |

Diagnosis:
* **2.1 near 25 mA (current-limited).** Check that Q2 is not reversed (SOT-363 pin 1 = E1, symbol `Q_Dual_PNP_PNP_E1B1C2E2B2C1`), the R5/R6 values, and that Q1 is not fitted rotated.
* **2.1 near 1.45 mA and 2.5 near 0.76 V.** This is the drain-open fault (SIM: IG 1.35 mA). Q1's drain path is open: L2, R7, or the drain joint. The gate diode is carrying the servo's full drive. It is within the 2 mA rating [DS], but fix it promptly.
* **2.1 near 0.** Q2A is not conducting. Check the R6 reference branch and the NREF tie between Q2 pins 2 and 3.
* **2.5 outside 0.20-0.48 V with 2.4 correct.** Q1's threshold is outside the datasheet spread. Suspect ESD damage.

## 3. Oscillation detection (before any VNA work)

The simulation claims unconditional stability from 30 MHz to 20 GHz. The thinnest margins [SIM, Design_Report.md §5]:

| Region | min μ | Comment |
|---|---|---|
| 30-100 MHz | 1.002 | flat, set by R3/R4 and C1/C5 roll-off. Device data EXTRAPOLATED below 100 MHz. |
| **about 4 GHz** | **1.029** (K 1.088 at 3.97 GHz) | the bare device's lowest-frequency unstable region ends at 4.5 GHz [MF]. **The most likely place for a v2 oscillation.** |
| 11-18 GHz | 1.21 | bare device K < 1 again [MF] |
| 18-20 GHz | 1.30 | EXTRAPOLATED. With S21/S12 3 dB higher than the extrapolation, μ is 1.21; with 6 dB higher, 0.66. |

**No time-domain stability test was run for v2.** There is no nonlinear SPICE model for the SAV-551+, so the v1 impulse test cannot be repeated. This section is therefore the only check of the stability claim apart from the port factors and the device-plane loop check (max 0.60).

Spectrum analyser settings: RBW 1 MHz, sweep 9 kHz-20 GHz (26.5 GHz if available), reference level 0 dBm, preamp off.
* Sample from the output through a 20 dB attenuator.
* For terminations other than 50 Ω on the output, sample through a −20 dB directional coupler or a 1-2 pF probe close to J2's launch.

| # | Input termination | Output termination | Spurious above the analyser floor? | Supply current change vs 2.1 | Pass |
|---|---|---|---|---|---|
| 3.1 | 50 Ω | 50 Ω (analyser via 20 dB) | | | none, < 0.2 mA |
| 3.2 | open | 50 Ω | | | |
| 3.3 | short | 50 Ω | | | |
| 3.4 | 50 Ω | open (sample with coupler/probe) | | | |
| 3.5 | 50 Ω | short (sample with probe) | | | |
| 3.6 | open | open | | | |
| 3.7 | sliding short / 1-2 m open cable on the input (rotates phase through 360°) | 50 Ω | | | |
| 3.8 | 50 Ω | same on the output | | | |
| 3.9 | Plastic tool near Q1, L3/L4, R7, R2/C6 (ESD: no fingers) | 50 Ω / 50 Ω | | | |
| 3.10 | Supply ramp 0 → 3.465 V and back, 3.1 terminations | | | | no step |

**Acceptance.** No discrete line above the floor at any frequency, and supply current within 0.2 mA of 2.1 in every case. Any line is a fail; record its frequency, which tells you where the model was wrong.

* **A line at 3-5 GHz.** This is the expected weak spot. Fixes, in order [SIM, `sim/evaluate.py` with the parts changed]:

  | Change | μ at 1-6 GHz | S21 | S11 / S22 | NF | VDS |
  |---|---|---|---|---|---|
  | as built (R7 1 Ω) | 1.029 | 16.69-16.82 dB | −20.3 / −19.8 dB | 0.655 dB | 3.10 V |
  | **R7 → 10 Ω** | 1.083 | 16.30-16.44 dB | −18.3 / −19.2 dB | 0.661 dB | 2.97 V |
  | R7 → 22 Ω | 1.123 | 15.79-15.94 dB | −16.3 / −17.3 dB | 0.670 dB | 2.79 V |

  Raising R7 also lifts μ at 6-12 GHz (1.17 → 1.21-1.25) and leaves 12-20 GHz unchanged. Beyond 22 Ω the S21 and S11 margins get thin (R7 27 Ω: S21 15.59 dB, S11 −15.6 dB).
* **A line at 11-18 GHz.** First R7 → 10 Ω, as above. The snubber resistor R2 (24 Ω) moves μ there by only ±0.01 between 12 and 47 Ω [SIM], so it is not the lever. Beyond that the model is wrong in this region, and a layout change is needed.
* **A line below 100 MHz.** This points at the bias loop or the low-frequency μ margin. Check that C7 = 100 nF is fitted and that R8 is not open.
* Re-run §2 and this section after any change.

## 4. VNA calibration

Settings:

| Setting | Value |
|---|---|
| Span A (band) | 800-1030 MHz, 401 points |
| Span B (wideband stability) | 10 MHz-20 GHz, 1601 points, log sweep if available |
| IF bandwidth | 1 kHz |
| Port power | **−35 dBm**. The CALC input P1dB is about −9.8 dBm (OP1dB proxy +6.9 dBm minus 16.7 dB gain), so this is 25 dB below it. Port 2 receives about −18 dBm. |
| Averaging | 8 for span B |

Steps (unchanged from v1):
1. Calibrate full 2-port SOLT/TOSM at the ends of the test cables. The reference planes are the J1/J2 connector interfaces, where the specs are defined.
2. Verify the calibration before the DUT:
   * load on each port: |S11| < −40 dB in band;
   * thru: |S21| = 0 ± 0.05 dB;
   * a characterised 20 dB attenuator should read within its data ± 0.1 dB.
3. Save the cal set and record the cal kit and serial number.

## 5. Small-signal S-parameters

Save Touchstone files for both spans as `measured/lna915v2_<serial>_<span>.s2p`. Compare with `sim/results.json` and `plots/` (s_parameters.png, stability.png). `sim/rfmetrics.py` (mu, mu_prime, rollet_k, delta) computes the stability factors from a measured file loaded with scikit-rf.

| # | Parameter (902-928 MHz) | Spec | SIM, nominal | SIM, Monte Carlo 1st/99th percentile | SIM, 3 V / 10 mA and 20 mA device files | Measured | Pass |
|---|---|---|---|---|---|---|---|
| 5.1 | S21 | 15-20 dB | 16.69-16.82 dB | ≥ 16.46 dB, ≤ 17.01 dB | 15.96-17.22 dB | | |
| 5.2 | S11 | < −15 dB | −20.3 dB | ≤ −18.1 dB | −16.2 / −22.9 dB | | |
| 5.3 | S22 | < −15 dB | −19.8 dB | ≤ −17.8 dB | −15.8 / −23.5 dB | | |
| 5.4 | S12 | — | −22.4 dB | — | — | | |
| 5.5 | Gain flatness | — | 0.13 dB | — | — | | |
| 5.6 | μ, μ′ from measured S, 10 MHz-20 GHz | > 1 | min 1.002 (30 MHz); 1.029 at 4.1 GHz | — | — | | |
| 5.7 | K, \|Δ\| | K > 1, \|Δ\| < 1 | K ≥ 1.088, \|Δ\| ≤ 0.974 | — | — | | |

* **Compare 5.6 with the model at about 4 GHz and at 11-18 GHz.** Those are where the stability margin is thinnest, and where a measured μ below the simulated value is an early warning even if §3 found no oscillation.
* If S11 or S22 measures between −15 and −12 dB, use the tuning positions (Matching_Networks.md §7), then re-check §3.
* μ from measured data is meaningful only where the VNA's dynamic range on S12 is at least 20 dB above its noise floor. Above about 15 GHz S12 is small; note where the trace gets noisy.
* If S21 sits about 0.7 dB low and S11/S22 are worse, compare ID (2.4) with the 10 mA corner before blaming the matching.

## 6. Compression (OP1dB)

**There is no nonlinear simulation for v2.** Mini-Circuits provides only an ADS model, so the numbers below are a CALC proxy and a datasheet value. Neither describes this circuit exactly, and this measurement is the first real number.

* **CALC proxy** (`sim/evaluate.py`): a class-A load line at Q1's drain, current-limited: P = ½·ID²·RL, with RL = 50.1 Ω, the simulated load at the drain. That is multiplied by the output efficiency η = 0.873. Result: **+6.9 dBm** at 15 mA. Scaled to the lowest-current bias corner (12.67 mA), it gives **+5.4 dBm**.
* **Datasheet:** P1dB **+17.2 dBm** at 0.9 GHz, 3 V / 15 mA, on the TB-471+ test board [DS]. That is 52 mW out of a 45 mW DC input at the quiescent point, so the drain current must rise under drive in that test [CALC]. The fixed-gate test fixture allows it to.
* **Servo.** This board's servo holds the *average* drain current with a 42 µs time constant (Bias_Calculations.md §7). It removes that rise for CW signals. So expect the CW OP1dB to be much nearer the proxy than the datasheet. Short pulses see a frozen gate voltage and should compress higher.

Setup:
* Generator (+ driver if needed) → 10 dB pad → DUT → 20 dB pad → power meter.
* Characterise both pad paths and correct for them.
* Low-pass the generator (cutoff ≈ 1.2 GHz) if its harmonics are above −30 dBc at the highest level.

| # | Measurement | Spec | Expected | Measured | Pass |
|---|---|---|---|---|---|
| 6.1 | Small-signal gain at Pin = −40 dBm, 915 MHz | — | 16.76 dB [SIM] | | |
| 6.2 | **CW OP1dB** (Pin −30 → +5 dBm, 1 dB steps, 0.25 dB near compression; 2 s settle per step) | > +5 dBm | ≈ +6.9 dBm [CALC proxy], DS fixed-bias value +17.2 dBm as an upper bound | | |
| 6.3 | Supply current at the 6.2 compression point | — | ≈ 15.2 mA if the servo holds | | |
| 6.4 | V_GS at the 6.2 point (NG) | — | below 0.34 V: the servo pulls the gate down as the device rectifies | | |
| 6.5 | Pulsed OP1dB: 2 µs pulses, 1 % duty, peak sensor (≪ 42 µs servo time constant) | info | between 6.2 and +17.2 dBm | | |
| 6.6 | CW OP1dB at 3.135 V (and at −40 °C if §9 is run) | > +5 dBm | ≈ +5.4 dBm at the lowest-current corner [CALC] | | |
| 6.7 | OP1dB at 902 and 928 MHz | > +5 dBm | within 0.1 dB of 915 MHz | | |

If 6.2 or 6.6 is below +5 dBm, the spec fails at the corners. The first step is to raise ID: R5 5.9 k → 6.8 k gives about 17.3 mA [CALC, ID ≈ I_ref·R5/R4]. That costs power, and the gate fault current scales with it (Bias_Calculations.md §3), so re-check 2.1 with the drain open before keeping the change.

## 7. Intermodulation (OIP3)

There is no design simulation. The datasheet gives **OIP3 +22.4 dBm** at 0.9 GHz, 3 V / 15 mA, TB-471+ [DS]. At a 5 MHz tone spacing the servo (3.8 kHz bandwidth) cannot follow the beat, so the measured IM3 is the device's with its average current held.

Setup:
* Two generators at 912.5 and 917.5 MHz → 3 dB pads → combiner (≥ 20 dB isolation) → 6 dB pad → DUT → 20 dB pad → spectrum analyser.
* Check the setup's IM floor with a thru in place of the DUT; it must be ≥ 15 dB below the expected DUT IM3.

| # | Measurement | Reference value | Measured | Pass |
|---|---|---|---|---|
| 7.1 | IM3 at −36 dBm per tone in | −102.5 dBm out, *if* OIP3 = +22.4 dBm (DS) | | |
| 7.2 | IM3 at −30 dBm per tone in | −84.5 dBm out, same assumption | | |
| 7.3 | IM3 slope between 7.1 and 7.2 | 3 dB/dB | | 2.7-3.3 |
| 7.4 | **OIP3** = P_fund + ΔIM/2 | DS +22.4 dBm (different circuit) | | info (no spec) |

Analyser setup: RBW ≤ 1 kHz, and attenuation set so a 10 dB change in input attenuation does not move the IM3 reading.

## 8. Noise figure

Setup (unchanged from v1):
* Y-factor method, with the noise source directly on J1.
* Calibrate the second stage first, with the same cables.
* Work inside the shielded enclosure.

| # | Measurement | Spec | SIM | Measured | Pass |
|---|---|---|---|---|---|
| 8.1 | NF at 902, 915, 928 MHz | < 2 dB | 0.66 / 0.65 / 0.65 dB | | |
| 8.2 | Gain from the NF analyser (cross-check with 5.1) | — | 16.82 / 16.76 / 16.69 dB | | ± 0.3 dB of 5.1 |
| 8.3 | NF at 3.135 V and 3.465 V | < 2 dB | ID changes ±7 %. The 10 / 20 mA device files give 0.70 / 0.64 dB. | | |

Uncertainty budget (typical, to be recalculated with the instruments used):

| Term | Contribution |
|---|---|
| ENR uncertainty | ±0.10 dB |
| Source/DUT mismatch (S11 −20 dB, source match ≈ −20 dB) | ±0.04 dB |
| Second-stage correction (DUT gain 16.7 dB, analyser NF ≈ 8 dB: a 0.4 dB correction) | ±0.06 dB |
| Analyser jitter (averaged) | ±0.03 dB |
| **RSS** | **≈ ±0.13 dB** |

The 1.35 dB margin to the 2 dB spec is far above this. To check the simulated **0.65 dB** itself, ±0.13 dB is 20 % of the reading. Use a low-ENR source with a recent calibration. The extra loss of SMA connectors (≈ 0.02-0.05 dB) is not in the simulation.

## 9. Temperature and supply (optional)

Chamber at −40, +25, +85 °C, supply at 3.135 / 3.3 / 3.465 V. Repeat 2.1, 2.3, 2.5, 5.1-5.3 and 6.2 at each point, and compare with the 27-corner table in Bias_Calculations.md §5 (typical-threshold rows below).

| T (°C) | Vcc (V) | I_total (mA) SIM | V_GS SIM | I measured | V_GS measured | S21 measured | OP1dB measured |
|---|---|---|---|---|---|---|---|
| −40 | 3.135 | 13.35 | 0.332 V | | | | |
| 25 | 3.3 | 15.24 | 0.339 V | | | | |
| 85 | 3.465 | 17.13 | 0.346 V | | | | |

The V_GS column tests the assumption in Bias_Calculations.md §4 that the servo absorbs Q1's threshold drift. The model has no threshold tempco, so the change in measured V_GS across temperature *is* that tempco.

## 10. Summary sheet

| Parameter | Spec | Expected | Measured | Pass |
|---|---|---|---|---|
| Frequency | 902-928 MHz | — | | |
| Supply | 3.3 V | 15.24 mA, 50.3 mW [SIM] | | |
| V_GS | — | 0.34 V typ., 0.22-0.46 V [DS] | | |
| Gain | 15-20 dB | 16.69-16.82 dB [SIM] | | |
| NF | < 2 dB | 0.66 dB [SIM] | | |
| S11 | < −15 dB | −20.3 dB [SIM] | | |
| S22 | < −15 dB | −19.8 dB [SIM] | | |
| OP1dB (CW) | > +5 dBm | +6.9 dBm [CALC proxy]; +17.2 dBm [DS, fixed bias, different circuit] | | |
| OIP3 | — | +22.4 dBm [DS, different circuit] | | |
| Unconditional stability | 10 MHz-20 GHz | μ ≥ 1.002 [SIM] | | |
| No oscillation, any termination (§3) | — | not simulated in the time domain | | |

Board serial: ______  Date: ______  Operator: ______  Equipment IDs / cal due: ______
