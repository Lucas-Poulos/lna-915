# Report: NXP and other non-Infineon discrete RF transistors for a 915 MHz LNA

Date of research: 2026-12-28. Scope: NXP BFU7xx / BFU6xx / BFU5xx, plus Renesas/CEL NESG parts.
Labels: DATASHEET (manufacturer document), MODEL FILE (read from a downloaded .s2p), DERIVED (computed here), APP NOTE (NXP application note, measured by NXP).
Lifecycle text comes from the status badge on each NXP product page (read through the WebFetch tool on 2026-12-28).

## 1. Headline findings

1. Every NXP discrete RF transistor checked is End of Life on nxp.com (status badge): BFU730F, BFU760F, BFU630F, BFU690F, BFU725F, BFU768F, BFU730LX, BFU520, BFU530, BFU550, BFU520W. BFU910F is under "no longer manufactured". Distributors still show stock on some, for example BFU530WX at about $0.20 with a 99-week quoted lead time (Arrow search snippet). Treat them as buy-once, last-time-buy parts, not parts for a product with a future.
2. Renesas/CEL NESG parts: no lifecycle statement found on a Renesas product page, because the guessed renesas.com product URLs returned 404. Aggregator snippets (findchips, Rochester) list NESG2101M05-T1-A as Obsolete. A forum thread (undated) says CEL moved the SiGe discretes to "Phase Out". Treat as obsolete or unavailable until proven otherwise.
3. The SiGe parts have a breakdown problem for a 3.3 V or 5 V rail. BFU730F, BFU760F and BFU725F/N1 have VCEO(max) = 2.8 V (DATASHEET). Their S-parameters and noise data are taken at Vce = 2 V (noise) and 1 to 2.5 V (S-par only). A 3.3 V or 5 V supply needs a collector-side or emitter-side drop resistor or a regulator to keep Vce at or below about 2.5 V. That drop costs output headroom (P1dB).
4. The Si BJTs BFU520, BFU530 and BFU550 are not SiGe (the NXP title is "NPN wideband silicon RF transistor", fT 11 GHz). Their VCEO is 12 V, so 3.3 V or 5 V works directly. NXP has 866 MHz application notes with measured results for all three.
5. For every device, K < 1 at 0.9 GHz in the raw MODEL FILE data (section 4). All have more than 20 dB of MSG at 0.9 GHz, so the amplifier needs emitter degeneration, resistive loading or shunt feedback. Unconditional stability across the model frequency range is a design effort, not a given.
6. None of the NXP datasheets gives gain or NF at 0.9 GHz for the 6xx/7xx parts. The lowest datasheet frequency is 1.5 GHz. The 0.9 GHz figures must come from the S/N model files. The BFU5xx datasheets do quote 900 MHz.
7. The datasheets give no fmax for NXP parts (not found). fT is given at high current only (section 3).
8. No NXP application note for a 900 MHz LNA with a SiGe part exists. The closest are the BFU5xx 866 MHz notes (Si parts). The BFU730F note is 2.3 to 2.7 GHz (AN11006).

## 2. Lifecycle and sourcing

| Part | Technology (per NXP title) | Status | Source |
|---|---|---|---|
| BFU730F | silicon germanium | End of Life | nxp.com product page (badge) |
| BFU760F | silicon germanium | End of Life | nxp.com product page (badge) |
| BFU725F/N1 | silicon germanium | End of Life (NXP badge). Findchips said "Active"; it is a distributor aggregator and is contradicted by NXP. | nxp.com product page |
| BFU768F, BFU730LX | silicon germanium | End of Life | nxp.com product pages |
| BFU910F | SiGe, 12 GHz class | "No longer manufactured" (url path), DigiKey lists the BFU910FX as obsolete. Not relevant at 0.9 GHz. | nxp.com |
| BFU630F | silicon | End of Life | nxp.com product page |
| BFU690F | silicon | End of Life | nxp.com product page |
| BFU520 / 530 / 550 | silicon | End of Life | nxp.com product pages. OM7962 starter kit is "No Longer Manufactured". |
| NESG3031M05 | SiGe:C HBT | not found on a Renesas page. Aggregators: stocked at brokers (about $0.54 to $0.70 at Win Source, snippet, low reliability). | web search snippets |
| NESG2101M05 | SiGe | Aggregators list Obsolete. Renesas, Rochester about 9000 pcs. DigiKey NESG2101M05-A shows 0 in stock (snippets). | web search snippets |

