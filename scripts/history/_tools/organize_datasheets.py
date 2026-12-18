"""Riordina i file sparsi in Labs/: datasheet -> datasheets/, asset -> assets/, doppioni -> backups/.

Usage:  python _tools/organize_datasheets.py --dry-run
        python _tools/organize_datasheets.py

Lascia in Labs/ SOLO il materiale del corso (Lab 0..6, BLE_TH_Sensor, FullAdder, VIEWS).
I file vengono SPOSTATI (non copiati) e rinominati solo se il nome originale era criptico.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABS = ROOT / "Labs"
DS = ROOT / "datasheets"
ASSETS = ROOT / "assets"

# sorgente in Labs/ -> nome in datasheets/  (nome nuovo solo se l'originale era poco chiaro)
DATASHEETS = {
    "150060GS75000.pdf": "150060GS75000.pdf",                      # LED verde 0603 Wurth
    "2N7002.pdf": "2N7002.pdf",                                    # N-MOS SOT-23 (Nexperia)
    "7BB-27-4L0.pdf": "Murata_7BB-27-4L0_DISCONTINUED.pdf",       # piezo Ø27 (EOL 2026!)
    "an043_antenna_swra117.pdf": "an043_antenna_swra117.pdf",      # TI AN043 antenna
    "bav99_datasheet.pdf": "bav99_datasheet.pdf",                  # clamp BAV99
    "BLM18HE152SN1.pdf": "BLM18HE152SN1.pdf",                      # ferrite 0603
    "bss84_datasheet.pdf": "bss84_datasheet.pdf",                  # P-MOS SOT-23
    "cc2640r2f_datasheet.pdf": "cc2640r2f_datasheet.pdf",          # MCU BLE
    "CEM-1203(42).pdf": "CEM-1203(42).pdf",                        # buzzer Same Sky
    "eSH.pdf": "JST_SH_connector_eSH.pdf",                         # connettore JST SH
    "EVQ-P7C01P_sw_lt_eng_3529s_side-1289027.pdf": "EVQ-P7C01P_sw_lt_eng_3529s_side-1289027.pdf",
    "ina333_datasheet.pdf": "ina333_datasheet.pdf",                # INA333
    "JELF243B-0086.pdf": "Murata_LQM18DN100M70_JELF243B-0086.pdf", # induttore 10 uH DC/DC
    "MAX1555_datasheet.pdf": "MAX1555_datasheet.pdf",              # charger
    "MAX1555_21-0057_physicalChipDimension.PDF": "MAX1555_21-0057_physicalChipDimension.PDF",
    "MAX1555_90-0174_padstackDimension.PDF": "MAX1555_90-0174_padstackDimension.PDF",
    "max1555_chipPhysicalDimension_21-0113.PDF": "max1555_chipPhysicalDimension_21-0113.PDF",
    "max1555_padsPhysicalDimension_90-0241.PDF": "max1555_padsPhysicalDimension_90-0241.PDF",
    "molex_1051640001_sd.pdf": "molex_1051640001_sd.pdf",          # micro-USB
    "opa333_datasheet.pdf": "opa333_datasheet.pdf",                # buffer VREF
    "SC20S-7PF20PPM.pdf": "Epson_TSX-3225_crystal_unit.pdf",       # ATTENZIONE: contenuto = famiglia TSX-3225/FA-238 (24 MHz), NON SC20S
    "tps7a02_datasheet.pdf": "tps7a02_datasheet.pdf",              # LDO 3V3
    "usblc6-2_datasheet.pdf": "usblc6-2_datasheet.pdf",            # ESD USB
}

ASSET_FILES = [
    "ina333_stencil.fsm",            # Flash Symbol stencil (gia' copiato in workspace\libraries\footprints)
    "SOT23-5.stp",                   # modello 3D (gia' copiato in workspace\libraries\STEP)
    "EC-classification-ENGLISH-200316.png",
]

DUPLICATES = {
    "MAX1555_datasheet (2).pdf": ROOT / "backups" / "duplicati" / "MAX1555_datasheet (2).pdf",
}


def main() -> None:
    dry = "--dry-run" in sys.argv
    assert LABS.is_dir(), "Labs/ non trovato"
    actions: list[tuple[Path, Path]] = []

    for src_name, dst_name in DATASHEETS.items():
        actions.append((LABS / src_name, DS / dst_name))
    for name in ASSET_FILES:
        actions.append((LABS / name, ASSETS / name))
    for src_name, dst in DUPLICATES.items():
        actions.append((LABS / src_name, dst))

    missing = [str(s.relative_to(ROOT)) for s, _ in actions if not s.exists()]
    clashes = [str(d.relative_to(ROOT)) for s, d in actions if s.exists() and d.exists()]

    for src, dst in actions:
        if not src.exists():
            continue
        rel = f"{src.relative_to(ROOT)}  ->  {dst.relative_to(ROOT)}"
        if dry or dst.exists():
            print(("SKIP  " if dst.exists() else "DRY   ") + rel)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        print("MOVE  " + rel)

    if missing:
        print("\nNon trovati (gia' spostati?): " + ", ".join(missing))
    if clashes:
        print("Esistono gia' a destinazione (non toccati): " + ", ".join(clashes))


if __name__ == "__main__":
    main()
