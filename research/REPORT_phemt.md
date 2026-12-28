# GaAs E-pHEMT discrete transistors for the 915 MHz LNA

Researched 2026-12-28. Scope: discrete GaAs enhancement-mode pHEMTs as the alternative to SiGe HBTs.
Labels: **DATASHEET** (manufacturer document), **MODEL FILE** (read from a file I downloaded), **DERIVED** (I computed it), **SECONDARY** (distributor or search-result page, not verified against a vendor document).

## 1. Bottom line

1. **The only active, orderable E-pHEMT family I found is Mini-Circuits SAV-541+ / SAV-551+ / SAV-581+** (SOT-343, MMM1362 case). DigiKey shows all three as "Active" with stock (section 4).
2. **Every Broadcom/Avago ATF part in scope is obsolete or discontinued.** DigiKey says ATF-58143 is "no longer manufactured". Search-result summaries say the same for ATF-54143, -55143, -531P8 and -50189. Mini-Circuits' own datasheets call SAV-541+ a replacement for ATF-54143, SAV-551+ for ATF-55143 and SAV-581+ for ATF-58143.
3. **Qorvo and Skyworks:** no active discrete low-noise E-pHEMT found. Qorvo TGF2021-04-SD and CFH800 are marked discontinued. Skyworks SKY65050-372LF is being discontinued and is not recommended for new designs (SECONDARY, search-result summaries).
4. **Downloaded and read:** S-parameters plus noise parameters for SAV-541+, SAV-551+ and SAV-581+ (30 `.s2p` files), and the ADS nonlinear model kit for each.
   - Noise data covers 0.5 to 6 GHz, including 0.9 GHz, at 10 bias points per part.
   - **The noise block is commented out** with `!`, so scikit-rf will not read it. It needs a small custom parser.
   - The three Mini-Circuits S2P sets are largely the same dataset (section 3.2). Treat them as one E-pHEMT dataset, not three independent measurements.
5. **No Broadcom model files were obtained**, only datasheets. The S-parameter and noise-parameter tables are printed in the datasheets. No downloadable `.s2p` or ADS model library was reachable (broadcom.com returned 404 for the URLs I tried).
6. **For this project the best fit is a SAV-551+ at VDS = 3 V, IDS = 10 to 20 mA** (45 mW at 15 mA, DERIVED). Intrinsic NF is small, P1dB comfortably exceeds +5 dBm, and 3.3 V works. Details are in sections 3.3 and 6.
7. **Every candidate is potentially unstable at 0.9 GHz.** K is about 0.27 to 0.44 there (MODEL FILE, DERIVED K). Stabilisation is required, and it conflicts with minimum-NF matching (section 6).

## 2. Candidate comparison (all values at or near 0.9 GHz unless stated)

Test-board NF and gain "include board loss" (Mini-Circuits TB-471+, Rogers 4350, 0.020 in, no matching components). Avago NF and Ga are measured on a production test board with circuit losses de-embedded.