Prices (rough, from search snippets, unverified): BFU530XRR $0.93 at qty 1 on Mouser (End of Life, 1655 in stock). BFU520WX $1.15 (Mouser, 952 in stock). BFU530WX $0.20 at Arrow (99-week lead time). No prices found for the BFU7xxF parts. DigiKey and Mouser pages could not be fetched directly (HTTP 403).

## 3. Datasheet comparison

All values DATASHEET unless stated. Document and revision in the last column. Text taken with `pdftotext -layout` from the saved PDFs in `models/raw/nxp/<part>/`.

| Part | Package | VCEO max / BV(CEO) | IC max | fT | fmax | NFmin / NF | Gain | P1dB (out) | IP3 | Document |
|---|---|---|---|---|---|---|---|---|---|---|
| BFU730F | SOT343F, 4-pin dual emitter | 2.8 V (Tbl 1, 5, 7) | 30 mA | 55 GHz at 25 mA, 2 V, 2 GHz | not found | 0.50 dB at 1.5/1.8 GHz, 0.55 at 2.4, 0.80 at 5.8 (5 mA, 2 V, Gs=Gopt). Nothing below 1.5 GHz. | Gp(max) 29 dB at 1.5 GHz (17 mA, 2 V). Gass 25.0 dB at 1.5 GHz (5 mA) | 12.5 dBm at 1.5 GHz (15 mA, 2.5 V, 50 ohm) | IP3 26.5 dBm at 1.5/1.8/2.4 GHz (20 mA, 2.5 V). It is a tuned-for-50-ohm figure, not OIP3 at 0.9 GHz. | BFU730F Rev 1, 29 Apr 2011, Tbl 1, 7 |
| BFU760F | SOT343F | 2.8 V | 70 mA (typ 25) | 45 GHz at 50 mA, 1 V | not found | 0.40 dB at 1.5 GHz, 0.45 at 1.8 (12 mA, 2 V) | Gp(max) 25.5 dB at 1.5 GHz (50 mA, 1 V) | 18 dBm at 1.5/1.8 GHz (30 mA, 2.5 V) | 32 dBm at 1.5/1.8 GHz (30 mA, 2.5 V) | BFU760F Rev 1, 29 Apr 2011, Tbl 1, 7 |
| BFU725F/N1 | SOT343F | 2.8 V | 40 mA (typ 25) | 55 GHz at 25 mA, 2 V | not found | 0.42 dB at 1.5 GHz, 0.43 at 1.8, 0.47 at 2.4 (5 mA, 2 V) | Gp(max) 28 dB at 1.5 GHz (25 mA, 2 V) | 8.5 dBm at 1.5 GHz (25 mA, 2 V) | table present (Tbl 7) | BFU725F/N1 Rev 2, 3 Nov 2011 |
| BFU630F | SOT343F | 5.5 V | 30 mA | 21 GHz at 10 mA, 2 V | not found | 0.75 dB at 1.5 GHz, 0.85 at 2.4 (3 mA, 2 V) | Gp(max) 27 dB at 1.5 GHz (15 mA, 2 V) | 12.5 dBm at 1.5 GHz (30 mA, 2.5 V) | 25.5 dBm at 1.5 GHz (30 mA, 2.5 V) | BFU630F Rev 1, 15 Dec 2010 |
| BFU690F | SOT343F | 5.5 V | 100 mA (typ 70) | 18 GHz at 60 mA, 1 V | not found | 0.60 dB at 1.5 GHz, 0.65 at 1.8 (15 mA, 2 V) | Gp(max) 22 dB at 1.5 GHz (60 mA, 1 V) | 22 dBm at 1.5 GHz (70 mA, 4 V) | 34 dBm at 1.5/1.8 GHz (70 mA, 4 V) | BFU690F Rev 2, 14 Mar 2014 |
| BFU520 | SOT143B | 12 V | 30 mA (50 abs) | 10.5 GHz at 10 mA, 8 V, 900 MHz | not found | NFmin 0.65 dB at 900 MHz (1 mA, 8 V) | Gp(max) 20 dB at 900 MHz (5 mA, 8 V) | 6.5 dBm at 900 MHz (10 mA, 8 V) | see datasheet tables, at 433 MHz | BFU520 Rev 2, 5 Mar 2014 |
| BFU530 | SOT143B | 12 V | 40 mA | 11 GHz at 15 mA, 8 V, 900 MHz | not found | NFmin 0.7 dB at 900 MHz (1 mA, 8 V) | Gp(max) 21.5 dB at 900 MHz (10 mA, 8 V) | 10 dBm at 900 MHz (15 mA, 8 V) | at 433 MHz | BFU530 Rev 1, 5 Mar 2014 |
| BFU550 | SOT143B | 12 V | 50 mA | 11 GHz at 25 mA, 8 V, 900 MHz | not found | NFmin 0.7 dB at 900 MHz (1 mA, 8 V) | Gp(max) 21 dB at 900 MHz (15 mA, 8 V) | 13.5 dBm at 900 MHz (25 mA, 8 V) | at 433 MHz | BFU550 Rev 2.1, 17 Apr 2019 |
| NESG3031M05 (Renesas) | M05, flat-lead 4-pin thin super minimold | 4.3 V | 35 mA | not tabulated at the datasheet text level (curves only) | 110 GHz | 0.6 dB at 2.4 GHz, 1.1 at 5.8 (2 V, 6 mA) | Ga 16.0 dB at 2.4 GHz; MSG 14 dB at 5.8 GHz | 13 dBm at 5.8 GHz (3 V, 20 mA) | OIP3 18 dBm at 5.8 GHz | PU10414EJ04V0DS, 4th ed, Dec 2008 |
| NESG2101M05 (Renesas) | M05 | 5.0 V | 100 mA | 17 GHz at 50 mA, 3 V, 2 GHz | not found | NF 0.6 dB, Ga 19 dB at 1 GHz (2 V, 7 mA) | MSG 17 dB at 2 GHz (3 V, 50 mA) | 21 dBm at 2 GHz (3.6 V, Icq 10 mA) | not found | R09DS0036EJ0300 Rev 3.00, 20 Jun 2012 |

