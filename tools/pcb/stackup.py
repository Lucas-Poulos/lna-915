"""Stackup, 50-ohm RF geometry and fab rules for lna-915.

Adapted from radar-prototype (same JLCPCB stackup). RF geometry SIMULATED in
lna-915/sim/design_gcpw.py (FD solver, gcpw_result.json: w 0.30 / gap 0.20 mm);
fab limits from the JLCPCB capabilities page (URLs and dates inline).

JLCPCB JLC04161H-7628, 4 layers, 1.6 mm. Read from
https://jlcpcb.com/impedance on 2026-11-16:
    F.Cu   35 um  |  prepreg 7628x1 0.2104 mm Er 4.4  |  In1.Cu 15.2 um
    core 1.065 mm Er 4.6  |  In2.Cu 15.2 um  |  prepreg 7628x1 0.2104 mm Er 4.4
    B.Cu   35 um
"""

from __future__ import annotations

import uuid as _uuid
from typing import Dict, List, Tuple

FAB = "JLCPCB JLC04161H-7628"
BOARD_THICKNESS_MM = 1.6
STACK = [  # (layer or dielectric, thickness_mm, er or None)
    ("F.Cu", 0.035, None),
    ("prepreg 7628x1", 0.2104, 4.4),
    ("In1.Cu", 0.0152, None),
    ("core", 1.065, 4.6),
    ("In2.Cu", 0.0152, None),
    ("prepreg 7628x1", 0.2104, 4.4),
    ("B.Cu", 0.035, None),
]

# Layer roles (PCB_LAYOUT.md):
#   F.Cu  : parts, RF GCPW, local routing, GND fill
#   In1.Cu: SOLID GND, never split
#   In2.Cu: GND fill + power pours/traces; GND under every B.Cu RF segment
#   B.Cu  : cal trunk GCPW (over In2 GND), control routing, GND fill

# --- 50-ohm grounded coplanar waveguide on F.Cu over In1.Cu --------------
# SIMULATED, derived in simulation/pcb/ (gcpw.py, run.py; README.md).
# h = 0.2104 mm, Er 4.4, t = 35 um, JLC solder mask 30/15 um Er 3.8:
#   as built (mask over line), 2-D FD solver ......... Z0 = 49.5 ohm
#   mask opened over the line, FD ...................... Z0 = 51.8 ohm
#   conformal CBCPW + sidewall thickness term (bare) ... Z0 = 53.4 ohm
#   validation (t -> 0): FD 56.04 vs conformal 56.59 ohm (1 %)
#   eps_eff 3.16 (as built) -> lambda_g(1.5 GHz) = 112.4 mm
# Tolerances (FD, as built): Er +-10% -> -1.8/+2.0 ohm, h +-10% -> -2.2/+1.9,
# etch +-25 um -> -2.3/+2.5, JLC track +-20% -> -5.3/+6.3 (RSS +-7.0 ohm). See simulation/pcb/results/gcpw_summary.txt for exact values.
RF50_W_MM = 0.30          # signal width (0.01 mm grid)
RF50_GAP_MM = 0.20        # gap to coplanar ground = RF50 clearance to the GND fill
# Fence pitch: lambda_g/20 = 5.6 mm at 1.5 GHz; 1.5 mm keeps <= lambda_g/20
# to 5.6 GHz (covers the 3rd harmonic of a 1.5 GHz TX and the SMA rating).
RF50_FENCE_PITCH_MM = 1.0   # lna-915: lambda_g/10 at 18 GHz (stability checked to 20 GHz)
# Via centre to signal centreline: W/2 + gap + VIA_DIA/2 + 0.05 mm, so the
# via pad sits 0.05 mm outside the slot and is 0.25 mm from the track edge.
RF50_FENCE_OFFSET_MM = 0.70

# B.Cu cal trunk over In2.Cu: the prepreg and copper are the mirror image of
# F.Cu/In1.Cu (same 7628 0.2104 mm, Er 4.4, 35 um), so the geometry is equal.
RF50_B_W_MM = RF50_W_MM
RF50_B_GAP_MM = RF50_GAP_MM

