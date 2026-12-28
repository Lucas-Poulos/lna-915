# Transistor comparison: 915 MHz discrete LNA

Date: 2026-12-28. Every number carries its source:

* **[DS]** manufacturer datasheet (document and table named in the research reports)
* **[MF]** manufacturer model file (Touchstone S-parameters with noise block, or SPICE model)
* **[DER]** derived by me from [MF] data with standard formulas (K, MSG, Gmax)
* **[SIM]** my simulation
* **[WEB]** distributor or search page, not verified against the manufacturer

Nothing here is measured by us. The full source trail, with URLs and file names, is in
`research/REPORT_infineon.md`, `REPORT_nxp_other.md`, `REPORT_phemt.md` and `REPORT_bom_verify.md`.
The raw downloads are in `models/raw/<vendor>/<part>/`, each with a `SOURCE.txt`.

## 1. What the requirements ask of the device

| Requirement | What it needs from the transistor |
|---|---|
| NF < 2 dB at 902-928 MHz | NFmin ≲ 0.7 dB, so that matching and part losses fit inside the budget |
| Gain 15-20 dB, single stage | MSG of 23 dB or more, so feedback and stabilising loss can be spent |
| OP1dB > +5 dBm | about 8 dBm or more for the bare device at a moderate current |
| 3.3 V or 5 V supply | VCEO > the VCE used, ideally VCEO ≥ 4 V |
| Unconditional stability over the model range | data that runs well past the band (≥ 10 GHz), and a validated model |
| Nonlinear model validated (compression, IMD) | a manufacturer SPICE or nonlinear model we can run (ngspice) |
| "Do not fabricate models" | manufacturer Touchstone with a noise block at or near 0.9 GHz |
| Minimum power | high gain and low NF at 10-15 mA |

## 2. Candidates

At least three were required. Eight were evaluated, from four vendors and three technologies.

| Part | Tech | VCEO max | NFmin @ 0.9 GHz | MSG @ 0.9 GHz | K @ 0.9 GHz | OP1dB (50 Ω, bare) | Data / model | Lifecycle (2026-12-28) |
|---|---|---|---|---|---|---|---|---|
| **Infineon BFP740F** | SiGe:C HBT, TSFP-4-1 | 4.0 V [DS] | 0.44 dB (3 V, 6 mA) [MF]; 0.53 dB (2.5 V, 12 mA) [MF]; 0.45 dB [DS] | 25.6-28.8 dB (6-15 mA) [DER] | 0.10-0.19 [DER] | +8 dBm at 15 mA, 3 V [DS] | s2p + noise 0.03-10 GHz, 80 files, 1-20 mA [MF]; Gummel-Poon v1.1, "valid to 10 GHz" [MF] | Discontinued (EOL notice 2026-06-03) [Infineon]; DigiKey last-time buy 2027-05-15, about 11k in stock [WEB] |
| Infineon BFP640F | SiGe:C HBT, TSFP-4-1 | 4.1 V [DS] | 0.55 dB (6 mA) [MF] | 24.9-28.6 dB [DER] | 0.33-0.79 [DER] | +12.5 dBm at 25 mA [DS] | s2p + noise [MF]; GP model **valid only to 6 GHz** [MF] | Discontinued 2026-06-03 |
| Infineon BFP760 | SiGe:C HBT, SOT-343 | 4.0 V [DS] | 0.48 dB (10 mA) [MF] | 25.6-28.8 dB [DER] | 0.24-0.45 [DER] | +14 dBm at 30 mA [DS] | s2p + noise from 0.9 GHz [MF]; GP to 10 GHz | Discontinued 2026-06-03 |
| Infineon BFP840FESD | SiGe:C, 85 GHz fT | **2.25 V** [DS] | 0.59 dB (1.8 V, 5 mA) [MF] | 28-31 dB [DER] | 0.08-0.15 [DER] | **+4 dBm** at 10 mA [DS] | s2p + noise to 12 GHz; GP to 12 GHz | Discontinued 2026-06-03 |
| NXP BFU730F | SiGe, SOT-343F | **2.8 V** [DS] | ≈0.5 dB (2 V) [MF] | > 20 dB [DER] | < 1 [DER] | +12.5 dBm at 1.5 GHz [DS] | s2p + noise (de-embedded, "smoothed") [MF]; no 0.9 GHz datasheet row | End of Life [NXP] |
| NXP BFU550 | **Si** BJT, SOT-143B | 12 V [DS] | 0.7 dB (1 mA, 8 V) [DS] | Gp(max) 21 dB at 15 mA, 8 V [DS] | < 1 | +13.5 dBm at 25 mA, 8 V [DS] | s2p + noise; 866 MHz app note (measured by NXP) | End of Life [NXP] |
| Mini-Circuits SAV-551+ | GaAs E-pHEMT, SOT-343 | VDS 5 V | 0.23 dB device / 0.48 dB on the vendor board (3 V, 15 mA) [DS] | ≈22.8 dB [DER] | < 1 | +17 dBm at 15 mA (vendor test board) [DS] | s2p + noise 0.5-6 GHz [MF]; nonlinear model **ADS EEHEMT kit only** | **Active**, stocked [WEB] |
| Infineon BFP460 (reference) | Si BJT | 4.5 V [DS] | 0.8-1.26 dB [MF] | 19-23 dB [DER] | 0.46-0.85 [DER] | +11.5 dBm at 1.8 GHz [DS] | s2p + noise; GP to 6 GHz | Discontinued 2026-06-03 |