Note on the 5xx IP3 column: the datasheet IP3o tables I read are at 433 MHz. Their 866 MHz IP3o is in the application notes (section 5).

## 4. Model-file data near 0.9 GHz (MODEL FILE)

Method: a Python script kept in the scratchpad (outside models/raw, run with `python3 -I`) reads each .s2p and reports S21, K, MSG and the noise-block row nearest 0.9 GHz. K = (1 - |S11|^2 - |S22|^2 + |D|^2) / (2 |S12 S21|), MSG = |S21/S12| when K < 1. These are intrinsic (de-embedded) transistor values with no matching, so DERIVED from MODEL FILE data. The noise values are the files' own NFmin, Gamma_opt and Rn/50, "smoothed" per the NXP readme.

Readme notes: the NXP zips state "de-embedded s-parameters; de-embedded and smoothed noise parameters". The BFU760F readme says "Type number BFU730" and the BFU690F readme says "BFU660F". These are copy-paste mistakes in the readmes; the files' own headers name BFU760 and BFU690 respectively.

### 4.1 Noise at 0.9 GHz, Vce = 2 V (BFU7xx/6xx), and at 3.3 V and 5 V (BFU5xx)

| Part, bias | |S21| dB | K | MSG dB | NFmin dB | Gamma_opt | Rn/50 |
|---|---|---|---|---|---|---|
| BFU730F 2 V, 2 mA | 16.0 | 0.06 | 22.8 | 0.40 | 0.675 at 18 deg | 0.24 |
| BFU730F 2 V, 5 mA | 22.9 | 0.12 | 26.6 | 0.48 | 0.480 at 16 deg | 0.149 |
| BFU730F 2 V, 10 mA | 27.2 | 0.20 | 29.3 | 0.59 | 0.300 at 15 deg | 0.123 |
| BFU730F 2 V, 15 mA | 29.1 | 0.28 | 30.7 | 0.71 | 0.183 at 13 deg | 0.113 |
| BFU760F 2 V, 5 mA | 20.9 | 0.12 | 22.0 | 0.40 | 0.393 at 52 deg | 0.089 |
| BFU760F 2 V, 10 mA | 24.1 | 0.22 | 24.8 | 0.46 | 0.184 at 64 deg | 0.061 |
| BFU760F 2 V, 12 mA | 24.8 | 0.26 | 25.5 | 0.45 | 0.131 at 73 deg | 0.059 |
| BFU725F/N1 2 V, 5 mA | 22.5 | 0.12 | 25.6 | 0.42 | 0.550 at 13 deg | 0.159 |
| BFU725F/N1 2 V, 10 mA | 26.1 | 0.19 | 27.9 | 0.58 | 0.308 at 8 deg | 0.130 |
| BFU630F (Si) 2 V, 3 mA | 18.3 | 0.10 | 24.8 | 0.75 | 0.492 at 16 deg | 0.254 |
| BFU630F (Si) 2 V, 5 mA | 21.4 | 0.14 | 26.6 | 0.86 | 0.380 at 16 deg | 0.216 |
| BFU690F (Si) 2 V, 10 mA | 18.3 | 0.26 | 21.3 | 0.55 | 0.348 at 147 deg | 0.042 |
| BFU690F (Si) 2 V, 15 mA | 19.1 | 0.35 | 22.8 | 0.59 | 0.402 at 164 deg | 0.033 |
| BFU520 (Si) 3.3 V, 3 mA | 15.3 | 0.38 | 18.1 | 0.69 | 0.339 at 49 deg | 0.146 |
| BFU520 (Si) 3.3 V, 5 mA | 17.0 | 0.52 | 19.9 | 0.76 | 0.175 at 58 deg | 0.114 |
| BFU520 (Si) 5 V, 5 mA | 17.2 | 0.52 | 20.0 | 0.77 | 0.178 at 55 deg | 0.115 |
| BFU530 (Si) 3.3 V, 5 mA | 16.0 | 0.53 | 18.8 | 0.73 | 0.179 at 76 deg | 0.100 |
| BFU530 (Si) 3.3 V, 10 mA | 17.2 | 0.75 | 20.7 | 0.85 | 0.136 at 167 deg | 0.079 |
| BFU550 (Si) 3.3 V, 10 mA | 16.7 | 0.75 | 20.2 | 0.82 | 0.185 at 164 deg | 0.068 |
| BFU550 (Si) 5 V, 10 mA | 16.9 | 0.75 | 20.4 | 0.81 | 0.174 at 164 deg | 0.071 |

