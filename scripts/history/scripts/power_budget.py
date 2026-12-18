"""Bilancio di corrente e durata della batteria (LiPo 150 mAh) del Fencing Hit Detector.

Uso:   python scripts/power_budget.py
Fonti: datasheets/ (INA333, OPA333, TPS7A02, CC2640R2F, CEM-1203, AB2746B), slide 15 dei
       colleghi (assunzioni: 1 colpo ogni 10 s, 10 µC per connection event), DESIGN_DECISIONS.md.
Confronta i numeri ricalcolati con quelli dichiarati nella presentazione
(0,68 mA medi -> 220 h ; 72 µA idle -> 87 giorni).
"""
from __future__ import annotations

# --------------------------------------------------------------------------- #
# DATI (datasheet + specifiche)
# --------------------------------------------------------------------------- #
CAP_MAH = 150.0            # capacita' batteria [mAh] (slide 4)
V_BAT_NOM = 3.7            # V nominale LiPo (3.0–4.2 V)
V_3V3 = 3.3                # rail dell'LDO [V]

# Correnti sull'LDO 3V3 (valori a 25 °C, dal datasheet)
INA_IQ_TYP, INA_IQ_MAX = 50e-6, 75e-6        # INA333
OPA_IQ_TYP, OPA_IQ_MAX = 17e-6, 25e-6        # OPA333
VREF_DIV = V_3V3 / 2e6                        # partitore 1M/1M = 1.65 µA
LDO_IQ = 25e-9                                # TPS7A02 25 nA
MCU_STANDBY = 1.3e-6                          # CC2640 standby con XOSC_LF+RTC (1.3 µA)
BLE_EV_MC, CI_S = 10e-6, 1.0                  # 10 µC/connection event, intervallo 1 s (slide 15)
BLE_ADV_MC = 15e-6                            # 15 µC/advertising event (slide 15)

# Giorno/uso
HITS_INTERVAL_S = 10.0     # 1 colpo ogni 10 s (slide 15)
LED_PULSE_S = 0.200        # LED flash 200 ms (slide 4)
MCU_CAPTURE_S = 2e-3       # burst ADC 2 ms (slide 13)
MCU_ACTIVE_MA = 1.45 + 0.031 * 48.0   # CC2640 "Active CoreMark": 1.45 mA + 31 µA/MHz × 48 MHz
BUZ_PATTERN_S = 0.100      # assunzione: 100 ms di buzzer per colpo
BUZ_MA = 35.0 * V_3V3 / 3.5   # 35 mA a 3.5 V nominali -> ~33 mA a 3.3 V

# LED (Q7, sess. 11): resta il verde Würth 150060GS75000 (VF = 3.2–3.5 V @20 mA)
LED_VF_GREEN = 3.0         # VF a bassa corrente (1–5 mA): assunzione da verificare sul grafico VF-IF
R_LED_SCELTA = 100.0       # ohm — SCELTA (Q7): ~3 mA con 3,3 V
LED_SCENARIOS = {
    "verde Würth + 100 Ω (SCELTA, ~3 mA)": (V_3V3 - LED_VF_GREEN) / R_LED_SCELTA,
    "verde Würth + 150 Ω": (V_3V3 - LED_VF_GREEN) / 150.0,
    "verde Würth + 680 Ω": (V_3V3 - LED_VF_GREEN) / 680.0,
    "LED rosso (VF≈2,0 V) + 150 Ω": (V_3V3 - 2.0) / 150.0,
    "slide: 10 mA": 10e-3,
}

# Altro
CHARGE_MA = 100.0          # MAX1555 da USB: 100 mA (datasheet)


# --------------------------------------------------------------------------- #
# FUNZIONI DI CALCOLO
# --------------------------------------------------------------------------- #
def to_bat(i_load: float, v_load: float = V_3V3, v_bat: float = V_BAT_NOM) -> float:
    """Corrente tirata dalla batteria da un carico su LDO (stima LDO lineare)."""
    return i_load * v_load / v_bat


def idle_3v3(typ: bool = True) -> float:
    """Corrente di riposo sul rail 3V3 (AFE + MCU in standby + BLE connesso)."""
    ina = INA_IQ_TYP if typ else INA_IQ_MAX
    opa = OPA_IQ_TYP if typ else OPA_IQ_MAX
    ble = BLE_EV_MC / CI_S          # connection event ogni CI_S
    return ina + opa + VREF_DIV + LDO_IQ + MCU_STANDBY + ble


def per_hit(led_a: float, buz_ma: float = None, buz_s: float = None) -> dict:
    """Carica (C) consumata per un colpo, suddivisa per voce."""
    buz_ma = BUZ_MA if buz_ma is None else buz_ma
    buz_s = BUZ_PATTERN_S if buz_s is None else buz_s
    return {
        "MCU capture (2 ms)": MCU_ACTIVE_MA * 1e-3 * MCU_CAPTURE_S,
        "BLE notify (1 event)": BLE_EV_MC,
        "LED (200 ms)": led_a * LED_PULSE_S,
        "buzzer": buz_ma * 1e-3 * buz_s,
    }


def hours_for(i_mA: float) -> float:
    return CAP_MAH / i_mA


