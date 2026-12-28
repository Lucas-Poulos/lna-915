# lna-915: 915 MHz single-stage discrete LNA (BFP740F)

Single-transistor low-noise amplifier for the 902-928 MHz ISM band. 3.3 V, 15 mA, 50 Ω in/out.
Infineon BFP740F SiGe:C HBT, inductive emitter degeneration, resistive C-B feedback, collector series R and RC snubber
for stability to 20 GHz, PNP active bias. 4-layer 24 × 24 mm PCB with edge SMA connectors.

**Status: designed and simulated, not yet built or measured.**

| | Spec | Simulated |
|---|---|---|
| Gain | 15-20 dB | 19.6 dB |
| Noise figure | < 2 dB | 1.16 dB |
| S11 / S22 | < −15 dB | −19.3 / −20.1 dB |
| OP1dB (CW) | > +5 dBm | +6.2 dBm (+5.35 dBm worst corner) |
| OIP3 | — | +21.7 dBm |
| Stability | unconditional | μ > 1, 30 MHz-20 GHz |
| Power | minimum | 50 mW |

## Documents
- [Design_Report.md](Design_Report.md): results, requirement conflicts, topology evaluation, stability, tolerances, PCB
- [Transistor_Comparison.md](Transistor_Comparison.md): device selection
- [Bias_Calculations.md](Bias_Calculations.md): active bias derivation and corners
- [Matching_Networks.md](Matching_Networks.md): input/output/feedback/emitter networks
- [Hardware_Validation.md](Hardware_Validation.md): bench test plan
- [BOM.csv](BOM.csv)

## Layout
- `design/`: KiCad 10 project (schematic + PCB), **generated** by `tools/bootstrap/gen_project.py` and `tools/pcb/gen_pcb.py`. Edit the generators, not the KiCad files.
- `sim/`: nodal RF solver, ngspice wrappers, optimiser, analyses. `RF_Simulation.py` is the entry point.
- `plots/`: simulation plots.
- `models/`: vendor model files are **not included** (Murata's terms forbid redistribution). See [models/README.md](models/README.md) for download sources.

## Run
```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # plus ngspice and KiCad 10
.venv/bin/python RF_Simulation.py --mc 300 [--spice]
python3 tools/check.py
```
