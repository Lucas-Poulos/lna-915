# Infineon SiGe / SiGe:C RF HBTs as 915 MHz LNA candidates

Researched 2026-12-28. Labels: **DATASHEET** (Infineon document, rev/date and table given), **MODEL FILE** (read from a file I downloaded), **DERIVED** (computed by me, method stated), **WEB** (distributor/search snippet, unverified by me).
Raw files: `models/raw/infineon/<part>/` (each has `SOURCE.txt` with exact URLs).

## 0. Headline findings

1. **Every Infineon RF bipolar transistor on the candidate list is marked "discontinued" on infineon.com as of 2026-12-28.** The Infineon product-table API (`https://www.infineon.com/dataApi/en/product-table/lownoise-rf-transistors.product-table.en.json` and `.../highlinearity-rf-transistors.product-table.en.json`) returns `productStatusInfo = discontinued` for all 42 low-noise and all 19 high-linearity RF transistor OPNs, with `eolIssuedDate = 2026-06-03` (BFP720ESD: 2025-03-04). Each part page shows "end of life product" and `data-hasreplacement="false"`. The family page template is Infineon's "product-end-family" template. No active SiGe LNA transistor remains in these two Infineon families.
   Product pages for BFP720F, BFP740FESD, BFP640FESD (and BFP780, BFQ790, BFP540) no longer exist (the URL redirects to the family page or returns "Page Not Found"), so their lifecycle status could not be read.
   Brief rule was "drop any that are discontinued". All were dropped from the "recommended" set, but I still evaluated them because the models are downloadable and distributors still stock them (WEB: DigiKey lists BFP740F and BFP760 as "Not For New Designs"; a search snippet mentions an LTB date of 2027-05-15 for BFP760, not verified). Treat Infineon as a **model/learning source and a short-lifetime prototype part**, not a long-term sourcing choice.
2. **Downloads succeeded.** Infineon's S-parameter library (with noise blocks) is public (no login). The SPICE model library `.lib` is login-gated, but the public AWR MWO design kit zip contains Infineon's Gummel-Poon SPICE 2G6 `.mdl` models with package parasitics for every candidate.
3. **Noise data does cover 0.9 GHz** for BFP740F, BFP840FESD, BFP640F, BFP760, BFR740L3RH, BFP460, BFP720F. The `*FESD` BFP740FESD and BFP640FESD files have noise grids of only 0.45/2.4/5.5/10 GHz (no 0.9 GHz point; interpolation required).
4. **Supply-voltage conflict:** absolute-max VCEO is only about 4 V (BFP740F/BFP760/BFR740L3RH 4.0 V, BFP640F 4.1 V, BFP460 4.5 V) and **2.25 V for BFP840FESD**. With a 3.3 V or 5 V rail the collector needs a dropping resistor or active bias to hold VCE at about 2 to 3 V. This is a design-level conflict with the supply requirement.
5. **All candidates are conditionally stable at 0.9 GHz** (Rollet K = 0.08 to 0.9 from the model files, section 5), and available gain at the noise-optimum bias (about 23 to 28 dB MSG) exceeds the 15-20 dB target, so degeneration/feedback is needed anyway to hit the gain target and make the stage unconditionally stable.
6. `fmax` is **not given** in any of the datasheets (grep found no fmax). Only fT is specified.

## 1. Datasheet comparison (all at 25 C, DATASHEET unless noted)

Document revisions used: BFP740F v3.0 (2018-09-26); BFP840FESD v2.0 (2018-09-26); BFP640F Rev 4.0 (2024-07-01); BFP760 v3.0 (2024-07-01); BFR740L3RH v3.1 (2023-12-04); BFP460 Rev 2.3 (2024-07-01). Table numbers refer to those documents (Table 2 abs. max; Table 4 DC; Table 5 general AC; the 900 MHz AC table is Table 7 in BFP740F/BFP840FESD/BFP640F, Table 6 in BFP760, Table 8 in BFR740L3RH, and BFP460 has no 900 MHz table).

