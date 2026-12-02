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
