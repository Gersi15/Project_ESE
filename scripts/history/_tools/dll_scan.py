"""Piccolo helper: cerca stringhe nel DLL Tcl DBO di Capture per capire le firme API."""
import re
import sys

DLL = r"C:\Cadence\OrCADX_26.1\tools\bin\orDb_Dll_Tcl64.dll"
b = open(DLL, "rb").read()

pat = sys.argv[1].encode()
for m in list(re.finditer(pat, b))[:30]:
    p = m.start()
    seg = b[max(0, p - 120):p + 160].decode("latin-1").replace("\x00", "|")
    print("----", p)
    print(seg)
