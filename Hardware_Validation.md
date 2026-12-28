# Hardware validation plan: 915 MHz BFP740F LNA

Nothing on this board has been measured yet. Every expected value below is **[SIM]**, **[CALC]** or **[DS]**, with its source. The **Measured** columns are for the bench results. A design claim becomes a measured claim only when this document's tables are filled in.

Order matters:
1. DC first.
2. Then the oscillation check.
3. Then small-signal.
4. Then large-signal and noise.

An LNA that oscillates gives plausible-looking but wrong S-parameters, compression and NF numbers. Do not skip §3.

## 0. Equipment

| Item | Minimum | Notes |
|---|---|---|
| Bench supply | 3.3 V, current limit settable to 25 mA, readback to 0.1 mA | The design draws 15.2 mA. |
| DMM | 4½ digit | |
| Spectrum analyser | 9 kHz to ≥ 20 GHz (26.5 GHz preferred) | Stability was simulated to 19.9 GHz; the margin above 10 GHz depends on an extrapolated model (Design_Report.md §2 item 7, §10). |
| VNA, 2-port | 10 MHz to ≥ 20 GHz, SOLT or TOSM 3.5 mm/SMA cal kit | A 6 GHz VNA covers the band, but not the region where the stability risk is. |
| Signal generators | 2 at 915 MHz, ≥ +10 dBm, low harmonics | Second one for two-tone |
| Power meter + sensor | CW sensor; peak sensor for the pulsed P1dB | |
| Combiner | 2-way, ≥ 20 dB port isolation | Wilkinson or hybrid |
| Noise source | ENR ≈ 5-6 dB (346A class), calibrated ENR table | Low ENR keeps the DUT's input match change between hot/cold small. |
| NF analyser | or a spectrum analyser with an NF personality and preamp | |
| Attenuators | 10 dB, 20 dB SMA, characterised | |
| Shielded enclosure / screen room | — | **902-928 MHz is a busy ISM band (LoRa, RFID, meters).** Ambient signals land in the NF and spectrum measurements. |
| Thermal chamber (optional) | −40 to +85 °C | §8 |

## 1. Before power

| # | Check | Expected | Measured | Pass |
|---|---|---|---|---|
| 1.1 | Visual: Q1 orientation. TSFP-4 pin 1 = base, by the dot. Pin 3 = collector, toward the output. | as on fab drawing | | |
| 1.2 | L3 and L4 present (1.3 nH, unmarked 0402). An open emitter inductor leaves one emitter pin floating; both missing leaves Q1 with no DC emitter path. | continuity E pin → GND via inductor < 1 Ω | | |
| 1.3 | +3V3 (J3 pin 1) to GND | > 10 kΩ after the caps charge | | |
| 1.4 | RF_IN centre pin to GND | open (C1 blocks DC) | | |
| 1.5 | RF_OUT centre pin to GND | open (C2 blocks DC) | | |
| 1.6 | C11, C12 not fitted | DNP | | |

## 2. DC bias

* Supply 3.300 V, current limit 25 mA. RF ports terminated in 50 Ω loads.
* Ramp from 0 V while watching the current. It should rise smoothly; a step or hysteresis points to oscillation (§3).

