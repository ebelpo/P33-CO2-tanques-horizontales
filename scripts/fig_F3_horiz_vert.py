"""Figura F3: comparación horizontal vs. vertical (mismo volumen, 16 bar(a)): (a) BOR del viaje vs. llenado
y (b) perfiles finales de temperatura del vapor a 72 h con la altura normalizada.

Entradas: resultados/F3_horiz_vert.csv, resultados/F3_perfiles_horizontal.csv y resultados/F3_perfiles_vertical.csv.
Salidas: figs/F3_horiz_vert.png y figs/F3_horiz_vert.pdf.
Cómo se corre (desde la raíz del repositorio): python scripts/fig_F3_horiz_vert.py
Tiempo: segundos (no simula; para generar los CSV de entrada ver scripts/barrido_F3.py).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo_F3 import COL_GEO, COL_LF, guardar, leer, plt  # noqa: E402

df = leer("F3_horiz_vert.csv")
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.9))
for geo, ls, mk in (("horizontal", "-", "o"), ("vertical", "--", "s")):
    g = df[df.geometria == geo]
    a.plot(g.llenado * 100, g.BOR_viaje_pct_dia, ls, marker=mk, color=COL_GEO[geo], label=geo.capitalize())
a.set_xlabel("Llenado inicial (%)"); a.set_ylabel("BOR del viaje (%/día)")
a.set_title("(a) BOR, 16 bar(a), H/D = L/D = 3", fontsize=10); a.legend()

d_i = df.d_i_m.iloc[0]
H_tot = {"horizontal": d_i, "vertical": 3 * d_i}   # altura total del recipiente: horizontal = d_i (techo del casco); vertical = H = 3 d_i (barrido_F3.py)
for geo, ls in (("horizontal", "-"), ("vertical", "--")):
    p = leer(f"F3_perfiles_{geo}.csv")
    for lf, g in p.groupby("llenado"):
        if round(lf, 2) not in (0.20, 0.95):
            continue
        zL = g.z_m.iloc[0]
        zn = (g.z_m - zL) / (H_tot[geo] - zL)
        b.plot(g.T_K, zn, ls, color=COL_LF[round(lf, 2)], label=f"{geo}, {lf*100:.0f} %")
b.set_xlabel("Temperatura del vapor a 72 h (K)")
b.set_ylabel("Altura normalizada (z − z$_L$)/(H$_{total}$ − z$_L$)")
b.set_title("(b) Perfiles finales del vapor", fontsize=10)
b.legend(fontsize=8, loc="lower right")
fig.tight_layout()
guardar(fig, "F3_horiz_vert")