At 0.9 GHz the device NFmin of the SiGe parts is 0.4 to 0.6 dB at 2 to 10 mA, which leaves room for the 2 dB target even after input matching and inductor loss.

### 4.2 Files with noise blocks and bias points

Noise block present and covering 0.9 GHz (confirmed in the file contents: a second set of rows after the S-parameters, with decreasing frequency, columns f, NFmin, |Gopt|, angle, Rn/50):

| Part (dir) | Files with S and noise | Bias points with noise | Noise f range | S-par f range | S-par only bias points |
|---|---|---|---|---|---|
| BFU730F | 12 of 41 (`*_2V_*_S_N.s2p`) | Vce 2 V; 1, 2, 3, 5, 6, 9, 10, 12, 15, 17, 20, 25 mA | 0.4 to 14 or 18 GHz | 0.04 to 20 GHz | Vce 1, 1.5, 2.5 V (1 to 30 mA) |
| BFU760F | 10 of 34 | Vce 2 V; 5, 6, 9, 10, 12, 15, 17, 20, 25, 60 mA | 0.4 to 6 GHz | 0.04 to 20 GHz | Vce 1, 1.5, 2.5 V |
| BFU725F/N1 | 8 of 29 | Vce 2 V; 2, 5, 8, 10, 12, 15, 20, 25 mA | 0.4 to 16 GHz (to 13.2 GHz at 2 mA) | 0.04 to 26 GHz | Vce 1, 1.5, 2.5 V |
| BFU630F | 12 of 69 | Vce 2 V; 1, 2, 3, 5, 6, 9, 10, 12, 15, 17, 20, 25 mA | 0.4 to 8 GHz | 0.04 to 20 GHz | Vce 1, 1.5, 2.5, 3, 3.5, 4, 5 V |
| BFU690F | 11 of 59 | Vce 2 V; 5, 6, 9, 10, 12, 15, 17, 20, 25, 60, 80 mA | 0.4 to 8 GHz (to 3 GHz at 60 and 80 mA) | 0.04 to 20 GHz | Vce 1, 1.5, 2.5, 3, 3.5, 4 V |
| BFU520 | 32 of 32 (`*_NF_SP.s2p`) | Vce 3.3, 5, 8, 12 V; 1, 2, 3, 5, 8, 10, 15, 20 mA | 0.4 to 2 GHz | 0.4 to 2 GHz only (37 points) | none |
| BFU530 | 32 of 32 | Vce 3.3, 5, 8, 12 V; 1 to 25 mA | 0.4 to 2 GHz | 0.4 to 2 GHz only | none |
| BFU550 | 32 of 32 | Vce 3.3, 5, 8, 12 V; 1 to 35 mA | 0.4 to 2 GHz | 0.4 to 2 GHz only | none |