| Part | Tech | Pkg (pins) | fT (GHz) @ test | fmax | V(BR)CEO min/typ; abs-max VCEO / VCBO | Max IC / Ptot / RthJS | hFE (min/typ/max) | NFmin @0.9 GHz | Gms / |S21|^2 @0.9 GHz | OIP3 / OP1dB @0.9 GHz | Bias for 0.9 GHz row |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **BFP740F** | SiGe:C HBT | TSFP-4-1 (1=B 2=E 3=C 4=E) | 45 @ 3 V, 25 mA, 2 GHz | not found | 4.0 / 4.7 V; 4.0 V / 13 V | 45 mA / 160 mW / 300 K/W | 160/250/400 @ 3 V, 25 mA | 0.45 dB (IC = 6 mA) | 29 dB / 28 dB (IC = 15 mA); Gass 25 dB | 23 / 8 dBm (IC = 15 mA, 50 ohm) | VCE = 3 V |
| **BFP840FESD** | SiGe:C HBT, 1.5 kV HBM ESD | TSFP-4-1 (1=B 2=E 3=C 4=E) | 85 @ 1.8 V, 25 mA, 2 GHz | not found | 2.25 / 2.6 V; 2.25 V / 2.9 V | 35 mA / 75 mW / 541 K/W; PRFin max 20 dBm | 150/260/450 @ 1.8 V, 10 mA | 0.6 dB (IC = 5 mA) | 31 dB / 27 dB (IC = 10 mA); Gass 26.5 dB | 19.5 / 4 dBm (IC = 10 mA) | VCE = 1.8 V |
| **BFP640F** | SiGe:C HBT | TSFP-4-1 (1=B 2=E 3=C 4=E) | 42 @ 3 V, 30 mA, 1 GHz | not found | 4.1 / 4.7 V; 4.1 V / 13 V | 50 mA / 200 mW / 290 K/W | 110/180/270 @ 3 V, 30 mA | 0.55 dB (IC = 6 mA) | 28.5 dB / 26.5 dB (IC = 25 mA); Gass 23.5 dB | 26 / 12.5 dBm (IC = 25 mA) | VCE = 3 V |
| **BFP760** | SiGe:C HBT | SOT343 (1=B 2=E 3=C 4=E) | 45 @ 3 V, 35 mA, 1 GHz | not found | 4 / 4.7 V; 4.0 V / 13 V | 70 mA / 240 mW / 230 K/W | 160/250/400 @ 3 V, 35 mA | 0.5 dB (IC = 10 mA) | 29 dB / 28 dB (IC = 30 mA); Gass 25.5 dB | 27 / 14 dBm (IC = 30 mA) | VCE = 3 V |
| **BFR740L3RH** | SiGe:C HBT | TSLP-3-9, leadless, 3 pin (1=B 2=C 3=E) | 42 @ 3 V, 25 mA, 2 GHz | not found | 4 / 4.7 V; 4.0 V / 13 V | 40 mA / 160 mW / 280 K/W | 160/250/400 @ 3 V, 25 mA | 0.45 dB (IC = 6 mA) | 28 dB / 27 dB (IC = 15 mA); Gass 25 dB | 22.5 / 8 dBm (IC = 15 mA) | VCE = 3 V |
| **BFP460** (reference; **silicon, not SiGe**, 4th gen) | Si NPN | SOT343 (1=E 2=C 3=E 4=B) | 22 (min 16) @ 3 V, 30 mA, 1 GHz | not found | 4.5 / 5.8 V; 4.5 V / 15 V | 70 mA / 230 mW / 250 K/W | 90/120/160 @ 3 V, 20 mA | 1.1 dB @ 1.8 GHz (no 0.9 GHz table in DS); model: 0.8 dB at 5 mA | 17.5 dB @ 1.8 GHz | 27.5 / 11.5 dBm @ 1.8 GHz, IC = 20 mA (13 dBm at 35 mA) | VCE = 3 V |

