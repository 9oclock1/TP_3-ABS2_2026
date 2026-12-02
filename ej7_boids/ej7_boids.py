import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

AQUI = Path(__file__).resolve().parent
ARCHIVO = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "ej7_boids barrido_alineacion-table.csv"


def leer_behaviorspace(ruta):
    with open(ruta, encoding="utf-8") as f:
        for i, linea in enumerate(f):
            if linea.startswith('"[run number]"') or linea.startswith("[run number]"):
                break
    return pd.read_csv(ruta, skiprows=i)


df = leer_behaviorspace(ARCHIVO)
df = df.sort_values("[step]").groupby("[run number]").tail(1)

resumen = df.groupby("peso_alineacion").agg(
    polar_media=("polarizacion", "mean"), polar_std=("polarizacion", "std"),
    vecinos_media=("vecinos_promedio", "mean"), vecinos_std=("vecinos_promedio", "std"),
    replicas=("polarizacion", "size"),
).reset_index()
print(resumen.round(3).to_string(index=False))
resumen.round(4).to_csv(AQUI / "ej7_resumen.csv", index=False)

# ---------- Grafica 1: alineacion vs polarizacion ----------
fig, ax = plt.subplots(figsize=(7, 5))
ax.errorbar(resumen["peso_alineacion"], resumen["polar_media"], yerr=resumen["polar_std"],
            fmt="o-", capsize=4, color="tab:blue")
ax.axhline(0.85, ls="--", color="gray", label="umbral bandada sincronizada (0.85)")
ax.set_xlabel("peso_alineacion"); ax.set_ylabel("polarización promedio")
ax.set_ylim(0, 1.05); ax.set_title("Transición orden-desorden")
ax.grid(alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(AQUI / "ej7_grafica1_polarizacion.png", dpi=150)

# ---------- Grafica 2: alineacion vs vecinos promedio ----------
fig, ax = plt.subplots(figsize=(7, 5))
ax.errorbar(resumen["peso_alineacion"], resumen["vecinos_media"], yerr=resumen["vecinos_std"],
            fmt="s-", capsize=4, color="tab:red")
ax.set_xlabel("peso_alineacion"); ax.set_ylabel("vecinos promedio (radio 5)")
ax.set_title("Agrupamiento vs peso de alineación")
ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(AQUI / "ej7_grafica2_vecinos.png", dpi=150)
plt.show()

sobre = resumen.loc[resumen["polar_media"] > 0.85, "peso_alineacion"]
print("\nPrimer peso_alineacion con polarizacion media > 0.85:",
      sobre.iloc[0] if not sobre.empty else "ninguno en el rango probado")

"""
RESPUESTAS (ajusta a tus numeros):

1. Transicion de fase: con peso_alineacion = 0 la polarizacion es baja (movimiento
   caotico, cerca de 0.1-0.3). Al aumentar el peso sube bruscamente; el valor a partir del
   cual la media supera 0.85 es el que imprime el script (suele estar entre 0.6 y 1.0).
   Desde ahi los agentes forman una bandada sincronizada que se mueve en una direccion.

2. Tension entre reglas: con cohesion y separacion altas y alineacion = 0, los agentes se
   atraen y se repelen pero nadie copia el rumbo del otro: aparecen enjambres o remolinos
   (milling), grupos compactos que giran o vibran en el sitio. En las metricas: la
   polarizacion queda baja (los rumbos se cancelan) aunque vecinos_promedio sea alto
   (hay agrupamiento). Agrupamiento sin orden direccional.
"""
