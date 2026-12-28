"""Drawn-wire schematic helpers on top of kicad_sch.py.

kicad_sch.Wirer joins every pin by a stub and a net label. That reads badly
on a small RF board, so this module draws real wires between pins instead
and keeps labels for the few nets that leave a block. Coordinates are mm.

finish() splits every wire at any connection point that lands on its
interior and adds a junction wherever three or more connections meet, so
the generated sheet behaves exactly as if it had been drawn in the GUI.
"""

from __future__ import annotations

import math

from kicad_sch import (Comp, Junction, Label, NoConnect, Note, PowerPort,
                       Sheet, SymbolCache, Wire, Wirer, _xform)

G = 2.54          # pin grid
H = 1.27          # connection grid


def sn(v: float, step: float = G) -> float:
    return round(math.floor(v / step + 0.5) * step, 4)


def r4(v: float) -> float:
    return round(v, 4)


class Draw:
    def __init__(self, sheet: Sheet, cache: SymbolCache):
        self.s = sheet
        self.c = cache
        self._w: Wirer | None = None

    # -- parts --------------------------------------------------------------
    def add(self, ref, lib, value, x, y, rot=0, mirror=None, dnp=False,
            unit=1, **props) -> Comp:
        if not props.get("Footprint"):
            # inherit the symbol's default footprint (emit_comp does not)
            import re as _re
            m = _re.search(r'\(property "Footprint" "([^"]+)"',
                           self.c.definition(lib) or "")
            if m:
                props["Footprint"] = m.group(1)
        comp = Comp(ref, lib, value, x, y, rot, unit=unit, props=dict(props),
                    mirror=mirror, dnp=dnp)
        self.s.comps.append(comp)
        self._w = None
        return comp

    @property
    def w(self) -> Wirer:
        if self._w is None:
            self._w = Wirer(self.s, self.c)
        return self._w

    def P(self, ref, pin):
        x, y = self.w.pin_xy(ref, pin)
        return r4(x), r4(y)

    def pt(self, a):
        if isinstance(a[0], str):
            return self.P(*a)
        return r4(a[0]), r4(a[1])

    def ends(self, ref):
        """Both pins of a two-terminal part, sorted left->right / top->bottom."""
        comp = next(c for c in self.s.comps if c.ref == ref)  # first unit
        pts = []
        for g in self.c.pins(comp.lib_id, comp.unit).values():
            dx, dy = _xform(g.x, g.y, comp.rot, comp.mirror)
            pts.append((r4(comp.x + dx), r4(comp.y + dy)))
        pts = sorted(set(pts))
        return pts[0], pts[-1]

    # -- wiring -------------------------------------------------------------
    def wire(self, *pts, vfirst=False):
        """Orthogonal polyline. Non-aligned hops turn once (h then v)."""
        p = [self.pt(a) for a in pts]
        for a, b in zip(p, p[1:]):
            if a == b:
                continue
            if a[0] == b[0] or a[1] == b[1]:
                self.s.wires.append(Wire(a[0], a[1], b[0], b[1]))
            else:
                k = (a[0], b[1]) if vfirst else (b[0], a[1])
                self.s.wires.append(Wire(a[0], a[1], k[0], k[1]))
                self.s.wires.append(Wire(k[0], k[1], b[0], b[1]))

    def gnd(self, a, dy=0.0):
        x, y = self.pt(a)
        if dy:
            self.wire((x, y), (x, y + dy))
        self.s.powers.append(PowerPort("GND", x, y + dy, 0))

    def rail(self, name, a, dy=0.0, rot=0):
        """Rail symbol, arrow up (rot 90 = pointing left), optionally lifted dy."""
        x, y = self.pt(a)
        if dy:
            self.wire((x, y), (x, y + dy))
        self.s.powers.append(PowerPort(name, x, y + dy, rot))

    def flag(self, a):
        x, y = self.pt(a)
        self.s.powers.append(PowerPort("PWR_FLAG", x, y, 0))

    def label(self, name, a, rot=0, kind="local", shape="passive"):
        x, y = self.pt(a)
        self.s.labels.append(Label(name, x, y, rot, kind, shape))

    def stub_label(self, ref, pin, name, kind="local", shape="passive",
                   length=G * 2):
        ex, ey, rot = self.w.stub(ref, pin, length)
        self.s.labels.append(Label(name, r4(ex), r4(ey), rot, kind, shape))

    def nc(self, ref, pin):
        x, y = self.P(ref, pin)
        self.s.no_connects.append(NoConnect(x, y))

    def nc_all(self, ref, pins):
        for p in pins:
            self.nc(ref, p)

    def note(self, text, x, y, size=1.27, bold=False):
        self.s.notes.append(Note(text, x, y, size, bold))

    # -- two-terminal parts -------------------------------------------------
    def series(self, ref, lib, value, a, length=None, dnp=False, **props):
        """Horizontal part to the right of point a. Returns its right node
        (snapped onto the 2.54 grid with a short wire if needed)."""
        ax, ay = self.pt(a)
        cx = sn(ax + G * 2)
        self.add(ref, lib, value, cx, ay, 90, dnp=dnp, **props)
        left, right = self.ends(ref)
        self.wire((ax, ay), left)
        out = (sn(right[0] + H * 0.99 + (length or 0)), ay)
        self.wire(right, out)
        return out

    def shunt(self, ref, lib, value, a, dnp=False, ground=True, **props):
        """Vertical part hanging below node a, bottom pin to GND."""
        ax, ay = self.pt(a)
        cy = sn(ay + 3.81 + H * 0.99)
        self.add(ref, lib, value, ax, cy, 0, dnp=dnp, **props)
        top, bot = self.ends(ref)
        self.wire((ax, ay), top)
        if ground:
            self.gnd(bot)
        return bot

    def vpart(self, ref, lib, value, a, dnp=False, **props):
        """Vertical part whose top pin meets node a. Returns bottom pin."""
        return self.shunt(ref, lib, value, a, dnp=dnp, ground=False, **props)

    # -- finish -------------------------------------------------------------
    def _comp_pins(self):
        pts = []
        for comp in self.s.comps:
            for g in self.c.pins(comp.lib_id, comp.unit).values():
                dx, dy = _xform(g.x, g.y, comp.rot, comp.mirror)
                pts.append((r4(comp.x + dx), r4(comp.y + dy)))
        return pts

    def _points(self):
        pts = []
        for comp in self.s.comps:
            for g in self.c.pins(comp.lib_id, comp.unit).values():
                dx, dy = _xform(g.x, g.y, comp.rot, comp.mirror)
                pts.append((r4(comp.x + dx), r4(comp.y + dy)))
        pts += [(r4(p.x), r4(p.y)) for p in self.s.powers]
        pts += [(r4(lb.x), r4(lb.y)) for lb in self.s.labels]
        return pts

    def finish(self):
        pins = self._points()
        # split wires at every interior connection point
        changed = True
        while changed:
            changed = False
            ends = [(r4(w.x1), r4(w.y1)) for w in self.s.wires] + \
                   [(r4(w.x2), r4(w.y2)) for w in self.s.wires]
            cand = set(ends) | set(pins)
            out = []
            for w in self.s.wires:
                a, b = (r4(w.x1), r4(w.y1)), (r4(w.x2), r4(w.y2))
                cut = None
                for p in cand:
                    if p in (a, b):
                        continue
                    if a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1]):
                        cut = p
                    elif a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0]):
                        cut = p
                    if cut:
                        break
                if cut:
                    out += [Wire(a[0], a[1], cut[0], cut[1]),
                            Wire(cut[0], cut[1], b[0], b[1])]
                    changed = True
                else:
                    out.append(w)
            self.s.wires = out
        # dedupe
        seen, uniq = set(), []
        for w in self.s.wires:
            k = tuple(sorted([(r4(w.x1), r4(w.y1)), (r4(w.x2), r4(w.y2))]))
            if k not in seen and k[0] != k[1]:
                seen.add(k)
                uniq.append(w)
        self.s.wires = uniq
        # junctions: >= 3 wire ends, or >= 2 wire ends on a pin/port
        deg: dict = {}
        for w in self.s.wires:
            for p in ((r4(w.x1), r4(w.y1)), (r4(w.x2), r4(w.y2))):
                deg[p] = deg.get(p, 0) + 1
        pinset = set(self._comp_pins())
        for p, n in sorted(deg.items()):
            if n >= 3 or (n >= 2 and p in pinset):
                self.s.junctions.append(Junction(*p))
        return self.s
