"""Scarica CAD da Ultra Librarian (pagine embedded dei produttori, es. TI) senza login.

ATTENZIONE (sess. 12): le pagine UL embedded TI contengono un reCAPTCHA. Il consenso passa,
ma QueueExport risponde "An error occurred" → il download NON è automatizzabile.
Il flusso resta qui documentato per riferimento; in pratica si scarica a mano dal browser
(vedi work\\cad\\README.md).

Uso:
    python _tools\\ul_download.py --gpn INA333 --package DRG --pin 8 --formats 33,31 --out work\\cad\\INA333.zip

Formati (valore checkbox del sito UL):
    33 = OrCAD Capture v23.1+ (simbolo .OLB/.LIB)      31 = OrCAD/Allegro PCB Editor v23.1+ (footprint)
     8 = OrCAD Capture v17.x                            5 = OrCAD/Allegro PCB Editor v17.x
    37 = STEP                                            57 = STL
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
BASE = "https://vendor.ultralibrarian.com"


def parse_page(html: str) -> dict:
    d = {}
    d["part_id"] = re.search(r'id="PartUniqueId" name="PartUniqueId" value="([^"]+)"', html).group(1)
    d["token"] = re.search(r'name="__RequestVerificationToken" type="hidden" value="([^"]+)"', html).group(1)
    for key in ("CheckUrl", "DownloadUrl", "StartUrl", "ConsentAction"):
        m = re.search(r"ultralibrarian\.export\." + key + r"\s*=\s*'([^']+)'", html)
        d[key] = m.group(1).replace("\\/", "/") if m else None
    return d


def export_options(html: str) -> dict:
    """Valori dei select export_options[0..] (pin ordering, units)."""
    out = {}
    for m in re.finditer(r'<select name="export_options\[(\d)\][^>]*>(.*?)</select>', html, re.S):
        first = re.search(r'<option[^>]*value="([^"]*)"', m.group(2))
        if first:
            out["export_options[%s]" % m.group(1)] = first.group(1)
    return out


def download(gpn: str, package: str, pin: int, formats: list[str], out: Path, vendor: str = "TI",
             vendor_path: str = "/TI") -> Path:
    s = requests.Session()
    s.headers.update(UA)
    url = f"{BASE}{vendor_path}/embedded/?gpn={gpn}&package={package}&pin={pin}&sid=&c=1"
    r = s.get(url, timeout=60)
    r.raise_for_status()
    html = r.text
    info = parse_page(html)
    opts = export_options(html)
    print(f"pagina {gpn} {package} pin={pin}: {r.status_code}, token={len(info['token'])} car.")

    # 1) consenso T&C
    consent_value = "on"
    m = re.search(r'<input[^>]*class="[^"]*consentRequest[^"]*"[^>]*>', html)
    if m and 'value="' in m.group(0):
        consent_value = re.search(r'value="([^"]*)"', m.group(0)).group(1)
    h = {"RequestVerificationToken": info["token"], "X-Requested-With": "XMLHttpRequest",
         "Referer": url, "Origin": BASE}
    rc = s.post(BASE + info["ConsentAction"], headers=h,
                data={"checkedConsentIds[]": consent_value, "unCheckedConsentIds[]": []}, timeout=60)
    print("consent:", rc.status_code, rc.text[:120])

    # 2) queue export: serializza il form (exports multipli + export_options + current_url)
    pairs = [("PartUniqueId", info["part_id"])]
    pairs += [("exports", f) for f in formats]
    pairs += list(opts.items())
    pairs += [("TermsAndConditions", consent_value),
              ("__RequestVerificationToken", info["token"]),
              ("current_url", url)]
    rq = s.post(BASE + info["StartUrl"], headers=h, data=pairs, timeout=90)
    print("queue:", rq.status_code, rq.text[:200])
    rq.raise_for_status()
    js = rq.json()
    if not js.get("success"):
        raise RuntimeError(f"export non accettato: {js}")
    qtoken = js["token"]

    # 3) poll CheckQueue
    for _ in range(60):
        time.sleep(2)
        c = s.get(BASE + info["CheckUrl"] + "&queueToken=" + qtoken, headers=h, timeout=60)
        st = c.json().get("state")
        if st == 2:
            break
        if st in (3, 4):
            raise RuntimeError(f"export fallito (state {st}): {c.text[:200]}")
    else:
        raise RuntimeError("timeout in attesa dell'export")

    # 4) download zip
    d = s.get(BASE + info["DownloadUrl"] + "&queueToken=" + qtoken, headers=h, timeout=180)
    d.raise_for_status()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(d.content)
    print(f"ok: {out} ({len(d.content)} byte)")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gpn", required=True)
    ap.add_argument("--package", required=True)
    ap.add_argument("--pin", type=int, required=True)
    ap.add_argument("--formats", default="33", help="valori exports separati da virgola")
    ap.add_argument("--out", required=True)
    ap.add_argument("--vendor", default="TI")
    ap.add_argument("--vendor-path", default="/TI")
    a = ap.parse_args()
    download(a.gpn, a.package, a.pin, a.formats.split(","), Path(a.out), a.vendor, a.vendor_path)


if __name__ == "__main__":
    sys.exit(main())
