# CAD dei componenti — cartella, stato e cosa manca (agg. sess. 14)

## Stato attuale di `work\cad\` (verificato sess. 14)

Tutti da **SnapEDA**, formato **OrCAD Capture + OrCAD/Allegro PCB Editor 17** (la sola opzione OrCAD che SnapEDA dà).
Ogni cartella contiene: `*.OLB` (simbolo Capture), `*.edf` (EDIF), `*.dra` + `*.psm` + `*.pad` (footprint Allegro),
`*.CFG`, `how-to-import.htm`.

| Cartella | Nostro ref / componente | Simbolo (pin) | Esito verifica |
|---|---|---|---|
| `105164-0001` | `J1` Molex USB micro-B | 11 pin: 1–5 + SHIELD, SHIELD_1…5 | ✔ ok (shell = schermo) |
| `EVQ-P7C01P` | `SW1` pulsante | 4 pin: 1, 1__1, 2, 2__1 (2 coppie) | ✔ ok (coppie interne) |
| `MAX1555EZK_T` | `U1` caricatore | 5 pin: USB, GND, CHG (scritto `C\H\G\`), DC, BAT | ✔ nome file `MAX1555EZK+T.OLB`; footprint `SOT95P275X110-5N` |
| `WL-SMCW_0603` | `LED1` Würth 150060GS75000 | 2 pin: `-`, `+` (valore simbolo "LED") | ✔ famiglia WL-SMCW 0603; `+` = anodo |
| `2N7002` | `Q2`, `Q3`, `Q4` | 3 pin: G, S, D | ✔ |
| `BSS84` | `Q1` | 3 pin: G, S, D | ✔ |
| `BLM18HE152SN1D` | `FB1` ferrite | 2 pin: 1, 2 | ✔ (suffisso D = confezione) |
| `LQM18DN100M70B` | `L_DCDC` 10 µH | 2 pin: 1, 2 | ✔ (suffisso B = confezione) |
| `SM02B-SRSS-TB_LF__SN_` | `J2`, `J3` JST SH | 2 pin: 1, 2 | ✔ |
| `CEM-1203_42_` | `BUZ1` buzzer | 2 pin: N, P | ✔ |
| `FTSH-105-01-L-D-K` | `CON1` header cJTAG | 10 pin: 01…10 | ✔ |
| `USBLC6-2SC6` | `D1` ESD USB | 6 pin: I/O1_IN, GND, I/O2_IN, I/O2_OUT, VBUS, I/O1_OUT | ✔ |
| `TSX-3225_25.0000MF18X-G0` | `Y1` quarzo 24 MHz | 4 pin: 1, GND, 2, GND | ⚠ è il **25 MHz** (stessa famiglia/pad 3225, pinout uguale) → si usa il simbolo/footprint rinominato per il nostro 24.0000MF15X-AC3; meglio se scarichi l'MPN giusto |
| `_UL_non_scaricati\` | INA333/OPA333/TPS7A02 | — | ✘ **non sono CAD**: 3 file di testo (`File already downloaded`, `File download is not ready`) dal sito UL |

**Mancano ancora (serve l'utente, da SnapEDA con il proprio account — stessa procedura: cerca MPN → OrCAD/Allegro 17):**

| MPN | Nota |
|---|---|
| `INA333AIDRGR` | simbolo WSON-8 (footprint lo disegnamo noi per l'esame) |
| `OPA333AIDBVR` | simbolo SOT-23-5 |
| `TPS7A0233DBVR` | simbolo SOT-23-5 |
| `CC2640R2FRHB` | **in alternativa lo estraggo dal reference** `Labs\BLE_TH_Sensor\BLE_TH_SENSOR.DSN` (contiene il simbolo nel Design Cache) |
| `SC20S-7PF20PPM` | l'utente dice: niente footprint su SnapEDA → lo faccio io (simbolo 2 pin + footprint 2012) |
| `BAV99`, `BAT54` | simboli già in Cadence `Discrete.olb` (solo simbolo) + footprint `smsot23123` nostro |
| passivi 0603 (R, C) | simboli Cadence (`capsym`/`Discrete`) + footprint lab `smdres`/`smdcap` |
| `AB2746B-LW100-R` (piezo) | off-board: nessun footprint (va su `J3`) |

Nota: i file SnapEDA sono in formato Allegro **17**; con OrCAD X 26.1 vanno verificati in import (Step 5/6).
`temp\` ora è vuota (gli zip sono stati scompattati qui dentro).

---

## Storia: come sono stati trovati (sess. 12–13)

**Regola**: qui dentro (**`work\cad\`**) si mettono gli zip scaricati (anche senza scompattarli).
Poi li importo io: `*.OLB` → merge in `FENCING_LIB.OLB` · `*.dra/*.psm/*.pad` → `ORCAD_LABORATORIES\workspace\libraries\footprints` ·
`*.lib` PSpice → `work\pspice\`.

## Cosa ho verificato (e perché non posso scaricarli io)

- **CIS di Capture (CIS ODBC / SamacSys / Ultra Librarian / SnapMagic)**: non usabili. La configurazione CIS locale
  punta a un database di esempio (`C:\Cadence\OrCADX_26.1\tools\Capture\Samples\BENCHACC.DBC`) e ha
  `Number of Configured Libraries = 0`: il part selector è vuoto. I provider online richiedono il login cloud
  Cadence, che abbiamo disattivato (`ConnectToCloudOnAppLaunch=False`). → **i CAD si scaricano fuori da Capture**.
- **Ultra Librarian**: solo le pagine *embedded* dei produttori sono gratuite senza account. **TI ne ha una per ogni
  suo componente** (verificato HTTP 200 + PartUniqueId). Il download però è protetto da **reCAPTCHA**: il consenso
  passa, la coda di export no → **va cliccato a mano nel browser** (io ho pronto `_tools\ul_download.py`, inutile finché
  c'è il captcha).
- **SnapEDA (SnapMagic)**: le pagine esistono, ma serve **account gratuito** (login) e il sito è dietro Cloudflare
  (non scaricabile da script).
- **SamacSys (Component Search Engine)**: pagine `part-view` presenti, download **gratis con registrazione**.
- **Nexperia** blocca i download diretti (403). Analog Devices (MAX1555) indirizza a Ultra Librarian / SamacSys.

## Priorità 1 — i 4 IC TI (Ultra Librarian, gratis, niente account)

Nella pagina: spunta **Terms and Conditions** → CAPTCHA → scegli i formati:
- **OrCAD Capture v23.1+** (valore 33) → simbolo `.OLB` + modello `.LIB` → **questo è quello che ci serve** (più, se vuoi, v17.x)
- **OrCAD/Allegro PCB Editor v23.1+** (valore 31) → footprint (guarda sotto la nota d'esame!) — facoltativo
- **STEP** (valore 37) → 3D — facoltativo

| MPN | Link diretto (verificato) | Nota |
|---|---|---|
| `INA333AIDRGR` | https://vendor.ultralibrarian.com/TI/embedded/?gpn=INA333&package=DRG&pin=8&sid=&c=1 | pagina = INA333AIDRGR (esatto) |
| `OPA333AIDBVR` | https://vendor.ultralibrarian.com/TI/embedded/?gpn=OPA333&package=DBV&pin=5&sid=&c=1 | pagina = OPA333AIDBVR (esatto) |
| `TPS7A0233DBVR` | https://vendor.ultralibrarian.com/TI/embedded/?gpn=TPS7A02&package=DBV&pin=5&sid=&c=1 | la pagina UL è per **TPS7A0212PDBVR** (1,2 V) ma è lo **stesso package DBV-5 e stesso pinout** → simbolo e footprint valgono; nel BOM resta `TPS7A0233DBVR` |
| `CC2640R2FRHB` | https://vendor.ultralibrarian.com/TI/embedded/?gpn=CC2640R2F&package=RHB&pin=32&sid=&c=1 | pagina = CC2640R2FRHBR (stesso chip, confezione reel); package RHB-32 esatto |

> Il package `RHA` non esiste su UL (verificato): RHB è quello giusto.

## Priorità 2 — gli altri componenti (SnapEDA / SamacSys, account gratuito)

Cerca l'MPN esatto su https://www.snapeda.com (registrati) oppure https://componentsearchengine.com (registrati);
formato da scaricare: **OrCAD Capture / OrCAD PCB (v17 o v23.1)**.

| MPN | Link utili |
|---|---|
| `MAX1555EZK+T` | SnapEDA: https://www.snapeda.com/parts/MAX1555EZK%2BT/Analog%20Devices/view-part/ · ADI: https://www.analog.com/en/products/max1555.html (sezione CAD → Ultra Librarian / SamacSys) |
| `105164-0001` (Molex USB) | SnapEDA: https://www.snapeda.com/parts/105164-0001/Molex/view-part/ |
| `EVQ-P7C01P` (Panasonic) | SnapEDA: https://www.snapeda.com/parts/EVQ-P7C01P/Panasonic%20Electronic%20Components/view-part/ · SamacSys: https://componentsearchengine.com/part-view/EVQP7C01P/Panasonic |
| `150060GS75000` (Würth LED) | SnapEDA: https://www.snapeda.com/parts/150060GS75000/Wurth%20Electronics/view-part/ · UL: https://app.ultralibrarian.com/details/392ca954-b538-11e9-ab3a-0a3560a4cccc/Wurth-Electronics/150060GS75000 · SamacSys: https://componentsearchengine.com/part-view/150060GS75000/Wurth%20Elektronik |
| `BAV99`, `BAT54` | già in Cadence `Discrete.olb` / `Misc.olb` (solo simbolo) → si possono prendere da lì + footprint `smsot23123`; oppure SnapEDA/SamacSys |
| `2N7002`, `BSS84`, `USBLC6-2SC6` | SnapEDA/SamacSys per MPN (o generico Cadence + `smsot23123` / SOT-23-6) |
| `SM02B-SRSS-TB` (JST) | SnapEDA o SamacSys per MPN; JST ha CAD sul sito (richiede registrazione) |
| `TSX-3225 24.0000MF15X-AC3`, `SC20S-7PF20PPM`, `LQM18DN100M70`, `BLM18HE152SN1`, `CEM-1203(42)`, `FTSH-105-01-L-D-K`, `AB2746B-LW100-R` | SnapEDA/SamacSys per MPN (se non ci sono, li faccio io: sono simboli piccoli) |

## Se il bottone "Download Now" / "Submit" non parte (verificato sess. 13)

La pagina UL abilita il bottone solo se sono vere **tutte** queste condizioni (logica JS `exportvalidation`):

1. **almeno un formato spuntato** (`exports` non vuoto, max 5) → bisogna **espandere "Cadence"** e spuntare
   `OrCAD Capture v23.1+` (o v17.x) — e se vuoi `OrCAD/Allegro PCB Editor v23.1+`. Nel form chiuso nessuna
   spunta è possibile → il bottone non manda nulla (errore lato server "An error occurred").
2. **consenso spuntato** (T&C / privacy).
3. **reCAPTCHA risolto** (se si cambia formato si azzera: spuntare prima i formati, risolvere il captcha dopo).
4. **cookie attivi**: la pagina, se aperta dentro ti.com (banner "Built by Texas Instruments" = iframe), ha bisogno
   di **cookie di terze parti** per `vendor.ultralibrarian.com` (antiforgery cookie `SameSite=None`).
   Se compaiono il messaggio "3rd party cookies are currently disabled…" il download fallisce.
   → Aprire il **link diretto** (pagina in prima persona, niente iframe) e consentire i cookie per il sito,
   disattivare ad-blocker, oppure usare una finestra in incognito.
5. Se tutto è a posto e fallisce ancora: il messaggio "Too many downloads have been requested" (HTTP 429) è un
   rate-limit temporaneo dell'IP → aspettare qualche minuto e riprovare (i miei tentativi automatici, una
   manciata di richieste, non bloccano in modo permanente: la pagina risponde 200).

## Nota d'esame (IMPORTANTE)

Per i 5 componenti "custom" (**INA333, MAX1555, Molex 105164-0001, EVQ-P7C01P, CC2640R2F**) i **footprint vanno
disegnati da noi in Presto** (lo chiede il corso). Quindi dai pacchetti scaricati usiamo il **simbolo** (`.OLB`) e il
**pinout** come verifica; il footprint lo disegnamo noi (o lo usiamo solo per confronto, mai copiato).
Per gli altri (SOT-23, SOT-23-5, SOT-23-6, JST SH, LED 0603, quarzi 3225/2012, buzzer, header) il footprint scaricato va bene.

## Dove mettere i nuovi download

`work\cad\<MPN>\` (o basta lo zip in `work\cad\`, lo scompatto io). Per i 4 TI che mancano:
SnapEDA → cerca l'MPN → **Download → OrCAD Capture / OrCAD PCB Editor 17** (come hai fatto per gli altri).

## Sessione 15 - dove sono finiti i CAD
- I 16 `.OLB` SnapEDA sono stati copiati in `ORCAD_LABORATORIES\workspace\libraries\symbols\` (insieme a `FENCING_LIB.OLB` e `TEMPLATES.OLB`): vanno aggiunti al progetto da Capture (Place Part -> Add Library...).
- `FENCING_LIB.OLB` ora contiene i 2 simboli creati da noi: `TPS7A0233DBVR` e `SC20S-7PF20PPM` (via `_tools\tcl\build_symbols.tcl`).
- Footprint SnapEDA ammessi copiati in `...\workspace\libraries\footprints\`: beadc1608x95n, indc1608x95n, sot95p280x145-6n, sm02b-srss-tblfsn, cui_cem-120342, samtec_ftsh-105-01-l-d-k, xtal_tsx-3225_250000mf18x-g0.
- Non copiati (da disegnare in Presto per l'esame): INA333, MAX1555, Molex, EVQ-P7C01P, CC2640, LED/0603.
- I file in `work\cad\<MPN>\` restano come archivio (sorgente).