Sources for the table: Table 2 (abs max), Table 3 (RthJS), Table 4 (DC), Table 5 (fT), the 900 MHz AC table, and the Table 1 "Device information" line for package/pins in each datasheet. BFP460 values: Tables 2, 5, 7 (1.8 GHz). BFP840FESD Ptot 75 mW at TS <= 109 C (Table 2), "PRFin 20 dBm" (Table 2).
Notes:
* OIP3/OP1dB are into 50 ohm source and load at the stated IC, not for a matched or degenerated stage. The brief requires nonlinear results to come from a nonlinear model, so these are only anchors.
* The BFP740F datasheet gives no ESD rating in the text; the ESD-protected variants are the `FESD` parts (BFP840FESD: 1.5 kV HBM, Table 2).
* Datasheet fT of 22 GHz for BFP460 is the 4th-generation silicon process; its OIP3/P1dB are higher than the SiGe parts only in the sense that it runs at higher current for lower gain. NFmin from the model at 0.9 GHz is 0.8 dB at 5 mA, 1.19 dB at 10 mA (section 5). It is a poor LNA choice at 0.9 GHz relative to the SiGe devices (NFmin 0.45 to 0.6 dB).

### Package parasitics (MODEL FILE, `spice/<part>.mdl`, see section 3)
Series lead/bondwire inductances (nH) as listed in each `.SUBCKT`; "total" is my DERIVED sum of the in-chip bondwire (`LE`) and package (`LEX`) emitter inductance, which is the part that adds to emitter degeneration on top of any PCB inductance.

| Part | LB + LBX (base) | LC + LCX (collector) | LE + LEX (emitter) | total LE | Model note |
|---|---|---|---|---|---|
| BFP740F | 0.362 + 0.178 | 0.338 + 0.178 | 0.1588 + 0.0540 | 0.213 nH | v1.1 Nov 2012, "valid up to 10 GHz" |
| BFP840FESD | 0.43 + 0.05 | 0.43 + 0.2329 | 0.15 + 0.0485 | 0.199 nH | v2.2 Apr 2016, valid to 12 GHz |
| BFP640F | 0.438 + 0.2 | 0.525 + 0.2 | 0.21 + 0.05 | 0.26 nH | v1.1 Apr 2013, **valid up to only 6 GHz** |
| BFP760 | 0.508 + 0.24 | 0.53 + 0.24 | 0.1093 + 0.0765 | 0.186 nH | v1.1 Nov 2012, valid to 10 GHz |
| BFR740L3RH | 0.4 + 0.1 | 0.4 + 0.05 | LEX 0.01 only | 0.01 nH | v3.1 May 2012, valid to 10 GHz (leadless, very low emitter L) |
| BFP460 | 0.82 + 0.408 | LCx 0.397 | 0.2706 + 0.0313 | 0.302 nH | v2.1 Dec 2011, valid to 6 GHz |
| BFP740FESD | 0.681 + 0.005 | 0.369 + 0.037 | 0.0576 + 0.0481 | 0.106 nH | v2.1 Nov 2011, valid to 10 GHz |
| BFP640FESD | 0.505 + 0.040 | 0.510 + 0.021 | 0.0989 + 0.0418 | 0.141 nH | v1.1 Apr 2016, valid to 10 GHz |
| BFP720F | LBx 0.461 | LC 0.619 + LCx 0.002 | 0.065 + 0.005 | 0.07 nH | v3.2 May 2016, valid to 12 GHz |

Gummel-Poon core parameters (MODEL FILE), BFP740F: IS 1.249e-15, BF 987, VAF 380, IKF 0.19 A, RB 7.0, RBM 1.97, RE 0.18, RC 4.1, CJE 253 fF, CJC 54.5 fF, TF 2.33 ps. The full parameter sets are in each `.mdl`. (The BFP720F file has two `IS` lines because it contains more than one model card; read it before use.)
Not checked: whether these `.mdl` models are identical to the login-gated `Infineon-RFTransistor-SPICE.lib-SM-v02_10-EN` library.