| # | Quantity | Where | Expected | Source | Measured | Pass |
|---|---|---|---|---|---|---|
| 2.1 | Total current | supply readback | 15.17 mA (13.6-16.9 mA over all corners) | SIM, Bias_Calculations.md §4 | | 13.0-17.5 mA |
| 2.2 | V(NCC) | TP2 | 3.3 − 15.06 mA × 33 Ω = **2.80 V** | CALC; SIM 2.799 V | | 2.75-2.85 V |
| 2.3 | V(R4) = +3V3 − TP2 | J3 pin 1 − TP2 | 0.497 V (Ic = V/33 Ω + Ib) | SIM | | 0.45-0.55 V |
| 2.4 | Ic(Q1) | (2.3)/33 Ω − 0.06 mA | 15.0 mA | CALC | | 13.5-16.8 mA |
| 2.5 | V(base) | base side of L1 at NBB, probe the R3/C3 pad | 0.795 V | SIM | | 0.75-0.85 V |
| 2.6 | V(collector) | collector-side pad of R7 | 2.37 V (= VCE) | SIM | | 2.25-2.50 V |
| 2.7 | Reference current | V across R6 / 43.2 kΩ | 51 µA (V(R6) ≈ 2.23 V) | SIM | | 46-57 µA |
| 2.8 | Supply sensitivity | 2.1 at 3.135 and 3.465 V | −5.9 % / +5.9 % | SIM | | ±8 % |
| 2.9 | Q1 case temperature (thermocouple or IR, 5 min) | top of Q1 | ≈ 41 °C at 25 °C ambient (RthSA ASSUMED 150 K/W) | CALC | | < 55 °C |

If 2.1 reads much higher (around 25 mA, current limited):
* check that Q2 is not reversed: SOT-363 pin 1 = E1, matching the KiCad symbol pinout `Q_Dual_PNP_PNP_E1B1C2E2B2C1`;
* check R5/R6 values.

If it reads near 0: Q2A is not conducting. Check the R6 reference branch and the NREF tie between Q2 pins 2 and 3.

## 3. Oscillation detection (before any VNA work)

The simulation claims unconditional stability from 30 MHz to 19.9 GHz:
* min μ = 1.004, min μ′ = 1.008;
* time-domain impulse test passes under 6 terminations, with decay > 100 dB in 20 ns (`sim/stability_transient.py`).

Above 10 GHz that rests on the Infineon Gummel-Poon model, not measured data, and on an ASSUMED FR-4 tanδ of 0.02. This section is where that gets tested.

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
| 3.9 | Finger or plastic tool near Q1, L3/L4, R7, R2/C6 | 50 Ω / 50 Ω | | | |
| 3.10 | Supply ramp 0 → 3.465 V and back, 3.1 terminations | | | | no step |

* **Acceptance.** No discrete line above the floor at any frequency, and supply current within 0.2 mA of 2.1 in every case. Any line is a fail; record its frequency, which tells you where the model was wrong.
  * A line at **11-17 GHz** is the region the first design was unstable in (Design_Report.md §5.2). If seen, the fixes in order are:
    1. increase R7 (27 → 33 Ω);
    2. raise R2 from 2.4 Ω toward 4.7 Ω;
    3. fit C11/C12 only if the line is below 3 GHz.
  * A line **below 100 MHz** points at the bias loop or the low-frequency μ margin (1.004 at 30 MHz). Check that C7 = 100 nF is fitted.

## 4. VNA calibration

Settings:

| Setting | Value |
|---|---|
| Span A (band) | 800-1030 MHz, 401 points |
| Span B (wideband stability) | 10 MHz-20 GHz, 1601 points, log sweep if available |
| IF bandwidth | 1 kHz (A), 1 kHz (B) |
| Port power | **−35 dBm**. That is 22 dB below IP1dB (−12.5 dBm [SIM]), so the measurement stays linear. Port 2 receives about −15 dBm. Confirm the VNA's receiver compression rating, or add 10 dB on port 2 inside the cal. |
| Averaging | 8 for span B |

Steps:
1. Calibrate full 2-port SOLT/TOSM at the ends of the test cables, with the SMA-male cal kit matching the board's female edge-mount SMA. The reference planes are the J1/J2 connector interfaces. The specs are defined there, so no de-embedding is needed.
2. Verify the calibration before the DUT:
   * load on each port: |S11| < −40 dB in band;
   * thru: |S21| = 0 ± 0.05 dB, phase flat;
   * a characterised 20 dB attenuator should read within its data ± 0.1 dB.
3. Save the cal set and record the cal kit and serial number.

## 5. Small-signal S-parameters

