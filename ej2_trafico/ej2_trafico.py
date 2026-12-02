import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

AQUI = Path(__file__).resolve().parent
ARCHIVO = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "ej2_trafico diagrama_fundamental-table.csv"
CELDAS = 100


def leer_behaviorspace(ruta):
    with open(ruta, encoding="utf-8") as f:
        for i, linea in enumerate(f):
            if linea.startswith('"[run number]"') or linea.startswith("[run number]"):
                break
    return pd.read_csv(ruta, skiprows=i)


df = leer_behaviorspace(ARCHIVO)
df = df.sort_values("[step]").groupby("[run number]").tail(1)
df["densidad"] = df["num_coches"] / CELDAS

# Se usa el promedio de los ticks 101-300 (descarta calentamiento). Si no existe, el valor final.
col_vel = "vel_media_post100" if "vel_media_post100" in df else "velocidad_promedio"
col_flu = "flujo_medio_post100" if "flujo_medio_post100" in df else "flujo_vehicular"
print(f"Usando columnas: {col_vel}, {col_flu}")

resumen = df.groupby(["p_frenado", "densidad"]).agg(
    vel_media=(col_vel, "mean"), vel_std=(col_vel, "std"),
    flujo_media=(col_flu, "mean"), flujo_std=(col_flu, "std"),
    replicas=(col_vel, "size"),
).reset_index()
print(resumen.round(3).to_string(index=False))
resumen.round(4).to_csv(AQUI / "ej2_resumen.csv", index=False)

estilos = {0.0: ("o-", "tab:blue", "p_frenado = 0.0 (ideales)"),
           0.3: ("s-", "tab:red", "p_frenado = 0.3 (reales)")}

# ---------- Grafica 1: densidad vs velocidad ----------
fig, ax = plt.subplots(figsize=(7, 5))
for p, g in resumen.groupby("p_frenado"):
    fmt, c, lab = estilos.get(round(p, 2), ("^-", None, f"p = {p}"))
    ax.errorbar(g["densidad"], g["vel_media"], yerr=g["vel_std"], fmt=fmt, color=c, capsize=4, label=lab)
ax.set_xlabel("densidad (coches / celda)"); ax.set_ylabel("velocidad promedio (celdas/tick)")
ax.set_title("Diagrama fundamental: velocidad vs densidad")
ax.grid(alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(AQUI / "ej2_grafica1_velocidad.png", dpi=150)

# ---------- Grafica 2: densidad vs flujo ----------
fig, ax = plt.subplots(figsize=(7, 5))
for p, g in resumen.groupby("p_frenado"):
    fmt, c, lab = estilos.get(round(p, 2), ("^-", None, f"p = {p}"))
    ax.errorbar(g["densidad"], g["flujo_media"], yerr=g["flujo_std"], fmt=fmt, color=c, capsize=4, label=lab)
    imax = g["flujo_media"].idxmax()
    ax.annotate(f"máx {g.loc[imax, 'flujo_media']:.2f}\nρ={g.loc[imax, 'densidad']:.1f}",
                (g.loc[imax, "densidad"], g.loc[imax, "flujo_media"]),
                textcoords="offset points", xytext=(10, 5), color=c)
ax.set_xlabel("densidad (coches / celda)"); ax.set_ylabel("flujo vehicular (coches/tick)")
ax.set_title("Diagrama fundamental: flujo vs densidad")
ax.set_ylim(0, resumen["flujo_media"].max() * 1.2)
ax.grid(alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(AQUI / "ej2_grafica2_flujo.png", dpi=150)
plt.show()

print()
for p, g in resumen.groupby("p_frenado"):
    i = g["flujo_media"].idxmax()
    print(f"p_frenado={p}: flujo maximo {g.loc[i, 'flujo_media']:.3f} en densidad {g.loc[i, 'densidad']:.2f}; "
          f"DE promedio del flujo = {g['flujo_std'].mean():.3f}")

"""
RESPUESTAS

1. Capacidad critica: con p_frenado = 0.0 (ideal) el flujo maximo es 0.80 coches/tick y se
   alcanza en densidad = 0.20. Con p_frenado = 0.3 (real) el flujo maximo cae a 0.464
   coches/tick y el pico se adelanta a densidad = 0.10: con conductores imperfectos la via
   colapsa (entra en congestion/atasco fantasma) con muchos menos autos que en el caso ideal.

2. Impacto humano: el factor de aleatoriedad reduce la capacidad maxima de la via en
   aproximadamente 42% (de 0.80 a 0.464 coches/tick) y adelanta el punto de colapso de
   densidad 0.20 a 0.10. Ademas introduce variabilidad entre replicas que en el caso ideal
   no existe (DE = 0 siempre, porque sin frenado aleatorio el sistema es determinista): con
   p_frenado = 0.3 aparece dispersion entre corridas (DE del flujo entre 0.001 y 0.019,
   mayor en densidades intermedias), producto de que un frenazo sin motivo se propaga hacia
   atras como una "onda fantasma" y amplifica pequeñas diferencias iniciales entre replicas.
"""