## 2. Downloads: what exists and what failed

### Succeeded (all public, `curl -L -A "Mozilla/5.0"`)
| File | URL | Size | Saved to |
|---|---|---|---|
| S-parameter + noise library for all Infineon RF transistors (doc Z8F47126443, "v02_20") | https://www.infineon.com/assets/row/public/documents/30/50/infineon-rftransistor-spar.zip-sm-en.zip | 38,390,339 B | `models/raw/infineon/_spar_library/` (zip) and `.s2p` copies in `<part>/s2p/` |
| AWR Microwave Office design kit (doc Z8F47120243, "v02_10"), contains Gummel-Poon SPICE `.mdl` | https://www.infineon.com/assets/row/public/documents/30/50/infineon-rftransistor-awr-mwo-design-kit-sm-en.zip | 37,305,654 B | `models/raw/infineon/_awr_kit/` (zip) and `.mdl` in `<part>/spice/` |
| Datasheets (PDF + `datasheet.txt` via `pdftotext -layout`) | see each `SOURCE.txt` | 0.3 to 0.7 MB | `<part>/*.pdf` for BFP740F, BFP840FESD, BFP640F, BFP760, BFR740L3RH, BFP460, BFP740ESD, BFP640ESD, BFP740 |

Where the zip URL came from: `https://www.infineon.com/dataApi/en/part.designresources.en.BFP740F.json?path=/root/ifxcontainer_809656638/ifxcontainer_1270043983/designresources` lists the "Simulation Models" documents with their `damGated` flag. S-param zip: `damGated: f`. AWR kit: `damGated: f`. SPICE lib: `damGated: t`. ADS kit: `damGated: t`.

### Failed or not available
* **Stand-alone SPICE library** `https://www.infineon.com/assets/row/public/documents/30/50/infineon-rftransistor-spice.lib-simulationmodels-en.lib` (138,530 B, doc Z8F47120242): the server returned the myInfineon SSO login HTML (12 KB) instead. Needs a browser login. Replaced by the `.mdl` files from the public AWR kit (same Gummel-Poon SPICE 2G6 syntax; Infineon header text in each file).
* **Keysight ADS design kit** `.../infineon-rftransistor-keysight-ads-design-kit-simulationmodels-en.zip`: HTTP 302 to a login (gated). Not downloaded.
* **Datasheets for BFP740FESD, BFP640FESD, BFP720F**: part pages are gone (redirect to family page); guessed datasheet URLs returned HTTP 404. Only their S-parameter and `.mdl` files exist locally.
* The Infineon S-parameter files carry no nonlinear information. There is **no Infineon nonlinear model with large-signal validation other than the Gummel-Poon `.mdl`** (usable for harmonic balance / transient in ngspice or Xyce, but not validated by me; the models say valid to 6 to 12 GHz for small signal and give no compression guarantee). Datasheet OP1dB/OIP3 are the only manufacturer-stated linearity data.

### S-parameter file contents (MODEL FILE; read by my script outside the raw tree)
Format: `# GHz S MA R 50`; header "Common Emitter S-Parameters: Oct 2012" for BFP740F. Frequency span 0.03 to 10 GHz (99 pts) for BFP740F, BFP640F, BFP760; 0.03 to 12 GHz (103 pts) BFP840FESD; 0.45 to 12 GHz (85 pts) BFR740L3RH; 0.01 to 10 GHz (233 pts) for the FESD/ESD/720F parts; BFP460 0.03 to 10 GHz (229 pts).
A file contains noise data when it has a second block of rows (freq, NFmin dB, |Gamma_opt|, angle, Rn/50) after the S-parameter rows; the files named `*_w_noise_*` have it, the plain `*_VCE_..._IC_...mA.s2p` files do **not** (I checked every file; no plain file has a noise block). In all parts except BFP460, **the noise block is identical for all VCE at a given IC** (checked by comparing blocks), so the noise parameters depend only on IC.

