"""Calcoli di dimensionamento del front-end analogico (pagina 02_PIEZO_AFE).

Uso:   python scripts/afe_design.py
Fonti: datasheets/AB2746B-LW100-R_piezo_bender.pdf, ina333_datasheet.pdf, opa333_datasheet.pdf,
       bav99_datasheet.pdf, cc2640r2f_datasheet.pdf; DESIGN_DECISIONS.md (sez. 2.2 e 6).
NOTA: qui si usano i valori TIPICI/MAX del datasheet per una prima verifica numerica;
      la conferma sul circuito completo si fa con la simulazione PSpice (Step 4).
"""
from __future__ import annotations

import math

# --------------------------------------------------------------------------- #
# DATI DEL PROGETTO (DESIGN_DECISIONS.md sez. 2.2 + datasheet)
# --------------------------------------------------------------------------- #
VCC = 3.3                  # rail analogico 3V3_ANA [V]
VREF = VCC / 2             # tensione di riferimento [V]

# Piezo AB2746B-LW100-R
F_PIEZO = 4_600.0          # risonanza [Hz], tolleranza ±500 Hz
C_PIEZO = 16e-9            # capacita' @100 Hz [F], ±30 %
R_PIEZO = 250.0            # impedenza di risonanza MAX [ohm]

# Rete di ingresso
R_PZ = 10e3                # R serie per lead [ohm]
R_BIAS = 100e3             # bias/bleed verso VREF [ohm] — SCELTA (Q7, sess. 11): 100 kΩ
R_BIAS_ALT = 1e6           # alternativa scartata (mostrata per confronto)

# Clamp BAV99 (datasheet ST: VF = 715 mV @1 mA, 855 @10 mA; IF 215 mA, IFRM 450 mA)
BAV99_IF_MAX = 215e-3      # A
BAV99_IFRM = 450e-3        # A
BAV99_TJ_MAX_C = 150.0     # degC
INA333_INPUT_CLAMP_MAX = 10e-3  # A (limite dichiarato in DESIGN_DECISIONS, pin 2/3)
VF_1MA, VF_10MA = 0.715, 0.855

# INA333
INA_G_FORMULA_K = 100e3    # ohm -> G = 1 + 100k/RG
R_G = 100e3                # ohm
INA_BW_G1 = 150e3          # Hz (datasheet: G=1 150 kHz, G=10 35 kHz)
INA_BW_G10 = 35e3
INA_SR = 0.16e6            # V/s @ G=1
INA_OVERLOAD_US = 75.0     # us (50% overdrive)
INA_OUT_RAIL_GAP = 0.05    # V dal rail (datasheet: 50 mV @ RL 10k, VS 5.5V)
INA_IB_MAX = 200e-12       # A
INA_NOISE_NV = 50.0        # nV/sqrt(Hz) a G=100
INA_REF_RIN = 300e3        # ohm ingresso pin REF

# OPA333
OPA_VOS = 10e-6            # V
OPA_IB = 200e-12           # A
OPA_IQ_TYP = 17e-6         # A
OPA_IQ_MAX = 25e-6         # A

# VREF: partitore 1 MΩ / 1 MΩ
R_VREF_DIV = 1e6

# Filtro RC di uscita (da scegliere) e filtri di ingresso
C_IN_CM = 100e-12          # 100 pF per lead verso GND (EMI/RF)
C_IN_DIFF = 10e-9          # 10 nF differenziale "da dimensionare" nella sez. 2.2

# ADC del CC2640R2F
ADC_BITS = 12
ADC_FS_VDDS = 3.3          # fondo scala con VDDS come riferimento [V]
ADC_FS_INT = 4.3           # riferimento interno equivalente [V]
ADC_FS_SR = 20e3           # burst richiesto dalla specifica [S/s]
BURST_S = 2e-3             # durata del burst [s] (slide 13)

# --------------------------------------------------------------------------- #
# FORMULE
# --------------------------------------------------------------------------- #


def num(x, d=0):
    """Numero con separatore delle migliaia 'all'italiana' (spazio)."""
    return f"{x:,.{d}f}".replace(",", " ")


def loglog_interp(x, x1, y1, x2, y2):
    """Interpolazione in scala log-log tra due punti."""
    k = math.log(y2 / y1) / math.log(x2 / x1)
    return y1 * (x / x1) ** k


def vf_bav99(i):
    """VF del BAV99 interpolato log-log tra 1 mA e 10 mA."""
    return VF_1MA * (i / 1e-3) ** (math.log(VF_10MA / VF_1MA) / math.log(10.0))


def clamp_current(vpk):
    """Corrente di picco nel clamp con generatore Vpk e R_PZ (clamp verso VCC)."""
    i = (vpk - VCC) / R_PZ
    for _ in range(50):
        i = (vpk - VCC - vf_bav99(max(i, 1e-6))) / R_PZ
    return i