| Part | Status | Bias used for spec | NF @0.9 GHz | Ga/Gain @0.9 GHz | OIP3 @0.9 GHz | P1dB @0.9 GHz | Vds max / Vgd | Idss / Vth / Vgs | Package |
|---|---|---|---|---|---|---|---|---|---|
| **Mini-Circuits SAV-541+** | **Active** | 3 V, 60 mA (180 mW) | 0.4 dB typ | 23.2 dB | 32.6 dBm | 19.1 dBm | 5 V / -5 to 0.7 V | 1 uA typ / 0.26 V / 0.48 V typ @60 mA | SOT-343, MMM1362 |
| **Mini-Circuits SAV-551+** | **Active** | 3 V, 15 mA (45 mW) | 0.5 dB typ | 20.9 dB | 22.4 dBm | 17.2 dBm | 5 V / -5 to 0.7 V | 1 uA typ / 0.26 V / 0.34 V typ @15 mA | SOT-343, MMM1362 |
| **Mini-Circuits SAV-581+** | **Active** | 3 V, 30 mA (90 mW) | 0.4 dB typ | 22.3 dB | 28.6 dBm | 18.5 dBm | 5 V / -5 to 0.7 V | 1 uA typ / 0.26 V / 0.39 V typ @30 mA | SOT-343, MMM1362 |
| Avago ATF-54143 | Obsolete (SECONDARY) | 3 V, 60 mA | 0.3 dB typ | 23.4 dB | 35.5 dBm | 18.4 dBm | 5 V / -5 to 1 V | 1 uA / 0.38 V / 0.59 V | SOT-343 |
| Avago ATF-55143 | Discontinued (SECONDARY) | 2.7 V, 10 mA | 0.3 dB typ | 21.6 dB | 22.3 dBm | 14.2 dBm | 5 V / -5 to 1 V | 0.1 uA / 0.37 V / 0.47 V | SOT-343 |
| Avago ATF-58143 | **Obsolete (DigiKey page fetched)** | 3 V, 30 mA | 0.3 dB typ | 23.1 dB | 28.6 dBm | 18 dBm | 5 V / -5 to 1 V | 1 uA / 0.38 V / 0.51 V | SOT-343 |
| Avago ATF-531P8 | Discontinued (SECONDARY) | 4 V, 135 mA (540 mW) | 0.6 dB | 25 dB | 37 dBm | 23 dBm | 7 V / -7 to 1 V | 3.7 uA / 0.3 V / 0.68 V | 2x2 mm LPCC-8 |
| Avago ATF-50189 | No longer manufactured (SECONDARY) | 4.5 V, 280 mA (1.26 W) | 1.0 dB | 21.5 dB | 44 dBm | 28.5 dBm | 7 V / not captured | 4.1 uA / 0.38 V / 0.53 V | SOT-89 |
| Qorvo TGF2021-04-SD, CFH800 | Discontinued (SECONDARY) | not examined | - | - | - | - | - | - | SOT-89, SOT-143 |
| Skyworks SKY65050-372LF | Being discontinued, NRND (SECONDARY) | not examined | - | - | - | - | - | - | SOT-343 |

Sources for the table, all DATASHEET:
- SAV-541+, -551+, -581+: Mini-Circuits datasheets REV. F, ECO-010314, "Electrical Specifications" and "Maximum Ratings", page 2.
- ATF-54143: Avago AV02-0488EN, 8 Jun 2012, p. 2-3 (electrokit-hosted copy).
- ATF-55143: AV02-0923EN, 8 Jun 2012.
- ATF-58143: AV02-0672EN, 8 Jun 2012.
- ATF-531P8: AV02-0845EN, 26 Aug 2008.
- ATF-50189: AV02-0049EN, 11 Nov 2013.

Notes on the table:
- Mini-Circuits states that Idss is typically 1 uA and 5 uA max. Their OIP3 and P1dB are measured at 0.9 GHz; P1dB was measured with drain current allowed to rise.
- **No separate gate-drain breakdown voltage (BVgd) is specified** by Mini-Circuits or Avago, only the absolute-maximum Vds, Vgs and Vgd above. The EEHEMT model in the Mini-Circuits ADS kit has `Vbr=15`. That is a model parameter, not a specification.
- Power-handling limits: SAV-541+/551+ Pdiss 360 mW, SAV-581+ 500 mW, theta-jc 160 C/W, Pin max 17 dBm, Tch 150 C (Mini-Circuits datasheets p. 2). ATF-54143 Pdiss 725 mW, Pin max +20 dBm if Igs is limited to 2 mA.
- fT and fmax are not stated in any of these datasheets. I did not find them, so I report "not found".

## 3. Model files and data

### 3.1 What I downloaded

Saved under `models/raw/`. URLs and dates are in each directory's `SOURCE.txt`.

| Directory | Contents | Notes |
|---|---|---|
| `minicircuits/SAV-541+/` | datasheet PDF and text, `_S2P.zip` (unzipped to `S2P/`), `_VIEW.pdf`, `_GRAPHS.pdf` | Vendor files from minicircuits.com. 10 `.s2p` files plus ADS model kit. |
| `minicircuits/SAV-551+/` | same | 10 `.s2p` files plus ADS kit |
| `minicircuits/SAV-581+/` | same | 13 `.s2p` files plus ADS kit |
| `broadcom/ATF-54143/` | datasheet (electrokit-hosted copy), Broadcom WiMAX LNA white paper AV02-2418EN | Datasheet is a distributor copy of AV02-0488EN, not provably byte-identical to Broadcom's file. White paper is from docs.broadcom.com. |
| `broadcom/ATF-55143/` | AV02-0923EN (RS-hosted), older Agilent 2004 datasheet (Farnell-hosted) | datasheets only |
| `broadcom/ATF-58143/` | AV02-0672EN (RS-hosted) | datasheet only |
| `broadcom/ATF-531P8/` | AV02-0845EN (Farnell-hosted) | datasheet only |
| `broadcom/ATF-50189/` | AV02-0049EN (RS-hosted) | datasheet only |

