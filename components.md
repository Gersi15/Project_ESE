# Components — Fencing Hit Detector (Politecnico di Torino)

All components with reference, MPN and what they are.
Packages / footprint names in brackets when useful. Passives are 0603 unless noted.

POWER (page 01_POWER)
- J1 — Molex 105164-0001 — micro-USB connector, power/charge only (SMD + through slots)
- U1 — MAX1555EZK+T — Li-Ion battery charger from USB/DC, 100 mA (SOT-23-5, footprint sot23-5_dbv)
- U2 — TPS7A0233DBVR — 3.3 V LDO, 200 mA, 25 nA quiescent current (SOT-23-5, footprint sot23-5_dbv)
- J2 — JST SH SM02B-SRSS-TB(LF)(SN) — LiPo battery connector, 2 pin (1 = +, 2 = -)
- FB1 — Murata BLM18HE152SN1D — ferrite bead isolating 3V3 from 3V3_ANA, 1.5 kΩ @100 MHz, 500 mA
- Q1 — BSS84 — P-channel MOSFET, high-side switch for the battery sense divider (SOT-23)
- Q2 — 2N7002 — N-channel MOSFET driving Q1 gate from BATT_EN (SOT-23)
- D1 — ST USBLC6-2SC6 — ESD protection for USB VBUS, D+, D- (SOT-23-6)
- R_BAT1, R_BAT2 — 1 MΩ 1% — battery voltage divider (VBAT/2 to ADC)
- R_BAT_G — 1 kΩ — series resistor to Q2 gate
- R_BAT_PD — 100 kΩ — pull-down on Q2 gate
- C_BULK_VBAT — 10 µF X5R — bulk on battery
- C_LDO_IN, C_LDO_OUT — 1 µF — LDO input/output capacitors
- C_DEC_3V3 — 100 nF — decoupling on 3V3 (one per supply pin)
- TP_VBAT, TP_3V3, TP_3V3_ANA, TP_USB_VBUS, TP_CHG_STAT, TP_GND — 1 mm test pads

PIEZO FRONT-END (page 02_PIEZO_AFE)
- PZT1 — PUI Audio AB2746B-LW100-R — piezo disc Ø27 mm with wires, off-board (via J3); 4.6 kHz ±0.5, R1 ≤ 250 Ω, C 16 nF
- J3 — JST SH SM02B-SRSS-TB(LF)(SN) — piezo connector, 2 pin (PIEZO_P, PIEZO_N)
- R_PZ1, R_PZ2 — 10 kΩ 1% — input series resistors (limit clamp current)
- R_BIAS1, R_BIAS2 — 100 kΩ 1% — bias to VREF_1V65 and piezo discharge
- D2, D3 — BAV99 — dual series diode clamp, one per line to 3V3_ANA / GND (SOT-23)
- U3 — INA333AIDRGR — instrumentation amplifier, G = 2 (WSON-8, footprint ina333_wson8)
- RG — 100 kΩ 1% — gain resistor: G = 1 + 100 kΩ / RG = 2
- U4 — OPA333AIDBVR — buffer for the 1.65 V reference (SOT-23-5, footprint sot23-5_dbv)
- R_VREF1, R_VREF2 — 1 MΩ 1% — 3V3/2 = 1.65 V divider
- R_ISO — 1 kΩ 1% — series resistor on U4 output before C_VREF (buffer stability)
- C_VREF — 100 nF — VREF_1V65 decoupling (after R_ISO, close to INA333 REF pin)
- C_IN_CM1, C_IN_CM2 — 100 pF C0G — common-mode input filter (fc 159 kHz)
- R_FILT — 1 kΩ — output anti-alias filter resistor
- C_FILT — 22 nF X7R — output anti-alias filter capacitor (fc 7.23 kHz)
- C_DEC_U3 — 100 nF — INA333 decoupling
- TP_PIEZO_P, TP_PIEZO_N, TP_CLAMP_P, TP_CLAMP_N, TP_AFE_P, TP_AFE_N, TP_INA_OUT, TP_VREF_1V65 — 1 mm test pads
- note: no differential input capacitor (10 nF would give fc 796 Hz, it would cut the 4.6 kHz signal)

MCU + BLE (page 03_MCU_BLE)
- U5 — CC2640R2FRHB — MCU Cortex-M3 + BLE 5 radio (VQFN-32 RHB, 5x5 mm, footprint cc2640_rhb32)
- Y1 — Epson TSX-3225 24.0000MF15X-AC3 — 24 MHz crystal for the radio (3225, 4 pad); no external load caps (internal to the CC2640)
- Y2 — Seiko SC20S-7PF20PPM — 32.768 kHz crystal (2012, 2 pad, footprint xtal_2012); CL 7 pF, ESR ≤ 70 kΩ
- C_X32 (x2) — 10 pF C0G — load capacitors for Y2
- L_DCDC — Murata LQM18DN100M70 — 10 µH inductor for the internal DC/DC of the MCU
- L_RF1, L_RF2, C_RF1, C_RF2 — 2 nH, 15 nH, 1.2 pF, 12 pF — RF balun / antenna filter 2.4 GHz (values from the reference design, to re-check)
- A1 — PCB antenna TI AN043 — 2.4 GHz inverted-F, copper trace on top layer (no component)
- CON1 — Samtec FTSH-105-01-L-D-K — 2x5 cJTAG debug header, 1.27 mm
- R_NRST — 100 kΩ — pull-up on RESET_N
- C_NRST — 100 nF — filter on RESET_N
- C_DCOUPL — 1 µF — internal regulator capacitor (DCOUPL pin)
- C_VDDS — 100 nF — decoupling on VDDS/VDDS2/VDDS3/VDDR (one per pin)
- C_BULK_MCU — 10 µF — bulk on 3V3 of the MCU block
- TP_3V3_MCU, TP_RESET, TP_GND — 1 mm test pads

UI / DRIVERS (page 04_UI_DRIVERS)
- LED1 — Würth 150060GS75000 — green LED, 0603 (hit indicator)
- R_LED — 100 Ω — LED series resistor, I ≈ 3 mA
- Q3 — 2N7002 — N-channel MOSFET switch for the LED (SOT-23)
- R_G3 — 1 kΩ, R_PD3 — 100 kΩ — gate resistor and pull-down for Q3
- Q4 — 2N7002 — N-channel MOSFET switch for the buzzer (SOT-23)
- R_G4 — 1 kΩ, R_PD4 — 100 kΩ — gate resistor and pull-down for Q4
- BUZ1 — Same Sky (CUI) CEM-1203(42) — magnetic buzzer 3 V, ~2.7 kHz, Ø12 mm, 2 pin
- D_FLY — BAT54 — flyback diode in parallel with the buzzer (SOT-23)
- SW1 — Panasonic EVQ-P7C01P — side push button (pairing/reset)
- R_SW — 10 kΩ — pull-up on BTN_USER
- C_SW — 100 nF — debounce
- R_SW_SER — 100 Ω — series resistor between button and MCU pin
- TP_LED_DRV, TP_BUZ_DRV, TP_BTN_USER — 1 mm test pads

OTHER
- Vias — via 0.4/0.8 mm (drill 0.4, pad 0.8, tented) — padstack from Lab 3 (via_drill_0d4_pad_0d8_tented)
- Passives — 0603, 1% resistors, X5R/X7R capacitors (C0G where noted)
- MPNs for LED1, BUZ1 and CON1 are provisional (any equivalent part fits)

