"""Estilo y utilidades comunes de las figuras F3 y F4 (no es un script ejecutable).

Define la paleta, los rcParams de matplotlib, `leer(nombre)` (CSV de resultados/) y
`guardar(fig, nombre)` (PNG a 200 dpi y PDF en figs/). Lo importan fig_F3_*.py y F4_wang_merida.py.
Entradas: archivos CSV de resultados/ (solo vía leer). Salidas: figs/<nombre>.png y figs/<nombre>.pdf (vía guardar).
Cómo se corre: no se corre; se importa. La raíz del repositorio se deduce de la ubicación del archivo.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados")
FIGS = os.path.join(RAIZ, "figs")

# Paleta Okabe-Ito (apta para daltonismo), la misma en todas las figuras
COL_P = {8: "#0072B2", 12: "#009E73", 16: "#E69F00", 20: "#D55E00"}            # por presion
COL_LF = {0.20: "#0072B2", 0.40: "#009E73", 0.60: "#E69F00", 0.80: "#D55E00", 0.95: "#CC79A7"}
COL_GEO = {"horizontal": "#0072B2", "vertical": "#D55E00"}
COL_REF = "#444444"

plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "legend.frameon": False, "figure.dpi": 100})


def leer(nombre):
    return pd.read_csv(os.path.join(RES, nombre))


def guardar(fig, nombre):
    os.makedirs(FIGS, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIGS, f"{nombre}.{ext}"), dpi=200, bbox_inches="tight")
    print("guardada", nombre)