# --- fab limits: JLCPCB 4-layer, 1 oz outer ----------------------------------
# https://jlcpcb.com/capabilities/pcb-capabilities  (read 2026-11-16)
FAB_MIN_TRACK_MM = 0.09        # "0.09 / 0.09 mm (3.5 / 3.5 mil)" multilayer 1 oz
FAB_MIN_SPACE_MM = 0.09
FAB_MIN_VIA_DRILL_MM = 0.15    # "0.15 mm hole size / 0.25 mm via diameter"
FAB_MIN_VIA_DIA_MM = 0.25
FAB_MIN_ANNULAR_MM = 0.05      # via: diameter >= hole + 0.1 mm ("0.15 preferred")
FAB_PTH_ANNULAR_MM = 0.15      # PTH ring absolute min 0.15 (0.20 recommended)
FAB_HOLE_TO_HOLE_MM = 0.20     # "Via hole to hole spacing 0.2mm"
FAB_PAD_HOLE_TO_HOLE_MM = 0.45 # "Pad hole to hole spacing 0.45mm" (PTH pads)
FAB_COPPER_EDGE_MM = 0.20      # routed edge ">=0.2 mm" (V-cut >= 0.4)
FAB_VIA_TO_TRACK_MM = 0.20     # "Via hole to Track 0.2mm"
FAB_TRACK_TOL = 0.20           # "Track width tolerance +-20%"
FAB_IMPEDANCE_TOL = 0.10       # "+-10%" standard (+-5% on special request)
FAB_VIA_IN_PAD = "POFV (epoxy filled + capped) optional, extra cost on 4-layer; free only 6+ layers"
# Board-level minima used by DRC: the fab limit plus margin.
VIA_DRILL_MM = 0.30            # 2x the fab minimum; JLC prefers holes >= 0.2 mm
VIA_DIA_MM = 0.60              # annular 0.15 mm (pref. 0.15+)
MIN_TRACK_MM = 0.10            # fab 0.09 + 0.01
MIN_CLEARANCE_MM = 0.10        # fab 0.09; JLC "pad to track 0.1mm"
#   (board setting only; NOT a .kicad_dru rule, see DRU_TEXT / review PF-01)
MIN_HOLE_TO_HOLE_MM = 0.25     # fab 0.20 + 0.05
MIN_COPPER_EDGE_MM = 0.30      # fab 0.20 + 0.10 (SMA launch pads overridden by rule)

# --- dielectric data for the KiCad board stackup -----------------------------
# Er per https://jlcpcb.com/impedance (2026-11-16). JLC does not publish a loss
# tangent for this stackup; 0.02 is JLC's generic "standard FR4 Df roughly
# 0.017 to 0.025" (@10 GHz) from https://jlcpcb.com/blog/pcb-laminate-selection-guide
# (2026-11-16). Stackup-specific Df: TBD. Laminate brand: TBD (JLC does not
# name it on the impedance page).
LOSS_TANGENT = 0.02
MASK_THICKNESS_MM = 0.0152     # "Coating Above Trace C2 0.6mil"; 1.2 mil over substrate
MASK_ER = 3.8                  # "Coating Dielectric CEr 3.8"


def stackup_sexpr() -> str:
    """The (stackup ...) block for the board's (setup ...) section."""
    L = ['\t\t(stackup',
         '\t\t\t(layer "F.SilkS"\n\t\t\t\t(type "Top Silk Screen")\n\t\t\t)',
         '\t\t\t(layer "F.Paste"\n\t\t\t\t(type "Top Solder Paste")\n\t\t\t)',
         '\t\t\t(layer "F.Mask"\n\t\t\t\t(type "Top Solder Mask")\n\t\t\t\t(thickness %s)'
         '\n\t\t\t\t(epsilon_r %s)\n\t\t\t\t(loss_tangent 0)\n\t\t\t)' % (MASK_THICKNESS_MM, MASK_ER)]
    n = 0
    for name, th, er in STACK:
        if er is None:
            L.append('\t\t\t(layer "%s"\n\t\t\t\t(type "copper")\n\t\t\t\t(thickness %s)\n\t\t\t)'
                     % (name, th))
        else:
            n += 1
            kind = "core" if name == "core" else "prepreg"
            L.append('\t\t\t(layer "dielectric %d"\n\t\t\t\t(type "%s")\n\t\t\t\t(thickness %s)'
                     '\n\t\t\t\t(material "FR4 %s (JLC04161H-7628)")\n\t\t\t\t(epsilon_r %s)'
                     '\n\t\t\t\t(loss_tangent %s)\n\t\t\t)'
                     % (n, kind, th, "7628x1" if kind == "prepreg" else "core", er, LOSS_TANGENT))
    L += ['\t\t\t(layer "B.Mask"\n\t\t\t\t(type "Bottom Solder Mask")\n\t\t\t\t(thickness %s)'
          '\n\t\t\t\t(epsilon_r %s)\n\t\t\t\t(loss_tangent 0)\n\t\t\t)' % (MASK_THICKNESS_MM, MASK_ER),
          '\t\t\t(layer "B.Paste"\n\t\t\t\t(type "Bottom Solder Paste")\n\t\t\t)',
          '\t\t\t(layer "B.SilkS"\n\t\t\t\t(type "Bottom Silk Screen")\n\t\t\t)',
          '\t\t\t(copper_finish "None")',
          '\t\t\t(dielectric_constraints no)',
          '\t\t)']
    return "\n".join(L) + "\n"


