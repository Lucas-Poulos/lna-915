# Report: PCB stackup, RF passives, edge-launch SMA (915 MHz LNA)

Date of all downloads/lookups: 2026-12-28. Label key (per BRIEF): DATASHEET = manufacturer document, MODEL FILE = read from a downloaded model file, DERIVED = computed by me (method stated), THIRD-PARTY = distributor/aggregator page, not the manufacturer.
Raw files: `models/raw/<vendor>/<series>/` (each has SOURCE.txt with exact URLs).

---------------------------------------------------------------------------

## 1. JLCPCB 4-layer impedance-controlled stackups

Sources (all fetched 2026-12-28):
- https://jlcpcb.com/impedance (saved: `models/raw/jlcpcb/stackup/impedance.html`) - stackup tables, prepreg/core Er, solder-mask parameters.
- https://jlcpcb.com/help/article/User-Guide-to-the-JLCPCB-Impedance-Calculator - core material, inner copper thickness, trace-top-width rule.
- https://jlcpcb.com/capabilities/pcb-capabilities - 4-layer design rules (read via WebFetch summary only, not saved: re-check numbers against the live page before freezing DRC).

### 1.1 JLCPCB's dielectric / copper / mask assumptions (DATASHEET, impedance page)

| Item | Value |
|---|---|
| Prepreg Er | 7628 = 4.4, 3313 = 4.1, 1080 = 3.91, 2116 = 4.16 |
| Core Er | 4.6 (core material for 4-8 layer: Nan Ya NP-155F, per calculator user guide) |
| Solder mask Er | 3.8 |
| Solder mask thickness (impedance model) | C1 above substrate 1.2 mil (30.5 um); C2 above trace 0.6 mil (15.2 um); C3 between traces 1.2 mil (30.5 um) |
| Outer copper (finished) | 0.035 mm (1 oz as listed; user guide: "1 oz, 1.6 mil" - calculator only supports 1 oz outer) |
| Inner copper | 0.0152 mm for the 0.5 oz default (user guide: 0.5 oz = 0.6 mil nominal 17.5 um but 15.2 um finished on 4-8 layer); the page also lists 1 oz = 1.2 mil inner as an option |
| Etch compensation note | "Trace top width = Trace base width - 0.7 mil" (user guide) |
| Impedance tolerance | +/-10 % (JLCPCB help/FAQ via search result; not stated numerically on the impedance page) |

### 1.2 The two requested stackups (DATASHEET, https://jlcpcb.com/impedance, "4-Layer Impedance Control Stackup", 1.6 mm column)

