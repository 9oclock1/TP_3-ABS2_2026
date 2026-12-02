import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

AQUI = Path(__file__).resolve().parent
ARCHIVO = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "ej3_incendio umbral_critico-table.csv"

with open(ARCHIVO, encoding="utf-8") as f:
    for i, linea in enumerate(f):
        if "[run number]" in linea:
            break
df = pd.read_csv(ARCHIVO, skiprows=i)
df = df.sort_values("[step]").groupby("[run number]").tail(1)
df["atraveso"] = df["atraveso?"].astype(str).str.lower().eq("true")

r = df.groupby("probabilidad_propagacion").agg(
    quemado_media=("porcentaje-quemado", "mean"), quemado_std=("porcentaje-quemado", "std"),
    prob_atravesar=("atraveso", "mean")).reset_index()
print(r.round(2).to_string(index=False))

fig, ax = plt.subplots(figsize=(7, 5))
ax.errorbar(r["probabilidad_propagacion"], r["quemado_media"], yerr=r["quemado_std"], fmt="o-", capsize=4,
            label="% bosque quemado")
ax.plot(r["probabilidad_propagacion"], 100 * r["prob_atravesar"], "s--", label="% corridas que atraviesan")
ax.set_xlabel("probabilidad_propagacion (%)"); ax.set_ylabel("%")
ax.set_title("Umbral crítico de percolación"); ax.grid(alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(AQUI / "ej3_umbral.png", dpi=150); plt.show()

"""
RESPUESTAS

1. Umbral critico: la transicion ocurre entre 50% y 55% de probabilidad_propagacion. En 45%
   ninguna corrida atraviesa el bosque (0%) y se quema menos del 7%. En 50% el resultado ya
   es mixto (algunas corridas atraviesan y otras no, con % quemado muy disperso, de 20% a
   72%), y en 55% el 100% de las corridas atraviesa, quemando 85-88% del bosque. Por lo
   tanto el valor minimo para que el fuego atraviese casi todo el bosque de forma consistente
   es aproximadamente 55% (el umbral critico teorico de percolacion esta justo antes, ~50%).

2. Cortafuegos: una fila de patches que nunca puede incendiarse corta la conectividad del
   reticulado (percolacion) en esa linea. El fuego que la alcanza no puede cruzarla directo,
   por lo que debe "rodearla" por sectores donde el cortafuegos tenga huecos o terminar ahi.
   Esto desplaza el umbral critico hacia valores de probabilidad_propagacion mas altos (se
   necesita mas probabilidad de propagacion para que el fuego encuentre un camino alternativo
   y aun asi atraviese), reduce el % de bosque quemado promedio para una misma probabilidad,
   y la probabilidad de atravesar (atraveso?) baja en todo el rango barrido, sobre todo cerca
   del umbral critico original (50-55%), donde el cortafuegos puede ser la diferencia entre
   un incendio contenido y uno que arrasa todo el mapa.
"""
