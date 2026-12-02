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
RESPUESTAS

1. Transicion de fase (orden-desorden): con peso_alineacion = 0 la polarizacion es muy baja
   (0.0998, DE 0.0545): movimiento practicamente caotico, cada boid va por su cuenta. Al
   subir el peso sube de forma abrupta, no gradual: 0.3 -> 0.47, 0.6 -> 0.81, y recien en
   peso_alineacion = 1.0 la polarizacion media (0.9229) supera el umbral de 0.85 que define
   una bandada sincronizada. Es decir, la transicion de fase se da entre 0.6 y 1.0, y a
   partir de peso_alineacion = 1.0 el sistema queda establemente en el regimen de bandada
   ordenada (y sigue subiendo levemente hasta 0.971 en 2.5).

2. Tension entre reglas: con peso_alineacion = 0.0 (cohesion y separacion fijas en sus
   valores por defecto, tipicamente altos) no aparece una bandada direccional sino un
   patron de agrupamiento sin orden: los boids se atraen entre si (cohesion) y se evitan a
   corta distancia (separacion), pero nadie copia el rumbo de nadie, por lo que el grupo
   tiende a formar enjambres compactos que giran, vibran o describen remolinos en el lugar
   (milling) en vez de desplazarse en una direccion comun. Esto se refleja en las metricas de
   esa fila del barrido: vecinos_promedio es el mas bajo del rango (4.34, DE 0.59) -hay
   agrupamiento pero moderado y inestable, no una bandada compacta- mientras que
   polarizacion tambien es la mas baja (0.10) porque los rumbos individuales se cancelan
   entre si al promediarlos: hay agrupamiento espacial sin orden direccional.
"""
