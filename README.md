# ESE — Fencing Hit Detector (Politecnico di Torino)

Stato: libreria simboli, progetto OrCAD, datasheet e risultati di simulazione pronti.
Prossimo passo: schematico multi-pagina in OrCAD Capture (Step 5), poi footprint in
OrCAD X PCB Editor e netlist (Step 6).

## Cosa c'e' nelle cartelle

- `components.md` — elenco conciso di tutti i componenti (MPN + cosa sono, in inglese)
- `ORCAD_LABORATORIES/` — il workspace OrCAD (usare cosi' com'e'):
  - `workspace/libraries/symbols/FENCING_LIB.OLB` — libreria simboli unica (18 componenti)
  - `workspace/libraries/symbols/TEMPLATES.OLB` — libreria template di Cadence
  - `workspace/libraries/footprints/` — footprint (`.dra` / `.psm` / `.pad`) dei lab + aggiunti
  - `workspace/libraries/STEP/SOT23-5.stp` — modello 3D
  - `workspace/projects/fencinghitdetector/` — progetto Capture: `FENCINGHITDETECTOR.DSN`,
    `fencinghitdetector.opj`, `FENCINGHITDETECTOR.png`, `fencinghitdetector_output/`
- `datasheets/` — i 26 datasheet PDF dei componenti
- `assets/` — `ina333_stencil.fsm` (stencil WSON-8 per Presto), `SOT23-5.stp`
- `work/pspice/sim/` — simulazione PSpice del front-end (Step 4): netlist `afe_30V.cir` e
  `afe_50V.cir`, modelli `ina333.lib` / `opax333.lib` / `bav99.lib`, numeri in
  `risultati_afe.txt`, figure `fig_*.png` (ingressi e uscita per i colpi da 30 V e 50 V,
  recupero del bias)

## Per aprire il progetto

1. Il `.opj` punta a `C:\ORCAD_LABORATORIES\workspace\libraries\symbols\FENCING_LIB.OLB`:
   creare la junction con
   `cmd /c mklink /J C:\ORCAD_LABORATORIES "<percorso>\ORCAD_LABORATORIES"`
   (oppure in Capture: `Add File...` -> `workspace/libraries/symbols/FENCING_LIB.OLB`).
2. OrCAD X PCB Editor: `File > New > Footprint`, poi
   `Edit > Preferences > Libraries > Directories & Paths`: aggiungere come prima voce
   `.../ORCAD_LABORATORIES/workspace/libraries/footprints` in `psmpath Items` e `padpath Items`.

## Note per lo schematico (Step 5) e i footprint (Step 6)

- Valori/particolari: `R_ISO = 1 kOhm` in serie all'uscita dell'OPA333 (buffer VREF),
  2x100 pF in ingresso al piezo, R_BIAS = 100 kOhm, R_LED = 100 Ohm, filtro uscita
  1 kOhm + 22 nF, 10 pF su ciascun pin del quarzo 32,768 kHz, nessun condensatore sul
  quarzo 24 MHz (load cap interne al CC2640R2F).
- Il simbolo del quarzo si chiama `TSX-3225_250000MF18X-G0` (variante 25 MHz, stesso package
  e pinout): usare lo stesso simbolo con Value `TSX-3225 24.0000MF15X-AC3`.
- Footprint da disegnare in Presto: `sot23-5_dbv`, `ina333_wson8`, `molex_1051640001`,
  `evq_p7c01p`, `cc2640_rhb32`, `xtal_2012`, 0603 (`smdres`/`smdcap` dei lab), via.