| Part | Total files | Files with noise block | Noise-file VCE (V) | Noise-file IC (mA) | Plain (S-only) IC (mA) | Noise freq grid (GHz) | Covers 0.9 GHz? |
|---|---|---|---|---|---|---|---|
| BFP740F | 136 | 80 | 0.5,1,1.5,2,2.5,3,3.5,4 | 1,2,4,5,6,8,10,12,15,20 | 18,22,25,28,30,35,40 | 0.45,0.9,1.5,1.9,2.4,3.5,5.5,10 | **Yes, exact point** |
| BFP740FESD | 60 | 55 | 1,2,2.5,3,4 | 1,2,4,6,8,10,15,20,25,30,35 | 5 | 0.45,2.4,5.5,10 | No (interpolate 0.45 to 2.4) |
| BFP840FESD | 130 | 70 | 0.5,1,1.5,1.8,2 | 1,2,3,4,5,6,7,8,9,10,12,14,15,20 | 16 to 40 | 0.45,0.9,1.5,1.9,2.4,3.5,5.5,8,10,12 | **Yes** |
| BFP640F | 161 | 91 | 1,1.5,2,2.5,3,3.5,4 | 1,2,4,5,6,8,10,12,15,20,25,30,40 | 18 to 50 | 0.45,0.9,1.5,1.9,2.4,3.5,5.5,10 | **Yes** |
| BFP640FESD | 60 | 60 | 1,2,2.5,3,4 | 1,2,4,5,6,8,10,15,20,30,40,50 | none | 0.45,2.4,5.5,10 | No (interpolate) |
| BFP720F | 138 | 129 | 0.5,0.7,1,1.5,2,2.5,3,3.5,4 | 0.5 to 20 (16 values) | 25 | 0.45,0.9,1.8 or 2.4,5.5,(10) | **Yes** |
| BFP760 | 154 | 84 | 1,1.5,2,2.5,3,3.5,4 | 1,2,4,6,8,10,15,20,25,30,35,40 | 5,12,22,28,45 to 70 | 0.9,1.8,2.4,3.5,5.5,8 | **Yes** (starts at 0.9) |
| BFR740L3RH | 65 | 65 | 1,2,2.5,3,4 | 1,2,4,6,8,10,15,20,25,30,35,40,45 | none | 0.45,0.9,1.5,1.9,2.4,3.5,5.5,8,10,12 | **Yes** |
| BFP460 | 105 | 105 | 1.5,2,2.5,3,4 | 1 to 70 (21 values) | none | 0.1 or 0.45,0.9,1.9,3.5 | **Yes** |
| BFP740ESD | 64 | 50 | 1,2,2.5,3,4 | 1,2,4,6,8,10,15,20,25,30 | 35,40,50 | 0.45,0.9,1.9,2.4,5.5,(10) | Yes |
| BFP640ESD | 60 | 60 | 1,2,2.5,3,4 | 1,2,2.5,4,5,6,8,10,16,20,30,40,50 | none | 0.45,0.9,1.9,2.4,5.5,(10) | Yes |

Practical consequence: **noise data exist only up to about 20 mA for BFP740F and 40 mA for BFP640F/BFP760**. At the datasheet linearity bias (BFP740F IC = 15 mA) noise data exist; at 25+ mA (BFP740F plain files) you only get S-parameters.
Datasheet vs model cross-check (BFP740F, VCE = 3 V, IC = 6 mA, 0.9 GHz): datasheet NFmin 0.45 dB (Table 7); model file 0.44 dB, |Gamma_opt| = 0.32 angle 12 deg, Rn = 9.0 ohm (DERIVED: Rn/50 = 0.18). Consistent.

## 3. Lifecycle and price (rough)

