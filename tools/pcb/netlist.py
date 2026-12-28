"""Read the KiCad s-expression netlist that gen_pcb builds the board from.

Stdlib only, and Python 3.9 compatible: gen_pcb runs under KiCad's bundled
interpreter (3.9), which is the only one that can import pcbnew.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Tuple


@dataclass
class NlComp:
    ref: str
    value: str
    footprint: str            # "lib:name" or "" if unassigned
    sheet: str                # "RX Front End"
    path: str                 # KIID path "/<sheet-uuid>/<symbol-uuid>"
    props: Dict[str, str] = field(default_factory=dict)
    dnp: bool = False


@dataclass
class Netlist:
    comps: Dict[str, NlComp]
    nets: Dict[str, List[Tuple[str, str]]]   # net name -> [(ref, pad)]

    def bare(self, net: str) -> str:
        return net.rsplit("/", 1)[-1]

    def net_of(self, ref: str, pad: str) -> str:
        for n, nodes in self.nets.items():
            if (ref, pad) in nodes:
                return n
        return ""


def _q(blk: str, key: str) -> str:
    m = re.search(r'\(%s "((?:[^"\\]|\\.)*)"\)' % key, blk)
    return m.group(1) if m else ""


def dnp_refs(design: Path) -> set:
    """References whose schematic symbol carries ``(dnp yes)``.

    The kicadsexpr netlist does not export the DNP flag, so it is read from
    the sheet files. Each placed symbol's instance block names its reference.
    """
    refs = set()
    for f in Path(design).glob("*.kicad_sch"):
        t = f.read_text()
        for m in re.finditer(r"\n\t\(symbol\n", t):
            end = t.find("\n\t)\n", m.end())
            blk = t[m.end():end]
            if "(dnp yes)" in blk:
                r = re.search(r'\(reference "([^"]+)"\)', blk)
                if r:
                    refs.add(r.group(1))
    return refs


def read(path: Path, design: Path = None) -> Netlist:
    text = Path(path).read_text()
    dnp = dnp_refs(design) if design else set()
    comp_sec = text[text.index("(components"):text.index("(libparts")]
    comps: Dict[str, NlComp] = {}
    for blk in re.split(r"\n\t\t\(comp\b", comp_sec)[1:]:
        ref = _q(blk, "ref")
        sp = re.search(r'\(sheetpath\s*\(names "([^"]*)"\)\s*'
                       r'\(tstamps "([^"]*)"\)', blk)
        # The symbol's own tstamp is the (tstamps ...) that is NOT inside
        # (sheetpath ...): the last one in the block.
        sym = re.findall(r'\(tstamps "([^"]*)"\)', blk)[-1]
        props = dict(re.findall(r'\(property\s*\(name "([^"]+)"\)\s*'
                                r'\(value "((?:[^"\\]|\\.)*)"\)', blk))
        # Datasheet and Description are standard fields: the netlist writes
        # them under (fields ...), not as (property ...) entries.
        for fname, fval in re.findall(
                r'\(field\s*\(name "(Datasheet|Description)"\) "((?:[^"\\]|\\.)*)"\)',
                blk):
            props.setdefault(fname, fval)
        comps[ref] = NlComp(
            ref=ref, value=_q(blk, "value"), footprint=_q(blk, "footprint"),
            sheet=sp.group(1).strip("/") if sp else "",
            path=(sp.group(2) if sp else "/") + sym,
            props=props,
            dnp=ref in dnp,
        )
    nets: Dict[str, List[Tuple[str, str]]] = {}
    body = text[text.index("(nets"):]
    for blk in re.split(r"\n\t\t\(net\b", body)[1:]:
        name = _q(blk, "name")
        nets[name] = re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk)
    return Netlist(comps, nets)