def patch_board_file(path) -> None:
    """Insert the dielectric stackup into a saved .kicad_pcb (idempotent).

    KiCad's Python API does not expose BOARD_STACKUP (GetStackupDescriptor
    returns an unwrapped SWIG pointer in KiCad 10.0.5), so the stackup is
    written into the file right after BOARD.Save().
    """
    import re
    from pathlib import Path
    p = Path(path)
    t = p.read_text()
    t = re.sub(r"\t\t\(stackup\n.*?\n\t\t\)\n", "", t, flags=re.S)
    t = t.replace("\t(setup\n", "\t(setup\n" + stackup_sexpr(), 1)
    p.write_text(t)


def apply(board) -> None:
    """Board-level setup, called by gen_pcb.new_board() (KiCad Python 3.9).

    - design-settings minima (also enforced by DRU_TEXT, because gen_pcb
      restores the .kicad_pro, which is where KiCad 10 keeps these);
    - default zone clearance = RF50 gap, so the in-process zone fill (which
      does not read the .kicad_dru) cuts the coplanar gap at exactly
      RF50_GAP_MM around every RF track;
    - the dielectric stackup, injected after BOARD.Save() (see
      patch_board_file).
    """
    import pcbnew
    mm = pcbnew.FromMM
    ds = board.GetDesignSettings()
    ds.m_TrackMinWidth = mm(MIN_TRACK_MM)
    ds.m_MinClearance = mm(MIN_CLEARANCE_MM)
    ds.m_ViasMinSize = mm(DRU_VIA_MIN_DIA_MM)
    ds.m_MinThroughDrill = mm(DRU_MIN_DRILL_MM)
    ds.m_ViasMinAnnularWidth = mm(DRU_VIA_MIN_ANNULAR_MM)
    ds.m_HoleToHoleMin = mm(MIN_HOLE_TO_HOLE_MM)
    ds.m_HoleClearance = mm(FAB_VIA_TO_TRACK_MM)
    ds.m_CopperEdgeClearance = mm(MIN_COPPER_EDGE_MM)
    ds.m_SolderMaskMinWidth = mm(0.1)
    zs = ds.GetDefaultZoneSettings()
    zs.m_ZoneClearance = mm(RF50_GAP_MM)
    ds.SetDefaultZoneSettings(zs)
    ds.SetBoardThickness(mm(BOARD_THICKNESS_MM))

    save = board.Save

    def _save(path, *a, **k):
        r = save(path, *a, **k)
        patch_board_file(path)
        return r
    board.Save = _save


# --- custom design rules -> design/lna-915.kicad_dru ---------------------
DRU_MIN_DRILL_MM = 0.20        # fab 0.15; JLC prefers >= 0.2
DRU_VIA_MIN_DIA_MM = 0.35      # drill 0.20 + 0.15 ("0.15 mm preferred")
DRU_VIA_MIN_ANNULAR_MM = 0.075
DRU_PTH_MIN_ANNULAR_MM = FAB_PTH_ANNULAR_MM
RF50_W_TOL_MM = 0.01           # RF50 tracks must be RF50_W +- this

