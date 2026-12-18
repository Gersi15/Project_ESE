"""Scarica i datasheet dei componenti del Fencing Hit Detector nella cartella Labs/.

Uso:  python _tools\\fetch_datasheets.py [--dry]
Salta i file gia' presenti. Verifica l'header %PDF del file scaricato.
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "Labs"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

# (nome file da salvare, [url da provare in ordine])
ITEMS = [
    ("cc2640r2f_datasheet.pdf", ["https://www.ti.com/lit/ds/symlink/cc2640r2f.pdf"]),
    ("tps7a02_datasheet.pdf", ["https://www.ti.com/lit/ds/symlink/tps7a02.pdf"]),
    ("opa333_datasheet.pdf", ["https://www.ti.com/lit/ds/symlink/opa333.pdf"]),
    ("an043_antenna_swra117.pdf", ["https://www.ti.com/lit/an/swra117d/swra117d.pdf"]),
    ("usblc6-2_datasheet.pdf", ["https://www.st.com/resource/en/datasheet/usblc6-2.pdf"]),
    ("bav99_datasheet.pdf", [
        "https://assets.nexperia.com/documents/data-sheet/BAV99_SER.pdf",
        "https://www.vishay.com/docs/85542/bav99.pdf",
    ]),
    ("2n7002_datasheet.pdf", [
        "https://assets.nexperia.com/documents/data-sheet/2N7002.pdf",
        "https://www.onsemi.com/pdf/datasheet/2n7002lt1-d.pdf",
    ]),
    ("bss84_datasheet.pdf", [
        "https://assets.nexperia.com/documents/data-sheet/BSS84P.pdf",
        "https://www.onsemi.com/pdf/datasheet/bss84-d.pdf",
    ]),
    ("jst_sh_datasheet.pdf", [
        "https://www.jst-mfg.com/product/pdf/eng/eSH.pdf",
        "https://media.digikey.com/pdf/Data%20Sheets/JST%20PDFs/eSH.pdf",
    ]),
    ("wurth_150060gs75000_led.pdf",
     ["https://www.we-online.com/components/products/datasheet/150060GS75000.pdf"]),
    ("epson_tsx-3225.pdf",
     ["https://support.epson.biz/td/api/doc_check.php?dl=brief_TSX-3225&lang=en"]),
]


def fetch(name: str, urls: list[str], dry: bool) -> str:
    dst = LABS / name
    if dst.exists() and dst.stat().st_size > 10_000:
        return f"skip (esiste, {dst.stat().st_size} B)"
    if dry:
        return "dry-run"
    errs = []
    for url in urls:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf,*/*"})
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = resp.read()
        except Exception as exc:  # noqa: BLE001
            errs.append(f"{type(exc).__name__}: {exc}")
            continue
        if not data.lstrip()[:5].startswith(b"%PDF"):
            head = data[:60].decode("latin1", "replace").replace("\n", " ")
            errs.append(f"non-PDF ({len(data)} B): {head}")
            continue
        dst.write_bytes(data)
        return f"OK {len(data)} B  <- {url}"
    return "ERRORE " + " | ".join(errs)


def main() -> int:
    dry = "--dry" in sys.argv
    for name, urls in ITEMS:
        print(f"{name:32s} {fetch(name, urls, dry)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