Not obtainable:
- Broadcom's own product pages returned 404 for the URL patterns I tried.
- Mouser's Broadcom EOL/PCN PDFs returned an "Access Denied" page. I could not read the notices that list ATF part numbers and last-time-buy dates.
- DigiKey and Mouser product pages blocked most automated requests, so stock comes from the few pages I could fetch.

### 3.2 Mini-Circuits S2P sets (MODEL FILE)

Touchstone options line is `# GHZ S MA R 50`. Each file has 413 S-parameter rows, 0.1 to 18 GHz. Header: "Data provided by Modelithics, Inc., Tampa, Florida USA, June 2008". The ADS kit is dated Jul 2009.

**Noise block.** Each file ends with `!BEGIN NDATA`, then 12 rows of `freq(GHz) NFmin(dB) |Gamma_opt| angle(deg) rn` covering 0.5 to 6 GHz. `rn` is Rn/50 (normalised). Every line is prefixed `!`, so it is a comment to a standard Touchstone reader. A custom parser is needed (I used a 20-line script kept outside `models/raw`).

Bias points present (VDS / IDS), each with a noise block:

| Part | Files |
|---|---|
| SAV-541+ | 2 V: 30, 40, 60, 80 mA. 3 V: 30, 40, 60, 80 mA. 4 V: 40, 60 mA |
| SAV-551+ | 2 V: 10, 15, 20, 30 mA. 3 V: 10, 15, 20, 30 mA. 4 V: 15, 30 mA |
| SAV-581+ | 2 V: 15, 20, 30, 40, 60 mA. 3 V: 15, 20, 30, 40, 60 mA. 4 V: 15, 30, 40 mA |

**The three data sets overlap.** I compared the non-comment lines with md5 sums. Files with the same VDS/IDS are byte-identical in their data across parts. Examples:
- `SAV_541_S2_3V_60mA` equals `SAV_581_S2_3V_60mA`.
- `SAV_541_S2_3V_30mA` equals `SAV_551_S2_3V_30mA` equals `SAV_581_S2_3V_30mA`.
- `SAV_551_S2_3V_15mA` equals `SAV_581_S2_3V_15mA`.

The `_VIEW.pdf` performance tables for all three parts are also identical. So the "551" and "581" files are the same die data at different bias points, not independent measurements of different geometries. The datasheet tables for each part match the files at the matching bias (checked for 551+ at 3 V/15 mA and 581+ at 3 V/30 mA). I do not know why Mini-Circuits did this. It is possible that the parts share a die, or that one dataset was reused. Either way, the S-parameter data at 3 V and 10, 15, 20, 30, 40, 60, 80 mA is all one transistor family, and I would pick a bias point rather than a part number when simulating.

**One datasheet error.** In the SAV-541+ datasheet (REV. F), the "Typical Noise Parameters, VDS=3V, IDS=60 mA" table on p. 9 is identical to the 40 mA table on p. 8 (Fmin 0.131 dB at 0.9 GHz). The 3 V/60 mA file gives 0.141 dB. The files and the 40 mA table are consistent, so the 60 mA datasheet table looks like a copy of the 40 mA one. Use the file.

**Measurement basis.** The datasheet says noise parameters were measured 0.5 to 6 GHz (Maury tuner system, about 16 source impedances, some smoothing). S-parameters were measured by Modelithics with on-wafer probes and TRL, with the reference plane at the package leads. So the 0.9 GHz noise data is measured, not extrapolated. This contrasts with Avago, whose datasheets say Fmin below 2 GHz is extrapolated (section 3.4).

### 3.3 Values at 0.9 GHz read from the model files

