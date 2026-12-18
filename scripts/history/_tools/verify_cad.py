"""Verifica i pacchetti CAD in work\\cad: valore del simbolo, numero/nomi dei pin, footprint e pad."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "work" / "cad"
for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith("_")):
    edf = next(d.glob("*.edf"), None)
    olb = next(d.glob("*.OLB"), None) or next(d.glob("*.olb"), None)
    dra = next(d.glob("*.dra"), None)
    psm = next(d.glob("*.psm"), None)
    pads = sorted(p.name for p in d.glob("*.pad"))
    ports, value = [], "?"
    if edf:
        t = edf.read_text(encoding="utf-8", errors="ignore")
        value = (re.search(r'\(rename VALUE "Value"\)\s*\(string "([^"]*)"', t) or [None, "?"])[1]
        ports = re.findall(r'\(port\s*\(rename\s+\S+\s+"([^"]+)"', t)
    print(f"=== {d.name}")
    print(f"    valore : {value}")
    print(f"    pin    : {len(ports)} -> {', '.join(ports)}")
    print(f"    OLB    : {olb.name if olb else 'MANCA'}   DRA: {dra.name if dra else 'MANCA'}   PSM: {psm.name if psm else 'MANCA'}")
    print(f"    pad    : {', '.join(pads) if pads else '-'}")
