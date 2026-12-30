# Models

`models/raw/` holds the vendor files the simulation reads. It is **not** in version control:
Murata's S-parameter terms forbid redistribution, and the other vendors' files are theirs.
Each part folder has a `SOURCE.txt` with the URL and download date. To reproduce:

| Folder | What | Where |
|---|---|---|
| `raw/minicircuits/SAV-551+/S2P/` (**v2 device**) | Measured S-parameters 0.1-18 GHz + noise parameters 0.5-6 GHz (noise block commented out with `!`, parsed by `sim/device.py`), 10 bias points, Modelithics 2008 | `https://www.minicircuits.com/pages/s-params/SAV-551+_S2P.zip`, unzip into `S2P/` |
| `raw/minicircuits/SAV-551+/SAV-551+.pdf`, `SAV-551+_VIEW.pdf` | Datasheet REV. F; performance tables incl. the I-V table that `sim/v2_bias.py` fits | `https://www.minicircuits.com/pdfs/SAV-551+.pdf`, `https://www.minicircuits.com/pages/s-params/SAV-551+_VIEW.pdf` |
| `raw/infineon/BFP740F/s2p/` (v1 device) | Measured S-parameters + noise parameters, several VCE/IC | Infineon RF transistor S-parameter library zip (doc Z8F47126443), product page BFP740F → Simulation Models |
| `raw/infineon/BFP740F/spice/BFP740F.mdl` | Gummel-Poon model with package parasitics, v1.1 | Infineon design kit for AWR MWO (same product page) |
| `raw/murata/LQW15AN/lqw15an-80/` | LQW15AN_80 inductor S-parameters | murata.com → S-parameter data → inductors, `lqw15an-80-s-v45` |
| `raw/murata/GJM15/` | GJM1555C1H C0G capacitor S-parameters | murata.com → S-parameter data → MLCC, `gjm-s-v79` (Temperature_compensating/1005_0402) |
| `raw/ltspice_lib/BC857B_NXP.lib` | NXP BC857B Gummel-Poon (stand-in for each half of the BCM857BS; the Diodes model could not be downloaded automatically) | LTspice `standard.bjt` |
| `raw/koa/RK73_hf_note/` | KOA RK73 high-frequency parasitics, technical note KDST_TN-010 | koaspeer.com |

The other folders (BFP640F, BFP760, NESG3031, SAV-541+, ...) were downloaded for the device comparison in Transistor_Comparison.md.
