"""Genera CALCOLI.md: il report leggibile di tutti i calcoli di progetto.

Uso:        python scripts\\calcola_tutto.py     (riscrive CALCOLI.md nella radice)
Solo AFE:   python scripts\\afe_design.py
Solo bat.:  python scripts\\power_budget.py

I numeri in CALCOLI.md NON sono scritti a mano: sono l'output dei due script
(catturato con redirect_stdout) inserito nei blocchi di testo. Le spiegazioni sono
testo fisso in questo file. Se cambia un valore -> si modifica lo script -> si rigenera.
"""
from __future__ import annotations

import contextlib
import io
from datetime import datetime
from pathlib import Path

import afe_design
import power_budget

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "CALCOLI.md"


def capture(mod):
    """Esegue mod.main() e restituisce l'output come stringa."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mod.main()
    return buf.getvalue().rstrip()


def block(text):
    """Blocco di codice markdown."""
    return ["```text", text, "```", ""]


def crystal_table():
    """Load caps del quarzo 32,768 kHz: C = 2·(CL − C_stray), CL = 7 pF (SC-20S)."""
    cl = 7.0
    rows = ["| C_stray stimato (pin + PCB) | C per lato = 2·(CL − C_stray) |",
            "|---|---|"]
    for c in (1.0, 2.0, 3.0):
        rows.append(f"| {c:.0f} pF | {2 * (cl - c):.0f} pF |")
    return rows


def main():
    afe_out = capture(afe_design)
    pw_out = capture(power_budget)
    today = datetime.now().strftime("%Y-%m-%d")
    psp_file = ROOT / "work" / "pspice" / "sim" / "risultati_afe.txt"
    psp_res = psp_file.read_text(encoding="utf-8").rstrip() if psp_file.exists() \
        else "(eseguire work\\pspice\\sim\\report_afe.py)"

    md = [
        "# Calcoli di progetto — Fencing Hit Detector",
        "",
        f"> **Generato** il {today} da `scripts\\calcola_tutto.py` — **non modificare a mano**.",
        "> I numeri sono l'output di `scripts\\afe_design.py` e `scripts\\power_budget.py`",
        "> (blocchi `text` qui sotto); le spiegazioni sono testo fisso nel generatore.",
        "> Per aggiornare: si cambia il valore nello script → `python scripts\\calcola_tutto.py`.",
        "> In caso di discrepanza tra prosa e blocchi, **vincono i blocchi**.",
        "",
        "Fonti dei dati numerici: i datasheet in `datasheets/` (testi in `_extracted/datasheets/`),",
        "le scelte di `DESIGN_DECISIONS.md` (§2 e §6) e le specifiche delle slide (§3 di `PROJECT_CONTEXT.md`).",
        "",
        "---",
        "",
        "## 1. Dati di partenza",
        "",
        "| Grandezza | Valore usato | Fonte |",
        "|---|---|---|",
        "| Piezo PZT1 (PUI AB2746B-LW100-R): f_res | 4 600 ± 500 Hz | datasheet PUI |",
        "| Piezo: C0 statica (100 Hz) | 16 nF ± 30 % | datasheet PUI |",
        "| Piezo: R1 (impedenza a risonanza) | ≤ 250 Ω | datasheet PUI |",
        "| Piezo: tensione di picco max | 30 Vp-p | datasheet PUI |",
        "| Rail analogico `3V3_ANA` | 3,3 V | progetto (LDO TPS7A02 + ferrite FB1) |",
        "| `VREF` | 1,65 V = 3V3/2 | progetto (partitore 1 MΩ/1 MΩ + OPA333) |",
        "| Clamp BAV99: VF | 715 mV @ 1 mA, 855 mV @ 10 mA | datasheet |",
        "| Clamp BAV99: IF / IFRM | 215 mA / 450 mA | datasheet |",
        "| INA333: G, banda, IB | G = 1 + 100 kΩ/RG; 150 kHz (G=1) / 35 kHz (G=10); IB ≤ 200 pA; uscita a 50 mV dai rail | datasheet |",
        "| OPA333 | Vos ≤ 10 µV, IB ≤ 200 pA, Iq 17 µA (25 max) | datasheet |",
        "| ADC CC2640R2F | 12 bit, fino a 200 kS/s, fondo scala = VDDS (3,3 V) o rif. interna 4,3 V | datasheet |",
        "| Batteria | LiPo 150 mAh, 3,7 V nominale | slide 4 |",
        "| Consumo dichiarato (da verificare) | 0,68 mA in uso / 72 µA idle | slide 15 |",
        "",
        "---",
        "",
        "## 2. Front-end analogico (pagina `02_PIEZO_AFE`)",
        "",
        "Catena: `PIEZO` → R serie 10 kΩ (per lead) → bias verso `VREF` → clamp BAV99 → INA333 (G = 2, REF = 1,65 V)",
        "→ filtro RC → ADC + comparatore.",
        "",
        "### 2.1 Il piezo e la R di serie da 10 kΩ — perché non attenuano",
        "",
        "A riposo il piezo è un condensatore C0 = 16 nF; a 4,6 kHz la sua reattanza è 1/(2π·f·C) ≈ 2,2 kΩ.",
        "**A risonanza però il piezo si comporta come R1 (≤ 250 Ω) in parallelo a C0**: l'impedenza vista",
        "dall'ingresso scende a ~248 Ω, quindi il partitore con R = 10 kΩ dà V_in/V_th = 10k/(10k+248) = 0,976",
        "(solo −0,21 dB).",
        "",
        "- **Conclusione**: i 10 kΩ non servono ad attenuare (il classico 1/(2πRC) = 1 kHz con 16 nF non vale",
        "  qui, perché a risonanza il piezo NON è un condensatore) ma a **limitare la corrente** verso il clamp",
        "  e i diodi interni dell'INA333. L'attenuazione vera la fa il clamp (~4,1 V).",
        "",
        "### 2.2 Clamp BAV99 — corrente, tensione, energia",
        "",
        "Formula usata: I = (V_pk − (V_rail + V_F)) / R_serie, con V_F del BAV99 interpolato in log-log tra",
        "i due punti del datasheet (715 mV @ 1 mA → 855 mV @ 10 mA) e iterata fino a convergenza.",
        "",
        "- Clamp alto (verso 3V3_ANA) e clamp basso (verso GND) sono i due diodi del BAV99; il picco positivo",
        "  viene tagliato a ≈ 3,3 V + V_F ≈ 4,1 V, quello negativo a ≈ −0,8 V.",
        "- L'**energia** dell'impulso si stima con ½·C0·V_pk² (scarica di C0): ordine di grandezza 10–20 µJ,",
        "  cioè a 1 colpo/s qualche µW medio; la potenza di picco nella R da 10 kΩ è ~0,2 W per ~160 µs",
        "  → resistenza 0603 1/10 W accettabile (è un impulso, non potenza continua).",
        "- **Margini**: IF del BAV99 215 mA (×50–×80), corrente max ammessa dall'INA333 10 mA (×2–×4).",
        "  È il margine più stretto: **non ridurre la R serie sotto i 10 kΩ**.",
        "- Nota: il limite assoluto dell'INA333 è (V−)−0,3 V … (V+)+0,3 V = −0,3 … +3,6 V, quindi il clamp a 4,1 V",
        "  supera di ~0,5 V il rail: i diodi ESD interni dell'INA333 conducono quel poco di corrente (pochi mA,",
        "  limitati da R), che è esattamente ciò per cui ci sono i 10 kΩ. In PSpice si vede se il modello lo riproduce.",
        "",
        "### 2.3 Bias (R3, R4) e recupero del piezo — scelta: 100 kΩ",
        "",
        "I due ingressi sono polarizzati a VREF tramite R3 = R4 = R. La carica immagazzinata in C0 si",
        "scarica attraverso le due R in serie: **τ = (R3 + R4)·C0**; f_alto = 1/(2π·τ).",
        "",
        "- Con **R = 100 kΩ (SCELTA)**: τ = 3,2 ms → il 95 % della carica se ne va in 5τ ≈ 16 ms,",
        "  **dentro il dead time di 50 ms** → nessuno strascico sul colpo successivo.",
        "- Con R = 1 MΩ (scartata): τ = 32 ms, 5τ ≈ 160 ms > 50 ms → possibile coda dopo un colpo forte.",
        "- Consumo statico: nullo. Tra i due ingressi c'è il piezo (condensatore) → nessun cammino DC;",
        "  la corrente di bias dell'INA333 è ~pA, quindi nelle due R non scorre corrente continua.",
        "- Rumore termico: ogni R dà √(4kTR) = 40,7 nV/√Hz (100 kΩ) contro 128,7 nV/√Hz (1 MΩ);",
        "  in uscita, con G = 2 e banda 1,57·fc ≈ 11 kHz, ~12 µVrms = 0,015 LSB (trascurabile).",
        "",
        "### 2.4 Filtri: cosa resta e cosa si toglie (scelta Q7)",
        "",
        "- **Ingresso**: 2 × 100 pF, uno per lead verso GND → fc = 1/(2π·R_serie·C) = 159 kHz:",
        "  taglia solo l'RF entrante, non tocca i 4,6 kHz.",
        "  Il **condensatore differenziale da 10 nF va eliminato**: con 2 × 10 kΩ darebbe 1/(2π·2R·C) = 796 Hz",
        "  e mangerebbe il segnale utile. **Non si monta** (in alternativa, al massimo 1 nF → 8 kHz).",
        "- **Uscita (anti-alias)**: **R7 = 1 kΩ + C8 = 22 nF → fc = 7,23 kHz** (τ = 22 µs).",
        "  Sta dentro l'obiettivo 4–8 kHz, lascia passare la 1ª e la 2ª armonica del piezo (4,6 e 9,2 kHz),",
        "  attenua la 3ª (13,8 kHz) a ~0,46, e resta sotto Nyquist (10 kHz a 20 kS/s).",
        "  In tabella anche le alternative (1 kΩ+10 nF → 15,9 kHz; 2,2 kΩ+10 nF → 7,2 kHz; ecc.).",
        "",
        "### 2.5 INA333 — guadagno, banda, saturazione",
        "",
        "- **G = 1 + 100 kΩ/RG**. Con RG = 100 kΩ → **G = 2**. (La banda a G = 2 si stima interpolando",
        "  log-log tra 150 kHz @G=1 e 35 kHz @G=10 → ~97 kHz: non è un limite per un segnale a 4,6 kHz.)",
        "- **Uscita**: V_out = VREF + G·(V+ − V−), limitata dal datasheet a 0,05 … 3,25 V con VS = 3,3 V",
        "  → il fondo scala differenziale è **±0,80 V**. Oltre, l'uscita satura: il clamp consente ±4 V,",
        "  quindi un colpo forte satura l'INA333 di proposito (il picco utile si ricava dalla forma).",
        "- Slew rate 0,16 V/µs: 3 V in ~19 µs; overload recovery ~75 µs.",
        "",
        "### 2.6 VREF (1,65 V)",
        "",
        "- Partitore 1 MΩ/1 MΩ: corrente 1,65 µA, resistenza equivalente 500 kΩ, tensione 3V3/2.",
        "- Errore per I_bias dell'OPA333 (200 pA max): 500 kΩ × 200 pA = 100 µV (trascurabile).",
        "- V_os dell'OPA333 (10 µV max) × G = 20 µV di errore di zero in uscita.",
        "- Carico sul buffer: pin REF dell'INA333 (R_in 300 kΩ) → 5,5 µA. OK per l'OPA333.",
        "- **C5 = 100 nF** il più vicino possibile al pin REF; se in PSpice il buffer mostra instabilità,",
        "  si aggiunge R_iso = 47–100 Ω in serie a C5 (footprint già previsto).",
        "",
        "### 2.7 ADC del CC2640R2F",
        "",
        "- 12 bit: 1 LSB = 3,3 V/4096 = **806 µV** con VDDS come riferimento (1 050 µV con la rif. interna da 4,3 V).",
        "- Burst di cattura: 2 ms a 20 kS/s = **40 campioni** ≈ 8,7 periodi a 4,6 kHz (abbastanza per trovare il picco).",
        "- Nyquist 10 kHz > fc del filtro (7,23 kHz) > f del piezo (4,6 kHz).",
        "",
        "### 2.8 Rumore dei resistori di bias",
        "",
        "Conti: tensione di rumore √(4·k·T·R) a 300 K, somma in radice (due R), × G, larghezza di banda",
        "equivalente di un polo (1,57·fc = 11,3 kHz). Risultato: decine di µV rms → pochi centesimi di LSB",
        "→ irrilevante. (Il rumore dell'INA333 a G = 2 va verificato col modello in PSpice: il datasheet",
        "dà 50 nV/√Hz solo per G = 100.)",
        "",
        "### 2.9 Modello equivalente del piezo per PSpice",
        "",
        "Per simulare il sensore si usa il modello di van Dyke semplificato: **C0 in parallelo al ramo",
        "motorio serie Rm–Lm–Cm**, con la sorgente impulsiva in serie al ramo motorio.",
        "Cm si sceglie C0/100 e Lm si calcola per avere la risonanza a 4 600 Hz (vedi blocco [8]);",
        "l'ampiezza della sorgente si regola per ottenere V_pk = 30 V (colpo medio) o 50 V (colpo forte).",
        "",
        "**Output completo di `scripts\\afe_design.py`:**",
        "",
    ]
    md += block(afe_out)
    md += [
        "---",
        "",
        "## 3. Power budget (batteria LiPo 150 mAh)",
        "",
        "Modello di calcolo (corrente **continua equivalente** sul rail 3V3, poi riportata alla batteria",
        "con il fattore 3,3/3,7 = 0,892: l'LDO è lineare, quindi I_in ≈ I_out):",
        "",
        "- **Riposo**: I_3V3 = INA333 (50 µA tip, 75 max) + OPA333 (17 / 25) + partitore VREF (1,65 µA) +",
        "  MCU in standby (1,3 µA con RTC su 32 kHz) + BLE (10 µC per connection event ogni 1 s = 10 µA) +",
        "  LDO (25 nA). Il partitore di misura batteria a MOSFET spento non consuma (IDSS ~nA; il valore di",
        "  15 µA del datasheet BSS84 è a −50 V).",
        "- **Per colpo**: si somma la **carica** Q = I·t di ogni evento: burst ADC 2 ms a MCU attivo",
        "  (1,45 mA + 31 µA/MHz × 48 MHz), 10 µC per la notify BLE, LED per 200 ms, buzzer ~33 mA per 100 ms",
        "  (assunzione).",
        "- **Media in uso**: I_media = Q_colpo / 10 s + I_riposo (assunzione slide: 1 colpo ogni 10 s).",
        "- **Durata**: t = 150 mAh / I_batteria (senza derating, come la slide).",
        "",
        "Confronti: la slide dichiara 72 µA idle → 87 giorni e 0,68 mA in uso → 220 h; i nostri numeri",
        "sono coerenti (e leggermente migliori perché il LED resta a pochi mA). Lo scenario con LED 10 mA",
        "è tenuto come termine di paragone.",
        "",
        "**Output completo di `scripts\\power_budget.py`:**",
        "",
    ]
    md += block(pw_out)
    md += [
        "---",
        "",
        "## 4. Scelte chiuse con Q7 (sess. 11)",
        "",
        "| Punto | Scelta | Perché |",
        "|---|---|---|",
        "| R3, R4 (bias verso VREF) | **100 kΩ** (non 1 MΩ) | τ = 3,2 ms, recupero 16 ms dentro il dead time di 50 ms; rumore ×3 più basso; nessun consumo statico |",
        "| LED | resta il **verde Würth 150060GS75000**, R_LED = **100 Ω** | ~3 mA a 3,3 V (VF ≈ 3,0 V a bassa corrente); con 150 Ω ~2 mA, con 680 Ω ~0,4 mA |",
        "| C di ingresso | **2 × 100 pF** (uno per lead verso GND) | fc 159 kHz, solo EMI/RF; **niente 10 nF differenziale** (fc 796 Hz) |",
        "| Filtro d'uscita | **R7 = 1 kΩ, C8 = 22 nF** | fc 7,23 kHz: dentro 4–8 kHz, sotto Nyquist 10 kHz |",
        "| C5 su VREF | **100 nF** (+ R_iso 47–100 Ω solo se servirà) | stabilità del buffer da verificare in PSpice |",
        "| Quarzo 32,768 kHz | **2 × 10 pF** (range utile 8–12 pF) | vedi §5 |",
        "| Quarzo 24 MHz | **nessun C esterno** | load cap integrate nel CC2640R2F |",
        "",
    ]
    md += [
        "---",
        "",
        "## 5. Load caps dei quarzi",
        "",
        "**32,768 kHz (SC-20S, CL = 7 pF)** — due condensatori uguali C fra i pin del quarzo e GND:",
        "CL = C/2 + C_stray → **C = 2·(CL − C_stray)**.",
        "",
    ]
    md += crystal_table()
    md += [
        "",
        "- C_stray (pin MCU + piste) stimato ~2 pF → **C = 10 pF (scelto)**; il progetto di riferimento",
        "  `BLE_TH_Sensor` usa 12 pF (corrisponde a C_stray ~1 pF) — differenza non critica perché il clock",
        "  32 kHz di BLE tollera ±500 ppm.",
        "- **24 MHz (TSX-3225, CL 9 pF)**: il datasheet CC2640R2F dice che le load cap sono **interne**",
        "  («External load capacitors are not required»); nel riferimento non ci sono condensatori sul 24 MHz.",
        "",
        "---",
        "",
        "## 6. Cosa resta da verificare in PSpice (Step 4)",
        "",
        "- forma d'onda del colpo con il modello equivalente del piezo [8] e clamp reale (modello Nexperia BAV99);",
        "- recupero dell'INA333 dopo la saturazione (overload recovery ~75 µs) e comportamento dei diodi interni;",
        "- stabilità del buffer VREF con C5 = 100 nF (eventuale R_iso in serie);",
        "- conferma di fc = 7,23 kHz sul segnale vero (e dell'ampiezza residua a 4,6 kHz);",
        "- recupero del bias con R3/R4 = 100 kΩ (atteso 16 ms al 95 %).",
        "",
        "## 7. Modelli SPICE scaricati (`work/pspice/`)",
        "",
        "| Componente | File | Sorgente |",
        "|---|---|---|",
        "| INA333 (`.SUBCKT INA333 IN+ IN- VCC VEE OUT REF RG+ RG-`) | `SBOM382_ina333_pspice.zip` → `INA333.LIB`, `INA333.OLB` | ti.com/lit/zip/SBOM382 (PSpice Model Rev. G) |",
        "| OPAx333 (`.SUBCKT OPAx333 IN+ IN- VCC VEE OUT`) | `SBOC084_opax333_pspice.zip` → `OPAx333.LIB`, `OPAx333.OLB` | ti.com/lit/zip/SBOC084 (PSpice Model Rev. G) |",
        "| OPAx333 (modello TINA-TI, alternativa) | `SBOM166_opa333_tina.zip` → `OPAx333.LIB`, `.TLD`, `.TSM` | ti.com/lit/zip/SBOM166 (Rev. F) |",
        "| TPS7A02/TPS7A03 (`.SUBCKT TPS7A02_03 VIN EN GND VOUT NC`) | `SBVM950_tps7a0x_pspice.zip` → `tps7a02_03.lib` | ti.com/lit/zip/SBVM950 |",
        "| BAV99 Nexperia (`.SUBCKT BAV99 1 2` = un diodo per chiamata; il BAV99 ne ha 2 in serie: pin 1 = A, pin 3 = catodo D1/anodo D2, pin 2 = K) | `BAV99_nexperia_spice.txt` | assets.nexperia.com/documents/spice-model/BAV99.txt |",
        "",
        "Note d'uso: gli zip TI contengono anche una libreria di simboli OrCAD (`.OLB`) e un circuito di test",
        "(`*_Test_Circuit.DSN`) utili come esempio di configurazione delle analisi. I `.LIB` si collegano in",
        "PSpice includendoli nel progetto (`.LIB nome.lib` o libreria di progetto).",
        "",
        "---",
        "",
        "## 8. Verifica PSpice (Step 4) — risultati delle simulazioni",
        "",
        "Simulazioni **transient** (PSpice 26.1 in batch con `psp_cmd.exe`) in `work\\pspice\\sim\\`:",
        "netlist generato da `gen_afe_cir.py`, estrazione dati con `parse_out.py`, numeri e figure con `report_afe.py`.",
        "",
        "**Circuito simulato** = pagina `02_PIEZO_AFE` completa:",
        "",
        "- piezo (van Dyke, §2.9): C0 16 nF ∥ [Rm 250 Ω – Lm **0,2595 H** – Cm **4,613 nF** (Qm = 30) + sorgente];",
        "- R_PZ 10 kΩ ×2, R_BIAS 100 kΩ ×2 verso VREF, C_IN_CM 100 pF ×2; clamp BAV99 (modello **Nexperia**) ×2 per linea;",
        "- INA333 (modello TI **SBOM382**), RG = 100 kΩ (G = 2), REF = VREF;",
        "- VREF = partitore 1 MΩ/1 MΩ + **OPA333** (modello TI **SBOC084**) + **R_iso 1 kΩ** + C_VREF 100 nF;",
        "- filtro 1 kΩ / 22 nF + carico ADC 1 MΩ; alimentazione 3,3 V (rampa, **UIC**).",
        "",
        "**Metodo**: alimentazione a rampa con `.TRAN ... UIC` (il bias point dell'OPA333 non converge con la rete",
        "ad alta impedenza del partitore 1 MΩ — il transitorio parte da 0 e si assesta in ~1 ms); colpo a t = 1,5 ms",
        "(sinusoide smorzata a 4,6 kHz, τ = 2 ms, con gate 30 µs); fine 22 ms; passo di stampa 1 µs.",
        "**Calibrazione**: ampiezza sorgente 24,78 V → V(PZP)−V(PZN) = 30,0 V di picco; 41,67 V → 50,0 V.",
        "",
        "**Risultati numerici:**",
        "",
        *block(psp_res),
        "**Cosa dicono** (e le 2 modifiche di progetto che ne escono):",
        "",
        "1. **R_iso sul buffer VREF — NUOVO COMPONENTE (1 kΩ)**. Con C_VREF = 100 nF direttamente sull'uscita",
        "   dell'OPA333 il circuito (e il solo buffer, isolato) **oscilla a ~6,1 kHz** con ampiezza 0,1–3,1 V.",
        "   Sweep di R_iso (fuori anello, feedback sul pin di uscita dell'OPA): 100 Ω e 220 Ω → ancora instabile;",
        "   **470 Ω, 1 kΩ, 2,2 kΩ → stabile (1,650 V costanti)**; 10 kΩ → troppo lento (RC = 1 ms) e caduta DC.",
        "   Scelta: **R_ISO = 1 kΩ** in serie tra l'uscita di U4 e il nodo `VREF_1V65` (C_VREF resta 100 nF a valle).",
        "   Con R_iso = 1 kΩ VREF simulato = 1,650 V (max 1,655 V durante il colpo), nessuna oscillazione.",
        "2. **Clamp misurato**: nodi di clamp limitati a **+3,79 V / −0,49 V** (modello BAV99 a I = 1,28 mA per",
        "   30 V e 2,29 mA per 50 V) → un po' più bassi della stima §2.2 (VF ~0,8 V a 2,6–4,6 mA). La corrente",
        "   per linea è **~1,2–2,3 mA**, cioè meno della metà della stima peggiore di §2.2 (che assumeva 30/50 V",
        "   su una sola 10 kΩ): i margini su BAV99 (IF 215 mA) e sui diodi d'ingresso INA (10 mA) sono ancora più ampi.",
        "   Il −0,49 V è sotto il limite assoluto dell'INA333 ((V−) − 0,3 V) ma con corrente ≪ 10 mA, come previsto.",
        "3. **INA333**: durante il burst l'uscita **satura** (3,277 V / min 0,07 V colpo da 50 V; 0,46 V colpo da 30 V):",
        "   il differenziale clampato è ±4,28 V, × G=2 = ±8,6 V ≫ rail → saturazione; esce solo per brevi istanti al",
        "   passaggio per zero (recupero in decine di µs, nessun bloccaggio). Uscita sempre dentro i rail (0,07–3,28 V):",
        "   nessun rischio per l'ADC. (L'informazione di intensità sta nella DURATA del burst saturato e nella coda.)",
        "4. **Filtro RC**: nella coda non satura (9–16 ms) il rapporto A(AFEOUT)/A(INAOUT) ≈ **0,71** (teoria a",
        "   4,6 kHz: 0,844; la coda contiene anche la deriva di bias, quindi il confronto è indicativo) → coerente.",
        "5. **Recupero del bias** (colpo 50 V): |AP−1,65| torna entro **±50 mV a 15,7 ms** dopo il colpo ed entro",
        "   **±16,5 mV (1 % FS) a 20,1 ms**; coda con τ ≈ 3 ms ≈ 2·R_BIAS·C0 = 3,2 ms. Dentro il dead time di 50 ms ✔.",
        "6. **Modello piezo rivisto**: con Cm = C0/100 si aveva Qm = 865 → il built-up a 4,6 kHz dura ~60 ms (irrealistico",
        "   per un colpo). Si usa **Qm = 30** → Cm 4,613 nF, Lm 0,2595 H (τ ring-down ≈ 2 ms, 10 cicli).",
        "",
        "**Figure** (in `work\\pspice\\sim\\`): `fig_30V_ingressi.png`, `fig_30V_uscita.png`, `fig_50V_ingressi.png`,",
        "`fig_50V_uscita.png`, `fig_recupero.png`. CSV dati: `afe_30V.csv`, `afe_50V.csv`.",
        "",
        "---",
        "",
        "*Fine del documento — rigenerare con `python scripts\\calcola_tutto.py`.*",
        "",
    ]
    text = "\n".join(md) + "\n"
    OUT.write_text(text, encoding="utf-8")
    print(f"scritto {OUT} ({len(text.splitlines())} righe, {len(text)} caratteri)")


if __name__ == "__main__":
    main()
