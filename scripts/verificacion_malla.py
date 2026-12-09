"""
P33 · Verificación 2: independencia de malla (tanque horizontal, LN2 al 50 %).

Corre el mismo caso con 11, 21, 41 y 81 nodos en el vapor y compara el BOG,
la temperatura del vapor en el techo (salida del BOG) y la temperatura media del vapor.
Se simulan 4 h: el perfil del vapor se estabiliza en menos de 3 h (prueba 1).

Entradas: ninguna (parámetros fijos; el caso es el de la prueba 1: LN2, 1 bar, d_i = 0,201 m, L = 0,60 m, 50 %).
Salidas: figs/malla_BOG.png, figs/malla_perfiles_Tv.png y resultados/verificacion_malla.csv
         (columnas n_z, BOG_g_h, T_techo_K, Tv_avg_K, error_masa_pct, t_calculo_s); imprime el cambio
         relativo de cada malla respecto de la de 81 nodos.
Cómo se corre (desde la raíz del repositorio): python scripts/verificacion_malla.py
Tiempo: ~8 min en total, dominado por la malla de 81 nodos (RK45 explícito: el paso cae con dz^2).
Siempre re-simula (no usa caché).
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from herramientas import crear_tanque_horizontal, simular, balance_masa, metricas

os.makedirs("figs", exist_ok=True)
os.makedirs("resultados", exist_ok=True)

# Caso de la prueba 1 (el tiempo de 4 h basta: el perfil del vapor se estabiliza en < 3 h)
FLUIDO, P = "nitrogen", 1e5
d_i, d_o, L, LF0 = 0.201, 0.204, 0.60, 0.50
t_f = 4 * 3600
mallas = [11, 21, 41, 81]

filas, tanques = [], {}
for n_z in mallas:
    tank = crear_tanque_horizontal(FLUIDO, P, d_i, d_o, L, LF0)
    t_calc = simular(tank, t_f, n_z)
    m = metricas(tank)
    _, err_masa = balance_masa(tank)
    filas.append([n_z, m["BOG_g_h"], m["T_techo_K"], m["Tv_avg_K"], err_masa, t_calc])
    tanques[n_z] = tank
    print(f"n_z = {n_z:3d} | BOG = {m['BOG_g_h']:.3f} g/h | T_techo = {m['T_techo_K']:.2f} K | "
          f"T_V media = {m['Tv_avg_K']:.2f} K | error de masa = {err_masa:.3f} % | {t_calc:.0f} s")

filas = np.array(filas)
T_sat = tanques[mallas[0]].cryogen.T_sat

# Cambio relativo respecto de la malla más fina. Para la temperatura del techo se compara el
# sobrecalentamiento (T - T_sat), no T en K, porque en K la diferencia parece despreciable.
ref = filas[-1]
print("\nCambio respecto de la malla más fina (81 nodos):")
for f in filas[:-1]:
    dBOG = abs(f[1] - ref[1]) / ref[1] * 100
    dSob = abs((f[2] - T_sat) - (ref[2] - T_sat)) / (ref[2] - T_sat) * 100
    print(f"  n_z = {int(f[0]):3d}: BOG {dBOG:.2f} % | sobrecalentamiento en el techo {dSob:.1f} %")

np.savetxt("resultados/verificacion_malla.csv", filas, delimiter=",",
           header="n_z,BOG_g_h,T_techo_K,Tv_avg_K,error_masa_pct,t_calculo_s", comments="")

# Figura 1: BOG en el tiempo para cada malla
fig, ax = plt.subplots()
for n_z, tank in tanques.items():
    ax.plot(tank.data["Time"][1:] / 3600, tank.data["BOG"][1:] * 3.6e6, label=f"{n_z} nodos")
ax.set_xlabel("Tiempo / h"); ax.set_ylabel("BOG / g h$^{-1}$")
ax.set_title("Independencia de malla: BOG"); ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("figs/malla_BOG.png", dpi=200); plt.close(fig)

# Figura 2: perfil final de temperatura del vapor para cada malla
fig, ax = plt.subplots()
for n_z, tank in tanques.items():
    z_L = tank.data["z"][-1]
    h = tank.z_grid * (d_i - z_L) + z_L
    ax.plot(tank.sol.y[1:, -1], h * 100, marker="o", ms=3, label=f"{n_z} nodos")
ax.set_xlabel("Temperatura del vapor / K"); ax.set_ylabel("Altura / cm")
ax.set_title(f"Perfil del vapor a {t_f/3600:.0f} h"); ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("figs/malla_perfiles_Tv.png", dpi=200); plt.close(fig)

print("\nListo: figs/malla_*.png y resultados/verificacion_malla.csv")
