import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

AQUI = Path(__file__).resolve().parent
ARCHIVO = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "ej4_hormigas barrido_evaporacion-table.csv"


def leer_behaviorspace(ruta):
    with open(ruta, encoding="utf-8") as f:
        for i, linea in enumerate(f):
            if linea.startswith('"[run number]"') or linea.startswith("[run number]"):
                break
    return pd.read_csv(ruta, skiprows=i)


df = leer_behaviorspace(ARCHIVO)
df = df.sort_values("[step]").groupby("[run number]").tail(1)
viajes = df["viajes_A"] + df["viajes_B"]
df["pct_A"] = np.where(viajes > 0, 100 * df["viajes_A"] / viajes.replace(0, np.nan), np.nan)
df["pct_B"] = 100 - df["pct_A"]

resumen = df.groupby("tasa_evaporacion").agg(
    comida_media=("comida_recolectada", "mean"), comida_std=("comida_recolectada", "std"),
    pctA_media=("pct_A", "mean"), pctA_std=("pct_A", "std"),
    pctB_media=("pct_B", "mean"), pctB_std=("pct_B", "std"),
    replicas=("comida_recolectada", "size"),
).reset_index()
print(resumen.round(2).to_string(index=False))
resumen.round(3).to_csv(AQUI / "ej4_resumen.csv", index=False)

# ---------- Grafica 1: evaporacion vs comida ----------
fig, ax = plt.subplots(figsize=(7, 5))
ax.errorbar(resumen["tasa_evaporacion"], resumen["comida_media"], yerr=resumen["comida_std"],
            fmt="o-", capsize=4, color="tab:green")
ax.set_xlabel("tasa_evaporacion"); ax.set_ylabel("comida recolectada promedio (1000 ticks)")
ax.set_title("Hormigas: recolección vs evaporación")
ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(AQUI / "ej4_grafica1_comida.png", dpi=150)

# ---------- Grafica 2: barras % Fuente A vs B ----------
x = np.arange(len(resumen)); w = 0.38
fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(x - w/2, resumen["pctA_media"], w, yerr=resumen["pctA_std"], capsize=3,
       color="tab:cyan", label="Fuente A (cercana)")
ax.bar(x + w/2, resumen["pctB_media"], w, yerr=resumen["pctB_std"], capsize=3,
       color="goldenrod", label="Fuente B (lejana)")
ax.set_xticks(x, [f"{t:g}" for t in resumen["tasa_evaporacion"]])
ax.set_xlabel("tasa_evaporacion"); ax.set_ylabel("% de viajes")
ax.set_ylim(0, 110); ax.set_title("Explotación de la Fuente A vs Fuente B")
ax.grid(axis="y", alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(AQUI / "ej4_grafica2_fuentes.png", dpi=150)
plt.show()

mejor = resumen.loc[resumen["comida_media"].idxmax()]
print(f"\nTasa que maximiza la recoleccion: {mejor['tasa_evaporacion']:g} "
      f"({mejor['comida_media']:.0f} unidades en promedio)")

"""
RESPUESTAS

1. Evaporacion optima: en este barrido (0.01 a 0.5) la recoleccion cae de forma monotonica
   a medida que sube tasa_evaporacion: 492 unidades en 0.01 vs 279 en 0.5 (-43%). El valor
   mas bajo probado (0.01) es el que maximiza la recoleccion, porque el rastro de feromona
   persiste el tiempo suficiente para reforzarse (positive feedback: mas hormigas pasan ->
   mas feromona -> mas hormigas pasan), concentrando el trafico en las mejores rutas ya
   encontradas. El extremo alto (0.5) falla porque el rastro se borra casi tan rapido como
   se deposita: las hormigas no logran "recordar" colectivamente el camino a las fuentes y
   terminan explorando casi al azar, bajando el rendimiento global de la colonia. El riesgo
   teorico del extremo bajo (evaporacion casi nula) es el opuesto -quedar ancladas a la
   primera ruta encontrada aunque exista una mejor, por falta de "olvido" para explorar-,
   pero en este experimento (ambiente estatico, dos fuentes fijas desde el inicio) ese riesgo
   no se manifiesta, y por eso la tasa mas baja es la que rinde mejor en la practica.

2. Emergencia del camino mas corto: ninguna hormiga conoce las coordenadas de A ni B; el
   sesgo hacia la Fuente A (cercana, 65-70% de los viajes vs 30-35% de B) emerge por
   estigmergia. Un viaje de ida y vuelta a la fuente cercana es mas corto en tiempo, asi que
   las hormigas que explotan A depositan feromona con mayor frecuencia por unidad de tiempo
   que las que van a B. Esa mayor densidad de feromona en el camino a A atrae a mas hormigas
   nuevas (refuerzo positivo autocatalitico), que a su vez refuerzan aun mas ese camino. Es
   un ciclo de retroalimentacion puramente local y sin coordinacion central: el camino "mas
   corto" gana porque se recorre -y por lo tanto se marca- mas veces por unidad de tiempo,
   no porque alguna hormiga compare distancias.
"""