| Part | infineon.com status (2026-12-28) | EOL issued | Price evidence (WEB, undated snippets, rough) |
|---|---|---|---|
| BFP740F | discontinued | 2026-06-03 | DigiKey IE page: "Not For New Designs", ~8.6k stock, ~EUR 0.48; Newark US ~USD 0.15 to 0.33; RS UK ~GBP 0.20 |
| BFP740FESD | page removed (status unreadable) | n/a | Not checked |
| BFP840FESD | discontinued | 2026-06-03 | RS UK ~GBP 0.16 to 0.18; LCSC ~USD 0.26 at 1k; Avnet 0 stock, 126 wk lead time |
| BFP640F | discontinued | 2026-06-03 | DigiKey (SG) ~USD 0.31, Avnet ~USD 0.16 at 3k |
| BFP640FESD | page removed | n/a | Not checked |
| BFP720F | page removed (BFP720ESD: discontinued 2025-03-04) | n/a | Not checked |
| BFP760 | discontinued | 2026-06-03 | DigiKey US ~USD 0.98 at 1, ~0.28 at 1k, "Not For New Designs"; Farnell UK ~GBP 0.14 to 0.38 |
| BFR740L3RH | discontinued | 2026-06-03 | Not checked (Infineon-site stock 272) |
| BFP460 | discontinued | 2026-06-03 | Not checked |

I could not read the Mouser pages. Prices are search-snippet values from different dates and regions; re-check live before relying on them. SiGe:C parts here are all roughly USD 0.15 to 1 per piece, i.e. cost is not the issue; availability is.

## 4. Bias recommendation per part (DATASHEET, plus DERIVED comments)
* Datasheet test biases: BFP740F VCE = 3 V, NFmin at IC = 6 mA, gain/linearity at IC = 15 mA; BFP640F 3 V, 6 mA / 25 mA; BFP760 3 V, 10 mA / 30 mA; BFR740L3RH 3 V, 6 mA / 15 mA; BFP840FESD 1.8 V, 5 mA / 10 mA; BFP460 3 V, 5 mA / 20 mA.
* DERIVED supply design note: for a 3.3 V rail, VCE = 3 V leaves only 0.3 V for emitter degeneration and bias resistor, so VCE of about 2 V with IC about 10 to 15 mA is more realistic. Model files show S-parameters change very little between VCE = 1.5 and 3 V (BFP740F at IC = 10 mA: S21 26.3 dB at 1.5 V, 26.4 dB at 2 V and 3 V), so lower VCE costs little small-signal performance. Linearity (OP1dB) will fall with lower VCE; datasheet OP1dB is quoted only at 3 V. For 5 V, a collector dropping resistor to hold VCE at 2 to 3 V is mandatory (VCEO abs max 4 V).
* DERIVED power: IC = 10 mA at 3.3 V = 33 mW; IC = 15 mA at 5 V = 75 mW.

## 5. Small-signal numbers at 0.9 GHz from the model files (MODEL FILE; K, |Delta|, MSG DERIVED from the S-parameters with the standard formulas; script at `/private/tmp/claude-501/s/595355359005/scratchpad/tools/bias.py`, run with `python3 -I`)
Nearest frequency point used is 0.900 GHz in all rows. Noise values for FESD parts are linearly interpolated between 0.45 and 2.4 GHz (marked "interp.", DERIVED and not a measured point). MAG is undefined because K < 1 everywhere (MSG = |S21/S12| shown instead). Gains in dB are 20log|S21|, MSG = 10log|S21/S12|.