def main():
    print("=" * 78)
    print("POWER BUDGET — batteria LiPo 150 mAh, 1 colpo ogni 10 s")
    print("=" * 78)

    # ---- 1. riposo --------------------------------------------------------- #
    i_typ, i_max = idle_3v3(True), idle_3v3(False)
    print("\n[1] CORRENTE DI RIPOSO (rail 3V3)")
    print(f"  INA333 {INA_IQ_TYP*1e6:.0f} µA (max {INA_IQ_MAX*1e6:.0f})  OPA333 {OPA_IQ_TYP*1e6:.0f} µA (max {OPA_IQ_MAX*1e6:.0f})")
    print(f"  partitore VREF {VREF_DIV*1e6:.2f} µA  LDO Iq {LDO_IQ*1e9:.0f} nA  MCU standby {MCU_STANDBY*1e6:.1f} µA")
    print(f"  BLE: {BLE_EV_MC*1e6:.0f} µC ogni {CI_S:.0f} s = {BLE_EV_MC/CI_S*1e6:.0f} µA  (advertising: {BLE_ADV_MC*1e6:.0f} µC/event se non connesso)")
    print(f"  TOTALE idle (rail 3V3): {i_typ*1e6:.1f} µA tip / {i_max*1e6:.1f} µA max")
    print(f"     -> dalla batteria (×3.3/3.7): {to_bat(i_typ)*1e6:.1f} µA tip / {to_bat(i_max)*1e6:.1f} µA max")
    print(f"  Durata in solo riposo: {hours_for(to_bat(i_typ)*1e3)/24:.0f} giorni (typ), {hours_for(to_bat(i_max)*1e3)/24:.0f} giorni (max)")
    print("  (la slide dichiara 72 µA -> 87 giorni: coerente)")
    print(f"  nota: BSS84 spento (VGS=0, VDS<=4.2 V): IDSS max datasheet 15 µA solo a -50 V -> nei fatti ~nA;")
    print(f"        quando acceso il partitore preleva {V_BAT_NOM/2e6*1e6:.2f} µA per la misura")

    # ---- 2. per colpo ------------------------------------------------------ #
    print("\n[2] CARICA PER COLPO (rail 3V3, poi convertita in corrente media)")
    base = per_hit((V_3V3 - LED_VF_GREEN) / R_LED_SCELTA)
    for k, v in base.items():
        print(f"  {k:24s}: {v*1e6:8.0f} µC")
    print(f"  {'TOTALE':24s}: {sum(base.values())*1e6:8.0f} µC  (con LED verde + 100 Ω ≈ 3 mA)")

    # ---- 3. scenari di LED -------------------------------------------------- #
    print("\n[3] SCENARI LED (R_LED e colore: il verde Würth a 3,3 V non arriva a 10 mA)")
    for name, i_led in LED_SCENARIOS.items():
        q = per_hit(i_led)
        qt = sum(q.values())
        i_avg = qt / HITS_INTERVAL_S                        # A sul 3V3
        i_tot = i_avg + i_typ
        batt = to_bat(i_tot)
        h = hours_for(batt * 1e3)
        print(f"  {name:42s} I_LED={i_led*1e3:4.1f} mA -> {qt*1e6:5.0f} µC/colpo, "
              f"media {i_tot*1e6:4.0f} µA, {h:4.0f} h ({h/2:4.0f} sessioni da 2 h)")

    # ---- 4. confronto con la slide ----------------------------------------- #
    print("\n[4] CONFRONTO CON LA SLIDE 15 DEI COLLEGHE")
    chosen = (V_3V3 - LED_VF_GREEN) / R_LED_SCELTA
    for label, i_led in (("slide (10 mA)", 10e-3), (f"nostro caso verde 100 Ω ({chosen*1e3:.1f} mA)", chosen)):
        q = sum(per_hit(i_led).values())
        i_tot = q / HITS_INTERVAL_S + i_typ
        b = to_bat(i_tot) * 1e3
        print(f"  {label:32s}: {i_tot*1e3:.2f} mA sul 3V3 -> {b*1e3:.0f} µA dalla batteria -> {hours_for(b):.0f} h "
              f"({hours_for(b)/2:.0f} sessioni)")
    print("  slide: 0,68 mA -> ≈220 h (≈110 sessioni da 2 h)")

    # ---- 5. ricarica -------------------------------------------------------- #
    print("\n[5] RICARICA (MAX1555 da USB, 100 mA max)")
    print(f"  tempo di carica teorico 150 mAh / 100 mA = {CAP_MAH/CHARGE_MA:.1f} h (+ tail)")
    print(f"  energia batteria: 150 mAh × 3,7 V = {CAP_MAH*V_BAT_NOM/1000:.2f} Wh")

    # ---- 6. numeri massimi -------------------------------------------------- #
    print("\n[6] CASO PEGGIORE (tutte le correnti max)")
    print(f"  idle max dalla batteria = {to_bat(i_max)*1e6:.0f} µA -> {hours_for(to_bat(i_max)*1e3)/24:.0f} giorni")

    # ---- 7. scelta di R_LED -------------------------------------------------- #
    print("\n[7] SCELTA R_LED — LED verde Würth 150060GS75000 (VF 3,2–3,5 V @20 mA)")
    print(f"  I = (3,3 V − VF) / R  con VF = {LED_VF_GREEN:.1f} V (valore a bassa corrente, da grafico VF-IF)")
    for r in (68.0, 100.0, 150.0, 220.0, 330.0, 470.0, 680.0):
        i = (V_3V3 - LED_VF_GREEN) / r
        mark = "   <-- SCELTA" if r == R_LED_SCELTA else ""
        print(f"    R = {r:5.0f} Ω -> I ≈ {i*1e3:4.2f} mA   (P_R = {(V_3V3-LED_VF_GREEN)**2/r*1e3:5.1f} mW){mark}")
    print("  Verifica casi limite: VF = 2,8 V -> I = 5,0 mA; VF = 3,2 V -> I = 1,0 mA (sempre accettabile)")
    print("  Corrente ben sotto il limite del 2N7002 (300 mA); il GPIO pilota solo il gate del MOSFET.")


if __name__ == "__main__":
    main()