DRU_TEXT = """(version 1)
# GENERATED by lna-915/tools/pcb/stackup.py. Do not edit.
# Fab: JLCPCB JLC04161H-7628, limits from
# https://jlcpcb.com/capabilities/pcb-capabilities (read 2026-11-16).
# Later rules take precedence over earlier ones (KiCad custom rules).
# Netclass names are exact; netclass *patterns* (in .kicad_pro) are wildcards.

# ---- fab minima (fab limit + margin) -------------------------------------
(rule "fab: min track width"
    (constraint track_width (min {MIN_TRACK}mm)))
# No unconditional copper-clearance rule: a custom rule outranks the netclass
# clearances, so "clearance min 0.10" here would silently replace every
# netclass value (RF50, Power, Control) with 0.10 (review PF-01). The fab
# floor {MIN_CLR} mm is below every netclass clearance, which DRC enforces.
(rule "fab: min drill"
    (constraint hole_size (min {MIN_DRILL}mm)))
(rule "fab: via diameter"
    (condition "A.Type == 'Via'")
    (constraint via_diameter (min {VIA_MIN}mm)))
(rule "fab: via annular ring"
    (condition "A.Type == 'Via'")
    (constraint annular_width (min {VIA_AR}mm)))
(rule "fab: PTH pad annular ring"
    (condition "A.Type == 'Pad' && A.Pad_Type == 'Through-hole'")
    (constraint annular_width (min {PTH_AR}mm)))
(rule "fab: hole to hole"
    (constraint hole_to_hole (min {H2H}mm)))
(rule "fab: PTH pad hole to hole"
    (condition "A.Type == 'Pad' && B.Type == 'Pad'")
    (constraint hole_to_hole (min {PAD_H2H}mm)))
(rule "fab: hole to other-net copper"
    (constraint hole_clearance (min {HCLR}mm)))
(rule "fab: copper to board edge"
    (constraint edge_clearance (min {EDGE}mm)))

# ---- RF50 grounded coplanar waveguide (simulation/pcb, SIMULATED) ---------
# Width {W} mm on F.Cu and B.Cu (same geometry, symmetric stackup).
(rule "RF50: GCPW track width"
    (condition "A.NetClass == 'RF50' && A.Type == 'Track'")
    (constraint track_width (min {WMIN}mm) (opt {W}mm) (max {WMAX}mm)))
# The two 50 ohm connector lines (RF_IN J1->C1, RF_OUT C2->J2) have the
# solder mask opened over the trace (0.05 mm past each edge), which lowers
# eps_eff, so they are 0.32 mm wide: 50.0 ohm SIMULATED (sim/gcpw.py mask_open).
# Set by tools/pcb/finish_rf.py on the hand-edited board.
(rule "RF50: mask-opened 50 ohm lines"
    (condition "A.Type == 'Track' && (A.NetName == '/LNA/RF_IN' || A.NetName == '/LNA/RF_OUT')")
    (constraint track_width (min 0.31mm) (opt 0.32mm) (max 0.33mm)))
# The coplanar gap IS the GND clearance: the GND fill stops {GAP} mm from
# every RF50 item. Applies to zone fill, GND vias (fence) and GND pads.
(rule "RF50: GCPW gap to GND"
    (condition "A.NetClass == 'RF50' && B.NetName == 'GND'")
    (constraint clearance (min {GAP}mm)))
# No other-net via inside the fence row along an RF50 track (fence vias sit
# at {OFF} mm from the centreline; a signal via must clear the whole row).
(rule "RF50: no signal via inside the via fence"
    (condition "A.NetClass == 'RF50' && A.Type == 'Track' && B.Type == 'Via' && B.NetName != 'GND' && B.NetClass != 'RF50'")
    (constraint clearance (min {FENCE_CLR}mm)))

# ---- SMA edge launch: lna915:SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount_1.57mm --
# Pads start 0.10 mm from the edge (Samtec print), below the general edge rule.
(rule "SMA launch: pads to the board edge"
    (condition "A.memberOfFootprint('lna915:SMA_Samtec*')")
    (constraint edge_clearance (min 0.09mm)))
""".format(
    MIN_TRACK=MIN_TRACK_MM, MIN_CLR=MIN_CLEARANCE_MM, MIN_DRILL=DRU_MIN_DRILL_MM,
    VIA_MIN=DRU_VIA_MIN_DIA_MM, VIA_AR=DRU_VIA_MIN_ANNULAR_MM,
    PTH_AR=DRU_PTH_MIN_ANNULAR_MM, H2H=MIN_HOLE_TO_HOLE_MM,
    HCLR=FAB_VIA_TO_TRACK_MM, PAD_H2H=FAB_PAD_HOLE_TO_HOLE_MM, EDGE=MIN_COPPER_EDGE_MM, W=RF50_W_MM,
    WMIN=round(RF50_W_MM - RF50_W_TOL_MM, 3), WMAX=round(RF50_W_MM + RF50_W_TOL_MM, 3),
    GAP=RF50_GAP_MM, OFF=RF50_FENCE_OFFSET_MM,
    FENCE_CLR=round(RF50_FENCE_OFFSET_MM + 0.3 - RF50_W_MM / 2, 3),
    FAB_EDGE=FAB_COPPER_EDGE_MM)


