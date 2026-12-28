#!/usr/bin/env python3
"""Generate design/lna-915.kicad_pcb from the schematic netlist.

    KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
    $KPY tools/pcb/gen_pcb.py

Bootstrap generator (radar-prototype pattern): like the schematic, the board
is generated once and is then hand-editable in KiCad. Re-running overwrites
design/lna-915.kicad_pcb (pass --force if it exists).

Stackup JLCPCB JLC04161H-7628 (tools/pcb/stackup.py):
  F.Cu   parts, 50 ohm GCPW (w 0.30 / gap 0.20 mm over In1), GND fill
  In1.Cu solid GND (GCPW reference), voided under the SMA centre pads
  In2.Cu +3V3 pour (bias/supply half) + GND fill (RF half), voided under SMA
  B.Cu   GND fill, one short low-frequency bias link (NREF)

Coordinates are board-relative mm, origin top-left, +y down. Every RF
distance that the simulation models (sim/lna.py DEFAULT len_*) is reported in
analysis/pcb_lengths.json so the model can be updated from the layout.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import uuid as _uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import pcbnew  # noqa: E402

import stackup as S  # noqa: E402
from netlist import read as read_netlist  # noqa: E402

PROJECT = "lna-915"
ROOT = HERE.parents[1]
DESIGN = ROOT / "design"
ANALYSIS = ROOT / "analysis"
PCB = DESIGN / f"{PROJECT}.kicad_pcb"
SCH = DESIGN / f"{PROJECT}.kicad_sch"
STOCK_FP = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")
NS = _uuid.UUID("6c1f0e8a-3d55-4f0b-9a7e-91b5f0c4e915")
ORIGIN = (100.0, 100.0)

W, H = 24.0, 24.0
Y_IN, Y_OUT = 8.65, 7.35          # Q1 at (QX, 8.0): B (QX-0.5, 8.65), C (QX+0.5, 7.35)
QX, QY = 10.8, 8.0
VIA_D, VIA_DRILL = 0.60, 0.30
RF_W = S.RF50_W_MM
SIG_W = 0.20
PWR_W = 0.40
SMA_VOID = (0.0, 4.5, 2.15)       # x0, x1, half-height of the In1/In2 void (sim/design_launch.py)

LAYER = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu,
         "B.Cu": pcbnew.B_Cu, "Edge.Cuts": pcbnew.Edge_Cuts, "F.SilkS": pcbnew.F_SilkS,
         "F.Fab": pcbnew.F_Fab, "B.SilkS": pcbnew.B_SilkS}


def mm(v):
    return pcbnew.FromMM(v)


class Board:
    def __init__(self, nl):
        self.b = pcbnew.BOARD()
        self.nl = nl
        self.fps = {}
        self.nets = {}
        self.vias = []              # (x, y, net)
        self.tracks = []            # (a, b, w, net, layer)
        self.lengths = {}
        self.text_boxes = []        # (x0, y0, x1, y1) of silk texts, kept free of vias

    # -- geometry
    def P(self, x, y):
        return pcbnew.VECTOR2I(mm(ORIGIN[0] + x), mm(ORIGIN[1] + y))

    def xy(self, v):
        return (round(pcbnew.ToMM(v.x) - ORIGIN[0], 4), round(pcbnew.ToMM(v.y) - ORIGIN[1], 4))

    def net(self, name):
        if name in self.nets:
            return self.nets[name]
        hits = [n for n in self.nets if n.rsplit("/", 1)[-1] == name]
        if len(hits) != 1:
            raise KeyError(f"net {name!r}: {hits}")
        return self.nets[hits[0]]

    def netname(self, name):
        return self.net(name).GetNetname()

    # -- footprints
    def pad(self, ref, num):
        p = self.fps[ref].FindPadByNumber(num)
        if p is None:
            raise KeyError(f"{ref} pad {num}")
        return p

    def pxy(self, ref, num):
        return self.xy(self.pad(ref, num).GetPosition())

    def pad_on(self, ref, net):
        full = self.netname(net)
        hits = [p for p in self.fps[ref].Pads() if p.GetNetname() == full]
        if not hits:
            raise KeyError(f"{ref} has no pad on {net}")
        return hits[0]

    def place(self, ref, x, y, rot=0.0):
        f = self.fps[ref]
        f.SetPosition(self.P(x, y))
        f.SetOrientationDegrees(rot)

    def place2(self, ref, x, y, d, first):
        """Two-pad part centred at (x, y); its pad on net `first` is at the
        start and the other pad lies in direction d (R/L/U/D)."""
        ux, uy = {"R": (1, 0), "L": (-1, 0), "U": (0, -1), "D": (0, 1)}[d]
        for rot in (0, 90, 180, 270):
            self.place(ref, x, y, rot)
            a = self.xy(self.pad_on(ref, first).GetPosition())
            if (a[0] - x) * ux + (a[1] - y) * uy < -0.1:
                return
        raise RuntimeError(f"{ref}: no orientation puts {first} first")

    def other_pad(self, ref, net):
        full = self.netname(net)
        return next(p for p in self.fps[ref].Pads() if p.GetNetname() != full)

    def pa(self, ref, net):            # pad position on a net
        return self.xy(self.pad_on(ref, net).GetPosition())

    def po(self, ref, net):            # the other pad's position
        return self.xy(self.other_pad(ref, net).GetPosition())

    # -- copper
    def track(self, net, pts, w, layer="F.Cu"):
        n = self.net(net)
        L = 0.0
        for a, b in zip(pts, pts[1:]):
            if a == b:
                continue
            t = pcbnew.PCB_TRACK(self.b)
            t.SetStart(self.P(*a)); t.SetEnd(self.P(*b))
            t.SetWidth(mm(w)); t.SetLayer(LAYER[layer]); t.SetNet(n)
            self.b.Add(t)
            self.tracks.append((a, b, w, n.GetNetname(), layer))
            L += math.dist(a, b)
        return L

    def via(self, net, at):
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(self.P(*at)); v.SetDrill(mm(VIA_DRILL)); v.SetWidth(mm(VIA_D))
        v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetNet(self.net(net))
        self.b.Add(v)
        self.vias.append((at[0], at[1], self.net(net).GetNetname()))

    def gnd_vias(self, ref, net_hot, d, n=2, gap=0.42, pitch=0.62):
        """Vias beyond the GND pad of a shunt part, outward along direction d."""
        gx, gy = self.po(ref, net_hot)
        ux, uy = {"R": (1, 0), "L": (-1, 0), "U": (0, -1), "D": (0, 1)}[d]
        cx, cy = gx + ux * (gap + VIA_D / 2), gy + uy * (gap + VIA_D / 2)
        pts = []
        for k in range(n):
            o = (k - (n - 1) / 2) * pitch
            pts.append((round(cx + uy * o, 3), round(cy + ux * o, 3)))
        for p in pts:
            self.track("GND", [(gx, gy), p], 0.3)
            self.via("GND", p)

    def zone(self, net, layer, poly, priority=0, name="", clearance=None):
        z = pcbnew.ZONE(self.b)
        z.SetLayer(LAYER[layer]); z.SetNet(self.net(net))
        ol = z.Outline(); ol.NewOutline()
        for x, y in poly:
            p = self.P(x, y); ol.Append(p.x, p.y)
        z.SetAssignedPriority(priority)
        if clearance is not None:
            z.SetLocalClearance(mm(clearance))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if net == "GND" else pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetMinThickness(mm(0.2))
        if name:
            z.SetZoneName(name)
        self.b.Add(z)

    def keepout(self, layers, poly, name):
        z = pcbnew.ZONE(self.b)
        z.SetIsRuleArea(True)
        ls = pcbnew.LSET()
        for l in layers:
            ls.AddLayer(LAYER[l])
        z.SetLayerSet(ls)
        z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        ol = z.Outline(); ol.NewOutline()
        for x, y in poly:
            p = self.P(x, y); ol.Append(p.x, p.y)
        z.SetZoneName(name)
        self.b.Add(z)

    def text(self, s, at, size=0.8, layer="F.SilkS", rot=0):
        t = pcbnew.PCB_TEXT(self.b)
        t.SetText(s); t.SetPosition(self.P(*at)); t.SetLayer(LAYER[layer])
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(size * 0.15))
        t.SetTextAngleDegrees(rot)
        if layer in ("F.SilkS", "B.SilkS"):
            hw, hh = 0.5 * len(s) * size * 0.9 + 0.2, 0.5 * size + 0.25
            self.text_boxes.append((at[0] - hw, at[1] - hh, at[0] + hw, at[1] + hh))
        if layer.startswith("B."):
            t.SetMirrored(True)
        self.b.Add(t)

    # -- stitching with a clearance check against everything already drawn
    def free(self, at, clr=0.25):
        x, y = at
        r = VIA_D / 2
        if not (0.7 <= x <= W - 0.7 and 0.7 <= y <= H - 0.7):
            return False
        for (vx, vy, _n) in self.vias:
            if math.dist((x, y), (vx, vy)) < VIA_D + 0.25:
                return False
        for (a, b, w, n, layer) in self.tracks:
            c = clr if n.endswith("GND") else clr + (0.05 if "RF_" in n else 0)
            if _seg_dist((x, y), a, b) < r + w / 2 + c:
                return False
        for f in self.fps.values():
            for p in f.Pads():
                bb = p.GetBoundingBox()
                x0, y0 = self.xy(pcbnew.VECTOR2I(bb.GetLeft(), bb.GetTop()))
                x1, y1 = self.xy(pcbnew.VECTOR2I(bb.GetRight(), bb.GetBottom()))
                dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
                extra = 0.35 if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else 0.0
                if math.hypot(dx, dy) < r + clr + extra:
                    return False
        for (x0, y0, x1, y1) in self.text_boxes:
            if x0 - r < x < x1 + r and y0 - r < y < y1 + r:
                return False
        for sx, sy, rot in ((0.0, Y_IN, 0), (W, Y_OUT, 180)):
            x0, x1, hh = SMA_VOID
            xa, xb = (sx + x0, sx + x1) if rot == 0 else (sx - x1, sx - x0)
            if xa - r < x < xb + r and sy - hh - r < y < sy + hh + r:
                return False
        return True

    def fence(self, pts, offset=S.RF50_FENCE_OFFSET_MM, pitch=S.RF50_FENCE_PITCH_MM):
        for a, b in zip(pts, pts[1:]):
            seg = math.dist(a, b)
            ux, uy = (b[0] - a[0]) / seg, (b[1] - a[1]) / seg
            nx, ny = -uy, ux
            for i in range(int(seg // pitch) + 1):
                cx, cy = a[0] + ux * i * pitch, a[1] + uy * i * pitch
                for sg in (1, -1):
                    p = (round(cx + sg * nx * offset, 3), round(cy + sg * ny * offset, 3))
                    if self.free(p, clr=0.2):
                        self.via("GND", p)

    def stitch_grid(self, pitch=1.5):
        n = 0
        y = 1.0
        while y < H - 0.9:
            x = 1.0 + (0.75 if int(round(y / pitch)) % 2 else 0.0)
            while x < W - 0.9:
                if self.free((round(x, 3), round(y, 3)), clr=0.3):
                    self.via("GND", (round(x, 3), round(y, 3)))
                    n += 1
                x += pitch
            y += pitch
        return n


def _seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


# ------------------------------------------------------------------ setup
def export_netlist():
    ANALYSIS.mkdir(exist_ok=True)
    out = ANALYSIS / "pcb_input.net"
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr",
                    "-o", str(out), str(SCH)], capture_output=True, text=True)
    if not out.exists():
        raise SystemExit("netlist export failed")
    return out


def resolve_fp(lib_id):
    lib, _, name = lib_id.partition(":")
    table = (DESIGN / "fp-lib-table").read_text()
    m = re.search(r'\(name "%s"\)\(type "KiCad"\)\(uri "([^"]+)"\)' % re.escape(lib), table)
    if m:
        return Path(m.group(1).replace("${KIPRJMOD}", str(DESIGN))), name
    return STOCK_FP / f"{lib}.pretty", name


def load(bd):
    b = bd.b
    b.SetCopperLayerCount(4)
    for name, lid in (("F.Cu", pcbnew.F_Cu), ("In1.Cu", pcbnew.In1_Cu),
                      ("In2.Cu", pcbnew.In2_Cu), ("B.Cu", pcbnew.B_Cu)):
        b.SetLayerName(lid, name)
    S.apply(b)
    for name in sorted(bd.nl.nets):
        n = pcbnew.NETINFO_ITEM(b, name)
        b.Add(n)
        bd.nets[name] = n
    pad_net = {(r, p): n for n, nodes in bd.nl.nets.items() for r, p in nodes}
    for ref in sorted(bd.nl.comps):
        c = bd.nl.comps[ref]
        if ref.startswith("#") or not c.footprint:
            continue
        pretty, name = resolve_fp(c.footprint)
        f = pcbnew.FootprintLoad(str(pretty), name)
        if f is None:
            raise SystemExit(f"{ref}: footprint {c.footprint} not found")
        f.SetReference(ref); f.SetValue(c.value)
        f.SetFPID(pcbnew.LIB_ID(c.footprint.split(":")[0], name))
        f.SetPath(pcbnew.KIID_PATH(c.path))
        f.SetSheetname(c.sheet)
        f.SetDNP(c.dnp)
        for k in sorted(c.props):
            if k in ("Sheetname", "Sheetfile") or k.startswith("ki_"):
                continue
            f.SetField(k, c.props[k])
            fld = f.GetField(k)
            if fld is not None:
                fld.SetVisible(False); fld.SetLayer(pcbnew.F_Fab)
        for p in f.Pads():
            n = pad_net.get((ref, p.GetNumber()))
            if n:
                p.SetNet(bd.nets[n])
        # small reference text, values on fab only
        # dense RF board: designators on the assembly (Fab) layer; silk only
        # for connectors and test points (labels added as board text)
        f.Reference().SetLayer(pcbnew.F_Fab)
        f.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.4), mm(0.4)))
        f.Reference().SetTextThickness(mm(0.06))
        f.Value().SetLayer(pcbnew.F_Fab)
        f.Value().SetTextSize(pcbnew.VECTOR2I(mm(0.4), mm(0.4)))
        f.Value().SetTextThickness(mm(0.06))
        b.Add(f)
        bd.fps[ref] = f


def outline(bd):
    s = pcbnew.PCB_SHAPE(bd.b)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(bd.P(0, 0)); s.SetEnd(bd.P(W, H))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    bd.b.Add(s)


# ------------------------------------------------------------------ layout
def layout(bd):
    L = bd.lengths
    # ---- connectors
    bd.place("J1", 0.0, Y_IN, 0)
    bd.place("J2", W, Y_OUT, 180)
    j1 = bd.pxy("J1", "1"); j2 = bd.pxy("J2", "1")
    j1_end = (round(j1[0] + 2.1, 3), Y_IN)          # centre pad 4.20 long, centred
    j2_end = (round(j2[0] - 2.1, 3), Y_OUT)

    # ---- input: launch end -> C11 (DNP shunt) -> C1 -> NB0 -> Q1 base
    bd.place("Q1", QX, QY, 0)
    b_pad, c_pad = bd.pxy("Q1", "1"), bd.pxy("Q1", "3")
    e_bot, e_top = bd.pxy("Q1", "2"), bd.pxy("Q1", "4")
    assert abs(b_pad[1] - Y_IN) < 1e-3 and abs(c_pad[1] - Y_OUT) < 1e-3, (b_pad, c_pad)
    nb0 = (round(b_pad[0] - 1.0, 3), Y_IN)
    c1x = round(nb0[0] - 1.0 - 0.48, 3)
    bd.place2("C1", c1x, Y_IN, "R", "RF_IN")
    bd.place2("C11", 5.6, Y_IN + 0.48, "D", "RF_IN")
    bd.gnd_vias("C11", "RF_IN", "D")
    c1a, c1b = bd.pa("C1", "RF_IN"), bd.pa("C1", "RF_NB0")
    L["len_in"] = bd.track("RF_IN", [j1_end, c1a], RF_W) - 0.28
    L["len_short_in_a"] = bd.track("RF_NB0", [c1b, nb0], RF_W) - 0.28
    L["len_short_in_b"] = bd.track("RF_NB0", [nb0, b_pad], RF_W) - 0.2

    # L1 down from NB0 to NBB; C3 bypass left; R3 down to NBS; C7 at NBS
    bd.place2("L1", nb0[0], Y_IN + 1.0, "D", "RF_NB0")
    L["stub_l1"] = bd.track("RF_NB0", [nb0, bd.pa("L1", "RF_NB0")], RF_W) - 0.3
    nbb = (nb0[0], 11.1)
    bd.track("NBB", [bd.po("L1", "RF_NB0"), nbb], SIG_W)
    bd.place2("C3", nbb[0] - 1.05, nbb[1], "L", "NBB")
    bd.track("NBB", [nbb, bd.pa("C3", "NBB")], SIG_W)
    bd.gnd_vias("C3", "NBB", "L")
    bd.place2("R3", nbb[0], nbb[1] + 1.4, "D", "NBB")
    bd.track("NBB", [nbb, bd.pa("R3", "NBB")], SIG_W)
    nbs = (nbb[0], 13.9)
    bd.track("NBS", [bd.po("R3", "NBB"), nbs], SIG_W)
    bd.place2("C7", nbs[0] - 1.05, nbs[1], "L", "NBS")
    bd.track("NBS", [nbs, bd.pa("C7", "NBS")], SIG_W)
    bd.gnd_vias("C7", "NBS", "L")

    # ---- emitters: L3 (pin 2, bottom-right) down, L4 (pin 4, top-left) up
    bd.place2("L3", e_bot[0], QY + 0.95 + 0.98, "D", "Net-(L3-Pad1)")
    L["len_e"] = bd.track("Net-(L3-Pad1)", [e_bot, bd.pa("L3", "Net-(L3-Pad1)")], 0.4) - 0.2 - 0.3
    bd.place2("L4", e_top[0], QY - 0.95 - 0.98, "U", "Net-(L4-Pad1)")
    bd.track("Net-(L4-Pad1)", [e_top, bd.pa("L4", "Net-(L4-Pad1)")], 0.4)
    for ref, net, d in (("L3", "Net-(L3-Pad1)", "D"), ("L4", "Net-(L4-Pad1)", "U")):
        bd.gnd_vias(ref, net, d, gap=0.30)

    # ---- output: C -> R7 -> NC0 -> (L2 down, Rf up, snubber up) -> C2 -> launch
    bd.place2("R7", round(QX + 0.80 + 0.98, 3), Y_OUT, "R", "Net-(Q1-C)")
    r7a, r7b = bd.pa("R7", "Net-(Q1-C)"), bd.pa("R7", "RF_NC0")
    bd.track("Net-(Q1-C)", [c_pad, r7a], RF_W)
    nc0 = (round(r7b[0] + 0.9, 3), Y_OUT)
    bd.track("RF_NC0", [r7b, nc0], RF_W)
    L["len_c_to_rs"] = math.dist(c_pad, r7a) - 0.2 - 0.27
    L["len_rs_to_nc0"] = math.dist(r7b, nc0) - 0.27
    # L2 down to NCC
    bd.place2("L2", nc0[0], Y_OUT + 1.3, "D", "RF_NC0")
    L["stub_l2"] = bd.track("RF_NC0", [nc0, bd.pa("L2", "RF_NC0")], RF_W) - 0.3
    ncc = (nc0[0], 10.1)
    bd.track("NCC", [bd.po("L2", "RF_NC0"), ncc], SIG_W)
    bd.place2("C4", ncc[0] + 1.05, ncc[1], "R", "NCC")
    bd.track("NCC", [ncc, bd.pa("C4", "NCC")], SIG_W)
    bd.gnd_vias("C4", "NCC", "R")
    # feedback: Rf up from NC0, over the top, Cf down into NB0
    bd.place2("R1", nc0[0], Y_OUT - 1.3, "U", "RF_NC0")
    bd.track("RF_NC0", [nc0, bd.pa("R1", "RF_NC0")], RF_W)
    L["len_fb_a"] = math.dist(nc0, bd.pa("R1", "RF_NC0")) - 0.27
    bd.place2("C5", nb0[0], Y_IN - 1.25, "U", "RF_NB0")
    bd.track("RF_NB0", [nb0, bd.pa("C5", "RF_NB0")], RF_W)
    L["len_fb_c"] = math.dist(nb0, bd.pa("C5", "RF_NB0")) - 0.28
    y_fb = 3.6
    ra, cb = bd.po("R1", "RF_NC0"), bd.po("C5", "RF_NB0")
    L["len_fb_b"] = bd.track("Net-(C5-Pad2)", [ra, (ra[0], y_fb), (cb[0], y_fb), cb], SIG_W)
    # snubber Rh (R2) + Ch (C6) up from the output line, right of Rf
    xs = round(nc0[0] + 1.0, 3)
    bd.place2("R2", xs, Y_OUT - 1.3, "U", "RF_NC0")
    L["stub_rh"] = bd.track("RF_NC0", [(xs, Y_OUT), bd.pa("R2", "RF_NC0")], RF_W) - 0.27
    bd.place2("C6", xs, Y_OUT - 1.3 - 1.85, "U", "Net-(C6-Pad1)")
    bd.track("Net-(C6-Pad1)", [bd.po("R2", "RF_NC0"), bd.pa("C6", "Net-(C6-Pad1)")], SIG_W)
    bd.gnd_vias("C6", "Net-(C6-Pad1)", "U", n=1)
    # C2 series, C12 DNP shunt, launch
    c2x = round(xs + 1.0 + 0.48 + 0.2, 3)
    bd.place2("C2", c2x, Y_OUT, "R", "RF_NC0")
    c2a, c2b = bd.pa("C2", "RF_NC0"), bd.pa("C2", "RF_OUT")
    bd.track("RF_NC0", [nc0, c2a], RF_W)
    L["len_short_out"] = math.dist(nc0, c2a) - 0.28
    L["snubber_offset"] = xs - nc0[0]
    bd.place2("C12", round(j2_end[0] - 1.3, 3), Y_OUT + 0.48, "D", "RF_OUT")
    bd.gnd_vias("C12", "RF_OUT", "D")
    L["len_out"] = bd.track("RF_OUT", [c2b, j2_end], RF_W) - 0.28

    # ---- bias block (Q2 BCM857BS, rot 180) and NCC / NBS / NREF routing
    bd.place("Q2", 12.0, 17.0, 180)
    q = {k: bd.pxy("Q2", k) for k in "123456"}
    # NBS: down the left column into pin 6 (bottom-left)
    bd.track("NBS", [nbs, (nbs[0], q["6"][1] + 0.0), q["6"]], SIG_W)
    # E2 pin 4 (top-left) -> R5 up -> +3V3 via
    bd.place2("R5", q["4"][0], q["4"][1] - 1.45, "U", "Net-(Q2B-E2)")
    bd.track("Net-(Q2B-E2)", [q["4"], bd.pa("R5", "Net-(Q2B-E2)")], SIG_W)
    r5v = bd.po("R5", "Net-(Q2B-E2)")
    v5 = (r5v[0], round(r5v[1] - 0.75, 3))
    bd.track("+3V3", [r5v, v5], SIG_W); bd.via("+3V3", v5)
    # NREF: pin 3 - pin 2 tie (right column), R6 to the right of pin 3,
    # pin 5 (left column) joined on B.Cu
    bd.track("NREF", [q["3"], q["2"]], SIG_W)
    bd.place2("R6", round(q["3"][0] + 1.55, 3), q["3"][1], "R", "NREF")
    bd.track("NREF", [q["3"], bd.pa("R6", "NREF")], SIG_W)
    bd.gnd_vias("R6", "NREF", "R", n=1)
    va = (round(q["5"][0] - 0.75, 3), q["5"][1])
    vb = (round(q["3"][0] + 0.65, 3), round(q["3"][1] - 0.8, 3))
    bd.track("NREF", [q["5"], va], SIG_W); bd.via("NREF", va)
    bd.track("NREF", [vb, (vb[0], q["3"][1])], SIG_W); bd.via("NREF", vb)
    bd.track("NREF", [va, (va[0], vb[1]), vb], SIG_W, layer="B.Cu")
    # NCC trunk: node -> down -> right -> down -> pin 1 (bottom-right)
    x_tr = 16.4
    y_tr = 12.4
    bd.track("NCC", [ncc, (ncc[0], y_tr), (x_tr, y_tr), (x_tr, q["1"][1] + 1.05),
                     (q["1"][0], q["1"][1] + 1.05), q["1"]], SIG_W)
    # R4 (Rsense) from the trunk to +3V3
    bd.place2("R4", x_tr + 1.05, y_tr, "R", "NCC")
    bd.track("NCC", [(x_tr, y_tr), bd.pa("R4", "NCC")], SIG_W)
    r4v = bd.po("R4", "NCC")
    v4 = (round(r4v[0] + 0.75, 3), r4v[1])
    bd.track("+3V3", [r4v, v4], SIG_W); bd.via("+3V3", v4)
    # TP2 on NCC, right of the trunk
    bd.place("TP2", x_tr + 1.6, 14.6)
    bd.track("NCC", [(x_tr, 14.6), bd.pxy("TP2", "1")], SIG_W)

    # ---- supply: J3 -> FB1 -> C10/C9/C8 -> +3V3 (In2 pour)
    bd.place("J3", 2.2, 21.6, 90)
    p1, p2 = bd.pxy("J3", "1"), bd.pxy("J3", "2")
    y_row = 18.6
    bd.place2("FB1", p1[0] + 1.0, y_row, "R", "VIN_3V3")
    bd.track("VIN_3V3", [p1, (p1[0], y_row), bd.pa("FB1", "VIN_3V3")], PWR_W)
    x = bd.po("FB1", "VIN_3V3")[0]
    xs_ = []
    for ref, dx in (("C10", 1.4), ("C9", 1.3), ("C8", 1.2)):
        x = round(x + dx, 3)
        bd.place2(ref, x, y_row - (0.9 if ref == "C10" else 0.48), "U", "+3V3")
        bd.gnd_vias(ref, "+3V3", "U", n=1)
        xs_.append(x)
    x_end = round(x + 1.2, 3)
    bd.track("+3V3", [bd.po("FB1", "VIN_3V3"), (x_end, y_row)], PWR_W)
    for ref, xc in zip(("C10", "C9", "C8"), xs_):
        bd.track("+3V3", [(xc, y_row), bd.pa(ref, "+3V3")], PWR_W)
    bd.via("+3V3", (x_end, y_row)); bd.via("+3V3", (x_end, round(y_row + 0.75, 3)))
    bd.place("TP1", x_end, 20.6)
    bd.track("+3V3", [(x_end, round(y_row + 0.75, 3)), bd.pxy("TP1", "1")], PWR_W)
    bd.place("TP3", x_end + 5.0, 20.6)
    bd.via("GND", (round(x_end + 5.0, 3), 21.75))
    bd.track("GND", [bd.pxy("TP3", "1"), (round(x_end + 5.0, 3), 21.75)], 0.4)
    return dict(j1_end=j1_end, j2_end=j2_end, nb0=nb0, nc0=nc0, c1a=c1a, c2b=c2b)


def planes(bd, k):
    full = [(0, 0), (W, 0), (W, H), (0, H)]
    bd.zone("GND", "F.Cu", full, 0, "GND_top")
    bd.zone("GND", "In1.Cu", full, 0, "GND_L2")
    y_split = 11.6
    bd.zone("GND", "In2.Cu", [(0, 0), (W, 0), (W, y_split), (0, y_split)], 0, "GND_L3_rf")
    bd.zone("+3V3", "In2.Cu", [(0.5, y_split + 0.3), (W - 0.5, y_split + 0.3), (W - 0.5, H - 0.5), (0.5, H - 0.5)],
            1, "PWR_3V3_L3")
    bd.zone("GND", "B.Cu", full, 0, "GND_bottom")
    for name, sx, sy, sg in (("J1", 0.0, Y_IN, 1), ("J2", W, Y_OUT, -1)):
        x0, x1, hh = SMA_VOID
        xa, xb = sorted((sx + sg * x0, sx + sg * x1))
        bd.keepout(["In1.Cu", "In2.Cu"], [(xa, sy - hh), (xb, sy - hh), (xb, sy + hh), (xa, sy + hh)],
                   f"SMA_VOID_{name}")
    bd.text("LNA-915  BFP740F", (W / 2 + 2.5, 1.2), 0.8)
    bd.text("IN", (1.6, Y_IN - 4.2), 0.8)
    bd.text("OUT", (W - 2.0, Y_OUT - 4.2), 0.8)
    for ref, dx, dy, lab in (("TP1", 0, -1.2, "TP1 3V3"), ("TP2", 0, 1.3, "TP2 NCC"), ("TP3", 0, -1.2, "TP3 GND")):
        x, y = bd.pxy(ref, "1")
        bd.text(lab, (x + dx, y + dy), 0.8)
    bd.text("J3: 1=+3V3 2=GND", (15.0, H - 1.5), 0.8, layer="B.SilkS")
    bd.text("JLC04161H-7628", (15.0, H - 2.8), 0.8, layer="B.SilkS")
    # GND via fences along the 50 ohm lines, then a stitching grid
    bd.fence([k["j1_end"], k["c1a"]])
    bd.fence([k["c2b"], k["j2_end"]])
    n = bd.stitch_grid(1.5)
    return n


def normalise_uuids(path):
    text = path.read_text()
    seen = {}

    def sub(m):
        u = m.group(2)
        if u not in seen:
            seen[u] = str(_uuid.uuid5(NS, f"pcb/{len(seen)}"))
        return f'{m.group(1)}"{seen[u]}"'

    path.write_text(re.sub(r'(\((?:uuid|tstamp) )"([0-9a-f-]{36})"', sub, text))


def main():
    if PCB.exists() and "--force" not in sys.argv:
        print(f"{PCB.name} exists (hand-editable). Re-run with --force to overwrite.")
        return 1
    pcbnew.KIID.SeedGenerator(20261228)
    nl = read_netlist(export_netlist(), DESIGN)
    bd = Board(nl)
    load(bd)
    outline(bd)
    k = layout(bd)
    nstitch = planes(bd, k)
    (DESIGN / f"{PROJECT}.kicad_dru").write_text(S.DRU_TEXT)
    pro = DESIGN / f"{PROJECT}.kicad_pro"
    pro_bytes = pro.read_bytes()
    bd.b.Save(str(PCB))
    pro.write_bytes(pro_bytes)
    S.patch_board_file(PCB)
    normalise_uuids(PCB)
    ANALYSIS.mkdir(exist_ok=True)
    out = dict(board_mm=[W, H], lengths_mm={a: round(v, 3) for a, v in bd.lengths.items()},
               vias=len(bd.vias), stitch_vias=nstitch)
    (ANALYSIS / "pcb_lengths.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