**JLC04161H-7628** (also identical to the page's "No requirement stackup")

| Layer | Material | Thickness mm | Er |
|---|---|---|---|
| L1 | Copper | 0.035 | |
| | Prepreg 7628 x1 | 0.2104 | 4.4 |
| L2 | Copper | 0.0152 | |
| | Core | 1.065 (labelled "1.1 mm H/HOZ with copper") | 4.6 |
| L3 | Copper | 0.0152 | |
| | Prepreg 7628 x1 | 0.2104 | 4.4 |
| L4 | Copper | 0.035 | |
| Total (DERIVED, sum of rows) | | 1.586 | |

**JLC04161H-3313**

| Layer | Material | Thickness mm | Er |
|---|---|---|---|
| L1 | Copper | 0.035 | |
| | Prepreg 3313 x1 | 0.0994 | 4.1 |
| L2 | Copper | 0.0152 | |
| | Core | 1.265 (labelled "1.3 mm H/HOZ with copper") | 4.6 |
| L3 | Copper | 0.0152 | |
| | Prepreg 3313 x1 | 0.0994 | 4.1 |
| L4 | Copper | 0.035 | |
| Total (DERIVED) | | 1.564 | |

The 0.0994 mm 3313 dielectric will give a much narrower 50 ohm trace (L1 over L2) than the 0.2104 mm 7628 dielectric; compute widths from the tables above (not done here).

### 1.3 Other 1.6 mm 4-layer stackups on the same page (current names; none of the two above were renamed)

All have 0.035 outer Cu, 0.0152 inner Cu, mirrored top/bottom build-up, core Er 4.6. Layer rows listed top to bottom between L1 and L2, total = DERIVED sum.

| Name | Prepregs between L1 and L2 (mm, Er) | Core mm | Total mm |
|---|---|---|---|
| JLC04161H-1080 | 1080: 0.0764 (3.91) | 1.265 | 1.518 |
| JLC04161H-2116 | 2116: 0.1164 (4.16) | 1.265 | 1.598 |
| JLC04161H-7628A | 7628 0.218 (4.4) + 1080 0.0764 (3.91) | 0.865 | 1.554 |
| JLC04161H-3313A | 3313 0.107 + 3313 0.0994 (4.1) | 1.065 | 1.578 |
| JLC04161H-1080A | 1080 0.084 + 1080 0.0764 | 1.065 | 1.486 |
| JLC04161H-2116C | 2116 0.124 + 1080 0.0764 | 1.065 | 1.566 |
| JLC04161H-2116E | 2116 0.124 + 2116 0.1164 | 0.865 | 1.446 |
| JLC04161H-7628B | 7628 0.218 + 7628 0.218 + 2116 0.1164 | 0.400 | 1.605 |
| JLC04161H-2116A | 2116 0.124 + 7628 0.218 + 2116 0.1164 | 0.600 | 1.617 |
| JLC04161H-2116B | 2116 0.124 + 7628 0.2104 | 0.865 | 1.634 |
| JLC04161H-1080B | 1080 0.084 + 0.084 + 0.0764 | 1.065 | 1.654 |
| JLC04161H-7628G | 7628 0.218 + 7628 0.218 + 1080 0.0764 | 0.500 | 1.625 |
| JLC04161H-7628E | 7628 0.218 + 7628 0.2104 | 0.600 | 1.557 |
| JLC04161H-2116D | 2116 0.124 + 7628 0.2104 | 0.700 | 1.469 |
| JLC04161H-7628F | 7628 0.218 + 0.218 + 0.2104 | 0.250 | 1.643 |
| JLC04161H-7628C | 7628 0.218 + 0.218 + 0.2104 | 0.150 | 1.543 |

Notes:
- The thinnest L1-L2 dielectric (best for narrow GCPW, tight coupling) is JLC04161H-1080 at 0.0764 mm (Er 3.91, 1.518 mm total) - but the SMA edge-launch connectors want 1.57-1.60 mm; JLC04161H-3313 (1.564 mm) is the closest match to a 1.57 mm connector drawing with a thin dielectric (0.0994). JLC04161H-2116 (1.598 mm, 0.1164 mm dielectric) matches the 1.60 mm Molex recommendation.
- The page's layer order was read from the saved HTML; I only extracted the first two stackups from the raw HTML myself. The rest of the table was extracted by a secondary summarizer of the same page; sums were checked only for the two requested ones (1.586 and 1.564 match). Re-verify any other stackup against the live page before use.
- 1.0 mm and 0.8 mm 4-layer stackups: the page shows thickness selector tabs (0.8/1.0/1.2/1.6/2.0 mm) but the static HTML I could fetch contains only JLC04161H-xxxx (1.6 mm) 4-layer tables and JLC06161H-xxxx (6-layer, 1.6 mm). Names like JLC04101H / JLC04081H do not appear in the HTML. 1.0/0.8 mm tables are presumably loaded by JavaScript: NOT FOUND (needs a browser). Not needed if 1.6 mm is used.

### 1.4 JLCPCB 4-layer design rules (DATASHEET, https://jlcpcb.com/capabilities/pcb-capabilities; extracted via WebFetch summary - verify on page)

| Rule | Value |
|---|---|
| Min trace/space, 1 oz outer | 0.09 / 0.09 mm (3.5 / 3.5 mil) |
| Min trace/space, 2 oz | 0.15 / 0.15 mm |
| Min via drill | 0.15 mm standard (0.1 mm only if board <= 1 mm thick and ENIG/OSP) |
| Min via diameter | 0.25 mm standard (0.2 mm under the 0.1 mm drill conditions); via diameter at least 0.1 mm larger than hole, 0.15 mm preferred |
| PTH annular ring (1 oz) | 0.20 mm recommended, 0.15 mm absolute min |
| Via-in-pad | requires epoxy-filled/capped; not default for 4-layer (default 6-layer+) |
| Copper to routed board edge | >= 0.2 mm (V-cut >= 0.4 mm) |
| Solder mask bridge | >= 0.10 mm (green etc.), 0.13 mm (black/white); mask clearance to adjacent trace >= 0.09 mm |
| Solder mask thickness | >= 10 um |
| Hole position tolerance / via hole-to-hole | +/-0.075 mm / 0.2 mm min |
| Impedance tolerance | +/-10 % |

---------------------------------------------------------------------------

## 2. Inductors, 0402 (1005 metric), usable at 915 MHz

Important finding: Coilcraft web pages are behind a Cloudflare challenge (HTTP 403 "Just a moment...") so the S-parameter zip download on coilcraft.com/en-us/models could NOT be fetched with curl. The datasheet PDFs and the SPICE-model PDFs (lumped R1,R2,C,L,k per value) ARE directly downloadable at `https://www.coilcraft.com/pdfs/<name>.pdf` and were obtained. The 0402HP page itself carries a "View newer version" link pointing at AR235RAG / ST235RAG (search-result note, not verified by me) and Coilcraft's recommended-alternative note for 0402HP on the Digi-Key forum lists 0402DC (THIRD-PARTY, https://forum.digikey.com/t/coilcraft-0402hp-series-supplier-recommended-alternatives/21483) - check lifecycle/stock before committing to 0402HP.
Murata S-parameter zips ARE downloadable with plain curl (no login/JS); the links are static in the page HTML.

### 2.1 Files obtained

| What | URL | Local |
|---|---|---|
| Coilcraft 0402HP datasheet, Doc 526-1/-2, rev 12/20/23 | https://www.coilcraft.com/pdfs/0402hp.pdf | models/raw/coilcraft/0402HP/0402hp.pdf |
| Coilcraft 0402HP SPICE lumped model table, Doc 158, rev 04/29/26 | https://www.coilcraft.com/pdfs/spice_0402hp.pdf | models/raw/coilcraft/0402HP/spice_0402hp.pdf |
| Coilcraft 0402DC datasheet, Doc 1153-1..3, rev 11/09/23 | https://www.coilcraft.com/pdfs/0402dc.pdf | models/raw/coilcraft/0402DC/0402dc.pdf |
| Coilcraft 0402DC SPICE lumped model table, rev 07/28/21 | https://www.coilcraft.com/pdfs/spice_0402dc.pdf | models/raw/coilcraft/0402DC/spice_0402dc.pdf |
| Coilcraft S-parameter zips (s2p per value) | https://www.coilcraft.com/en-us/models/spice (per spice_0402hp.pdf p.1) | NOT DOWNLOADED: Cloudflare 403 on all coilcraft.com HTML pages; needs a browser |
| Murata LQW15AN_00 S-params, 237 s2p, v45 | https://www.murata.com/-/media/webrenewal/tool/sparameter/inductor/v45/lqw15an-00-s-v45.ashx?la=en&cvid=20260803054044000000 (found on https://www.murata.com/en-us/tool/data/sparameterdata/sparameter-inductor) | models/raw/murata/LQW15AN/lqw15an-00-s-v45.zip, extracted to lqw15an-00/ |
| Murata LQW15AN_80 S-params, 296 s2p, v45 | .../lqw15an-80-s-v45.ashx?la=en&cvid=20260803054045000000 | models/raw/murata/LQW15AN/lqw15an-80-s-v45.zip, extracted to lqw15an-80/ |
| Murata LQW15AN_00 reference spec JELF243A_0050AE-01 | https://pim.murata.com/asset/pim4/inductor/JELF243A-0050_PDF_INDUCTOR | models/raw/murata/LQW15AN/JELF243A-0050_PDF_INDUCTOR.pdf |
| Murata LQW15AN_80 reference spec JELF243A_0100K-01 | https://pim.murata.com/asset/pim4/inductor/JELF243A-0100_PDF_INDUCTOR | models/raw/murata/LQW15AN/JELF243A-0100_PDF_INDUCTOR.pdf |

Murata terms (from search-result summary of the S-parameter page): data may not be redistributed without Murata consent and is for electrical simulation use. Do not commit the Murata zips/s2p to the public GitHub repo (the lora-lte-node repo is public; if lna-915 is ever pushed public, gitignore `models/raw/murata/`).

### 2.2 How the s2p files are defined (MODEL FILE header)

`# Hz S RI R 50`, 401 points, 50 MHz (inductors) / 100 MHz (caps) to 20 GHz, header "Parameters are Measured in Series Mode Connection" (a 2-port with the component in series between the ports). To get the component impedance: Z = 2*Z0*(1 - S21)/S21 (this is the standard series-element relation, DERIVED; I verified it recovers L = 10.3 nH at 50 MHz for LQW15AN10NG00, nominal 10 nH). In scikit-rf, the component s2p can be dropped into a network as a series two-port directly.

### 2.3 Murata LQW15AN (wirewound, ceramic core) - the main candidate

- Q (min) is specified only at 250 MHz (1.5-43 nH), 200 MHz (47-68 nH), 150 MHz (72-120 nH), inductance at 100 MHz (DATASHEET, JELF243A_0050AE-01 and JELF243A_0100K-01, test-condition section). There is NO manufacturer Q figure at 900 MHz; the "DERIVED Q @915" column is computed from the s2p (Q = Im(Z)/Re(Z), linearly interpolated to 915 MHz).
- _80 series = lower DCR, higher current, Q min 20-30 at 250 MHz (values 1.3-75 nH per the Mouser listing; spec covers more). _00 series = 1.5-120 nH, Q min 10-30.
- Tolerance codes: B +/-0.1 nH, C +/-0.2 nH, D +/-0.5 nH, G +/-2 %, H +/-3 %, J +/-5 %. Not every tolerance exists for every value; see tables.
- Operating -55 to +125 C. Lifecycle: not verified (some individual P/Ns appear discontinued at distributors per search results, THIRD-PARTY).
- Small-value caution: derived L_eff at 915 MHz for the smallest values deviates strongly from nominal (e.g. 1.5 nH _00 -> 1.21 nH): that is what the model file says, but de-embedding error on such small L is plausible; do not trust <3 nH values better than ~+/-0.3 nH without board-level measurement.

### Murata LQW15AN_00 (DATASHEET JELF243A_0050AE-01 p.1-; Q measured at 250 MHz for 1.5-43 nH)

| L nH | Tol codes (B ±0.1nH, C ±0.2nH, D ±0.5nH, G ±2%, H ±3%, J ±5%) | Q min @250 MHz (DATASHEET) | DCR max Ω | SRF min GHz | Irms mA | DERIVED L_eff @915 MHz nH | DERIVED Q @915 MHz |
|---|---|---|---|---|---|---|---|
| 1.5 | BCD | 10 | 0.03 | 18.0 | 1000 | 1.208 | 65.5 |
| 1.6 | CD | 10 | 0.07 | 17.0 | 750 | 1.240 | 26.0 |
| 1.7 | CD | 10 | 0.10 | 17.0 | 640 | 1.300 | 25.5 |
| 1.8 | CD | 10 | 0.16 | 16.0 | 460 | 1.415 | 24.3 |
| 2.4 | BCD | 20 | 0.05 | 15.0 | 850 | 2.066 | 60.8 |
| 2.5 | BCD | 20 | 0.05 | 15.0 | 850 | 2.202 | 51.5 |
| 2.6 | BCD | 20 | 0.05 | 15.0 | 850 | 2.126 | 49.1 |
| 2.7 | BCD | 20 | 0.05 | 15.0 | 850 | 2.376 | 58.9 |
| 2.8 | BCD | 20 | 0.05 | 15.0 | 850 | 2.313 | 47.0 |
| 2.9 | BCD | 20 | 0.07 | 15.0 | 750 | 2.581 | 50.5 |
| 3.0 | BCD | 20 | 0.07 | 15.0 | 750 | 2.606 | 68.8 |
| 3.1 | BCD | 20 | 0.13 | 14.0 | 570 | 2.617 | 34.5 |
| 3.2 | BCD | 15 | 0.17 | 14.0 | 500 | 2.740 | 31.6 |
| 3.9 | BCD | 25 | 0.07 | 10.0 | 750 | 3.525 | 58.4 |
| 4.1 | BCD | 25 | 0.07 | 10.0 | 750 | 3.722 | 55.7 |
| 4.3 | BCD | 25 | 0.07 | 10.0 | 750 | 3.957 | 55.5 |
| 4.4 | BCD | 25 | 0.07 | 8.0 | 750 | 3.881 | 48.6 |
| 4.5 | BCD | 25 | 0.07 | 8.0 | 750 | 3.936 | 53.8 |
| 4.6 | BCD | 25 | 0.07 | 8.0 | 750 | 4.223 | 47.0 |
| 4.7 | BCD | 25 | 0.07 | 8.0 | 750 | 4.303 | 51.9 |
| 4.8 | BCD | 25 | 0.07 | 8.0 | 750 | 4.307 | 57.6 |
| 4.9 | BCD | 25 | 0.12 | 8.0 | 600 | 4.359 | 49.2 |
| 5.0 | BCD | 25 | 0.12 | 8.0 | 600 | 4.474 | 48.8 |
| 5.1 | BCD | 25 | 0.12 | 8.0 | 600 | 4.690 | 49.8 |
| 5.8 | BCD | 25 | 0.09 | 8.0 | 700 | 5.402 | 47.7 |
| 6.2 | BCD | 25 | 0.09 | 8.0 | 700 | 5.751 | 59.7 |
| 6.3 | BCD | 25 | 0.09 | 6.0 | 700 | 5.835 | 82.6 |
| 6.4 | BCD | 25 | 0.09 | 6.0 | 700 | 5.835 | 68.9 |
| 6.5 | BCD | 25 | 0.09 | 6.0 | 700 | 5.881 | 54.1 |
| 6.6 | BCD | 25 | 0.09 | 6.0 | 700 | 5.937 | 55.7 |
| 6.7 | BCD | 25 | 0.09 | 6.0 | 700 | 6.104 | 54.4 |
| 6.8 | GHJ | 25 | 0.09 | 6.0 | 700 | 6.300 | 55.1 |
| 6.9 | GHJ | 25 | 0.13 | 6.0 | 570 | 6.558 | 47.3 |
| 7.0 | GHJ | 25 | 0.13 | 6.0 | 570 | 6.551 | 50.0 |
| 7.1 | GHJ | 25 | 0.13 | 6.0 | 570 | 6.705 | 51.7 |
| 7.2 | GHJ | 25 | 0.13 | 6.0 | 570 | 6.698 | 50.4 |
| 7.3 | GHJ | 25 | 0.13 | 6.0 | 570 | 6.917 | 53.4 |
| 7.5 | GHJ | 25 | 0.13 | 6.0 | 570 | 7.035 | 56.1 |
| 8.2 | GHJ | 25 | 0.14 | 5.5 | 540 | 7.749 | 58.1 |
| 8.6 | GHJ | 25 | 0.14 | 5.5 | 540 | 8.028 | 51.4 |
| 8.7 | GHJ | 25 | 0.14 | 5.5 | 540 | 8.492 | 64.5 |
| 8.8 | GHJ | 25 | 0.14 | 5.5 | 540 | 8.174 | 53.9 |
| 8.9 | GHJ | 25 | 0.14 | 5.5 | 540 | 8.354 | 52.9 |
| 9.0 | GHJ | 25 | 0.14 | 5.5 | 540 | 8.363 | 52.9 |
| 9.1 | GHJ | 25 | 0.14 | 5.5 | 540 | 9.078 | 57.5 |
| 9.2 | GHJ | 25 | 0.14 | 5.5 | 540 | 8.600 | 53.9 |
| 9.3 | GHJ | 25 | 0.14 | 5.5 | 540 | 8.977 | 52.0 |
| 9.4 | GHJ | 25 | 0.14 | 5.5 | 540 | 8.972 | 52.1 |
| 9.5 | GHJ | 25 | 0.14 | 5.5 | 540 | 9.103 | 65.8 |
| 9.6 | GHJ | 25 | 0.14 | 5.5 | 540 | 8.987 | 52.0 |
| 9.7 | GHJ | 25 | 0.14 | 5.5 | 540 | 8.999 | 51.9 |
| 9.8 | GHJ | 25 | 0.14 | 5.5 | 540 | 9.443 | 49.9 |
| 9.9 | GHJ | 25 | 0.14 | 5.5 | 540 | 9.465 | 53.5 |
| 10 | GHJ | 25 | 0.17 | 5.5 | 500 | 9.994 | 52.7 |
| 11 | GHJ | 30 | 0.14 | 5.5 | 500 | 10.380 | 53.8 |
| 12 | GHJ | 30 | 0.14 | 5.5 | 500 | 11.537 | 57.8 |
| 13 | GHJ | 25 | 0.21 | 5.0 | 430 | 12.609 | 56.5 |
| 15 | GHJ | 30 | 0.16 | 5.0 | 460 | 14.550 | 51.7 |
| 16 | GHJ | 25 | 0.24 | 4.5 | 370 | 15.672 | 50.5 |
| 18 | GHJ | 25 | 0.27 | 4.5 | 370 | 17.601 | 47.7 |
| 19 | GHJ | 25 | 0.27 | 4.5 | 370 | 18.928 | 50.4 |
| 20 | GHJ | 25 | 0.27 | 4.0 | 370 | 20.190 | 49.7 |
| 22 | GHJ | 25 | 0.30 | 4.0 | 310 | 21.524 | 49.8 |
| 23 | GHJ | 25 | 0.30 | 3.8 | 310 | 23.185 | 50.8 |
| 24 | GHJ | 25 | 0.52 | 3.5 | 280 | 23.221 | 49.6 |
| 27 | GHJ | 25 | 0.52 | 3.5 | 280 | 27.991 | 45.5 |
| 30 | GHJ | 25 | 0.58 | 3.3 | 270 | 29.838 | 49.4 |
| 33 | GHJ | 25 | 0.63 | 3.2 | 260 | 32.410 | 49.8 |
| 36 | GHJ | 25 | 0.63 | 3.1 | 260 | 36.021 | 51.2 |
| 39 | GHJ | 25 | 0.70 | 3.0 | 250 | 38.171 | 51.3 |
| 40 | GHJ | 25 | 0.70 | 3.0 | 250 | 39.018 | 49.4 |
| 43 | GHJ | 25 | 0.70 | 3.0 | 250 | 43.624 | 46.7 |
| 47 | GHJ | 25 | 1.08 | 2.9 | 210 | 45.892 | 51.6 |
| 51 | GHJ | 25 | 1.08 | 2.85 | 210 | 49.842 | 48.0 |
| 56 | GHJ | 25 | 1.17 | 2.8 | 200 | 58.884 | 44.8 |
| 62 | GHJ | 20 | 1.82 | 2.6 | 145 | 62.470 | 47.2 |
| 68 | GJ | 20 | 1.96 | 2.5 | 140 | 69.998 | 47.6 |
| 72 | GJ | 20 | 2.10 | 2.5 | 135 | 73.768 | 51.3 |
| 75 | GJ | 20 | 2.10 | 2.4 | 135 | 76.930 | 44.3 |
| 82 | GJ | 20 | 2.24 | 2.3 | 130 | 84.163 | 44.1 |
| 91 | GJ | 20 | 2.38 | 2.1 | 125 | 96.205 | 43.8 |
| 100 | J | 20 | 2.52 | 1.5 | 120 | 115.778 | 27.9 |
| 120 | J | 20 | 2.66 | 1.0 | 110 | 157.047 | 20.2 |

### Murata LQW15AN_80 (DATASHEET JELF243A_0100K-01; Q measured at 250 MHz for 1.3-43 nH)

| L nH | Tol codes (B ±0.1nH, C ±0.2nH, D ±0.5nH, G ±2%, H ±3%, J ±5%) | Q min @250 MHz (DATASHEET) | DCR max Ω | SRF min GHz | Irms mA | DERIVED L_eff @915 MHz nH | DERIVED Q @915 MHz |
|---|---|---|---|---|---|---|---|
| 1.3 | CD | 20 | 0.012 | 18.0 | 3150 | 0.950 | 109.6 |
| 1.5 | CD | 20 | 0.028 | 18.0 | 2100 | 1.194 | 57.9 |
| 1.6 | CD | 20 | 0.045 | 18.0 | 1450 | 1.265 | 52.9 |
| 1.7 | CD | 20 | 0.065 | 18.0 | 1150 | 1.204 | 44.9 |
| 2.2 | BCDG | 30 | 0.022 | 15.5 | 2530 | 1.926 | 82.7 |
| 2.3 | BCDG | 30 | 0.022 | 15.5 | 2530 | 2.074 | 85.6 |
| 2.4 | BCDG | 30 | 0.022 | 15.5 | 2530 | 2.170 | 74.1 |
| 2.5 | BCDG | 30 | 0.030 | 15.5 | 2100 | 2.272 | 71.3 |
| 2.6 | BCDG | 30 | 0.035 | 14.5 | 1950 | 2.311 | 68.3 |
| 2.7 | BCDG | 28 | 0.047 | 14.0 | 1500 | 2.423 | 69.7 |
| 2.8 | BCDG | 27 | 0.047 | 13.5 | 1500 | 2.491 | 55.2 |
| 2.9 | BCDG | 25 | 0.047 | 12.5 | 1500 | 2.613 | 55.3 |
| 3.0 | BCDG | 20 | 0.063 | 12.5 | 1350 | 2.803 | 54.3 |
| 3.3 | BCDG | 30 | 0.030 | 14.0 | 2000 | 3.011 | 77.7 |
| 3.4 | BCDG | 30 | 0.030 | 10.0 | 1950 | 3.038 | 78.3 |
| 3.5 | BCDG | 30 | 0.030 | 10.0 | 1950 | 3.111 | 77.5 |
| 3.6 | BCDG | 30 | 0.030 | 10.0 | 1950 | 3.432 | 82.3 |
| 3.7 | BCDG | 35 | 0.030 | 10.0 | 1950 | 3.485 | 77.9 |
| 3.8 | BCDG | 35 | 0.030 | 10.0 | 1950 | 3.543 | 68.8 |
| 3.9 | BCDG | 35 | 0.030 | 10.0 | 1950 | 3.684 | 74.9 |
| 4.0 | BCDG | 30 | 0.030 | 10.0 | 1950 | 3.754 | 70.1 |
| 4.1 | BCDG | 30 | 0.044 | 9.6 | 1800 | 3.809 | 68.6 |
| 4.2 | BCDG | 30 | 0.044 | 9.6 | 1800 | 3.901 | 70.0 |
| 4.3 | BCDG | 32 | 0.044 | 9.6 | 1800 | 3.991 | 70.4 |
| 4.4 | BCDG | 34 | 0.052 | 9.6 | 1600 | 4.057 | 61.2 |
| 4.5 | BCDG | 34 | 0.060 | 9.6 | 1450 | 4.228 | 61.6 |
| 4.6 | BCDG | 32 | 0.060 | 9.6 | 1450 | 4.270 | 63.2 |
| 4.7 | BCDG | 31 | 0.071 | 8.0 | 1200 | 4.295 | 58.2 |
| 4.8 | BCDG | 30 | 0.071 | 8.0 | 1200 | 4.326 | 57.7 |
| 4.9 | BCDG | 27 | 0.071 | 8.0 | 1200 | 4.419 | 55.0 |
| 5.0 | BCDG | 32 | 0.040 | 10.0 | 1770 | 4.710 | 68.6 |
| 5.1 | BCDG | 35 | 0.040 | 8.0 | 1770 | 4.838 | 69.7 |
| 5.2 | BCDG | 35 | 0.040 | 8.0 | 1770 | 4.948 | 68.9 |
| 5.3 | BCDG | 35 | 0.040 | 8.0 | 1770 | 4.964 | 67.1 |
| 5.4 | BCDG | 35 | 0.040 | 8.0 | 1770 | 4.954 | 67.7 |
| 5.5 | BCDG | 35 | 0.040 | 8.0 | 1770 | 5.293 | 71.1 |
| 5.6 | BCDG | 35 | 0.040 | 8.0 | 1770 | 5.190 | 67.4 |
| 5.7 | BCDG | 30 | 0.040 | 8.0 | 1770 | 5.498 | 57.6 |
| 5.8 | BCDG | 30 | 0.040 | 8.0 | 1770 | 5.243 | 64.1 |
| 5.9 | BCDG | 30 | 0.040 | 8.0 | 1770 | 5.535 | 67.3 |
| 6.0 | BCDG | 32 | 0.056 | 8.0 | 1600 | 5.732 | 64.8 |
| 6.1 | BCDG | 32 | 0.056 | 8.0 | 1600 | 5.768 | 67.0 |
| 6.2 | BCDG | 33 | 0.056 | 8.0 | 1600 | 5.749 | 58.0 |
| 6.3 | GJ | 32 | 0.057 | 7.8 | 1600 | 5.825 | 60.8 |
| 6.4 | GJ | 33 | 0.065 | 7.0 | 1380 | 6.002 | 62.0 |
| 6.5 | GJ | 32 | 0.065 | 7.0 | 1380 | 6.137 | 61.3 |
| 6.6 | GJ | 30 | 0.078 | 7.0 | 1280 | 6.304 | 62.6 |
| 6.7 | GJ | 30 | 0.078 | 7.0 | 1280 | 6.359 | 56.7 |
| 6.8 | GJ | 30 | 0.068 | 7.0 | 1450 | 6.367 | 61.0 |
| 6.9 | GJ | 32 | 0.069 | 8.5 | 1420 | 6.402 | 60.6 |
| 7.0 | GJ | 33 | 0.069 | 8.0 | 1420 | 6.706 | 60.2 |
| 7.1 | GJ | 32 | 0.069 | 7.0 | 1420 | 6.612 | 61.2 |
| 7.2 | GJ | 32 | 0.050 | 7.0 | 1700 | 6.871 | 64.1 |
| 7.3 | GJ | 32 | 0.050 | 7.0 | 1700 | 6.898 | 65.4 |
| 7.4 | GJ | 30 | 0.050 | 7.0 | 1700 | 7.004 | 62.4 |
| 7.5 | GJ | 35 | 0.050 | 7.0 | 1700 | 7.226 | 61.5 |
| 7.6 | GJ | 30 | 0.050 | 7.0 | 1700 | 7.248 | 62.9 |
| 7.7 | GJ | 30 | 0.050 | 7.0 | 1700 | 7.189 | 60.3 |
| 7.8 | GJ | 30 | 0.050 | 7.0 | 1700 | 7.490 | 62.2 |
| 7.9 | GJ | 30 | 0.050 | 7.0 | 1700 | 7.444 | 63.5 |
| 8.0 | GJ | 30 | 0.050 | 7.0 | 1700 | 7.593 | 59.8 |
| 8.1 | GJ | 32 | 0.069 | 6.5 | 1500 | 7.781 | 57.4 |
| 8.2 | GJ | 32 | 0.069 | 6.5 | 1500 | 8.031 | 59.6 |
| 8.3 | GJ | 32 | 0.069 | 6.5 | 1500 | 7.783 | 55.8 |
| 8.4 | GJ | 32 | 0.069 | 6.5 | 1500 | 7.982 | 56.7 |
| 8.5 | GJ | 32 | 0.069 | 6.5 | 1500 | 8.170 | 56.5 |
| 8.6 | GJ | 31 | 0.070 | 6.5 | 1420 | 8.390 | 60.2 |
| 8.7 | GJ | 31 | 0.070 | 6.5 | 1420 | 8.540 | 57.6 |
| 8.8 | GJ | 31 | 0.070 | 6.5 | 1420 | 8.569 | 59.3 |
| 8.9 | GJ | 31 | 0.070 | 6.5 | 1420 | 8.532 | 58.1 |
| 9.0 | GJ | 30 | 0.070 | 6.5 | 1420 | 8.743 | 57.2 |
| 9.1 | GJ | 32 | 0.080 | 6.5 | 1400 | 8.732 | 54.5 |
| 9.2 | GJ | 32 | 0.081 | 6.0 | 1400 | 8.681 | 57.2 |
| 9.3 | GJ | 34 | 0.081 | 6.0 | 1400 | 8.847 | 56.3 |
| 9.4 | GJ | 33 | 0.081 | 6.0 | 1400 | 9.045 | 59.7 |
| 9.5 | GJ | 32 | 0.081 | 6.0 | 1400 | 9.125 | 61.6 |
| 9.6 | GJ | 33 | 0.081 | 6.0 | 1400 | 9.286 | 58.7 |
| 9.7 | GJ | 33 | 0.081 | 6.0 | 1400 | 9.297 | 58.4 |
| 9.8 | GJ | 34 | 0.081 | 6.0 | 1400 | 9.279 | 59.0 |
| 9.9 | GJ | 32 | 0.081 | 6.0 | 1400 | 9.407 | 57.3 |
| 10 | GJ | 31 | 0.081 | 6.0 | 1400 | 9.629 | 57.9 |
| 11 | GJ | 32 | 0.083 | 6.2 | 1400 | 10.767 | 58.4 |
| 12 | GJ | 30 | 0.093 | 5.2 | 1240 | 11.558 | 56.6 |
| 13 | GJ | 30 | 0.093 | 5.2 | 1240 | 12.490 | 57.4 |
| 14 | GJ | 31 | 0.111 | 5.2 | 1150 | 13.633 | 53.2 |
| 15 | GJ | 31 | 0.114 | 5.5 | 1150 | 14.731 | 54.0 |
| 16 | GJ | 31 | 0.126 | 5.0 | 1000 | 15.545 | 53.3 |
| 17 | GJ | 30 | 0.126 | 5.0 | 1000 | 16.610 | 51.9 |
| 18 | GJ | 30 | 0.130 | 5.2 | 1050 | 17.812 | 50.4 |
| 19 | GJ | 30 | 0.156 | 5.0 | 920 | 18.478 | 50.5 |
| 20 | GJ | 30 | 0.186 | 4.5 | 800 | 19.665 | 49.4 |
| 21 | GJ | 30 | 0.202 | 4.5 | 780 | 20.492 | 48.9 |
| 22 | GJ | 30 | 0.202 | 4.5 | 780 | 21.537 | 47.8 |
| 23 | GJ | 29 | 0.201 | 4.5 | 760 | 22.546 | 47.3 |
| 24 | GJ | 31 | 0.212 | 4.0 | 770 | 24.084 | 45.9 |
| 25 | GJ | 31 | 0.221 | 4.1 | 750 | 24.702 | 46.6 |
| 26 | GJ | 29 | 0.282 | 4.1 | 720 | 25.587 | 45.6 |
| 27 | GJ | 30 | 0.288 | 4.0 | 680 | 27.257 | 43.8 |
| 30 | GJ | 30 | 0.309 | 3.8 | 660 | 29.323 | 43.7 |
| 33 | GJ | 30 | 0.336 | 3.6 | 620 | 33.425 | 42.4 |
| 36 | GJ | 30 | 0.431 | 3.5 | 540 | 36.733 | 40.0 |
| 39 | GJ | 28 | 0.456 | 3.4 | 530 | 38.518 | 39.9 |
| 43 | GJ | 30 | 0.516 | 3.4 | 515 | 44.071 | 37.2 |
| 47 | GJ | 25 | 0.648 | 3.2 | 440 | 47.561 | 35.0 |
| 51 | GJ | 25 | 0.696 | 2.9 | 415 | 52.415 | 33.5 |
| 53 | GJ | 25 | 0.696 | 2.9 | 415 | 53.502 | 32.9 |
| 56 | GJ | 25 | 0.996 | 2.9 | 340 | 58.156 | 31.1 |
| 68 | GJ | 25 | 1.128 | 2.5 | 320 | 68.813 | 28.2 |
| 75 | GJ | 25 | 1.224 | 2.4 | 320 | 79.364 | 25.5 |
(DERIVED Q at 915 MHz for 4.7-22 nH from the s2p: _00 about 48-58, _80 about 48-61.)

### 2.4 Coilcraft 0402HP / 0402HPH (ceramic-core wirewound) and 0402DC

- Datasheet gives L and Q typ AT 900 MHz and 1.7 GHz (DATASHEET), tested with L at 250 MHz (HP) - this is the most directly useful 900 MHz Q data of any series. 0402HP: 54 values 1.0-220 nH (0402HPH for >= 56 nH); stock tolerances G=2 %, H=3 %, J=5 % (bold in the PDF = stocked; which are bold cannot be read from the text extraction). 0402DC: 112 values 0.8-120 nH, 0.1 nH steps 2.8-10 nH, AEC-Q200 grade 1.
- SPICE model topology (read from Doc 158-1 figure p.1): series R2 + RVAR (= k*sqrt(f)) + [ L in parallel with ( C in series with R1 ) ]. The element values were taken from the Doc 158-2 table (MODEL FILE, PDF), and I evaluated the model at 915 MHz (DERIVED). Cross-check against datasheet Q typ @900 MHz: HP agrees within ~0-18 % (3.3 nH: 66 vs 67.7; 10 nH: 62 vs 67.7; 33 nH: 61 vs 72.2); DC model Q is 10-35 % ABOVE the datasheet typical (3.3 nH: 68 vs 92; 10 nH: 77 vs 103). So for design use the datasheet Q typ at 900 MHz, not the model-derived Q, especially for 0402DC. The topology interpretation (R1 in series with C) is mine; if that is wrong the derived Q is wrong.
- Coilcraft SPICE tables cover up to the "upper limit" frequency shown per value (e.g. 0402HP 1-3.9 nH: 14-20 GHz; 0402HPH-R10: 4 GHz).

### Coilcraft 0402HP / 0402HPH (DATASHEET Doc 526-2, Rev 12/20/23, p.2; last two columns DERIVED from Coilcraft SPICE doc 158)

| Part (series-value) | L nH | Tol % avail. | L typ @900 MHz | Q typ @900 MHz | SRF typ GHz | DCR max Ω | Irms mA | DERIVED L_eff @915 nH | DERIVED Q @915 (model) |
|---|---|---|---|---|---|---|---|---|---|
| 0402HP-1N0X_R_ | 1.0 | 5 | 0.97 | 46 | 16.0 | 0.030 | 2300 | 1.001 | 48.1 |
| 0402HP-2N0X_R_ | 2.0 | 5 | 1.96 | 58 | 15.2 | 0.038 | 2100 | 2.007 | 58.9 |
| 0402HP-2N2X_R_ | 2.2 | 5 | 2.17 | 60 | 15.1 | 0.038 | 2100 | 2.206 | 60.3 |
| 0402HP-2N4X_R_ | 2.4 | 5,3,2 | 2.37 | 60 | 14.0 | 0.042 | 2000 | 2.408 | 60.3 |
| 0402HP-2N7X_R_ | 2.7 | 5,3,2 | 2.66 | 62 | 13.0 | 0.085 | 1500 | 2.711 | 61.9 |
| 0402HP-3N3X_R_ | 3.3 | 5,3,2 | 3.26 | 66 | 12.8 | 0.045 | 1700 | 3.312 | 67.7 |
| 0402HP-3N6X_R_ | 3.6 | 5,3,2 | 3.56 | 65 | 11.7 | 0.045 | 1700 | 3.609 | 71.5 |
| 0402HP-3N9X_R_ | 3.9 | 5,3,2 | 3.87 | 64 | 9.50 | 0.045 | 1700 | 3.921 | 66.5 |
| 0402HP-4N3X_R_ | 4.3 | 5,3,2 | 4.26 | 63 | 7.15 | 0.050 | 1600 | 4.330 | 65.6 |
| 0402HP-4N7X_R_ | 4.7 | 5,3,2 | 4.67 | 58 | 6.85 | 0.075 | 1500 | 4.738 | 60.4 |
| 0402HP-5N1X_R_ | 5.1 | 5,3,2 | 5.07 | 54 | 6.80 | 0.125 | 1200 | 5.138 | 54.8 |
| 0402HP-5N6X_R_ | 5.6 | 5,3,2 | 5.56 | 73 | 6.50 | 0.055 | 1600 | 5.633 | 74.9 |
| 0402HP-6N2X_R_ | 6.2 | 5,3,2 | 6.18 | 73 | 5.80 | 0.055 | 1600 | 6.260 | 74.4 |
| 0402HP-6N8X_R_ | 6.8 | 5,3,2 | 6.78 | 68 | 5.80 | 0.070 | 1500 | 6.876 | 71.1 |
| 0402HP-7N5X_R_ | 7.5 | 5,3,2 | 7.49 | 60 | 5.40 | 0.100 | 1400 | 7.596 | 62.5 |
| 0402HP-8N2X_R_ | 8.2 | 5,3,2 | 8.10 | 68 | 5.40 | 0.065 | 1500 | 8.281 | 70.8 |
| 0402HP-8N7X_R_ | 8.7 | 5,3,2 | 8.73 | 66 | 5.00 | 0.070 | 1500 | 8.822 | 72.0 |
| 0402HP-9N0X_R_ | 9.0 | 5,3,2 | 8.99 | 67 | 5.00 | 0.080 | 1400 | 9.106 | 70.6 |
| 0402HP-9N5X_R_ | 9.5 | 5,3,2 | 9.52 | 64 | 4.70 | 0.090 | 1400 | 9.645 | 68.3 |
| 0402HP-10NX_R_ | 10 | 5,3,2 | 9.98 | 62 | 4.70 | 0.110 | 1300 | 10.171 | 67.7 |
| 0402HP-11NX_R_ | 11 | 5,3,2 | 11.0 | 68 | 4.70 | 0.065 | 1400 | 11.171 | 73.4 |
| 0402HP-12NX_R_ | 12 | 5,3,2 | 12.0 | 66 | 4.40 | 0.100 | 1200 | 12.208 | 75.3 |
| 0402HP-13NX_R_ | 13 | 5,3,2 | 13.1 | 62 | 4.20 | 0.155 | 870 | 13.268 | 65.2 |
| 0402HP-15NX_R_ | 15 | 5,3,2 | 15.1 | 62 | 3.90 | 0.115 | 1100 | 15.288 | 67.9 |
| 0402HP-16NX_R_ | 16 | 5,3,2 | 16.2 | 57 | 3.70 | 0.150 | 850 | 16.381 | 62.7 |
| 0402HP-17NX_R_ | 17 | 5,3,2 | 17.2 | 51 | 3.70 | 0.230 | 650 | 17.411 | 55.2 |
| 0402HP-18NX_R_ | 18 | 5,3,2 | 18.2 | 58 | 3.55 | 0.120 | 900 | 18.439 | 60.4 |
| 0402HP-19NX_R_ | 19 | 5,3,2 | 19.2 | 61 | 3.50 | 0.145 | 850 | 19.490 | 70.9 |
| 0402HP-20NX_R_ | 20 | 5,3,2 | 20.3 | 58 | 3.50 | 0.185 | 780 | 20.515 | 63.1 |
| 0402HP-21NX_R_ | 21 | 5,3,2 | 21.3 | 48 | 1.70 | 0.460 | 450 | 21.538 | 67.9 |
| 0402HP-22NX_R_ | 22 | 5,3,2 | 22.3 | 60 | 3.30 | 0.160 | 800 | 22.575 | 62.6 |
| 0402HP-23NX_R_ | 23 | 5,3,2 | 23.3 | 60 | 3.30 | 0.160 | 800 | 23.647 | 64.2 |
| 0402HP-24NX_R_ | 24 | 5,3,2 | 24.5 | 55 | 3.15 | 0.210 | 700 | 24.766 | 63.1 |
| 0402HP-25NX_R_ | 25 | 5,3,2 | 25.5 | 57 | 3.15 | 0.260 | 700 | 25.855 | 65.0 |
| 0402HP-26NX_R_ | 26 | 5,3,2 | 26.6 | 56 | 3.15 | 0.290 | 700 | 26.806 | 62.0 |
| 0402HP-27NX_R_ | 27 | 5,3,2 | 27.3 | 62 | 3.20 | 0.350 | 450 | 27.641 | 68.5 |
| 0402HP-30NX_R_ | 30 | 5,3,2 | 30.8 | 61 | 2.90 | 0.350 | 450 | 31.079 | 72.0 |
| 0402HP-33NX_R_ | 33 | 5,3,2 | 34.0 | 61 | 2.80 | 0.330 | 490 | 34.271 | 72.2 |
| 0402HP-36NX_R_ | 36 | 5,3,2 | 37.1 | 59 | 2.80 | 0.390 | 480 | 37.241 | 66.1 |
| 0402HP-37NX_R_ | 37 | 5,3,2 | 38.2 | 57 | 2.70 | 0.480 | 470 | 38.507 | 64.0 |
| 0402HP-39NX_R_ | 39 | 5,3,2 | 40.5 | 56 | 2.60 | 0.430 | 450 | 40.733 | 76.6 |
| 0402HP-40NX_R_ | 40 | 5,3,2 | 41.3 | 56 | 2.60 | 0.430 | 450 | 41.767 | 69.3 |
| 0402HP-43NX_R_ | 43 | 5,3,2 | 45.0 | 52 | 2.50 | 0.520 | 450 | 45.251 | 65.6 |
| 0402HP-47NX_R_ | 47 | 5,3,2 | 49.0 | 48 | 2.40 | 0.580 | 420 | 49.217 | 59.3 |
| 0402HP-51NX_R_ | 51 | 5,3,2 | 49.1 | 52 | 2.30 | 0.700 | 360 | 54.100 | 60.8 |
| 0402HPH-56NX_R_ | 56 | 5,3,2 | 58.8 | 56 | 2.07 | 0.900 | 330 | 60.598 | 65.5 |
| 0402HPH-68NX_R_ | 68 | 5,3,2 | 72.2 | 56 | 1.84 | 1.00 | 320 | 73.806 | 64.4 |
| 0402HPH-82NX_R_ | 82 | 5,3,2 | 89.7 | 52 | 1.75 | 1.10 | 315 | 90.593 | 60.7 |
| 0402HPH-R10X_R_ | 100 | 5,3,2 | – | – | 1.58 | 1.20 | 310 | 114.798 | 67.1 |
| 0402HPH-R12X_R_ | 120 | 5,3,2 | – | – | 1.25 | 1.20 | 310 | 141.295 | 69.5 |
| 0402HPH-R15X_R_ | 150 | 5,3,2 | – | – | 1.14 | 2.0 | 240 | 188.265 | 68.3 |
| 0402HPH-R16X_R_ | 160 | 5,3,2 | – | – | 1.65 | 2.0 | 240 | 201.569 | 74.3 |
| 0402HPH-R18X_R_ | 180 | 5,3,2 | – | – | 1.08 | 2.1 | 240 | 238.063 | 72.2 |
| 0402HPH-R22X_R_ | 220 | 5,3,2 | – | – | 0.96 | 3.1 | 160 | 300.974 | 81.5 |

Values >= 100 nH (0402HPH-R10 ... R22) have no L/Q at 900 MHz in the datasheet (SRF 0.96-1.58 GHz): not usable at 915 MHz.

### Coilcraft 0402DC (DATASHEET Doc 1153, Rev 11/09/23, pp.2-4; last two columns DERIVED from Coilcraft SPICE doc, Rev 07/28/21)

Values listed are those my text extraction parsed; the datasheet has 112 values (0.8-120 nH incl. 0.1 nH steps 2.8-10 nH). See the PDF for any value not shown.

| Part | L nH | Tol % | Q typ @900 | Q typ @1.7G | SRF typ GHz | DCR max mΩ | Irms 25C mA | DERIVED L_eff @915 nH | DERIVED Q @915 (model) |
|---|---|---|---|---|---|---|---|---|---|
| 0402DC-N80X_R_ | 0.8 | 5 | 54 | 62 | 28.80 | 25.0 | 2800 | - | - |
| 0402DC-N90X_R_ | 0.9 | 5 | 42 | 65 | 27.00 | 30.0 | 2300 | - | - |
| 0402DC-1N0X_R_ | 1.0 | 5 | 41 | 66 | 26.20 | 45.0 | 1700 | 1.001 | 47.5 |
| 0402DC-1N2X_R_ | 1.2 | 5 | 27 | 40 | 25.20 | 125.0 | 980 | 1.201 | 26.4 |
| 0402DC-1N7X_R_ | 1.7 | 5 | 62 | 82 | 18.00 | 35.0 | 2100 | 1.702 | 78.9 |
| 0402DC-1N8X_R_ | 1.8 | 5 | 63 | 81 | 17.00 | 35.0 | 2100 | 1.803 | 74.5 |
| 0402DC-1N9X_R_ | 1.9 | 5 | 63 | 103 | 16.80 | 35.0 | 2000 | 1.903 | 77.8 |
| 0402DC-2N0X_R_ | 2.0 | 5,3 | 60 | 93 | 15.60 | 35.0 | 2000 | 2.003 | 70.1 |
| 0402DC-2N1X_R_ | 2.1 | 5,3 | 47 | 72 | 15.80 | 48.0 | 1700 | 2.104 | 53.6 |
| 0402DC-2N2X_R_ | 2.2 | 5,3 | 43 | 65 | 16.00 | 90.0 | 1200 | 2.204 | 48.9 |
| 0402DC-2N3X_R_ | 2.3 | 5,3 | 43 | 64 | 15.80 | 110.0 | 1000 | 2.304 | 45.2 |
| 0402DC-2N4X_R_ | 2.4 | 5,3 | 40 | 60 | 16.10 | 170.0 | 850 | 2.404 | 40.0 |
| 0402DC-2N5X_R_ | 2.5 | 5,3 | 31 | 45 | 16.00 | 210.0 | 750 | 2.505 | 31.2 |
| 0402DC-2N8X_R_ | 2.8 | 5,3 | 57 | 86 | 16.80 | 37.0 | 2100 | 2.807 | 72.7 |
| 0402DC-2N9X_R_ | 2.9 | 5,3 | 59 | 89 | 16.29 | 37.0 | 2100 | 2.907 | 72.1 |
| 0402DC-3N0X_R_ | 3.0 | 5,3,2 | 61 | 92 | 15.78 | 37.0 | 2100 | 3.009 | 85.5 |
| 0402DC-3N1X_R_ | 3.1 | 5,3,2 | 63 | 100 | 15.26 | 37.0 | 2100 | 3.108 | 80.2 |
| 0402DC-3N2X_R_ | 3.2 | 5,3,2 | 65 | 108 | 14.75 | 37.0 | 2100 | 3.212 | 88.1 |
| 0402DC-3N3X_R_ | 3.3 | 5,3,2 | 68 | 116 | 14.24 | 37.0 | 2100 | 3.313 | 92.1 |
| 0402DC-3N4X_R_ | 3.4 | 5,3,2 | 66 | 108 | 13.73 | 46.0 | 2050 | 3.413 | 88.3 |
| 0402DC-3N5X_R_ | 3.5 | 5,3,2 | 67 | 110 | 13.71 | 46.0 | 2050 | 3.516 | 89.3 |
| 0402DC-3N6X_R_ | 3.6 | 5,3,2 | 68 | 112 | 13.45 | 46.0 | 2050 | 3.613 | 88.0 |
| 0402DC-3N7X_R_ | 3.7 | 5,3,2 | 68 | 112 | 13.18 | 46.0 | 2050 | 3.720 | 91.8 |
| 0402DC-3N8X_R_ | 3.8 | 5,3,2 | 69 | 113 | 12.92 | 46.0 | 2050 | 3.817 | 95.6 |
| 0402DC-3N9X_R_ | 3.9 | 5,3,2 | 69 | 114 | 12.65 | 46.0 | 2050 | 3.922 | 92.6 |
| 0402DC-4N0X_R_ | 4.0 | 5,3,2 | 70 | 114 | 12.39 | 46.0 | 2050 | 4.022 | 93.8 |
| 0402DC-4N1X_R_ | 4.1 | 5,3,2 | 71 | 115 | 12.13 | 46.0 | 2050 | 4.128 | 93.0 |
| 0402DC-4N2X_R_ | 4.2 | 5,3,2 | 71 | 116 | 11.87 | 46.0 | 2050 | 4.234 | 95.8 |
| 0402DC-4N3X_R_ | 4.3 | 5,3,2 | 62 | 100 | 13.80 | 48.0 | 1850 | 4.320 | 83.7 |
| 0402DC-4N4X_R_ | 4.4 | 5,3,2 | 64 | 102 | 13.55 | 48.0 | 1850 | 4.416 | 88.8 |
| 0402DC-4N5X_R_ | 4.5 | 5,3,2 | 65 | 104 | 13.28 | 48.0 | 1850 | 4.520 | 86.4 |
| 0402DC-4N6X_R_ | 4.6 | 5,3,2 | 66 | 106 | 13.00 | 48.0 | 1850 | 4.621 | 88.3 |
| 0402DC-4N7X_R_ | 4.7 | 5,3,2 | 67 | 108 | 12.70 | 48.0 | 1850 | 4.726 | 94.4 |
| 0402DC-4N8X_R_ | 4.8 | 5,3,2 | 67 | 109 | 12.45 | 48.0 | 1850 | 4.827 | 91.3 |
| 0402DC-4N9X_R_ | 4.9 | 5,3,2 | 67 | 110 | 12.30 | 48.0 | 1850 | 4.927 | 92.7 |
| 0402DC-5N0X_R_ | 5.0 | 5,3,2 | 68 | 111 | 12.15 | 48.0 | 1850 | 5.033 | 95.5 |
| 0402DC-5N1X_R_ | 5.1 | 5,3,2 | 68 | 111 | 12.00 | 48.0 | 1850 | 5.134 | 93.8 |
| 0402DC-5N2X_R_ | 5.2 | 5,3,2 | 68 | 112 | 11.90 | 48.0 | 1850 | 5.235 | 97.8 |
| 0402DC-5N3X_R_ | 5.3 | 5,3,2 | 67 | 110 | 11.90 | 57.0 | 1800 | 5.335 | 89.3 |
| 0402DC-5N4X_R_ | 5.4 | 5,3,2 | 68 | 111 | 11.60 | 57.0 | 1800 | 5.430 | 90.1 |
| 0402DC-5N5X_R_ | 5.5 | 5,3,2 | 68 | 111 | 11.30 | 57.0 | 1800 | 5.537 | 97.6 |
| 0402DC-5N6X_R_ | 5.6 | 5,3,2 | 69 | 112 | 11.00 | 57.0 | 1800 | 5.638 | 91.7 |
| 0402DC-5N7X_R_ | 5.7 | 5,3,2 | 69 | 112 | 12.70 | 57.0 | 1800 | 5.739 | 91.6 |
| 0402DC-5N8X_R_ | 5.8 | 5,3,2 | 70 | 112 | 12.40 | 57.0 | 1800 | 5.848 | 100.7 |
| 0402DC-5N9X_R_ | 5.9 | 5,3,2 | 70 | 112 | 12.10 | 57.0 | 1800 | 5.948 | 100.6 |
| 0402DC-6N0X_R_ | 6.0 | 5,3,2 | 71 | 112 | 9.80 | 57.0 | 1800 | 6.048 | 105.9 |
| 0402DC-6N1X_R_ | 6.1 | 5,3,2 | 71 | 112 | 9.50 | 57.0 | 1800 | 6.161 | 78.4 |
| 0402DC-6N2X_R_ | 6.2 | 5,3,2 | 71 | 112 | 9.20 | 57.0 | 1800 | 6.260 | 94.6 |
| 0402DC-6N3X_R_ | 6.3 | 5,3,2 | 72 | 113 | 8.90 | 57.0 | 1800 | 6.364 | 98.6 |
| 0402DC-6N4X_R_ | 6.4 | 5,3,2 | 73 | 113 | 8.60 | 57.0 | 1800 | 6.472 | 90.7 |
| 0402DC-6N5X_R_ | 6.5 | 5,3,2 | 73 | 114 | 8.30 | 57.0 | 1800 | 6.594 | 98.2 |
| 0402DC-6N6X_R_ | 6.6 | 5,3,2 | 68 | 109 | 10.65 | 63.0 | 1650 | 6.644 | 83.3 |
| 0402DC-6N7X_R_ | 6.7 | 5,3,2 | 69 | 109 | 10.40 | 63.0 | 1650 | 6.746 | 85.6 |
| 0402DC-6N8X_R_ | 6.8 | 5,3,2 | 69 | 110 | 10.15 | 63.0 | 1650 | 6.860 | 88.3 |
| 0402DC-6N9X_R_ | 6.9 | 5,3,2 | 69 | 110 | 9.90 | 63.0 | 1650 | 6.956 | 89.6 |
| 0402DC-7N0X_R_ | 7.0 | 5,3,2 | 69 | 110 | 9.65 | 63.0 | 1650 | 7.057 | 87.1 |
| 0402DC-7N1X_R_ | 7.1 | 5,3,2 | 69 | 110 | 9.40 | 63.0 | 1650 | 7.163 | 89.5 |
| 0402DC-7N2X_R_ | 7.2 | 5,3,2 | 70 | 111 | 9.15 | 63.0 | 1650 | 7.286 | 91.6 |
| 0402DC-7N3X_R_ | 7.3 | 5,3,2 | 70 | 111 | 8.90 | 63.0 | 1650 | 7.387 | 93.3 |
| 0402DC-7N4X_R_ | 7.4 | 5,3,2 | 70 | 111 | 8.65 | 63.0 | 1650 | 7.488 | 90.6 |
| 0402DC-7N5X_R_ | 7.5 | 5,3,2 | 71 | 112 | 8.40 | 63.0 | 1650 | 7.589 | 91.8 |
| 0402DC-7N6X_R_ | 7.6 | 5,3,2 | 72 | 113 | 8.15 | 63.0 | 1650 | 7.691 | 94.2 |
| 0402DC-7N7X_R_ | 7.7 | 5,3,2 | 70 | 109 | 9.00 | 70.0 | 1600 | 7.792 | 87.4 |
| 0402DC-7N8X_R_ | 7.8 | 5,3,2 | 70 | 110 | 8.87 | 70.0 | 1600 | 7.893 | 90.1 |
| 0402DC-7N9X_R_ | 7.9 | 5,3,2 | 71 | 110 | 8.74 | 70.0 | 1600 | 7.994 | 90.2 |
| 0402DC-8N0X_R_ | 8.0 | 5,3,2 | 71 | 111 | 8.60 | 70.0 | 1600 | 8.116 | 92.6 |
| 0402DC-8N1X_R_ | 8.1 | 5,3,2 | 71 | 112 | 8.47 | 70.0 | 1600 | 8.197 | 89.3 |
| 0402DC-8N2X_R_ | 8.2 | 5,3,2 | 72 | 113 | 8.33 | 70.0 | 1600 | 8.298 | 92.5 |
| 0402DC-8N3X_R_ | 8.3 | 5,3,2 | 72 | 113 | 8.21 | 70.0 | 1600 | 8.399 | 90.4 |
| 0402DC-8N4X_R_ | 8.4 | 5,3,2 | 72 | 114 | 8.07 | 70.0 | 1600 | 8.521 | 95.0 |
| 0402DC-8N5X_R_ | 8.5 | 5,3,2 | 73 | 115 | 7.94 | 70.0 | 1600 | 8.623 | 95.0 |
| 0402DC-8N6X_R_ | 8.6 | 5,3,2 | 73 | 115 | 7.81 | 70.0 | 1600 | 8.724 | 95.0 |
| 0402DC-8N7X_R_ | 8.7 | 5,3,2 | 73 | 116 | 7.68 | 70.0 | 1600 | 8.826 | 96.1 |
| 0402DC-8N8X_R_ | 8.8 | 5,3,2 | 74 | 116 | 7.54 | 70.0 | 1600 | 8.927 | 94.1 |
| 0402DC-8N9X_R_ | 8.9 | 5,3,2 | 74 | 117 | 7.41 | 70.0 | 1600 | 9.029 | 96.1 |
| 0402DC-9N0X_R_ | 9.0 | 5,3,2 | 75 | 117 | 7.28 | 70.0 | 1600 | 9.130 | 96.2 |
| 0402DC-9N1X_R_ | 9.1 | 5,3,2 | 75 | 118 | 7.15 | 70.0 | 1600 | 9.260 | 99.7 |
| 0402DC-9N2X_R_ | 9.2 | 5,3,2 | 75 | 118 | 7.01 | 70.0 | 1600 | 9.362 | 99.6 |
| 0402DC-9N3X_R_ | 9.3 | 5,3,2 | 71 | 105 | 8.24 | 73.0 | 1500 | 9.411 | 89.6 |
| 0402DC-9N4X_R_ | 9.4 | 5,3,2 | 72 | 106 | 8.12 | 73.0 | 1400 | 9.536 | 96.5 |
| 0402DC-9N5X_R_ | 9.5 | 5,3,2 | 73 | 108 | 8.00 | 73.0 | 1400 | 9.613 | 96.4 |
| 0402DC-9N6X_R_ | 9.6 | 5,3,2 | 74 | 109 | 7.88 | 73.0 | 1400 | 9.739 | 98.7 |
| 0402DC-9N7X_R_ | 9.7 | 5,3,2 | 75 | 110 | 7.75 | 73.0 | 1400 | 9.840 | 98.7 |
| 0402DC-9N8X_R_ | 9.8 | 5,3,2 | 76 | 112 | 7.63 | 73.0 | 1400 | 9.942 | 100.7 |
| 0402DC-9N9X_R_ | 9.9 | 5,3,2 | 77 | 113 | 7.51 | 73.0 | 1400 | 10.043 | 101.8 |
| 0402DC-10NX_R_ | 10 | 5,3,2 | 77 | 113 | 7.39 | 73.0 | 1500 | 10.145 | 103.3 |
| 0402DC-11NX_R_ | 11 | 5,3,2 | 68 | 100 | 5.28 | 78.2 | 1450 | 11.193 | 90.0 |
| 0402DC-12NX_R_ | 12 | 5,3,2 | 69 | 98 | 6.59 | 81.3 | 1450 | 12.256 | 79.0 |
| 0402DC-15NX_R_ | 15 | 5,3,2 | 70 | 100 | 6.20 | 115.0 | 1200 | 15.320 | 79.9 |
| 0402DC-16NX_R_ | 16 | 5,3,2 | 68 | 97 | 5.95 | 120.0 | 1200 | 16.341 | 78.8 |
| 0402DC-18NX_R_ | 18 | 5,3,2 | 68 | 95 | 5.59 | 137.9 | 1100 | 18.467 | 76.7 |
| 0402DC-20NX_R_ | 20 | 5,3,2 | 67 | 90 | 5.11 | 162.7 | 1000 | 20.631 | 75.5 |
| 0402DC-22NX_R_ | 22 | 5,3,2 | 67 | 88 | 4.95 | 190.0 | 970 | 22.695 | 73.2 |
| 0402DC-23NX_R_ | 23 | 5,3,2 | 68 | 89 | 4.98 | 176.5 | 970 | 23.727 | 75.4 |
| 0402DC-24NX_R_ | 24 | 5,3,2 | 63 | 85 | 4.82 | 185.0 | 960 | 24.921 | 71.2 |
| 0402DC-27NX_R_ | 27 | 5,3,2 | 65 | 83 | 4.52 | 192.9 | 920 | 28.036 | 73.3 |
| 0402DC-30NX_R_ | 30 | 5,3,2 | 62 | 76 | 4.15 | 245 | 810 | 31.408 | 71.2 |
| 0402DC-33NX_R_ | 33 | 5,3,2 | 62 | 76 | 4.18 | 288 | 780 | 34.549 | 70.3 |
| 0402DC-36NX_R_ | 36 | 5,3,2 | 60 | 72 | 4.02 | 320 | 700 | 38.061 | 68.0 |
| 0402DC-39NX_R_ | 39 | 5,3,2 | 60 | 68 | 3.86 | 375 | 670 | 41.232 | 66.9 |
| 0402DC-43NX_R_ | 43 | 5,3,2 | 55 | 54 | 3.82 | 430 | 640 | 45.462 | 66.1 |
| 0402DC-47NX_R_ | 47 | 5,3,2 | 55 | 54 | 3.36 | 427 | 640 | 51.053 | 65.8 |
| 0402DC-51NX_R_ | 51 | 5,3,2 | 55 | 54 | 3.35 | 432 | 620 | 55.388 | 65.6 |
| 0402DC-56NX_R_ | 56 | 5,3,2 | 54 | — | 3.21 | 690 | 460 | 60.781 | 62.4 |
| 0402DC-62NX_R_ | 62 | 5,3,2 | 54 | — | 3.00 | 756 | 440 | 67.191 | 60.4 |
| 0402DC-68NX_R_ | 68 | 5,3,2 | 54 | — | 2.80 | 943 | 400 | 75.649 | 63.3 |
| 0402DC-72NX_R_ | 72 | 5,3,2 | 54 | — | 2.83 | 787 | 430 | 79.784 | 64.6 |
| 0402DC-75NX_R_ | 75 | 5,3,2 | 54 | — | 2.75 | 882 | 410 | 83.094 | 61.8 |
| 0402DC-82NX_R_ | 82 | 5,3,2 | 51 | — | 2.86 | 1057 | 370 | 92.816 | 62.5 |
| 0402DC-91NX_R_ | 91 | 5,3,2 | 48 | — | 2.82 | 1119 | 360 | 103.302 | 59.3 |
| 0402DC-R10X_R_ | 100 | 5,3,2 | 51 | — | 2.38 | 1507 | 310 | 116.342 | 65.2 |
| 0402DC-R12X_R_ | 120 | 5,3,2 | 46 | — | 2.20 | 1600 | 300 | 144.604 | 64.1 |
### 2.5 Murata LQP15MN (thin-film 0402) - NOT RECOMMENDED / data not obtained

- Not present on Murata's S-parameter inductor page (only LQP01HV, LQP02HQ/HV/TN/TQ, LQP03HQ/PN/TG/TN/TQ, LQG15HN/HS, LQW15AN etc. are linked; I grepped the saved page HTML for "LQP15": no hits).
- I could not retrieve a Murata datasheet: pim.murata.com product pages are JavaScript-rendered (empty to WebFetch), and the pim.murata.com asset JELF243C-0019 that came up in search turned out to be LQP02TQ (not LQP15MN) - discarded. THIRD-PARTY search-result snippets (Arrow-sourced sheet, Octopart, Lion Circuits) for LQP15MN10NG02D: 10 nH +/-2 %, Q min 13 @500 MHz, SRF min 4.5 GHz, DCR 1.3 ohm max, 100 mA, -40..85 C, flagged NRND at one distributor. That Q (13) is roughly 4x lower than LQW15AN/0402HP and the part is NRND: not a candidate. The nearest Murata alternatives that DO have S-parameters in the 0402 multilayer family are LQG15HN_02 / LQG15HS_02 (links exist on the same page; I did not download them, and LQG multilayer Q is lower than wirewound).

---------------------------------------------------------------------------

## 3. Capacitors, 0402 (1005 metric), C0G

### 3.1 Files obtained

| What | URL | Local |
|---|---|---|
| Murata GJM S-params v79 (28 MB; GJM02/03/15/18/21...) | https://www.murata.com/-/media/webrenewal/tool/sparameter/mlcc/v79/gjm-s-v79.ashx?la=en-us&cvid=20261005004137000000 (page: https://www.murata.com/en-us/tool/data/sparameterdata/sparameter-mlcc) | models/raw/murata/GJM15/gjm-s-v79.zip; extracted `Temperature_compensating/1005_0402/GJM15*` (392 s2p) to gjm15/ |
| Murata GRM S-params v79 (101 MB) | https://www.murata.com/-/media/webrenewal/tool/sparameter/mlcc/v79/grm-s-v79.ashx?la=en-us&cvid=20261005004143000000 | models/raw/murata/GRM15/grm-s-v79.zip; extracted `Temperature_compensating/1005_0402/GRM15*` (1714 s2p, includes C0G/X-code/U-code variants) to grm15/ (the zip also holds 618 high-K 1005 files, not extracted) |
| GJM1555C1H100JB01 Reference Sheet, catalog dated Apr.15,2026, 29 pp | https://pim.murata.com/asset/pim4/ceramicCapacitorSMD/GJM1555C1H100JB01-01A-EN_PDF_CERAMICCAPACITORSMD | models/raw/murata/GJM15/GJM1555C1H100JB01-01A-EN.pdf |

Folder naming caution: Murata's "0402_01005" folder is metric 0402 = inch 01005 (GJM02xx); "1005_0402" is metric 1005 = inch 0402, which is what GJM15/GRM15 are (1.0 x 0.5 mm). I used the `1005_0402` folders.

s2p header (MODEL FILE, GJM1555C1H100FB01): `Operation Temp=25[degC], DC Bias Voltage=0[V]`, 100 MHz-20 GHz, 401 steps, series-mode connection, `# Hz S RI R 50`.

### 3.2 GJM15 (high-Q C0G, 50 V) vs GRM15 C0G

DATASHEET (GJM1555C1H100JB01 reference sheet): size 1.0 x 0.5 x 0.5 mm; C0G 0+/-30 ppm/C, -55..125 C; Q >= 400 + 20C (C in pF) at 1 MHz; ESR <= 250 mohm at 1.0 +/- 0.2 GHz (series-wide test item 17); reflow only. No ESR-vs-frequency curve is in this sheet (the web "product search" has curves, JS site).

Available value steps in the s2p set (MODEL FILE filenames; tolerance letters: W +/-0.05 pF, B +/-0.1 pF, C +/-0.25 pF, D +/-0.5 pF, F +/-1 %, G +/-2 %, J +/-5 %; R as printed in the files, meaning not confirmed):
- GJM1555C1H (50 V C0G, 119 values): 0.1-0.9 pF in 0.1 pF steps (B, W); 1.0-5.0 pF in 0.1 pF steps (B, C, W); 5.1-9.9 pF in 0.1 pF steps (B, C, D, W); then 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24, 27, 30, 33, 36, 39, 43, 47 pF (F, G, J; 10 pF also R).
- GRM1555C1H (50 V C0G, 152 values): 0.1-9.9 pF in 0.1 pF steps, then 10, 11, 12, 13, 15, 16, 18, 20, 22, 24, 27, 30, 33, 36, 39, 43, ... (E24-like) continuing through the hundreds of pF and, per the file names, up to 10000 pF (high-value file names not sanity-checked against the catalog). GRM15 also has 25 V (1E), 100 V (2A) C0G-type and other temperature codes (X, U) in the 1714-file set.

DERIVED @915 MHz from the s2p (Z = 2*Z0*(1-S21)/S21; C_eff = -1/(w*Im Z); ESR = Re Z; Q = -Im Z/Re Z; SRF = first sign change of Im Z). First file per value was used (tolerance variants are identical models).

| C nom pF | GJM15 C_eff @915 pF | ESR Ω @915 | Q @915 | first Im(Z)=0 GHz (model SRF) | GRM1555C1H C_eff pF | ESR Ω | Q | SRF GHz |
|---|---|---|---|---|---|---|---|---|
| 0.5 | 0.502 | 0.297 | 1167.4 | 13.18 | 0.503 | 0.864 | 400.2 | 10.45 |
| 1 | 1.011 | 0.237 | 726.3 | 8.41 | 1.014 | 0.736 | 233.0 | 7.26 |
| 1.5 | 1.522 | 0.223 | 513.5 | 7.41 | 1.524 | 0.553 | 206.4 | 6.82 |
| 2 | 2.041 | 0.196 | 434.6 | 6.27 | 2.047 | 0.375 | 226.8 | 5.94 |
| 2.2 | 2.251 | 0.175 | 442.1 | 5.97 | 2.257 | 0.375 | 205.7 | 5.67 |
| 2.7 | 2.781 | 0.146 | 429.0 | 5.27 | 2.785 | 0.306 | 204.1 | 5.12 |
| 3.3 | 3.427 | 0.137 | 369.2 | 4.68 | 3.428 | 0.282 | 179.8 | 4.62 |
| 3.9 | 4.061 | 0.134 | 319.7 | 4.53 | 4.066 | 0.241 | 177.6 | 4.30 |
| 4.7 | 4.938 | 0.122 | 288.0 | 4.08 | 4.973 | 0.247 | 141.4 | 3.92 |
| 5.6 | 5.960 | 0.109 | 268.7 | 3.68 | 5.963 | 0.247 | 118.1 | 3.67 |
| 6.8 | 7.344 | 0.109 | 216.4 | 3.33 | 7.338 | 0.245 | 96.6 | 3.38 |
| 8.2 | 8.982 | 0.103 | 188.0 | 3.08 | 8.996 | 0.240 | 80.6 | 3.08 |
| 10 | 11.131 | 0.092 | 169.8 | 2.84 | 11.312 | 0.205 | 75.0 | 2.64 |
| 12 | 13.513 | 0.097 | 133.2 | 2.69 | 13.784 | 0.186 | 67.8 | 2.52 |
| 15 | 17.621 | 0.093 | 105.6 | 2.34 | 18.506 | 0.200 | 46.9 | 2.10 |
| 18 | 21.775 | 0.099 | 81.1 | 2.14 | 23.182 | 0.197 | 38.1 | 1.93 |
| 22 | 27.820 | 0.083 | 75.8 | 1.94 | 30.321 | 0.187 | 30.7 | 1.74 |
| 27 | 37.209 | 0.075 | 62.6 | 1.72 | 40.004 | 0.162 | 26.8 | 1.59 |
| 33 | 49.748 | 0.074 | 47.5 | 1.55 | 54.620 | 0.178 | 17.9 | 1.44 |
| 39 | 62.645 | 0.072 | 38.3 | 1.47 | 71.804 | 0.161 | 15.1 | 1.34 |
| 47 | 84.161 | 0.073 | 28.3 | 1.36 | 100.327 | 0.149 | 11.6 | 1.23 |
Observations (DERIVED): at 915 MHz GJM15 ESR is ~0.07-0.3 ohm, about 2-3x lower than GRM15 C0G. Effective C grows quickly toward the SRF: 22 pF is already 27.8 pF effective (GJM) / 30.3 pF (GRM); 47 pF is 84 pF / 100 pF effective with SRF 1.36 / 1.23 GHz. For DC-block/bypass at 915 MHz keep values <= ~22 pF and model them with the s2p, not as ideal C. Murata series-connection s2p data include the mounting/fixture effects of Murata's test board (not described in the header beyond "series mode connection"); my derived values are only as good as that fixture.

CSVs of the derived data for every file: `models/raw/murata/GJM15/DERIVED_gjm15_915MHz.csv`, `models/raw/murata/GRM15/DERIVED_grm15_TC_915MHz.csv`, `models/raw/murata/LQW15AN/DERIVED_lqw15an-00_915MHz.csv`, `.../DERIVED_lqw15an-80_915MHz.csv`, `models/raw/coilcraft/0402HP/DERIVED_0402hp_model_915MHz.csv`, `models/raw/coilcraft/0402DC/DERIVED_0402dc_model_915MHz.csv` (computed by a script I kept outside models/raw; run with the project .venv python -I).

---------------------------------------------------------------------------

## 4. Edge-launch SMA connectors

KiCad version on this machine: 10.0.5 (`/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/Connector_Coaxial.pretty/`).

### 4.1 Edge-mount footprints that ship in KiCad 10.0.5 Connector_Coaxial.pretty

(Complete list of SMA footprints in that library: Amphenol 132134 family vertical, 132203-12 horizontal, 132289 EdgeMount, 132291 vertical, 901-143 horizontal, 901-144 vertical, BAT Wireless BWSMA-KWE-Z001, Molex 73251-1153 EdgeMount, Molex 73251-2120 EdgeMount, Molex 73251-2200 Horizontal, Samtec SMA-J-P-H-ST-EM1 EdgeMount, Wurth 60312x vertical. Footprint files do not store a board thickness; thickness comes from the source drawing/spec.) NOT in the library: Cinch/Johnson 142-0701-851 / 142-0761-881, Amphenol 132322 / 901-10512-1 / 132357 (no footprint found by those names), Molex 73251-1150 (the 73251-1153 footprint links to the 732511150 sales drawing, same layout family).

Pad geometry read from the .kicad_mod files (MODEL FILE, footprint origin = connector center pin; "pad length" is along the board-edge-normal axis; ground pads exist on both F.Cu and B.Cu, center pin pad on F.Cu only):

| KiCad footprint | Source link in footprint | Center pin pad (W x L, mm) | Ground pads | Other |
|---|---|---|---|---|
| SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount | http://suddendocs.samtec.com/prints/sma-j-p-x-st-em1-mkt.pdf | 1.27 x 3.2 (F.Cu only, mask only - no paste) | 2 x 1.35 x 3.7 on F.Cu and B.Cu at y = +/-2.825 (x offset -0.25) | no through-holes; inner ground-pad gap = 2*(2.825-0.675) = 4.30 |
| SMA_Molex_73251-1153_EdgeMount_Horizontal | https://tools.molex.com/pdm_docs/sd/732511150_sd.pdf | 2.29 x 5.08 (F.Cu) at x = -1.72 | 2 x 2.42 x 5.08 on F.Cu and B.Cu at y = +/-4.38, plus 0.95 x 0.46 pads at x=1.27 and 2 PTH (0.46 mm drill, 0.97 pad) at x=1.72, y = +/-4.38 | wide 2.29 mm center pad |
| SMA_Molex_73251-2120_EdgeMount_Horizontal | http://www.molex.com/pdm_docs/sd/732512120_sd.pdf | 1.78 x 3.69 (roundrect, F.Cu) at x = -0.25 | 2 x 2.665 x 3.69 (F.Cu and B.Cu) at y = +/-3.4925, plus 2 PTH (0.46 drill, 0.97 pad) at x=-2.985, y=+/-3.4925 | |
| SMA_Amphenol_132289_EdgeMount | https://www.amphenolrf.com/library/download/link/link_id/595984/parent/132289/ | 1.5 x 5.08 (F.Cu) | 2 x 1.5 x 5.08 on F.Cu and B.Cu at y = +/-4.25 | amphenolrf.com returns "Access Denied" to curl |

### 4.2 Candidate part data (board thickness / frequency / status)

| Part | Board thickness | Freq / Z0 | Source and label |
|---|---|---|---|
| Samtec SMA-J-P-H-ST-EM1 (-H = 30 uin Au center, 3 uin Au outer) | "Recommended PCB layout - BOARD THICKNESS: 1.57 MM" | 50 ohm, KiCad descr says 0-20 GHz (the Samtec print itself does not state frequency) | DATASHEET: Samtec print SMA-J-P-X-ST-EM1 Rev G, `models/raw/samtec/SMA-J-P-X-ST-EM1/sma-j-p-x-st-em1-mkt.pdf` (1 page) |
| Molex 73251-1150 | 1.60 mm recommended | 18 GHz, 50 ohm, Active (page generated Jul 9 2025) | THIRD-PARTY copy (RS-hosted) of Molex product spec page, `models/raw/molex/73251-1150/` ; Molex's own sales drawing (footprint) unreachable (see 5) |
| Molex 73251-1153 | 1.60 mm | 18 GHz, 50 ohm | same kind of doc, `models/raw/molex/73251-1153/` |
| Molex 73251-1290 ("50 Ohms, SMA Straight") | 1.57 mm | - | `models/raw/molex/73251-1290/` |
| Molex 73251-2123 (sibling of -2120) | 1.57 mm | - | `models/raw/molex/73251-2123/` (73251-2120 itself: 1.57 mm per search-snippet THIRD-PARTY, not verified in a file) |
| Molex 73251-4431 | 1.00 mm (for a 1.0 mm board) | - | `models/raw/molex/73251-4431/` |
| Amphenol 132289 | not verified; distributors describe ".062 in" (THIRD-PARTY search results) | to 18 GHz (distributor) | Amphenol drawing blocked (403) |
| Cinch/Johnson 142-0701-851 (gold) / -856 (nickel) | .062 in (1.57 mm); dims "A" .068 in (1.73), "B" .083 in (2.11) | 0-18 GHz (DATASHEET table) | Johnson Components catalog PDF (created 2002) hosted at Bucknell, `models/raw/cinch-johnson/142-07xx/`; only a 2-dimension table, no PCB land pattern on the page |
| Cinch/Johnson 142-0761-881 | not found | not found | No drawing obtained; Belfuse/Cinch application note URL returned an HTML page (blocked), nothing saved |

### 4.3 Samtec recommended PCB layout (DATASHEET, read from the rendered drawing)

For a 1.57 mm board: center pad 1.27 mm wide; two ground pads, outer-to-outer 7.00 mm, gap between ground pads 4.30 mm (so each ground pad is 1.35 mm wide: DERIVED (7.00-4.30)/2); center pad length 4.20 mm; ground pads extend 0.50 mm further than the center pad (4.70 mm); dimension 0.10 mm from the PCB-edge reference line shown at the pad ends. The drawing text extraction was ambiguous so I read these off the rendered image.

DISCREPANCY to check before layout: the KiCad footprint SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount has center pad length 3.2 mm and ground pad length 3.7 mm (the 0.5 mm difference matches), versus 4.20 / 4.70 mm on the Samtec drawing. Widths and the 4.30 / 7.00 mm lateral dimensions match exactly. I did not resolve whether the drawing's 4.20 includes something the footprint treats differently (the footprint's fab outline puts the board edge ~0.11 mm before the pad start, consistent with the 0.10 mm). Overlay the footprint on the Samtec drawing, or confirm in the sibling project's already-built board, before ordering.