Interpolation: nearest S-parameter row is 0.9055 GHz. Noise values are the exact 0.9 GHz row. K and mu are DERIVED from the S-parameters. Fmin and NF at 50 ohm source are in dB. NF(50 ohm) is DERIVED from the standard noise equation using Fmin, Gamma_opt and rn from the file, with Gamma_s = 0. It is the transistor-only NF, with no matching-network loss.

| File | S21 (dB) | S11 | S22 | K | mu-prime | MSG (dB) | Fmin (dB) | Gamma_opt | Rn (ohm) | NF at 50 ohm source (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 V / 10 mA | 20.0 | 0.836 at -92 deg | 0.533 at -55 deg | 0.23 | 0.22 | 21.7 | 0.154 | 0.407 at 44 deg | 3.9 | 0.27 |
| 3 V / 15 mA | 21.2 | 0.807 at -99 deg | 0.456 at -63 deg | 0.27 | 0.26 | 22.8 | 0.135 | 0.398 at 44 deg | 3.1 | 0.23 |
| 3 V / 20 mA | 21.8 | 0.789 at -104 deg | 0.407 at -69 deg | 0.31 | 0.28 | 23.5 | 0.134 | 0.398 at 51 deg | 2.7 | 0.22 |
| 3 V / 30 mA | 22.6 | 0.767 at -110 deg | 0.350 at -78 deg | 0.36 | 0.31 | 24.3 | 0.138 | 0.347 at 58 deg | 2.3 | 0.20 |
| 3 V / 60 mA | 23.5 | 0.736 at -117 deg | 0.286 at -90 deg | 0.44 | 0.36 | 25.3 | 0.141 | 0.319 at 49 deg | 2.2 | 0.19 |

The mu column is mu-prime (source-side stability factor, 1 - |S11|^2 over |S22 - Delta S11*| + |S12 S21|). It is below 1 at every row shown, as is K. DERIVED from the file S-parameters.

Stability over frequency (DERIVED, from the S-parameters of 3 V/60 mA, 3 V/15 mA and 3 V/10 mA): K stays below 1 from 0.1 GHz up to about 3.8 GHz (60 mA), 4.5 GHz (15 mA) and 4.8 GHz (10 mA). The device is only unconditionally stable above those frequencies, where gain is already low. The task requires unconditional stability across the full model range (0.1 to 18 GHz), so the stabilisation network must cover the whole band up to roughly 5 GHz.

What these numbers say for the design:
- **The transistor alone adds very little noise.** With a plain 50 ohm source the device-only NF is about 0.2 to 0.27 dB, against a 2 dB budget. Matching the input to Gamma_opt (about 0.4 at 44 deg) would save at most about 0.1 dB, which is smaller than the loss of a realistic input inductor.
- **The noise budget will be eaten by input-network loss and bias/stabilisation resistors, not by the device.** Avago's datasheet makes the same point at 900 MHz (section 3.4).
- **Max-gain match is not available as is.** K < 1 means no simultaneous conjugate match exists. MAG is undefined at 0.9 GHz for all bias points, and only MSG (22 to 25 dB) is defined.

### 3.4 Avago/Broadcom datasheet tables (DATASHEET)

- **ATF-54143, 3 V / 60 mA, 0.9 GHz** (AV02-0488EN p. 7-8): S21 22.93 dB, S11 0.71 at -117.9 deg, S22 0.29, Fmin 0.20 dB, Gamma_opt 0.32 at 62.8 deg, Rn/50 0.04, Ga 24.18 dB. Tables also exist for 3 V/40 mA, 3 V/80 mA and 4 V/60 mA.
- **ATF-55143, 2.7 V / 10 mA, 0.9 GHz** (AV02-0923EN): S21 19.68 dB, S11 0.896 at -53.8 deg, Fmin 0.26 dB, Gamma_opt 0.59 at 22.7 deg, Rn/50 0.12, Ga 23.24 dB. Tables also exist for 2 V at 10, 15, 20 mA.
- **ATF-58143, 3 V / 30 mA, 0.9 GHz** (AV02-0672EN): S21 21.87 dB, S11 0.75 at -126.4 deg, Fmin 0.18 dB, Gamma_opt 0.37 at 46.9 deg, Rn/50 0.04, Ga 22.26 dB. A 4 V/30 mA table also exists.
- **ATF-531P8, 4 V / 135 mA, 0.9 GHz** (AV02-0845EN): S21 21.85 dB, Fmin 0.26 dB, Gamma_opt 0.25 at 169 deg, Rn/50 0.018, Ga 24.42 dB.
- **Avago caveat, quoted from the ATF-54143 datasheet:** "Fmin values at 2 GHz and higher are based on measurements while the Fmins below 2 GHz have been extrapolated." The same note appears in the ATF-55143 datasheet. So at 0.9 GHz the Avago noise parameters are extrapolated, while the Mini-Circuits ones are measured.
- **Avago on 900 MHz loss, ATF-54143 datasheet p. 13:** at 900 MHz, even air-wound coils with Q > 100 can contribute up to 0.25 dB loss, and multilayer chip inductors with Q of 30 to 50 add 0.5 dB or more to the device's typical 0.15 dB Fmin, giving an amplifier NF of nearly 0.65 dB. This is the number to design around. It refers to Avago Application Note 1085 for measured and calculated circuit losses. I did not find AN 1085 online.
- **The ATF-54143 datasheet says** "typical LNA circuit normally used for 900 and 1900 MHz applications" for its Figure 23/24 bias circuits (a passive-bias circuit and a PNP active-bias circuit), but it gives no measured 900 MHz amplifier results.

### 3.5 Nonlinear models

| Part | Model | Format and tool | Obtained? | Notes |
|---|---|---|---|---|
| SAV-541+, -551+, -581+ | EEHEMT1 (Agilent EEHEMT) with package parasitics | ADS netlist (`circuit/models/Minicircuits_SAV541.net`) and `.dsn` symbols in an ADS design kit | **Yes**, in each `_S2P.zip` | Has noise flags on parasitics. Parameters include `Vto=0.18`, `Vbr=15`, `Idsoc`, `Gmmax` scaled by `Ugw`/`Nof` (gate width and finger count). The kit's own note states "Non Linear model works with ADS 2009 and is not compatible with ADS 2011." Not SPICE. ngspice has no EEHEMT; using it would mean rewriting the model, and I have not tried or validated that. |
| ATF-54143 | Curtice quadratic MESFET model plus package network ("ATF-54143 curtice ADS Model") | Parameters printed in the datasheet p. 12 (`Vto`, `Beta`, `Alpha=13`, `Lambda`, `Vgexp=1.91`, `Ucrit=-0.72`, `Cgs`, `Rd`, `Rg`, `Rs`, ...) | Datasheet listing only | The datasheet says the non-linear model includes die and package, but not the board-level source-via inductance. S and noise parameters do include 0.020 in vias. |
| ATF-55143, -58143, -531P8, -50189 | Models are referenced in the datasheets | Not found as files | No | I did not look for the ATF-55143 model parameter listing beyond noting it exists in its datasheet. |

Practical consequence: **there is no ready-to-run SPICE-format nonlinear transistor model** for any candidate. A harmonic-balance or SPICE compression/IMD simulation would need either ADS (Mini-Circuits EEHEMT kit, 2009 libraries) or a hand-built port of a Curtice/EEHEMT model to the chosen simulator. The brief forbids estimating nonlinear performance from small-signal S-parameters, so this is a limitation to record for the design report.

## 4. Lifecycle, stock and price

| Part | Status (source) | Stock / price seen |
|---|---|---|
| SAV-541+ | Active (DigiKey page, digikey.de, fetched 2026-12-28) | 98 in stock, 16 week standard lead time. 1 pc EUR 2.34, 200 pcs EUR 2.28, 3000 reel EUR 1.86 each (excl. VAT). LCSC C3279678 listed (SECONDARY; stock about 10 to 46, price about $2 to $3 in search snapshots). |
| SAV-551+ | Active (DigiKey page, digikey.de, fetched 2026-12-28) | 8,860 in stock, 16 weeks. 1 pc EUR 1.74, 100 pcs EUR 1.59, 1000 reel EUR 1.19 each (excl. VAT). LCSC C3289605 also listed (SECONDARY). |
| SAV-581+ | Active (DigiKey page, digikey.co.uk, fetched 2026-12-28) | 90 in stock, 16 weeks. 1 pc GBP 1.71, 100 pcs GBP 1.62, 1000 reel GBP 1.33 each (excl. VAT). LCSC C6856341: 46 in stock, $2.56 at 1 to 9 pcs (jlcsearch API, 2026-12-28). |
| ATF-58143 | **Obsolete, "no longer manufactured"** (DigiKey page for ATF-58143-TR2G, fetched 2026-12-28) | no stock shown |
| ATF-54143 | Obsolete (SECONDARY: search-result summaries of DigiKey and Mouser listings, element14 "no longer manufactured", Abacus "Discontinued"). Summary also cited "EOL 01/Dec/2017" and a Broadcom notice dated 1 Dec 2017 (OBS120117WSD3). I could not open either, and that notice may not list this part. | Gray-market stock listings only (for example a "48,200" figure at Win Source via Findchips, unverified) |
| ATF-55143 | Discontinued (SECONDARY: Abacus Select, element14) | not checked |
| ATF-531P8 | Discontinued (SECONDARY: Abacus Select, RS) | not checked |
| ATF-50189 | No longer manufactured (SECONDARY: element14) | not checked |

I found no Broadcom last-time-buy notice or date for any ATF part in scope. Distributor prices vary strongly by region and snapshot (for example one search snapshot showed single-piece SAV-541+ at $18 on DigiKey US); use the prices above only as order-of-magnitude, and check the live pages.

Mini-Circuits cross-reference statements (DATASHEET): "May be used as replacement for Avago ATF-54143 / ATF-55143 / ATF-58143" (page 1 of SAV-541+/-551+/-581+). The datasheets add that suitability is the customer's responsibility.

## 5. Application notes and measured 900 MHz results

- **No dedicated 900 MHz LNA application note with measured results was found** for ATF-54143 or the SAV parts. Mini-Circuits references "Application Note AN-60-040" for reference-plane location only, and I did not retrieve it.
- **Mini-Circuits SAV datasheets** show a recommended bias circuit (PNP active bias with two MMBT3906, p. 12): at 3 V/60 mA, R1 = R2 = 4320 ohm, R3 = 3570 ohm, R4 = 33.2 ohm, C1 = C2 = 0.01 uF, L1 = L2 = 840 nH from a +5 V supply. It is a bias-network example with no matching or measured amplifier data.
- **Broadcom white paper AV02-2418EN** (downloaded) describes an ATF-54143 LNA at 3.3 to 3.8 GHz (3.5 GHz, 3 V, 60 mA): measured NF 0.82 dB, 12.8 dB gain, OP1dB +19 dBm, OIP3 +36.7 dBm, input return loss -20 dB, output return loss -12 dB. This is on FR4 at 3.5 GHz, so it is not a 915 MHz result, but it is a real measured design with the same device.
- **Avago AN 5303 (MGA-631P8, 900 MHz)** was reported by a search tool with gain 17.9 dB, NF 0.7 dB, P1dB 18 dBm (SECONDARY, I could not open the file). MGA-631P8 is an integrated-bias GaAs amplifier IC, which the brief excludes.
- **Measured data at 0.9 GHz from the vendor test boards (DATASHEET):**
  - SAV-551+ at 3 V/15 mA: NF 0.48 dB, gain 21.2 dB, OIP3 22.8 dBm, P1dB 17.05 dBm (`SAV-551+_VIEW.pdf`, REV. X1, 5/26/2009, page 3).
  - Same sheet at 3 V/30 mA: NF 0.39 dB, gain 22.6 dB, OIP3 28.7 dBm, P1dB 18.5 dBm.
  - Same sheet at 3 V/60 mA: NF 0.34 dB, gain 23.5 dB, OIP3 32.6 dBm, P1dB 18.85 dBm.
  - At 10 mA the sheet gives NF 0.48 dB, gain 20.0 dB, OIP3 20.3 dBm, P1dB 17.6 dBm.
  - These are device test-board results with no external matching network, so they are not a matched amplifier result.
  - As noted in section 3.2, the SAV-541+ and SAV-581+ `_VIEW` sheets contain the same table.

## 6. Assessment against the project targets

All of this is DERIVED unless a source is named.

| Target | Status for a SAV-551+ at 3 V / 15 mA |
|---|---|
| Gain 15 to 20 dB | MSG about 22.8 dB at 0.9 GHz (MODEL FILE). Stabilisation (series/shunt R, or source degeneration) reduces it. Meeting 15 to 20 dB looks feasible. |
| NF < 2 dB | Device-only NF about 0.23 dB with a 50 ohm source. Vendor test-board NF is 0.48 dB. A realistic matched circuit with Q of 30 to 50 inductors should stay well under 1 dB (Avago's own estimate is about 0.65 dB). |
| S11 and S22 < -15 dB | S11 is 0.81 at -99 deg and S22 0.46 at -63 deg unmatched. Achievable with L/C matching plus stabilisation, but the bandwidth is only 26 MHz so it is a narrow-band match. |
| OP1dB > +5 dBm | Vendor data: P1dB 17.05 dBm at 3 V/15 mA (device test board). Margin is more than 10 dB. |
| Unconditionally stable across the model range | **Not met by the bare device.** K < 1 below about 4.5 GHz (15 mA) and mu-prime is near zero (0.003) at its minimum. The stabilisation network must work to about 5 GHz or more, not only near 915 MHz. |
| Minimise power | 3 V x 15 mA = 45 mW (DERIVED). At 10 mA, 30 mW, with NF 0.48 dB (vendor board) and P1dB 17.6 dBm. |
| 3.3 V or 5 V supply | Works from either. The datasheet bias example uses 5 V with a PNP active bias. At 3.3 V there is only 0.3 V of headroom for any source degeneration resistor and bias regulation, so a 5 V supply with a regulating drop is easier. |

**Conflicts to flag.**
- Low NF and unconditional stability pull against each other. A GaAs pHEMT has very high gain at 0.9 GHz (MSG 22 to 25 dB, K about 0.3) and stabilisation costs gain and some noise. The device is so quiet that this costs little in practice.
- GaAs E-pHEMTs have no emitter. "Inductive emitter degeneration" becomes inductive **source** degeneration here. The package has two source pins (SOT-343 pins 2 and 4), and the S-parameter reference plane sits at the package leads, so board source-via inductance is not included in the files and must be added in the simulation.
- The Mini-Circuits S-parameters have their reference plane at the package leads (datasheet p. 7). The Avago S-parameters are measured on a carrier and include the effect of four 0.020 in plated through vias to ground (datasheet note 2). These bases differ, so do not mix them in one simulation.

**Recommendation.**
1. Take SAV-551+ (or the equivalent 3 V/15 mA dataset) as the E-pHEMT reference design. It is active, cheap (about EUR 1.7 each), stocked in volume, and the model data is downloaded.
2. Treat the SAV model sets as one E-pHEMT dataset. Choose a bias (10, 15 or 20 mA at 3 V) rather than a part number.
3. For compression and IMD, the available model is the ADS EEHEMT kit only. If the project cannot run ADS, state that nonlinear results are not validated, and rely on the vendor's measured OP1dB/OIP3 tables for the comparison.
4. Keep the Avago parts out of the design: all are obsolete, no model files could be downloaded, and their noise data below 2 GHz is extrapolated.

## 7. Verification log

- Every Mini-Circuits and Broadcom file listed in section 3.1 was opened and read (pdftotext, or direct reads of the `.s2p` files).
- The 30 `.s2p` files were parsed with a script kept outside `models/raw` (run with `python3 -I`). All have 413 S rows, 12 noise rows, and a first noise frequency of 0.5 GHz and last of 6.0 GHz.
- K, mu-prime, MSG and NF(50 ohm) values in section 3.3 were computed by me from the file contents. The formulas are the standard ones (Rollet K, mu-prime from Edwards-Sinsky, NF = Fmin + 4 Rn |Gs - Gopt|^2 / ((1 - |Gs|^2)|1 + Gopt|^2) with Rn = rn x 50).
- Datasheet-versus-file checks: SAV-551+ noise table at 3 V/15 mA matches the file (0.135 dB, 0.40 at 43.5 deg). SAV-581+ at 3 V/30 mA matches (0.138 dB, 0.35 at 58.35 deg in the datasheet; the file reads 0.347 at 58.35 deg). SAV-541+ at 3 V/60 mA does not match its datasheet table (0.141 file vs 0.131 datasheet) because the datasheet table is a repeat of the 40 mA one.
- Not verified: all SECONDARY lifecycle claims for ATF-54143, -55143, -531P8, -50189, Qorvo and Skyworks parts, and any price not taken from a page I fetched.