Consequences for the project:
- The BFU5xx noise files cover only 0.4 to 2 GHz. A stability check over a wide range needs the separate "40 MHz to 6 GHz" S-parameter zip listed on each NXP page. I downloaded only the NF zips. BFU520 broad-band zip: https://www.nxp.com/downloads/en/s-parameters/BFU520_S_parameter_40_MHz_6_GHz.zip, BFU530: https://www.nxp.com/downloads/en/s-parameters/BFU530_Spar.zip, BFU550: https://www.nxp.com/downloads/en/s-parameters/BFU550_Spar.zip (all NOT downloaded).
- The SiGe noise data exists only at Vce = 2 V. If the design runs at Vce 1.5 V or 2.5 V, the S-parameters are available but the noise parameters are not.
- Both BFU760F and BFU690F noise files stop at 6 to 8 GHz, which is enough for 0.9 GHz.

## 5. Application notes (APP NOTE, NXP-measured on its own eval boards)

Downloaded and read (pdftotext). All at 866 MHz, Vcc = 3.6 V, T = 25 C, 0603 Murata LQW18A inductors, Table 2 of each note:

| AN | Part | Rev, date | Icc | NF | Gain | S11 | S22 | OIP3 | Notes |
|---|---|---|---|---|---|---|---|---|---|
| AN11428 | BFU520 | Rev 1, 24 Jan 2014 | 7 mA | 1.1 dB | 16 dB | -8 dB | -12 dB | 14 dBm | design target NF < 1.2 dB, gain about 17 dB |
| AN11430 | BFU530 | Rev 1, 24 Jan 2014 | 10 mA | 1.1 dB | 16 dB | -8 dB | -12 dB | 17 dBm | "NF close to 1.3 dB can be implemented, input return loss has to be compromised" (Conclusions); simulation NFmin 0.76 dB (Fig 6) |
| AN11442 | BFU530XR | Rev 1, 4 Feb 2014 | 10 mA | 1.1 dB | 16 dB | -8 dB | -12 dB | 17 dBm | same circuit and BOM as AN11430 in the XR package |
| AN11432 | BFU550 | Rev 1, 24 Jan 2014 | 20 mA | 1.4 dB | 15 dB | -8 dB | -12 dB | 19 dBm | target gain about 13 dB |

