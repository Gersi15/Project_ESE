"""Legge il file .out di PSpice (tabelle .PRINT TRAN) e stampa/salva i dati in CSV.

Uso: python parse_out.py <file.out> [file.csv]
PSpice spezza le colonne in piu' tabelle (una per "pagina"); qui si uniscono per TIME.
Stampa: per colonna i valori di picco e l'istante del picco.
"""
import sys
from pathlib import Path

import numpy as np

out = Path(sys.argv[1])
csv = Path(sys.argv[2]) if len(sys.argv) > 2 else out.with_suffix(".csv")

lines = out.read_text(errors="ignore").splitlines()
tables = []          # lista di (header_list, np.array)
i = 0
n = len(lines)
while i < n:
    s = lines[i].strip()
    parts = s.split()
    if parts and parts[0] == "TIME":
        cols = [c.replace("V([", "").replace("])", "") for c in parts]
        rows = []
        j = i + 1
        while j < n:
            sj = lines[j].strip()
            if not sj:
                j += 1
                if rows:
                    break
                continue
            try:
                vals = [float(x) for x in sj.split()]
            except ValueError:
                break
            if len(vals) != len(cols):
                break
            rows.append(vals)
            j += 1
        if rows:
            tables.append((cols, np.array(rows)))
        i = j
    else:
        i += 1

if not tables:
    print("nessuna tabella trovata in", out)
    sys.exit(1)

# unione per tempo (tutte le tabelle hanno la stessa griglia temporale)
t = tables[0][1][:, 0]
names = []
data = {"t": t}
for cols, arr in tables:
    if len(arr) != len(t) or not np.allclose(arr[:, 0], t):
        continue
    for k, c in enumerate(cols[1:], start=1):
        names.append(c)
        data[c] = arr[:, k]

mat = np.column_stack([data[k] for k in ["t"] + names])
np.savetxt(csv, mat, delimiter=",", header=",".join(["t"] + names), comments="", fmt="%.6g")
print(f"tabella: {mat.shape[0]} punti, colonne: t, {', '.join(names)} -> {csv}")
for c in names:
    v = data[c]
    imax = int(np.argmax(v))
    imin = int(np.argmin(v))
    print(f"  {c:>8}: max={v[imax]:+9.4f} @ {t[imax]*1e3:8.4f} ms   min={v[imin]:+9.4f} @ {t[imin]*1e3:8.4f} ms")
if "PZP" in data and "PZN" in data:
    d = data["PZP"] - data["PZN"]
    print(f"  V(PZP)-V(PZN): max={d.max():+8.3f} min={d.min():+8.3f} -> picco {(d.max()-d.min())/2:.3f} V")
if "AP" in data and "AN" in data:
    d = data["AP"] - data["AN"]
    print(f"  V(AP)-V(AN):   max={d.max():+8.3f} min={d.min():+8.3f}")
