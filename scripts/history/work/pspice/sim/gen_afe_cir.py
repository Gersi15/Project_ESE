"""Genera il netlist PSpice del front-end (02_PIEZO_AFE) per la simulazione transient.

Uso:  python gen_afe_cir.py <AHIT> <file.cir> [tstop]
  AHIT = ampiezza (V) della sorgente equivalente del piezo (ramo motorio).
Usa i modelli in questa cartella: ina333.lib, opax333.lib, bav99.lib.
"""
import sys
from pathlib import Path

AHIT = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("afe_sim.cir")
TSTOP = sys.argv[3] if len(sys.argv) > 3 else "25m"

# --- parametri di progetto (vedi CALCOLI.md, sess. 11) ---
C0 = "16n"        # PUI AB2746B-LW100-R: C0 = 16 nF
RM = "250"        # R1 <= 250 ohm
QM = 30.0         # fattore di merito scelto per il ramo motorio (realistico per disco piezo)
import math
_w0 = 2 * math.pi * 4600.0
_cm = 1.0 / (_w0 * 250.0 * QM)          # Cm da Qm = 1/(w0 Cm Rm)
_lm = 1.0 / (_w0 ** 2 * _cm)            # Lm da f0
CM = f"{_cm*1e9:.3f}n"                  # ~4.613 nF
LM = f"{_lm:.4f}"                       # ~0.2596 H
RPZ = "10k"       # R_PZ1, R_PZ2
RBIAS = "100k"    # R_BIAS1, R_BIAS2 (Q7)
CCM = "100p"      # C_IN_CM1, C_IN_CM2 (Q7)
RG = "100k"       # guadagno G = 2
RFILT = "1k"      # R_FILT (Q7)
CFILT = "22n"     # C_FILT (Q7)
CVREF = "100n"    # C_VREF
RISO = "1k"      # R_iso in serie a C_VREF (stabilita' del buffer)
RV1 = "1meg"      # R_VREF1
RV2 = "1meg"      # R_VREF2
F0 = 4600.0       # Hz (risonanza piezo)
TAUM = "2m"       # decadimento meccanico (burst ~ 2 ms)
T0 = "1.5m"       # istante del colpo (dopo l'accensamento con UIC)

cir = f"""* ============================================================================
* Fencing Hit Detector - front-end analogico (02_PIEZO_AFE) - TRANSIENT
* generato da gen_afe_cir.py   AHIT={AHIT:g} V   tstop={TSTOP}
* ============================================================================
.INC ina333.lib
.INC opax333.lib
.INC bav99.lib

* ---- alimentazione (rampa: il transitorio parte da 0 con UIC, niente bias) ----
V33   V3V3 0 PULSE(0 3.3 0 20u 20u)

* ---- piezo: modello di van Dyke  (C0 || [Rm-Lm-Cm + sorgente del colpo]) ----
* il colpo parte a T0 (dopo l'assestamento dell'accensione) tramite VGATE
VGATE GATE 0 PULSE(0 1 {T0} 30u 30u 1 100)
C0    PZP PZN {C0}
RM1   PZP M1 {RM}
LM1   M1  M2 {LM}
EHIT  M2  M3 VALUE = {{ V(GATE) * {AHIT:g} * sin(2*PI*{F0:g}*(TIME-{T0})) * exp(-(TIME-{T0})/{TAUM}) }}
CM1   M3  PZN {CM}

* ---- rete d'ingresso -------------------------------------------------------
RPZ1  PZP AP {RPZ}
RPZ2  PZN AN {RPZ}
RBIAS1 AP VREFF {RBIAS}
RBIAS2 AN VREFF {RBIAS}
CCM1  AP 0 {CCM}
CCM2  AN 0 {CCM}

* ---- clamp BAV99 (un package per linea: pin3 = segnale, pin1 = GND, pin2 = 3V3) ----
XDH_P  AP  V3V3 BAV99
XDL_P  0   AP   BAV99
XDH_N  AN  V3V3 BAV99
XDL_N  0   AN   BAV99

* ---- INA333 (G = 1 + 100k/RG = 2) --------------------------------------------
XINA  AP AN V3V3 0 INAOUT VREFF RG1 RG2 INA333
RG1   RG1 RG2 {RG}

* ---- VREF = 1.65 V: partitore 1M/1M + buffer OPA333 + R_iso + C_VREF -------------
* (il macromodello OPA333 oscilla a ~6 kHz con 100 nF diretto in uscita: serve R_iso)
RV1   V3V3 VREFD {RV1}
RV2   VREFD 0   {RV2}
XOP   VREFD VREF V3V3 0 VREF OPAx333
RISO  VREF VREFF {RISO}
CVREF VREFF 0 {CVREF}

* ---- filtro anti-alias d'uscita + carico ADC ----------------------------------
RFILT INAOUT AFEOUT {RFILT}
CFILT AFEOUT 0 {CFILT}
RADC  AFEOUT 0 1meg

* ---- analisi --------------------------------------------------------------------
.OPTIONS ITL4=200 METHOD=GEAR ABSTOL=1e-9 VNTOL=1e-4 RELTOL=1e-3
.TRAN 1u {TSTOP} 0 1u UIC
.PRINT TRAN V([PZP]) V([PZN]) V([AP]) V([AN]) V([INAOUT]) V([AFEOUT]) V([VREFF])
.END
"""

OUT.write_text(cir, encoding="ascii")
print(f"scritto {OUT} (AHIT={AHIT:g} V)")