Findings:
- These are the only NXP 900 MHz band LNA notes. Their input match is noise-optimised at -8 dB return loss. The project target is S11 < -15 dB, which conflicts with a noise-optimised input match (see section 7).
- AN11430 includes plots of P1dB against temperature (Fig 20); the values are in plots only and I did not read them numerically.
- AN11430 BOM (DATASHEET-class, as published): 3.6 pF, 3.9 pF, 56 pF x2, 100 nF, 4.7 uF, 10 ohm, 3.9 kohm, 8.2 kohm, 5.6 nH, 8.2 nH, 100 nH, BFU530.
- Downloaded for the SiGe part BFU730F: AN11006 "Single stage 2.3-2.7 GHz LNA with BFU730F", Rev 4, 21 Jun 2016. It is a 2.4 GHz design and not at 0.9 GHz. Not analysed further.
- Other NXP notes listed on the BFU730F page (not downloaded): AN11448, AN11007, AN11114, AN11147, AN11140, AN11066, AN11010. All are 2 GHz and above.
- BFU725F/N1 notes AN11118 (1.5 GHz LNA eval board) and AN11102 (2.4 GHz) are listed; not downloaded. AN11118 is the lowest-frequency SiGe note on the NXP pages.

## 6. Downloads

All saved to `models/raw/<vendor>/<part>/` with `SOURCE.txt` giving exact URLs. Zips are extracted to `unz/` (unzip -o). `*.txt` beside each PDF is `pdftotext -layout` output.

| Dir | Files |
|---|---|
| nxp/BFU730F | BFU730F.pdf, Spar_BFU730F.zip (41 .s2p), AN11006.pdf |
| nxp/BFU760F | BFU760F.pdf, Spar_BFU760F.zip (34 .s2p) |
| nxp/BFU725F_N1 | BFU725F_N1.pdf, Spar_BFU725FN1.zip (29 .s2p) |
| nxp/BFU630F | BFU630F.pdf, Spar_BFU630F.zip (69 .s2p) |
| nxp/BFU690F | BFU690F.pdf, Spar_BFU690F.zip (59 .s2p) |
| nxp/BFU520 | BFU520.pdf, BFU520_Spar_NF_400MHz_2GHz.zip (32 .s2p), AN11428.pdf, AN11442.pdf (this one is the BFU530XR note) |
| nxp/BFU530 | BFU530.pdf, BFU530_Spar_NF.zip (32 .s2p), AN11430.pdf |
| nxp/BFU550 | BFU550.pdf, BFU550_Spar_NF.zip (32 .s2p), AN11432.pdf |
| renesas/NESG3031M05 | nesg3031m05-ds-pu10414ej04v0ds.pdf |
| renesas/NESG3031M14 | nesg3031m14-ds-pu10415ej04v0ds.pdf (fetched speculatively, not analysed) |
| renesas/NESG2101M05 | nesg2101m05-data-sheet.pdf |

