# v1 (BFP740F) analyses, kept for reference

These scripts and results belong to the v1 design (Infineon BFP740F, `main` branch). They
use the Infineon Gummel-Poon SPICE model and the v1 device loader, so they **do not run
against the v2 code** (`sim/device.py` now loads the Mini-Circuits SAV-551+ data) and their
numbers do not describe the v2 board. To reproduce them, check out `main`.

v2 replacements: `sim/v2_bias.py` (DC bias, corners, fault, power-up) instead of
`bias_analysis.py`; there is no v2 equivalent of the nonlinear SPICE runs (no SAV-551+ model
outside Keysight ADS; see Design_Report.md §8).