| Part | VCE V | IC mA | S21 dB | S12 dB | S11 dB | S22 dB | K | abs(Delta) | MSG dB | NFmin dB | abs(Gopt) / angle | Rn ohm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BFP740F | 3 | 6 | 23.6 | -27.6 | -1.2 | -1.1 | 0.10 | 0.81 | 25.6 | 0.44 | 0.32 / 12 | 9.0 |
| BFP740F | 3 | 10 | 26.4 | -28.5 | -2.0 | -1.9 | 0.15 | 0.72 | 27.5 | 0.49 | 0.22 / 12 | 8.0 |
| BFP740F | 3 | 15 | 28.1 | -29.6 | -2.7 | -2.7 | 0.19 | 0.63 | 28.8 | 0.59 | 0.10 / 17 | 12.0 |
| BFP740F | 2 | 10 | 26.4 | -28.2 | -2.0 | -2.0 | 0.14 | 0.71 | 27.3 | 0.49 | 0.22 / 12 | 8.0 |
| BFP740FESD | 3 | 10 | 26.6 | -29.2 | -2.3 | -2.1 | 0.17 | 0.68 | 27.9 | 0.62 interp. | 0.21 / 14 interp. | 5.0 interp. |
| BFP840FESD | 1.8 | 5 | 22.9 | -33.3 | -0.8 | -0.4 | 0.08 | 0.89 | 28.1 | 0.59 | 0.49 / 12 | 9.0 |
| BFP840FESD | 1.8 | 10 | 27.3 | -34.0 | -1.7 | -0.9 | 0.15 | 0.80 | 30.6 | 0.68 | 0.30 / 11 | 7.5 |
| BFP640F | 3 | 6 | 22.6 | -27.3 | -3.0 | -2.1 | 0.33 | 0.71 | 24.9 | 0.55 | 0.33 / 19 | 5.0 |
| BFP640F | 3 | 10 | 24.8 | -28.5 | -5.2 | -3.4 | 0.49 | 0.63 | 26.7 | 0.63 | 0.19 / 19 | 3.0 |
| BFP640F | 3 | 25 | 26.7 | -30.6 | -11.2 | -6.1 | 0.79 | 0.57 | 28.6 | 0.92 | 0.16 / -169 | 3.0 |
| BFP640FESD | 3 | 10 | 26.5 | -29.9 | -3.2 | -2.7 | 0.25 | 0.60 | 28.2 | 0.69 interp. | 0.18 / 20 | 5.0 |
| BFP720F | 3 | 10 | 26.5 | -31.2 | -2.1 | -1.2 | 0.16 | 0.75 | 28.9 | 0.58 | 0.27 / 8 | 6.0 |
| BFP760 | 3 | 10 | 25.3 | -25.9 | -2.8 | -3.6 | 0.24 | 0.64 | 25.6 | 0.48 | 0.22 / 28 | 5.0 |
| BFP760 | 3 | 30 | 27.8 | -29.9 | -4.4 | -7.0 | 0.45 | 0.52 | 28.8 | 0.75 | 0.17 / -168 | 5.0 |
| BFR740L3RH | 3 | 6 | 23.2 | -26.8 | -1.1 | -1.0 | 0.09 | 0.83 | 25.0 | 0.45 | 0.41 / 16 | 6.5 |
| BFR740L3RH | 3 | 10 | 25.8 | -27.7 | -1.6 | -1.6 | 0.10 | 0.73 | 26.7 | 0.60 | 0.25 / 15 | 6.0 |
| BFP460 | 3 | 5 | 18.0 | -20.9 | -4.9 | -5.9 | 0.46 | 0.48 | 19.4 | 0.80 | 0.34 / 31 | 8.5 |
| BFP460 | 3 | 20 | 20.4 | -25.1 | -6.8 | -11.4 | 0.85 | 0.52 | 22.8 | 1.26 | 0.04 / 175 | 7.5 |

