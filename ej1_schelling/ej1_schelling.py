import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

AQUI = Path(__file__).resolve().parent
ARCHIVO = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "ej1_schelling barrido_umbral-table.csv"


def leer_behaviorspace(ruta):
    """Lee un CSV 'Table output' de BehaviorSpace saltando las lineas de cabecera."""
    with open(ruta, encoding="utf-8") as f:
        for i, linea in enumerate(f):
            if linea.startswith('"[run number]"') or linea.startswith("[run number]"):
                break
    return pd.read_csv(ruta, skiprows=i)


df = leer_behaviorspace(ARCHIVO)

df = df.sort_values("[step]").groupby("[run number]").tail(1)

df["ticks_convergencia"] = df["[step]"]
df["convergio"] = df["porcentaje-felices"] >= 100

resumen = df.groupby("umbral_similitud").agg(
    similitud_media=("porcentaje-similitud", "mean"),
    similitud_std=("porcentaje-similitud", "std"),
    ticks_media=("ticks_convergencia", "mean"),
    ticks_std=("ticks_convergencia", "std"),
    pct_convergidas=("convergio", lambda s: 100 * s.mean()),
    replicas=("porcentaje-similitud", "size"),
).reset_index()

pd.set_option("display.width", 120)
print(resumen.round(2).to_string(index=False))
resumen.round(3).to_csv(AQUI / "ej1_resumen.csv", index=False)

# ---------- Grafica 1: umbral vs % similitud real (con y = x) ----------
fig, ax = plt.subplots(figsize=(7, 5))
ax.errorbar(resumen["umbral_similitud"], resumen["similitud_media"], yerr=resumen["similitud_std"],
            fmt="o-", capsize=4, color="tab:blue", label="% similitud real (media ± DE)")
ax.plot([0, 100], [0, 100], "--", color="gray", label="y = x (tolerancia individual)")
ax.set_xlabel("umbral_similitud (%)")
ax.set_ylabel("% similitud real promedio")
ax.set_title("Schelling: tolerancia individual vs segregación emergente")
ax.set_xlim(0, 90); ax.set_ylim(0, 105)
ax.grid(alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(AQUI / "ej1_grafica1_similitud.png", dpi=150)

# ---------- Grafica 2: umbral vs ticks de convergencia ----------
fig, ax = plt.subplots(figsize=(7, 5))
ax.errorbar(resumen["umbral_similitud"], resumen["ticks_media"], yerr=resumen["ticks_std"],
            fmt="s-", capsize=4, color="tab:red")
ax.axhline(500, ls=":", color="gray", label="límite 500 ticks (no converge)")
ax.set_xlabel("umbral_similitud (%)")
ax.set_ylabel("ticks promedio de convergencia")
ax.set_title("Schelling: tiempo de convergencia")
ax.grid(alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(AQUI / "ej1_grafica2_ticks.png", dpi=150)
plt.show()

# ---------- Respuestas ----------
fila30 = resumen.loc[resumen["umbral_similitud"] == 30]
if not fila30.empty:
    print(f"\nUmbral 30%: similitud real media = {fila30['similitud_media'].iloc[0]:.1f}% "
          f"(DE {fila30['similitud_std'].iloc[0]:.1f})")
no_conv = resumen.loc[resumen["pct_convergidas"] < 50, "umbral_similitud"]
if not no_conv.empty:
    print(f"Primer umbral donde la mayoria de corridas NO converge en 500 ticks: {no_conv.iloc[0]}%")

"""
RESPUESTAS

1. Con umbral_similitud = 30%, la similitud real promedio es 74.7% (DE 0.89, 30 replicas).
   Difiere tanto de la tolerancia individual (30%) porque la regla es un piso minimo por
   agente, no un objetivo: un agente se muda si tiene MENOS de 30% de vecinos iguales, pero
   una vez que supera ese piso deja de mudarse, aunque su vecindario termine con 70, 80 o 90%
   de similitud. Ademas las mudanzas son interdependientes: cuando alguien se va, cambia la
   composicion de los vecindarios de alrededor, lo que puede dejar a otros agentes por debajo
   del umbral y gatillar nuevas mudanzas (efecto cascada/feedback positivo). La combinacion de
   "umbral como piso" + reaccion en cadena hace que la segregacion emergente sea mucho mayor
   que el minimo exigido individualmente: una preferencia modesta se amplifica a nivel colectivo.

2. Segun la grafica 2, el sistema colapsa en umbral_similitud = 80%: ahi el tiempo de
   convergencia salta al tope de 500 ticks en el 100% de las replicas (pct_convergidas = 0%),
   es decir, ninguna corrida logra estabilizarse. Ya se ve una suba fuerte en 70% (60.2 ticks
   en promedio, con DE alta de 12.8), que anticipa la transicion; en 80% la demanda de
   "vecinos iguales" supera lo que el espacio disponible puede ofrecer y los agentes quedan
   mudandose indefinidamente sin encontrar una configuracion estable.
"""

