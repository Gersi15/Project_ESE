"""Analizza i CSV di PSpice (afe_30V, afe_50V): numeri di riepilogo + grafici PNG.

Uso: python report_afe.py
Genera: fig_30V_ingressi.png, fig_30V_uscita.png, fig_50V_ingressi.png,
        fig_50V_uscita.png, fig_recupero.png, risultati_afe.txt
"""
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
T0 = 1.5e-3  # istante del colpo


def load(name):
    a = np.genfromtxt(HERE / f"{name}.csv", delimiter=",", names=True)
    return {n: a[n] for n in a.dtype.names}


def amp(v, t, a, b):
    m = (t >= a) & (t < b)
    return (v[m].max() - v[m].min()) / 2


lines = []
for tag, name in [("30 V", "afe_30V"), ("50 V", "afe_50V")]:
    d = load(name)
    t = d["t"]
    m = t > T0
    vd = d["VPZP"] - d["VPZN"]
    vdamp = (vd[m].max() - vd[m].min()) / 2
    iclp = max((d["VPZP"] - d["VAP"])[m].max() / 1e4,
               (d["VAP"] - d["VPZP"])[m].max() / 1e4)
    lines.append(f"=== colpo {tag} (AHIT tale da avere Vd = {vdamp:.1f} V picco) ===")
    lines.append(f"  V(PZP)   min/max : {d['VPZP'][m].min():+8.3f} / {d['VPZP'][m].max():+8.3f} V")
    lines.append(f"  V(PZN)   min/max : {d['VPZN'][m].min():+8.3f} / {d['VPZN'][m].max():+8.3f} V")
    lines.append(f"  V(clamp) min/max : {d['VAP'][m].min():+8.4f} / {d['VAP'][m].max():+8.4f} V  (AN: {d['VAN'][m].min():+8.4f} / {d['VAN'][m].max():+8.4f})")
    lines.append(f"  I(R_PZ) picco    : {iclp*1e3:.3f} mA")
    lines.append(f"  V(INAOUT) min/max: {d['VINAOUT'][m].min():+8.4f} / {d['VINAOUT'][m].max():+8.4f} V")
    lines.append(f"  V(AFEOUT) min/max: {d['VAFEOUT'][m].min():+8.4f} / {d['VAFEOUT'][m].max():+8.4f} V")
    lines.append(f"  V(VREF)  min/max : {d['VVREFF'][m].min():+8.4f} / {d['VVREFF'][m].max():+8.4f} V")

    # --- grafici ingressi / clamp (finestra 1.5-4.5 ms) ---
    w = (t >= T0) & (t <= T0 + 3e-3)
    fig, ax = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True)
    ax[0].plot(t[w] * 1e3, d["VPZP"][w], label="V(PZP)")
    ax[0].plot(t[w] * 1e3, d["VPZN"][w], label="V(PZN)", ls="--")
    ax[0].plot(t[w] * 1e3, vd[w], label="V(PZP)-V(PZN)", lw=1)
    ax[0].set_ylabel("V")
    ax[0].set_title(f"Colpo {tag}: piezo e nodi di clamp (PSpice transient)")
    ax[0].grid(True)
    ax[0].legend(loc="upper right", fontsize=8)
    ax[1].plot(t[w] * 1e3, d["VAP"][w], label="V(AP)")
    ax[1].plot(t[w] * 1e3, d["VAN"][w], label="V(AN)", ls="--")
    ax[1].axhline(3.3, color="0.5", lw=0.8)
    ax[1].axhline(0.0, color="0.5", lw=0.8)
    ax[1].set_ylabel("V")
    ax[1].set_xlabel("tempo (ms)")
    ax[1].set_title("nodi dopo R_PZ e clamp BAV99")
    ax[1].grid(True)
    ax[1].legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE / f"fig_{name.replace('afe_', '')}_ingressi.png", dpi=130)
    plt.close(fig)

    # --- grafici uscita ---
    fig, ax = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True)
    w2 = (t >= T0) & (t <= T0 + 4e-3)
    ax[0].plot(t[w2] * 1e3, d["VINAOUT"][w2], label="V(INAOUT)")
    ax[0].axhline(3.3, color="0.5", lw=0.8)
    ax[0].axhline(0.0, color="0.5", lw=0.8)
    ax[0].set_ylabel("V")
    ax[0].set_title(f"Colpo {tag}: uscita INA333 e dopo il filtro RC (1k/22n)")
    ax[0].grid(True)
    ax[0].legend(loc="upper right", fontsize=8)
    ax[1].plot(t[w2] * 1e3, d["VAFEOUT"][w2], label="V(AFEOUT)", color="C2")
    ax[1].set_ylabel("V")
    ax[1].set_xlabel("tempo (ms)")
    ax[1].grid(True)
    ax[1].legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE / f"fig_{name.replace('afe_', '')}_uscita.png", dpi=130)
    plt.close(fig)

