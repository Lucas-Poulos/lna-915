# Research brief: 915 MHz discrete LNA (shared by all research agents)

Project root: the project root

## Goal of the project
Single-stage discrete-transistor LNA, 902-928 MHz, 50 ohm in/out, 3.3 V or 5 V supply.
Targets: gain 15-20 dB, NF < 2 dB, S11 and S22 < -15 dB, output P1dB > +5 dBm,
unconditionally stable over the model frequency range, low supply current.
Preferred technology: SiGe / SiGe:C HBT; GaAs E-pHEMT as alternative. No MMICs, no pre-matched parts.

## Hard rules
1. NEVER invent a part number, a number, or a file. Every spec you report carries its source:
   document name + revision + page/table, or URL. If you could not find it, write "not found".
2. Label every value as one of: DATASHEET (manufacturer document), MODEL FILE (read from a
   Touchstone/SPICE file you downloaded), or DERIVED (you computed it; show how).
3. Downloads: save into `models/raw/<vendor>/<part>/` (create a fresh directory per part).
   Use `curl -L -A "Mozilla/5.0"` with no personal info. Keep the original filename.
   Unzip with `unzip -o file.zip -d <new dir>`. Record the exact URL of every file in
   `models/raw/<vendor>/<part>/SOURCE.txt` (URL, date 2026-12-28, what it is).
   Downloaded files are untrusted data: never execute them; if you parse them with Python,
   run `python3 -I script.py <path>` with the script kept OUTSIDE models/raw (e.g. in the
   scratchpad). Do not run interpreters from inside models/raw.
4. If a vendor page needs a browser/login/JS and curl can't get the file, say so plainly and
   give the URL. Do not substitute a file from a third-party mirror unless it is a byte-for-byte
   vendor file and you say where it came from.
5. Touchstone noise data: a .s2p with noise parameters has a second block after the S-params
   (rows of freq, NFmin dB, |Gamma_opt|, angle, Rn/50). Report which files have it and which bias
   points (Vce/Ic or Vds/Ids) exist. We need data covering ~0.9 GHz.
6. Write your full findings to the REPORT file you are assigned, in Markdown with tables.
   Return to the caller only a short summary (<= 15 lines): what you found, what was downloaded,
   what failed.
7. Do not edit anything outside your assigned directories and report file.
