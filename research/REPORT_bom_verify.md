# BOM MPN verification, lna-915

Date of checks: 2026-12-28. Rules per research/BRIEF.md. Labels: DATASHEET (manufacturer document), DISTRIBUTOR PAGE (distributor or aggregator listing), DERIVED (computed or decoded by me).

Access notes (what could and could not be read):
- DigiKey pages were read through WebFetch on digikey.co.uk (GBP site, UK warehouse view). digikey.com returned 403 to every client. Stock numbers are therefore DigiKey UK-site numbers and can differ from digikey.com.
- Mouser, Farnell, Newark, RS, Octopart, Future, Nexperia and the Murata product pages were blocked (403, timeout, or JS-only). No Mouser stock was verified for any row. Where Octopart or other sites appear below, the data came from a web-search result snippet only and is flagged "search snippet".
- LCSC C-numbers and stock come from the free jlcsearch API (https://jlcsearch.tscircuit.com/components/list.json?search=<MPN>), which mirrors the LCSC/JLCPCB catalogue. LCSC stock changes daily.
- Downloaded documents were opened only with pdftotext/pdftoppm. Scratch copies are in the session scratchpad, not in models/raw (no vendor model files were needed).

## Summary table

| # | MPN as given | Verdict | Key spec | Lifecycle | Distributor with stock | LCSC | KiCad footprint |
|---|---|---|---|---|---|---|---|
| 1 | GRM155R71C104KA88D | OK, orderable | 0.1 uF, +/-10%, 16 V, X7R, 0402 | DigiKey: Active. Octopart snippet says NRND (not verified) | DigiKey 10,366,611 in stock, 17 wk lead time (DigiKey PN 490-3261-1-ND) | C71629, 1,188,254 | Capacitor_SMD:C_0402_1005Metric (correct) |
| 2 | GRM155R61A105KE15D | **OBSOLETE, change part** | 1 uF, +/-10%, 10 V, X5R, 0402 | DigiKey: Obsolete, "no longer manufactured" | DigiKey: no stock shown | C76999, 225,640 (last-of-stock risk) | Capacitor_SMD:C_0402_1005Metric (correct) |
| 3 | GRM188R61A106KE69D | Exists, but poor sourcing, prefer alternate | 10 uF, +/-10%, 10 V, X5R, 0603 | Murata/DigiKey status field "Active", but DigiKey says "no longer carried"; RS snippet says discontinued | Not stocked at DigiKey; Mouser not verified | C77044, 472,604 | Capacitor_SMD:C_0603_1608Metric (correct) |
| 4 | BLM15PX601SN1D | OK, no change | 600 ohm @100 MHz, +/-25%, **900 mA, 230 mohm max DCR**, 0402 | DigiKey: Active | DigiKey 387,903, 23 wk lead time | C160977, 79,281 | Inductor_SMD:L_0402_1005Metric (no ferrite-specific footprint in std lib; this is the usual choice) |
| 5 | PH1-02-UA (Adam Tech) | OK, valid, active | 1x02, 2.54 mm, vertical, 6.00 mm mating / 3.05 mm tail, 3 A, 250 V | DigiKey: Active | DigiKey 211,488, 18 wk lead time | C5828287, 2,328 | Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical (correct) |
| 6 | KOA RK73H1ETTP#### F codes | Format CORRECT, all 7 values orderable | see section 6 | DigiKey: Active, all 7 | DigiKey, all 7 stocked | see section 6 | Resistor_SMD:R_0402_1005Metric |
| 7 | SMA-J-P-H-ST-EM1 | OK, matches 1.57 mm board (0.03 mm thicker on 1.6 mm) | 50 ohm SMA jack, straight edge-mount, 30 uin Au center contact | DigiKey: Active | DigiKey 61,088, 4 wk lead time; Samtec 101,140 | C5199907, 44 | Connector_Coaxial:SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount (exists in KiCad 10 std lib) |
| 8 | BCM857BS-7-F | OK; pinout below | Matched dual PNP, 45 V, 100 mA, hFE 10% match, VBE 2 mV match | DigiKey: Active | DigiKey 48,529 | C105896, 43,746 | Package_TO_SOT_SMD:SOT-363_SC-70-6 fits |
| 8b | Nexperia BCM857BS,115 (alternate) | Listed, but poor availability | matched PNP pair | DigiKey: Active, 0 stock | DigiKey 0 stock, restock 2,990 on 2027-11-23, 30 wk lead time | C105887, 647 | same SOT-363 |
| 9 | BFP740FH6327XTSA1 | MPN is exactly right, **but part is END OF LIFE** | SiGe:C NPN HBT, TSFP-4-1, 3000/reel | Infineon: "discontinued / END OF LIFE". DigiKey: "Last Time Buy", LTB date 2027-05-15 | DigiKey 11,340 | not found on LCSC (only BFP740H6327, SOT-343, C439776, 200) | No TSFP-4 in KiCad std lib; keep the project's custom Infineon_TSFP-4-1 |

## Per-item detail

### 1. GRM155R71C104KA88D
- DISTRIBUTOR PAGE: DigiKey description "CAP CER 0.1UF 16V X7R 0402", detailed "0.1 uF +/-10% 16V Ceramic Capacitor X7R 0402 (1005 Metric)", status Active, stock 10,366,611, lead time 17 weeks, DigiKey PNs 490-3261-1-ND / -2-ND / -6-ND. https://www.digikey.co.uk/en/products/result?keywords=GRM155R71C104KA88D
- DISTRIBUTOR PAGE: LCSC C71629, 1,188,254 in stock (jlcsearch). https://www.lcsc.com/product-detail/C71629.html
- Search snippet only (not verified by opening): Octopart lists lifecycle NRND, Future Electronics lists Active, Utmel notes Murata suggests GRM033C71C104KE14D as an alternate. https://octopart.com/part/murata/GRM155R71C104KA88D . Treat NRND as a flag to re-check, not a fact. Stock is enormous, so this is fine for a prototype.
- DERIVED (decode of Murata scheme, not re-fetched): GRM, 15 = 0402, R7 = X7R, 1C = 16 V, 104 = 100 nF, K = +/-10%, D = 180 mm paper reel. All consistent with the DigiKey description.

### 2. GRM155R61A105KE15D (WRONG, obsolete)
- DISTRIBUTOR PAGE: DigiKey shows "Obsolete: This product is no longer manufactured." Description "1 uF +/-10% 10V Ceramic Capacitor X5R 0402", DigiKey PN 490-3890-2-ND. https://www.digikey.co.uk/en/products/result?keywords=GRM155R61A105KE15D
- Search snippet: Ciiva lists End of Life; the sibling ME15D (+/-20%) shows EOL on Octopart with LTB 2021-12-31 and last delivery 2022-12-31. https://ciiva.com/m/part/grm155r61a105ke15d-119266 and https://octopart.com/part/murata/GRM155R61A105ME15D
- Also obsolete at DigiKey: Murata GRM155R61C105KE01D (1 uF 16 V X5R 0402). https://www.digikey.co.uk/en/products/detail/murata-electronics/GRM155R61C105KE01D/5027538
- LCSC still shows 225,640 of the old part (C76999), which is leftover stock, not a supply.
- No Murata-named successor was found. **Recommended replacement: Samsung Electro-Mechanics CL05A105KP5NNNC** (1 uF, 10 V, X5R, 0402). DISTRIBUTOR PAGE: DigiKey lists it as Samsung Electro-Mechanics, "CAP CER 1UF 10V X5R 0402", GBP 0.08 each, no stock figure read (DigiKey internal ID 3886734). https://www.digikey.co.uk/en/products/result?keywords=CL05A105KP5NNNC . LCSC C14445, 4,774,411 in stock, description "10V 1uF X5R +/-10% 0402" (jlcsearch). https://www.lcsc.com/product-detail/C14445.html . Tolerance and thickness on the DigiKey page were not shown; the +/-10% comes from the LCSC description. Check the Samsung datasheet for DC-bias derating before sign-off (not done).
- Alternate if a Murata part is mandatory: none verified.

### 3. GRM188R61A106KE69D
- DISTRIBUTOR PAGE: DigiKey shows status "Active" yet also "no longer carried by DigiKey"; description 10 uF +/-10% 10 V X5R 0603, thickness max 0.95 mm, DigiKey PN 490-10474-1-ND. https://www.digikey.co.uk/en/products/detail/murata-electronics/GRM188R61A106KE69D/5026392
- Search snippets: Octopart Production; RS "Discontinued product". Conflicting; unresolved. https://uk.rs-online.com/p/mlccs-multilayer-ceramic-capacitors/1706168
- The +/-20% sibling GRM188R61A106ME69D is DigiKey Active, but 0 stock (4,000 expected 2027-01-25, 17 wk lead). https://www.digikey.co.uk/en/products/result?keywords=GRM188R61A106ME69D
- The "J" packaging variant GRM188R61A106KE69J is also "not normally stocked" at DigiKey. https://www.digikey.co.uk/en/products/result?keywords=GRM188R61A106KE69J
- LCSC C77044 has 472,604 in stock, so JLCPCB assembly is fine today.
- **Recommended for DigiKey/prototype sourcing: Samsung CL10A106KP8NNNC** (10 uF 10 V X5R 0603). DISTRIBUTOR PAGE: DigiKey lists "CAP CER 10UF 10V X5R 0603", GBP 0.15, no stock figure read; LCSC C19702, 7,880,422 in stock, "10V 10uF X5R +/-10% 0603". https://www.digikey.co.uk/en/products/result?keywords=CL10A106KP8NNNC and https://www.lcsc.com/product-detail/C19702.html . Not a change to the schematic value or footprint.
- Decision for caller: keep the Murata MPN if the build goes through JLCPCB/LCSC only; switch to the Samsung part for a DigiKey order.

### 4. BLM15PX601SN1D (correct as given)
- DISTRIBUTOR PAGE: DigiKey: Active, 387,903 in stock, 23 wk lead time, impedance 600 ohm @100 MHz, **rated current 900 mA, DCR 230 mohm max**, 0402 (1.00 x 0.55 mm), series EMIFIL BLM15, power-line type, +/-25% impedance tolerance. https://www.digikey.co.uk/en/products/detail/murata-electronics/BLM15PX601SN1D/4421102
- DISTRIBUTOR PAGE: LCSC C160977, 79,281 in stock, "-55 to +125 C, 230 mohm, 600 ohm@100MHz, 900 mA, +/-25%". https://www.lcsc.com/product-detail/Ferrite-Beads_Murata-Electronics-BLM15PX601SN1D_C160977.html
- Meets the requirement (>= 100 mA, low DCR). No replacement needed. The Murata datasheet itself could not be fetched (ENFA0018.pdf URL returned HTTP 500), so the 900 mA / 230 mohm values are distributor-sourced, not DATASHEET. Not checked: impedance at 915 MHz, which is not 600 ohm (the 600 ohm figure is at 100 MHz only); read the Murata impedance curve before relying on the bead for RF isolation at 915 MHz.
- Note: BLM15PX601SN1D11 (LCSC C882965) is a different ordering code, not needed.

### 5. Adam Tech PH1-02-UA (valid)
- DATASHEET: Adam Tech PH1-XX-UA drawing (released 3/2006): 0.100" [2.54] pitch, 0.025" [0.64] square pin, plastic height 0.098" [2.50], mating pin 0.236" [6.00], tail 0.120" [3.05], PCB hole 0.040" [1.02], PBT glass-reinforced UL94V-0, brass contacts, gold flash over nickel, 3 A, 250 VAC, positions 1 to 40. https://app.adam-tech.com/products/download/data_sheet/201605/ph1-xx-ua-data-sheet.pdf
- DISTRIBUTOR PAGE: DigiKey: Active, 211,488 in stock, 18 wk lead time. https://www.digikey.co.uk/en/products/detail/adam-tech/PH1-02-UA/9830266
- DISTRIBUTOR PAGE: LCSC C5828287, 2,328 in stock (jlcsearch, search term PH1-02-UA). https://www.lcsc.com/product-detail/C5828287.html
- Footprint: PinHeader_1x02_P2.54mm_Vertical is correct (exists in std lib, checked locally in KiCad 10).
- No equivalent part needed. (Samtec TSW-102-07-G-S was not checked; not required.)

### 6. KOA RK73H ordering code format (our format is CORRECT)
DATASHEET: KOA Speer RK73H catalog sheet, page 23, dated 10/26/25, "ordering information" block. https://www.koaspeer.com/pdfs/RK73H.pdf . Worked example in the document: `RK73H 2B T TD 1003 F`.

| Field | Meaning (from the KOA sheet) |
|---|---|
| RK73H | Type: precision 0.5%/1% thick film chip resistor |
| size | 1F=01005, 1H=0201, **1E=0402**, 1J=0603, 2A=0805, 2B=1206, 2E=2010, W2H, W3A, 2H, 3A, W3A2 |
| characteristics | Nil = standard; A = heat shock resistance (only with T termination). Nil for us |
| termination | **T = Sn** (lead-free standard), G = Au (1E, 1J, 2A only, 10 ohm to 1 Mohm, consult factory), L = Sn/Pb |
| packaging | TX 4 mm width 1 mm pitch plastic embossed; TBL to TCM 2 mm pitch press paper; **TPL to TP: 2 mm pitch punch paper**; TD 4 mm pitch punch paper; TE 4 mm pitch plastic embossed |
| value | 3 significant figures plus 1 multiplier digit (4 characters); "R" marks the decimal point for values below 100 ohm |
| tolerance | D = +/-0.5%, **F = +/-1%** |

So `RK73H1ETTP1001F` = RK73H + 1E + T (termination Sn) + TP (2 mm punch paper) + 1001 + F. The "TT" in "1ETTP" is the termination letter T followed by the packaging code TP, not a "TTP" packaging code. The rule used by our generator is right.

DERIVED value decode (3 significant figures x 10^multiplier): 5600 = 560 x 10^0 = 560 ohm; 1001 = 100 x 10^1 = 1 kohm; 9761 = 976 x 10^1 = 9.76 kohm; 4322 = 432 x 10^2 = 43.2 kohm; values below 100 ohm use R: 75R0 = 75 ohm, 91R0 = 91 ohm, 33R0 = 33 ohm.

DATASHEET: RK73H1E 1% range is E24/E96, 10 ohm to 1 Mohm at 100 ppm/K, 0.1 W, 75 V max working. All seven values fall inside this range. 75 and 91 are E24 values, 33 and 560 and 1.0k are E24 values, 9.76k and 43.2k are E96 values (E96 is covered).

Distributor check (DISTRIBUTOR PAGE, DigiKey UK, all Active, 7 wk lead time) and LCSC (jlcsearch):

| MPN | DigiKey stock | DigiKey page | LCSC |
|---|---|---|---|
| RK73H1ETTP5600F (560) | 139,009 | https://www.digikey.co.uk/en/products/result?keywords=RK73H1ETTP5600F | C159995, 3,545 |
| RK73H1ETTP75R0F (75) | 254,229 | https://www.digikey.co.uk/en/products/result?keywords=RK73H1ETTP75R0F | C160004, 5 (effectively none) |
| RK73H1ETTP91R0F (91) | 8,923 | https://www.digikey.co.uk/en/products/result?keywords=RK73H1ETTP91R0F | C316859, 40 |
| RK73H1ETTP33R0F (33) | 827,454 | https://www.digikey.co.uk/en/products/result?keywords=RK73H1ETTP33R0F | C159974, 18 |
| RK73H1ETTP9761F (9.76 k) | 97,676 | https://www.digikey.co.uk/en/products/result?keywords=RK73H1ETTP9761F | not found on LCSC |
| RK73H1ETTP4322F (43.2 k) | 75,688 | https://www.digikey.co.uk/en/products/result?keywords=RK73H1ETTP4322F | C316992, 18,170 |
| RK73H1ETTP1001F (1 k) | 5,704,632 | https://www.digikey.co.uk/en/products/result?keywords=RK73H1ETTP1001F | C131360, 580,252 |

Practical note: if the board is built at JLCPCB/LCSC, the KOA codes for 75, 91, 33 and 9.76k have no usable LCSC stock; order those from DigiKey or substitute another maker's 0402 1% part. Footprint Resistor_SMD:R_0402_1005Metric (exists).

### 7. Samtec SMA-J-P-H-ST-EM1
- DATASHEET: Samtec drawing SMA-J-P-X-ST-EM1-MKT, Revision G: "SMA straight, edge mount jack, 50 ohm". Part key: -J jack, -P PCB termination, -H = 30 uin gold center contact / 3 uin gold outer contact, -ST straight, -EM1 edge mount. Recommended PCB layout box states **"BOARD THICKNESS: 1.57 MM"** (0.062"). PCB layout: 0.84 +/-0.03 mm dimension, 1.27 mm center pad pitch features, 4.30 mm and 7.00 mm layout dimensions. http://suddendocs.samtec.com/prints/sma-j-p-x-st-em1-mkt.pdf
- The suffix "EM1" does not encode board thickness; board thickness is fixed at 1.57 mm for this series (the "H" in the MPN is plating, not thickness). There is no separate 1.6 mm variant in the drawing.
- DERIVED: a 1.6 mm board is 0.03 mm (about 2%) thicker than the 1.57 mm the drawing is laid out for. I would expect this to be fine for a hand- or reflow-soldered edge launch, but I did not find a Samtec tolerance statement. Check the JLCPCB 4-layer 1.6 mm thickness tolerance (not checked) and keep the pad geometry from the drawing.
- DISTRIBUTOR PAGE: DigiKey UK: Active, 61,088 in stock, 101,140 factory stock, 4 wk lead time, DigiKey PN SAM8857-ND. https://www.digikey.co.uk/en/products/detail/samtec-inc/SMA-J-P-H-ST-EM1/2602450
- DISTRIBUTOR PAGE: Samtec product page: "Ships tomorrow 101140 pieces", GBP/USD price from USD 2.783 each at 1 piece, page says "only available to existing customers". https://www.samtec.com/products/sma-j-p-h-st-em1
- DISTRIBUTOR PAGE: LCSC C5199907, 44 in stock (jlcsearch), "20GHz 335V 50 ohm, -65 to +125 C". https://www.lcsc.com/product-detail/C5199907.html
- Footprint: KiCad 10 std lib already has `Connector_Coaxial:SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount` (checked locally; its description cites the same Samtec drawing). Use it.

### 8. Diodes BCM857BS-7-F
- DATASHEET: Diodes BCM857BS, DS37299 Rev. 2-2, June 2023, page 1: "45V matched PNP transistors in SOT363", BVCEO > -45 V, IC = -100 mA, 10% hFE matching, 2 mV VBE matching, marking M3W, orderable BCM857BS-7-F, 7" reel, 3,000/reel. https://www.diodes.com/assets/Datasheets/BCM857BS.pdf
- DATASHEET pin-out (top view, page 1 figure, read from rendered image):

| Pin | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Signal | E1 | B1 | C2 | E2 | B2 | C1 |

  Pins 1-3 run down the left side, 4-6 up the right side (counter-clockwise). Note the collectors are crossed: pin 3 is C2 and pin 6 is C1. Transistor 1 = pins 1, 2, 6; transistor 2 = pins 4, 5, 3. Check that our symbol maps pins this way.
- DATASHEET package: SOT363, E 2.00 to 2.20 mm, E1 1.15 to 1.35 mm, pitch 0.650 BSC; Diodes suggested pad: pitch 0.65, X 0.42, Y 0.60, Y1 2.50 mm, G 1.30 mm (page 4).
- DERIVED footprint check: KiCad `Package_TO_SOT_SMD:SOT-363_SC-70-6` (checked locally) has pads 1-3 on left, 4-6 on right, 0.65 mm pitch, pad 1.025 x 0.35 mm at x = +/-0.8375 mm (overall 2.70 mm, inner gap 0.65 mm). Same pitch, pin numbering and package as SOT363, so it fits. Its land pattern is larger than the Diodes suggested pad (2.70 mm vs 2.50 mm overall, 0.35 mm vs 0.42 mm pad width); acceptable but not identical.
- DISTRIBUTOR PAGE: DigiKey UK: Active, 48,529 in stock. https://www.digikey.co.uk/en/products/detail/diodes-incorporated/BCM857BS-7-F/5768732 . LCSC C105896, 43,746 in stock, https://www.lcsc.com/product-detail/C105896.html
- Alternate Nexperia BCM857BS,115: DISTRIBUTOR PAGE: DigiKey shows "Active" but 0 stock, restocks 2,990 on 2027-11-23 and 10 on 2028-01-03, 30 wk lead time; Nexperia's ratings differ slightly (300 mW, 175 MHz, hFE 200 at 2 mA/5 V). https://www.digikey.co.uk/en/products/detail/nexperia-usa-inc/BCM857BS-115/1232381 . LCSC C105887, 647 in stock. Search snippet: DigiKey UK "nxp-usa-inc" listing marks an older ordering record discontinued; Future Electronics lists Active. Nexperia's own site and datasheet returned 403, so the Nexperia pinout was **not verified**; do not assume it is the same as Diodes. Not a drop-in without checking the Nexperia datasheet.
- Other LCSC listings named plain "BCM857BS" (C20426291, C47435898, C53477667) are third-party clones with different ratings (300 mW); not verified.

### 9. Infineon BFP740FH6327XTSA1 (MPN correct, part is end of life)
- DATASHEET: Infineon BFP740F datasheet, v3.0, 2018-09-26, ordering table: "BFP740F / BFP740FH6327XTSA1, TSFP-4-1, pin configuration 1=B 2=E 3=C 4=E, marking R7s, 3000 pieces/reel". https://www.infineon.com/assets/row/public/documents/30/49/infineon-bfp740f-datasheet-en.pdf . Package drawing: https://www.infineon.com/assets/row/public/documents/30/76/infineon-pg-tsfp-4-1-bfp740fh6327xtsa1-pd-en.pdf
- DISTRIBUTOR PAGE (manufacturer product page): https://www.infineon.com/part/BFP740F . OPN BFP740FH6327XTSA1 (SP000750416) is the only ordering code. Product Status field "discontinued"; page banner "END OF LIFE" and "Please note that this is an end of life product. Explore the product family for available alternatives." Page also lists fT 45 GHz, NFmin 0.45 dB @ 900 MHz, Gmax 28 dB @ 900 MHz, IC max 45 mA, VCEO max 4 V, TSFP-4. No successor named on the page.
- DISTRIBUTOR PAGE: DigiKey (Ireland site): status "Last Time Buy", **LTB date 2027-05-15**, 11,340 in stock, description "RF transistor NPN 4.7V 30mA 42GHz 160mW 4-TSFP". https://www.digikey.ie/en/products/detail/infineon-technologies/BFP740FH6327XTSA1/2783422 . Search snippet: an earlier DigiKey listing showed "Not For New Designs".
- Not found on LCSC (only BFP740H6327, the SOT-343 variant, C439776, 200 in stock). Mouser stock not verified.
- Side finding (DISTRIBUTOR PAGE, Infineon product pages, same flag read): BFP640F, BFP840FESD, BFP740 (SOT-343), BFP640, BFP740ESD, BFP760, BFP650, BFP840ESD, BFP842ESD, BFP843, BFR740L3RH, BFR840L3RHESD, BFP420, BFP450, BFR183 all show "discontinued". The 7th-generation SiGe discrete family looks broadly retired at Infineon. The team should not assume any other Infineon SiGe discrete is a safe alternate without checking a distributor's status. (Several other Infineon part URLs I tried returned a generic page, so those are unchecked.) Source pages are https://www.infineon.com/part/<name>.
- Footprint: KiCad std lib has only `Package_TO_SOT_SMD:Infineon_PG-TSFP-3-1` (3-pin) and SOT-343_SC-70-4; no TSFP-4-1. The project's custom `Infineon_TSFP-4-1` (tools/bootstrap/gen_project.py) should be kept; verify it against the package drawing linked above. TSFP-4-1 is not SOT-343 and the two are not interchangeable.
- Practical consequence: for a one-off prototype the 11,340 DigiKey units are enough; if volume or a future respin is intended, select a different transistor now.

## Changes needed (short list)
1. GRM155R61A105KE15D: obsolete. Replace with Samsung CL05A105KP5NNNC (LCSC C14445). Footprint unchanged.
2. GRM188R61A106KE69D: not stocked at DigiKey; Murata status conflicting. Keep for JLCPCB (LCSC C77044), or use Samsung CL10A106KP8NNNC (LCSC C19702) for DigiKey. Optional.
3. BFP740FH6327XTSA1: MPN correct but discontinued, DigiKey last-time-buy 2027-05-15. Flag for design decision.
4. Nexperia BCM857BS,115 as an alternate: 0 stock at DigiKey, pinout unverified. Do not use as a drop-in.
5. No changes: GRM155R71C104KA88D, BLM15PX601SN1D, PH1-02-UA, all seven KOA codes (format right), SMA-J-P-H-ST-EM1, BCM857BS-7-F.
6. BCM857BS-7-F pinout is not the usual one: pin 3 = C2, pin 6 = C1.