Save Touchstone files for both spans as `measured/lna915_<serial>_<span>.s2p`. Compare with `sim/results.json` and the plots in `plots/` (s_parameters.png, stability.png). `sim/rfmetrics.py` (mu, mu_prime, rollet_k, delta) computes the stability factors from a measured file loaded with scikit-rf.

| # | Parameter (902-928 MHz) | Spec | SIM (hybrid, measured device data) | SIM (SPICE, GP model) | Measured | Pass |
|---|---|---|---|---|---|---|
| 5.1 | S21 | 15-20 dB | 19.50-19.52 dB | 19.84-19.91 dB | | |
| 5.2 | S11 | < −15 dB | −18.1 dB | −18.5 dB | | |
| 5.3 | S22 | < −15 dB | −20.9 dB | −17.1 dB | | |
| 5.4 | S12 | — | −24.6 dB | — | | |
| 5.5 | Gain flatness | — | 0.03 dB | — | | |
| 5.6 | μ, μ′ from measured S, 10 MHz-20 GHz | > 1 | min 1.004 (30 MHz) | min 1.003 | | |
| 5.7 | K, \|Δ\| | K > 1, \|Δ\| < 1 | K ≥ 1.04, \|Δ\| ≤ 0.987 | — | | |

* The two simulated S22 values differ (−20.9 vs −17.1 dB). The Gummel-Poon model's output admittance at 915 MHz is 1-3 dB off Infineon's measured S22 for the bare device (plots/model_validation_2.5V_15mA.png). The hybrid number is the better estimate; the SPICE one is the pessimistic bound.
* If S11 or S22 measures between −15 and −12 dB, use the tuning procedure in Matching_Networks.md §7: shunt 0.2-0.5 pF at C11 or C12. Re-check §3 after any change.
* Rule for 5.6: μ from measured data is meaningful only where the VNA's dynamic range on S12 is at least 20 dB above its noise floor. Above about 15 GHz S12 is small; note where the trace gets noisy.

## 6. Compression (OP1dB)

Setup:
* Generator → 10 dB pad → DUT → 20 dB pad → power meter.
* Characterise both pad paths with the VNA or power meter at 915 MHz and correct for them.
* Check the generator's harmonics: below −30 dBc at the highest level, or add a low-pass filter (cutoff ≈ 1.2 GHz).

| # | Measurement | Spec | SIM | Measured | Pass |
|---|---|---|---|---|---|
| 6.1 | Small-signal gain at Pin = −40 dBm, 915 MHz | — | 19.7 dB (SPICE) | | |
| 6.2 | **CW OP1dB** (Pin −30 → −5 dBm, 1 dB steps, 0.25 dB near compression; 2 s settle per step) | > +5 dBm | **+6.2 dBm** (servo-settled), IP1dB −12.5 dBm | | |
| 6.3 | Supply current at the 6.2 compression point | — | 15.1 mA: the servo holds the average current | | |
| 6.4 | Pulsed OP1dB: 1 µs pulses, 1 % duty, peak power sensor. Shorter than the 2.5 µs servo time constant. | info | +9.5 dBm (bias frozen) | | |
| 6.5 | CW OP1dB at 3.135 V (and at −40 °C if §8 is run) | > +5 dBm | +5.34 dBm at 3.135 V / −40 °C / low hFE | | |
| 6.6 | OP1dB at 902 and 928 MHz | > +5 dBm | within 0.1 dB of 915 MHz (SIM, flat gain) | | |

Why 6.2 and 6.4 differ by about 3 dB: the PNP servo keeps the average collector current constant. In a BJT driven into compression, the average current rises (self-bias), and the servo removes that rise. This is a property of the minimum-power constant-current bias (Design_Report.md §2, conflict 4).

## 7. Intermodulation (OIP3)