# --- figura recupero (colpo 50 V) ---
d = load("afe_50V")
t = d["t"]
fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
ax[0].plot(t * 1e3, np.abs(d["VAP"] - 1.65), label="|V(AP) - 1.65|", lw=0.8)
ax[0].plot(t * 1e3, np.abs(d["VAN"] - 1.65), label="|V(AN) - 1.65|", lw=0.8, alpha=0.6)
ax[0].set_yscale("log")
ax[0].set_ylim(1e-3, 5)
ax[0].set_ylabel("V")
ax[0].set_title("Recupero del bias dopo il colpo da 50 V (R_BIAS 100k, C0 16n)")
ax[0].grid(True, which="both", alpha=0.4)
ax[0].legend(fontsize=8)
ax[1].plot(t * 1e3, d["VINAOUT"], label="V(INAOUT)", lw=0.8)
ax[1].set_ylabel("V")
ax[1].set_xlabel("tempo (ms)")
ax[1].grid(True)
ax[1].legend(fontsize=8)
fig.tight_layout()
fig.savefig(HERE / "fig_recupero.png", dpi=130)
plt.close(fig)

# --- numeri recupero (50 V) ---
AP = d["VAP"]
for th in (0.05, 0.0165):
    bad = np.where((np.abs(AP - 1.65) > th) & (t > T0))[0]
    lines.append(f"  (50 V) AP entro +-{th*1e3:.1f} mV da 1.65 dopo t = {t[bad[-1]]*1e3:.2f} ms  ({t[bad[-1]]*1e3-1.5:.1f} ms dopo il colpo)")
IO = d["VINAOUT"]
for th in (0.05, 0.0165):
    bad = np.where((np.abs(IO - 1.65) > th) & (t > T0))[0]
    lines.append(f"  (50 V) INAOUT entro +-{th*1e3:.1f} mV da 1.65 dopo t = {t[bad[-1]]*1e3:.2f} ms  ({t[bad[-1]]*1e3-1.5:.1f} ms dopo il colpo)")

# --- attenuazione del filtro a ~4.6 kHz (coda non satura: 10-16 ms) ---
for name in ("afe_30V", "afe_50V"):
    d2 = load(name)
    t2 = d2["t"]
    w = (t2 > 9e-3) & (t2 < 16e-3)
    a_i = amp(d2["VINAOUT"], t2, 9e-3, 16e-3)
    a_f = amp(d2["VAFEOUT"], t2, 9e-3, 16e-3)
    lines.append(f"  {name}: coda 9-16 ms: amp(INAOUT)={a_i*1e3:.1f} mV amp(AFEOUT)={a_f*1e3:.1f} mV  ->  rapporto {a_f/a_i:.3f} (teoria @4.6kHz: {1/np.sqrt(1+(4.6/7.23)**2):.3f})")

txt = "\n".join(lines)
(HERE / "risultati_afe.txt").write_text(txt + "\n", encoding="utf-8")
print(txt)