Notes:
* **Every SiGe/SiGe:C discrete found is end-of-life.** All 42 Infineon low-noise and all 19 high-linearity RF transistor OPNs are discontinued; this comes from Infineon's own product-table API. NXP's BFU7xx/6xx/5xx families are also EOL. Renesas/CEL NESG parts are listed obsolete by aggregators. This is the first conflict in the requirements: "prefer SiGe" and "available parts" can no longer both be met. Section 5 has the consequence.
* The only **active** discrete LNA device family found is the Mini-Circuits SAV-541+/551+/581+ E-pHEMT. Its nonlinear model exists only as a Keysight ADS kit. We cannot run ADS, so its compression and IMD could not be simulated with a validated model. The requirement forbids estimating those from S-parameters.
* All candidates have K < 1 at 0.9 GHz. Stabilisation is a circuit task whichever part is chosen.

## 3. Scoring

Each criterion is weighted by how hard it is to fix in the circuit. Scores run 0-3.

| Criterion (weight) | BFP740F | BFP640F | BFP760 | BFP840FESD | BFU730F | BFU550 | SAV-551+ |
|---|---|---|---|---|---|---|---|
| NF margin (2) | 3 | 3 | 3 | 3 | 3 | 2 | 3 |
| Gain to spend on stability (1) | 3 | 3 | 3 | 3 | 3 | 2 | 3 |
| OP1dB at ≤ 15 mA (2) | 2 | 2 (needs 25 mA) | 1 (needs 30 mA) | 0 | 2 | 1 | 3 |
| VCEO vs 3.3 V rail (2) | 2 | 2 | 2 | 0 | 0 | 3 | 3 |
| Model range for stability (3) | 3 (10 GHz) | 1 (6 GHz) | 3 | 3 | 2 | 2 | 2 (6 GHz noise / S) |
| Validated nonlinear model we can run (3) | 3 (GP, SPICE) | 2 | 3 | 3 | 1 (none downloaded) | 1 | 0 (ADS only) |
| Availability (2) | 1 (LTB stock) | 1 | 1 | 1 | 0 | 0 | 3 |
| **Weighted total (max 45)** | **39** | 31 | 35 | 29 | 25 | 25 | 34 |

## 4. Decision

**BFP740F at VCE ≈ 2.4 V, Ic = 15 mA.** This was the recommendation, and the user selected it on 2026-12-28.

Why:
1. It is the only candidate that meets every **modelling** requirement with manufacturer data that we can run:
   * measured S-parameters with noise parameters at exactly 0.9 GHz;
   * a manufacturer Gummel-Poon model valid to 10 GHz.
   I validated the model against the measured data from 0.03 to 10 GHz: |S21| within 0.4 dB at 915 MHz at four bias points, and within 0.3 dB / 0.05 |S11|,|S22| from 1 to 10 GHz [SIM, `sim/spice_validate.py`, `plots/model_validation_*.png`].
2. Best NF/gain per milliamp of the parts that run on a 3.3 V rail with a 4 V VCEO.
3. Datasheet OP1dB of +8 dBm at 15 mA leaves room for the +5 dBm target after stabilisation losses. The final circuit gives +6.2 dBm servo-settled CW at nominal bias and +5.34 dBm at the worst bias corner [SIM, nonlinear].

Accepted risks:
* **End of life.** Buy prototype and spare stock now. A respin should move to the SAV-551+ E-pHEMT (section 5).
* **VCEO 4.0 V.** The 5 V rail option is rejected. With 5 V, any fault that turns Q1 off puts the full supply across C-E, above the 4 V VCEO. At 3.3 V that cannot happen.

## 5. Alternatives if BFP740F stock runs out

1. **Mini-Circuits SAV-551+ (E-pHEMT, active).**
   * Small-signal: `models/raw/minicircuits/` has the s2p and noise data, so the matching and stability flow here carries over directly.
   * Missing piece: a nonlinear model runnable outside ADS. Either get ADS access, or measure OP1dB/OIP3 on a first board before committing.
   * Bias changes: an E-pHEMT needs a positive VGS of about 0.4-0.5 V and a drain-current servo instead of a base-current feed. The same PNP active-bias topology works (the SAV datasheet shows one).
2. **BFP760** (SOT-343, same family). Better OP1dB, but needs about 30 mA for it, so higher power. It is also EOL.
3. **BFU550** (Si, 12 V VCEO). It removes the breakdown concern and has NXP measured 866 MHz notes, but costs 0.3-0.5 dB of NF and gives less gain. It is also EOL.