Setup:
* Two generators at 912.5 and 917.5 MHz → 3 dB pads → combiner (≥ 20 dB isolation) → 6 dB pad → DUT → 20 dB pad → spectrum analyser.
* Check the setup's IM floor with the DUT replaced by a thru; it must be ≥ 15 dB below the expected DUT IM3.

| # | Measurement | SIM (SPICE, servo frozen) | Measured | Pass |
|---|---|---|---|---|
| 7.1 | IM3 at −36 dBm per tone in | −92.6 dBm (out) | | |
| 7.2 | IM3 at −30 dBm per tone in | −74.4 dBm (out) | | |
| 7.3 | IM3 slope between 7.1 and 7.2 | 3.02 dB/dB | | 2.7-3.3 |
| 7.4 | **OIP3** = P_fund + ΔIM/2 | **+21.7 dBm** | | info (no spec) |

Analyser setup: RBW ≤ 1 kHz, attenuation set so a 10 dB change in input attenuation does not move the IM3 reading. Otherwise the analyser is generating the IM3.

## 8. Noise figure

Setup:
* Y-factor method. Noise source directly on J1, with no adapter if possible; otherwise characterise the adapter loss and subtract it.
* Calibrate the analyser's second stage with the noise source on the analyser input first, with the same cables.
* Work inside the shielded enclosure (§0).

| # | Measurement | Spec | SIM | Measured | Pass |
|---|---|---|---|---|---|
| 8.1 | NF at 902, 915, 928 MHz | < 2 dB | 1.16 / 1.15 / 1.14 dB | | |
| 8.2 | Gain from the NF analyser (cross-check with 5.1) | — | 19.5 dB | | ± 0.3 dB of 5.1 |
| 8.3 | NF at 3.135 V and 3.465 V | < 2 dB | Ic changes ±6 %; NF change < 0.05 dB | | |

Uncertainty budget (typical, to be recalculated with the instruments used):

| Term | Contribution |
|---|---|
| ENR uncertainty | ±0.10 dB |
| Source/DUT mismatch | S11 −19 dB, source match ≈ −20 dB: ±0.05 dB |
| Second-stage correction | 19.5 dB DUT gain, analyser NF ≈ 8 dB: ±0.05 dB |
| Analyser jitter | ±0.03 dB (averaged) |
| **RSS** | **≈ ±0.13 dB** |

The 0.84 dB margin to the 2 dB spec is well above this.

The simulated NF includes the SMA launches and every passive loss. It does not include:
* the connectors' own loss (≈ 0.02-0.05 dB for a good SMA at 1 GHz);
* any oxide or solder variation on the 0402 parts.

## 9. Temperature and supply (optional)

Chamber at −40, +25, +85 °C, supply at 3.135 / 3.3 / 3.465 V. Repeat 2.1, 2.2, 5.1-5.3 and 6.2 at each point, and compare with the 27-corner table in Bias_Calculations.md §4.

| T (°C) | Vcc (V) | I (mA) SIM | I measured | S21 measured | OP1dB measured |
|---|---|---|---|---|---|
| −40 | 3.135 | 13.56 | | | |
| 25 | 3.3 | 15.17 | | | |
| 85 | 3.465 | 16.88 | | | |

## 10. Summary sheet

| Parameter | Spec | Simulated | Measured | Pass |
|---|---|---|---|---|
| Frequency | 902-928 MHz | — | | |
| Supply | 3.3 V | 15.2 mA, 50 mW | | |
| Gain | 15-20 dB | 19.5 dB | | |
| NF | < 2 dB | 1.17 dB | | |
| S11 | < −15 dB | −18.1 dB | | |
| S22 | < −15 dB | −20.9 dB | | |
| OP1dB (CW) | > +5 dBm | +6.2 dBm | | |
| OIP3 | — | +21.7 dBm | | |
| Unconditional stability | 10 MHz-20 GHz | μ ≥ 1.004 | | |
| No oscillation, any termination | — | transient PASS | | |

Board serial: ______  Date: ______  Operator: ______  Equipment IDs / cal due: ______