def main():
    print("=" * 78)
    print("AFE — dimensionamento front-end piezoelettrico (02_PIEZO_AFE)")
    print("=" * 78)

    # ---- 1. Piezo e rete di ingresso -------------------------------------- #
    w = 2 * math.pi * F_PIEZO
    xc0 = 1 / (w * C_PIEZO)                       # reattanza di C0 a f0
    zc0 = complex(0, -xc0)
    z_th = (R_PIEZO * zc0) / (R_PIEZO + zc0)      # R1 || C0 (Thevenin del piezo a f0)
    print("\n[1] PIEZO + RETE D'INGRESSO")
    print(f"  f_res                  = {num(F_PIEZO)} Hz ±500  (C0 = {C_PIEZO*1e9:.0f} nF ±30 %)")
    print(f"  |Z(C0)| a f_res        = {num(xc0)} ohm")
    print(f"  |Z_th| del piezo a f0  = {num(abs(z_th))} ohm  (R1={R_PIEZO:.0f} || C0)")
    div_r = R_PZ / (R_PZ + abs(z_th))
    print(f"  partitore R_PZ {R_PZ/1e3:.0f} kohm :  V_in/V_th = {div_r:.3f}  (attenuazione {20*math.log10(div_r):+.2f} dB)")
    print("    -> a risonanza il 10 kohm NON attenua (l'impedenza del piezo e' ~250 ohm),")
    print("       quindi il segnale utile arriva quasi intero e il clamp lo limita a ~4 V")
    tau_bias = (2 * R_BIAS) * C_PIEZO             # scarica differenziale di C0 (R3+R4)
    f_hp = 1 / (2 * math.pi * tau_bias)
    print(f"  scarica del piezo (R3+R4 = {2*R_BIAS/1e3:.0f} kΩ su C0 = 16 nF): tau = {tau_bias*1e3:.1f} ms, f_hp = {f_hp:.1f} Hz")
    print(f"  recupero dopo un colpo: 5·tau = {5*tau_bias*1e3:.0f} ms (95 %) -> dentro il dead time di 50 ms ✔")
    tau_bias_alt = (2 * R_BIAS_ALT) * C_PIEZO
    print(f"  (alternativa 2×1 MΩ scartata: tau = {tau_bias_alt*1e3:.0f} ms, 5·tau = {5*tau_bias_alt*1e3:.0f} ms -> troppo lento)")
    f_cm = 1 / (2 * math.pi * R_PZ * C_IN_CM)
    f_diff = 1 / (2 * math.pi * (2 * R_PZ) * C_IN_DIFF)
    print(f"  C 100 pF per lead -> fc EMI = {f_cm/1e3:.0f} kHz  (SCELTA: 2×100 pF verso GND, taglio solo RF)")
    print(f"  C 10 nF differenziale con 2×10 kΩ -> fc = {f_diff:.0f} Hz  -> TROPPO BASSO (attenua i 4,6 kHz):")
    print("    -> SCELTA (Q7): NON si mette il 10 nF differenziale (nessun altro C in ingresso)")

    # ---- 2. Clamp ---------------------------------------------------------- #
    print("\n[2] CLAMP BAV99 — corrente, potenza, tensioni")
    for vpk in (30.0, 50.0):
        i = clamp_current(vpk)
        vf = vf_bav99(i)
        p_in_r = i * i * R_PZ
        e_pulse = 0.5 * C_PIEZO * vpk ** 2
        print(f"  V_pk = {vpk:4.0f} V -> I_clamp = {i*1e3:.2f} mA, VF_BAV99 = {vf*1e3:.0f} mV, "
              f"V_clamp = {VCC+vf:.2f} V, P_picco(R_PZ) = {p_in_r*1e3:.0f} mW")
        print(f"      energia impulso (½·C·V²) = {e_pulse*1e6:.1f} µJ  -> a 1 colpo/s: {e_pulse*1e6:.1f} µW media")
        print(f"      margine su BAV99 IF={BAV99_IF_MAX*1e3:.0f} mA: x{BAV99_IF_MAX/i:.0f};  "
              f"su INA333 (10 mA): x{INA333_INPUT_CLAMP_MAX/i:.1f}")
    i50 = clamp_current(50.0)
    print(f"  tensione ai capi dell'INA333 dopo il clamp:  -{vf_bav99(i50):.2f} V … {VCC+vf_bav99(i50):.2f} V")
    print("    (ass. max INA333: (V-)−0.3 … (V+)+0.3 = −0.3 … 3.6 V; i diodi interni reggono la parte")
    print("     sopra rail, la corrente totale resta limitata da R_PZ a < 5 mA < 10 mA)")
    print(f"  0603 1/10 W: 20 µJ a 1 colpo/s = 20 µW medi (ok); picco {i50**2*R_PZ*1e3:.0f} mW per ~{R_PZ*C_PIEZO*1e6:.0f} µs (impulso)")

    # ---- 3. INA333 -------------------------------------------------------- #
    print("\n[3] INA333")
    g = 1 + INA_G_FORMULA_K / R_G
    bw = loglog_interp(g, 1.0, INA_BW_G1, 10.0, INA_BW_G10)
    vout_hi, vout_lo = VCC - INA_OUT_RAIL_GAP, INA_OUT_RAIL_GAP
    d_hi = (vout_hi - VREF) / g
    d_lo = (vout_lo - VREF) / g
    print(f"  RG = {R_G/1e3:.0f} kΩ -> G = 1 + 100k/RG = {g:.2f}")
    print(f"  banda: G=1 {INA_BW_G1/1e3:.0f} kHz, G=10 {INA_BW_G10/1e3:.0f} kHz -> stima a G={g:.0f}: ~{bw/1e3:.0f} kHz")
    print(f"  uscita: Vout = VREF + G·(V+−V−), swing [{vout_lo:.2f}, {vout_hi:.2f}] V")
    print(f"    -> fondo scala differenziale: {d_lo:+.2f} … {d_hi:+.2f} V  (Vdiff oltre ±{d_hi:.2f} V satura)")
    print(f"  slew rate 0.16 V/µs: 3 V di escursione = {3.0/INA_SR*1e6:.0f} µs; recovery dopo overdrive tip. ~{INA_OVERLOAD_US:.0f} µs")
    print(f"  rumore d'ingresso: {INA_NOISE_NV:.0f} nV/√Hz (spec a G=100) — da verificare a G=2 in PSpice")

    # ---- 4. Filtro RC di uscita ------------------------------------------- #
    print("\n[4] FILTRO RC D'USCITA (anti-alias, prima dell'ADC)")
    print("  (Q3: fc obiettivo 4–8 kHz; n.b. il piezo risuona a 4,6 ±0,5 kHz e si campiona a 20 kS/s)")
    for r, c in ((1e3, 10e-9), (1e3, 22e-9), (2.2e3, 10e-9), (4.7e3, 4.7e-9), (10e3, 1.5e-9)):
        fc = 1 / (2 * math.pi * r * c)
        tau = r * c
        print(f"  R={r/1e3:4.1f} kΩ, C={c*1e9:4.1f} nF -> fc = {fc/1e3:5.2f} kHz, tau = {tau*1e6:5.1f} µs, "
              f"settle 12 bit (8.3·tau) = {8.32*tau*1e6:5.0f} µs")
    r_sel, c_sel = 1e3, 22e-9
    fc_sel = 1 / (2 * math.pi * r_sel * c_sel)
    print(f"  SCELTA (Q7): R7 = {r_sel/1e3:.0f} kΩ, C8 = {c_sel*1e9:.0f} nF -> fc = {fc_sel/1e3:.2f} kHz (< Nyquist 10 kHz)")
    print(f"  attenuazione della 3ª armonica (13,8 kHz): {1/math.sqrt(1+(13.8e3/fc_sel)**2):.2f}")

    # ---- 5. VREF ---------------------------------------------------------- #
    print("\n[5] VREF 1,65 V (partitore + buffer OPA333)")
    i_div = VCC / (2 * R_VREF_DIV)
    r_th = R_VREF_DIV / 2
    print(f"  partitore 1 MΩ/1 MΩ: I = {i_div*1e6:.2f} µA,  R_Th = {r_th/1e3:.0f} kΩ,  V = {VCC/2:.3f} V")
    print(f"  errore per I_bias dell'OPA333 (200 pA max): R_Th·IB = {r_th*OPA_IB*1e6:.1f} µV  (trascurabile)")
    print(f"  V_os OPA333 = {OPA_VOS*1e6:.0f} µV max -> errore di zero in uscita G·V_os = {g*OPA_VOS*1e6:.0f} µV")
    i_ref = VREF / INA_REF_RIN
    print(f"  carico sul buffer: pin REF dell'INA333 (300 kΩ) -> {i_ref*1e6:.1f} µA")
    print("  C5 = 100 nF sul pin di uscita dell'OPA333: verificare in PSpice la stabilità")
    print("    (se occorre, R_iso = 47–100 Ω in serie a C5)")

    # ---- 6. ADC ----------------------------------------------------------- #
    print("\n[6] ADC CC2640R2F (12 bit, 200 kS/s max)")
    print(f"  LSB con VDDS = 3,3 V : {ADC_FS_VDDS/2**ADC_BITS*1e6:.0f} µV")
    print(f"  LSB con ref int. 4,3 V: {ADC_FS_INT/2**ADC_BITS*1e6:.0f} µV")
    n_samples = ADC_FS_SR * BURST_S
    print(f"  burst {BURST_S*1e3:.0f} ms a {ADC_FS_SR/1e3:.0f} kS/s = {n_samples:.0f} campioni = {n_samples/F_PIEZO*1e3:.1f} periodi a 4,6 kHz")
    print(f"  Nyquist = {ADC_FS_SR/2/1e3:.0f} kHz > fc filtro ({fc_sel/1e3:.1f} kHz) > f_piezo (4,6 kHz): ok")

    # ---- 7. rumore dei resistori di bias ---------------------------------- #
    print("\n[7] RUMORE TERMICO DEI RESISTORI (4kTR, T = 300 K)")
    k_b = 1.38e-23
    for name, r in (("R_PZ 10 kΩ", R_PZ), ("R_BIAS 100 kΩ (scelta)", R_BIAS), ("R_BIAS 1 MΩ (alternativa)", R_BIAS_ALT)):
        en = math.sqrt(4 * k_b * 300 * r)
        print(f"  {name:28s}: {en*1e9:6.1f} nV/√Hz")
    en_bias = math.sqrt(2) * math.sqrt(4 * k_b * 300 * R_BIAS)
    en_bw = en_bias * math.sqrt(1.57 * fc_sel) * g
    print(f"  due R_BIAS 100 kΩ in ingresso: {en_bias*1e9:.0f} nV/√Hz -> in uscita (×G, BW 1,57·fc): {en_bw*1e6:.1f} µVrms")
    print(f"  vs LSB (806 µV): {en_bw/(ADC_FS_VDDS/2**ADC_BITS):.2f} LSB rms")
    en_bias_alt = math.sqrt(2) * math.sqrt(4 * k_b * 300 * R_BIAS_ALT)
    print(f"  con 1 MΩ: {en_bias_alt*1e9:.0f} nV/√Hz -> {en_bias_alt*math.sqrt(1.57*fc_sel)*g*1e6:.1f} µVrms")

    # ---- 8. modello equivalente del piezo per PSpice ---------------------- #
    print("\n[8] MODELLO EQUIVALENTE DEL PIEZO PER PSPICE (van Dyke semplificato)")
    q_m = 30.0                                 # fattore di merito scelto (disco piezo)
    c_m = 1.0 / (w * R_PIEZO * q_m)            # Cm da Qm = 1/(w0·Cm·Rm)
    l_m = 1 / (w ** 2 * c_m)                   # L del ramo motorio per f_res
    print("  circuito: C0 in parallelo a (Rm - Lm - Cm in serie); la sorgente impulsiva va in serie")
    print(f"    C0 = {C_PIEZO*1e9:.0f} nF       (capacita' statica misurata a 100 Hz)")
    print(f"    Rm = {R_PIEZO:.0f} Ω        (max datasheet)")
    print(f"    Qm = {q_m:.0f}          (scelto; con Cm = C0/100 verrebbe Qm = 865, troppo alto: built-up 60 ms)")
    print(f"    Cm = {c_m*1e9:.3f} nF    (da Qm = 1/(w0·Cm·Rm))")
    print(f"    Lm = {l_m:.4f} H      (1/((2πf0)²·Cm) con f0 = {F_PIEZO:.0f} Hz)")
    print(f"    f_res = 1/(2π·√(Lm·Cm)) = {1/(2*math.pi*math.sqrt(l_m*c_m)):.0f} Hz")
    print("  eccitazione in PSpice: sinusoide smorzata a f0 (tau 2 ms) in serie al ramo motorio,")
    print("           ampiezza calibrata per Vd(piezo) = 30 V (colpo medio) / 50 V (forte) di picco")

    # ---- 9. riepilogo dei punti aperti ------------------------------------ #
    print("\n[9] PUNTI VERIFICATI IN PSPICE (Step 4 — risultati in §8)")
    print("  - forma d'onda del colpo (modello [8]) + clamp BAV99 (modello Nexperia): §8")
    print("  - saturazione/recupero dell'INA333: l'uscita resta nei rail, satura durante il burst")
    print("  - buffer VREF con C5 = 100 nF: OSCILLA a ~6 kHz -> serve R_iso = 1 kΩ (scelta §8)")
    print("  - filtro d'uscita 1 kΩ + 22 nF: confermato (attenuazione residua a 4,6 kHz)")
    print("  - recupero del bias con R3/R4 = 100 kΩ: 15,7 ms a ±50 mV dopo il colpo — dentro 50 ms")


if __name__ == "__main__":
    main()