Download method (rule 4 disclosure):
- `curl -L -A "Mozilla/5.0"` returned HTTP 404 (an Akamai "page not available" HTML, 746 bytes) for every nxp.com and www.nxp.com document and download URL I tried, including ones the product page lists. The files exist. I did not try to impersonate a browser to get around it.
- The same URLs worked through the WebFetch tool using the host `nxp.com` (no www). That tool saves the raw server bytes of binary files, and I copied those unmodified into the project and restored the original file names. They are byte-for-byte vendor files fetched from the vendor host. Please note, however, that I could not run a checksum against a second source.
- NOT downloaded: BFU730F SPICE model https://www.nxp.com/downloads/en/spice-model/BFU730F.prm (the tool returned a text summary, not a saved file); BFU5xx SPICE zip https://www.nxp.com/downloads/en/spice-model/BFU5XX_family_SPICE_GP_v2.zip; NXP RF small-signal design kit https://www.nxp.com/downloads/en/design-support/NXP_Design_Kit_RF_smallsignal.zip (17 MB, may include nonlinear models; not checked); the BFU5xx ADS design kit https://www.nxp.com/downloads/en/design-support/BFU5XX_family_ADS_design_kit_v2.zip. The BFU760F, BFU690F and BFU725F pages list no SPICE model. These are the places to look for a nonlinear model.
- Renesas: both datasheets say S2P files with noise parameters were hosted on the old Renesas/NEC "Device Parameters" web page (http://www.renesas.com/products/microwave/). I could not find them online. Not found, not downloaded. The NESG2101M05 datasheet has an "S-PARAMETERS" section that only points to that web page (and a revision note about it); I did not check whether a printed table exists.

## 7. Assessment against the 915 MHz LNA requirements

All statements are DERIVED unless a source is named.

- Best noise margin: BFU730F or BFU725F/N1 at 2 V and 3 to 5 mA (NFmin 0.43 to 0.48 dB at 0.9 GHz, MODEL FILE). BFU760F at 10 mA gives a similar NF (0.46 dB) with higher IP3 and P1dB (DATASHEET, at 1.5 to 1.8 GHz).
- Output P1dB above +5 dBm: DATASHEET P1dB is 12.5 dBm for BFU730F (15 mA, 2.5 V) and 18 dBm for BFU760F (30 mA, 2.5 V), both measured in 50 ohm at 1.5 GHz and above. At low current, a rough class A limit is Pmax = Ic^2 R / 2, so 10 mA into 50 ohm is 2.5 mW (+4 dBm). A transformed load of about 150 ohm lifts it to about +8.8 dBm but the Vce swing then reaches the 2.8 V VCEO limit region. P1dB above +5 dBm and low current conflict; it needs about 10 to 15 mA or an optimised load. This is a hand estimate, not a model result, and needs a nonlinear model to confirm.
- Supply: 3.3 V works with the BFU5xx directly (VCEO 12 V). The 2.8 V VCEO SiGe parts need Vce at 2 V or so, so 1.3 V of the 3.3 V rail drops in a resistor (at 10 mA that is 130 ohm and 13 mW wasted) which sets a lossy DC load line.
- NF versus S11: NXP's own 866 MHz notes got NF 1.1 dB at S11 = -8 dB using a noise-optimised input. S11 < -15 dB with NF < 2 dB is easy with a lossy match, but both together with the best NF needs emitter degeneration. In the BFU5xx notes a "version with emitter degeneration" board is available (OM7962 contains two PCBs, one grounded-emitter and one with an emitter degeneration provision per AN11430 Section 2).
- Stability: K is below 1 at 0.9 GHz for every file (section 4). Unconditional stability will need degeneration, a series or shunt resistor, or feedback, and it must be checked over the full model range (0.04 to 20 GHz for the 7xx files).
- Technology fit: the Si BFU5xx parts are not SiGe, so they do not meet the "prioritise SiGe" brief, but they are the only ones with a documented 866 MHz design and a 3.3 V and 5 V S/N file set. The SiGe BFU7xx parts are better on noise and gain but need Vce at or below 2.8 V.
- Sourcing risk is high for all of them (section 2). A device with a lifecycle that is Active should be preferred if one is found by the other agents (Infineon BFP-series are in a separate report).

## 8. Not found / open items

- fmax for all NXP parts: not found in the datasheets.
- Nonlinear model: none downloaded. The BFU730F `.prm` (Gummel-Poon, SOT343F package, "valid up to 4 GHz" per the tool's summary, unverified) and the BFU5xx SPICE GP v2 zip are the candidates.
- Renesas lifecycle and S2P files: not found.
- BFU910F: not analysed (Ku-band part, not suited to 0.9 GHz).
- Prices from DigiKey and Mouser: pages blocked (403); only snippets.
- BFU725F/N1 datasheet: the 8.5 dBm P1dB is at 25 mA, 2 V. The IP3 line was not read. BFU760F's 1.5 GHz Gp(max) of 25.5 dB is at 50 mA, 1 V.