### 4.4 Launch geometry note for the stackup

With JLC04161H-3313 or -2116 stacks the L1-L2 dielectric is 0.099-0.116 mm, so the 50 ohm trace is much narrower than the 1.27 mm Samtec center pad (and 2.29 mm Molex 73251-1153 pad); the transition needs tapering/antipad cutouts in L2 (and L3 under the pad) - see Samtec/Cinch end-launch application notes (not obtained). Both SMA ground-pad pairs sit on L1 and L4 and must be tied with vias to L2/L3.

---------------------------------------------------------------------------

## 5. What failed / needs a browser

| Item | Result |
|---|---|
| coilcraft.com HTML pages incl. S-parameter/model download page | HTTP 403 Cloudflare "Just a moment..." (all variants tried). PDFs under /pdfs/ work. Need a browser to get the Coilcraft s2p zips (https://www.coilcraft.com/en-us/models/spice). Lumped SPICE parameters are available as PDF tables instead. |
| Molex sales drawings (www.molex.com/pdm_docs/sd/..., tools.molex.com) | curl and WebFetch timed out (HTTP/2 error, then no response). Only RS-hosted product-spec pages (no land pattern) obtained. 73251-1150/-2120 land-pattern dimensions come only from the KiCad footprints (derived from Molex drawings by KiCad library authors, not independently verified). |
| Amphenol 132289 drawing | amphenolrf.com: Access Denied. |
| Cinch/Johnson 142-0761-881, Belfuse application note | HTML (blocked) only. |
| Murata LQP15MN datasheet | pim.murata.com product pages JS-only; not on the S-parameter page. |
| JLCPCB 1.0/0.8 mm 4-layer stackup tables | not in static HTML, probably JS tabs. |
| JLCPCB capabilities page | read through WebFetch summarizer only; numbers not saved. |