Observations (DERIVED):
* NFmin at 0.9 GHz is 0.44 to 0.6 dB for every SiGe:C part at 5 to 10 mA, well below the 2 dB budget. The NF target is not the constraint; **gain, stability and linearity are**. A degenerated/matched stage will lose NF in the matching-network inductor ESR (Q) and degeneration, so the 2 dB budget leaves large room.
* The |Gamma_opt| at the low-NF bias points is small (0.2 to 0.4), i.e. the noise-optimum source impedance is already fairly close to 50 ohm, and the Rn/50 is 0.1 to 0.2. That makes simultaneous noise and input match (inductive degeneration) comparatively easy with these devices.
* Gain conflict: the devices offer 23 to 28 dB MSG at these biases against a 15 to 20 dB target, with K well below 1. A series-feedback (emitter inductor or resistor) or shunt-feedback stage that lowers gain to about 18 dB should also push K above 1; that is a design step for the circuit work, not something these files prove.
* OP1dB target (> +5 dBm) is within datasheet anchors (BFP740F 8 dBm at 15 mA, BFP640F 12.5 dBm at 25 mA, BFP760 14 dBm at 30 mA, all 50 ohm terminated, VCE 3 V). Not yet checked with a nonlinear simulation.

## 6. Candidate ranking for this project (my assessment, flagged as opinion)
1. **BFP740F (TSFP-4-1) or its non-F sibling BFP740 (SOT343)**: lowest NF with enough OP1dB at a modest 10 to 15 mA, full noise data at 0.9 GHz, public datasheet and models. Short supply life (discontinued, NFND at DigiKey).
2. **BFP640F (TSFP-4-1)**: lower gain and lower |Gopt|/higher K at the same current, better OP1dB at 25 mA (12.5 dBm); noise data up to 40 mA; its SPICE model is **valid only to 6 GHz**, which is a stability-analysis limitation because the "unconditionally stable across model frequency range" requirement runs to the model limit.
3. **BFP760 (SOT343)**: best linearity (OP1dB 14 dBm at 30 mA) but 30 mA at 3 V is 90 mW, against the power minimisation goal.
4. **BFP840FESD**: highest fT (85 GHz) so the most gain/stability trouble at 0.9 GHz (MSG 28 to 31 dB, K about 0.1 to 0.15), only 2.25 V VCEO, OP1dB just 4 dBm at 10 mA (fails the > +5 dBm target); poor fit for a 3.3 V or 5 V rail. Not recommended.
5. **BFR740L3RH**: lowest emitter inductance (leadless, one emitter pad, 0.01 nH) which hurts inductive-degeneration tuning unless the PCB provides the inductor; low NF; OP1dB 8 dBm. Usable but 3-pin leadless TSLP is awkward to hand-solder.
6. **BFP460** (silicon reference): lower gain (about 18 to 20 dB), K up to about 0.85, NFmin 0.8 to 1.3 dB at 0.9 GHz, OP1dB 11.5 dBm @ 20 mA at 1.8 GHz. It matches the 15 to 20 dB gain target without much feedback, and it is the most benign to stabilise, but at the cost of NF and about 20 mA.

None of these is a long-term sourcing choice because of the 2026-06-03 EOL; another research agent should supply non-Infineon alternatives (Skyworks/NXP/MACOM/Qorvo SiGe or GaAs E-pHEMT).

## 7. File map
```
models/raw/infineon/
  _spar_library/infineon-rftransistor-spar.zip-sm-en.zip   (+SOURCE.txt)
  _awr_kit/infineon-rftransistor-awr-mwo-design-kit-sm-en.zip (+SOURCE.txt)
  BFP740F/ BFP740FESD/ BFP840FESD/ BFP640F/ BFP640FESD/ BFP720F/ BFP760/ BFR740L3RH/ BFP460/ BFP740ESD/ BFP640ESD/ BFP740/
      SOURCE.txt, <datasheet>.pdf, datasheet.txt (where a datasheet exists), s2p/*.s2p, spice/<part>.mdl
```
Scripts (read-only parsers, outside the raw tree) are in `/private/tmp/claude-501/s/595355359005/scratchpad/tools/` (`scan.py`, `summ.py`, `bias.py`, `nzvce.py`); the scratchpad can be cleared by the OS, so copy them into `tools/` if you want to keep them.
