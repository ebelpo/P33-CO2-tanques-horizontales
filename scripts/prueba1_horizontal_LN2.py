"""
P33 · Prueba 1: tanque horizontal con tapas planas, LN2 al 50 %, 16 h.

Verifica tres cosas antes de pasar a CO2:
  1. Geometría: V coincide con d_i y L, y la altura inicial de líquido es la esperada.
  2. Balance de masa: líquido + vapor + BOG acumulado se mantiene constante (error < 1 %).
  3. Consistencia: la evaporación del integrador (-rho_L dV_L/dt) coincide con la reconstruida (B_L).

Entradas: ninguna (parámetros fijos en el script; propiedades de CoolProp).
Salidas: figs/p1_LN2_BOG.png, figs/p1_LN2_nivel_area.png, figs/p1_LN2_perfiles_Tv.png,
         figs/p1_LN2_balance_masa.png y resultados/prueba1_LN2.npz; imprime las tres verificaciones.
Cómo se corre (desde la raíz del repositorio): python scripts/prueba1_horizontal_LN2.py
Tiempo: ~1,2 min (21 nodos, 16 h). Siempre re-simula (no usa caché).
"""
import os
import time

import matplotlib
matplotlib.use("Agg")                      # guarda figuras sin abrir ventanas
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import cumulative_trapezoid

from cryoevap.storage_tanks import Tank
from cryoevap.cryogens import Cryogen

os.makedirs("figs", exist_ok=True)
os.makedirs("resultados", exist_ok=True)

# ------------------------------------------------------------------
# Parámetros del caso
# ------------------------------------------------------------------
d_i, d_o = 0.201, 0.204                    # diámetros interno y externo [m]
L = 0.60                                   # largo de la sección cilíndrica [m] (L/D ≈ 3)
V = np.pi * d_i**2 / 4 * L                 # volumen [m3], consistente con tapas planas
LF0 = 0.50                                 # llenado inicial [-]
P = 1e5                                    # presión de operación [Pa]
U_L = U_V = 0.026                          # coeficientes globales [W/m2/K]
T_air = 298.15                             # temperatura ambiente [K]
eta_w = 0.963                              # fracción del calor de pared seca que va al líquido por la pared [-]
t_f = 16 * 3600                            # tiempo de simulación [s]
dz_max = 0.005                             # espaciado máximo de la malla del vapor [m]

# ------------------------------------------------------------------
# Tanque y criógeno
# ------------------------------------------------------------------
tank = Tank(d_i, d_o, V,
            vapour_geometry="horizontal", liquid_geometry="horizontal",
            LF=LF0, L=L, head_type="flat")
tank.set_HeatTransProps(U_L, U_V, T_air, Q_b_fixed=None, Q_roof=0, eta_w=eta_w)

n2 = Cryogen(name="nitrogen")
n2.set_coolprops(P)
tank.cryogen = n2

# ------------------------------------------------------------------
# 1. Verificación de geometría
# ------------------------------------------------------------------
err_V = abs(tank.calculate_z_height(d_i, V)) / V   # volumen lleno vs. V
print(f"[Geometría] Error de volumen lleno: {err_V:.1e}  (debe ser ~0)")
print(f"[Geometría] Altura inicial de líquido: {tank.z*100:.2f} cm "
      f"(al 50 % se espera {d_i/2*100:.2f} cm)")
print(f"[Geometría] Área de la interfase: {tank.A_T:.4f} m2 "
      f"(al 50 % se espera {d_i*L:.4f} m2)")

# ------------------------------------------------------------------
# Malla y simulación
# ------------------------------------------------------------------
n_z = 1 + int(np.round(tank.l_V / dz_max, 0))
tank.z_grid = np.linspace(0, 1, n_z)
tank.time_interval = 60                    # guarda resultados cada 60 s

print(f"[Simulación] {n_z} nodos en el vapor, {t_f/3600:.0f} h ...")
t0 = time.time()
tank.evaporate(t_f)
print(f"[Simulación] Terminó en {time.time() - t0:.1f} s")

d = tank.data
t = d["Time"]
rho_L = tank.cryogen.rho_L

# ------------------------------------------------------------------
# 2. Balance de masa
# ------------------------------------------------------------------
m_L = rho_L * d["V_L"]                               # masa de líquido [kg] (rho_L cte: P cte)
m_V = d["rho_V_avg"] * (V - d["V_L"])                # masa de vapor [kg]
m_out = cumulative_trapezoid(d["BOG"], t, initial=0) # BOG acumulado [kg]
desbalance = (m_L + m_V + m_out) - (m_L[0] + m_V[0])  # debe ser ~0
err_masa = abs(desbalance[-1]) / m_out[-1] * 100     # % de la masa que salió como BOG
print(f"[Masa] Desbalance final: {desbalance[-1]*1e3:.4f} g "
      f"= {err_masa:.3f} % del BOG acumulado  ->  {'OK' if err_masa < 1 else 'REVISAR'} (criterio < 1 %)")

# ------------------------------------------------------------------
# 3. Consistencia de la evaporación
# ------------------------------------------------------------------
# dm_L/dt = -B_L a P cte; se excluyen los 2 puntos de cada extremo porque np.gradient es de 1er orden allí
evap_ode = -rho_L * np.gradient(d["V_L"], t)         # desde el integrador [kg/s]
err_evap = np.max(np.abs(evap_ode[2:-2] - d["B_L"][2:-2]) / d["B_L"][2:-2]) * 100
print(f"[Evaporación] Diferencia máx. integrador vs. reconstrucción: {err_evap:.3f} %")

# Indicadores
BOR = np.mean(d["BOG"][len(t)//2:]) * 86400 / m_L[0] * 100
print(f"[Resultado] BOR (segunda mitad): {BOR:.2f} %/día | "
      f"T_V promedio final: {d['Tv_avg'][-1]:.1f} K | T_sat: {tank.cryogen.T_sat:.1f} K")

# ------------------------------------------------------------------
# Figuras
# ------------------------------------------------------------------
th = t / 3600

# BOG y evaporación
fig, ax = plt.subplots()
ax.plot(th, d["B_L"] * 3.6e6, label=r"Evaporación, $\dot B_L$")
ax.plot(th, d["BOG"] * 3.6e6, label=r"BOG, $\dot B$")
ax.set_xlabel("Tiempo / h"); ax.set_ylabel("Flujo másico / g h$^{-1}$")
ax.set_title("Tanque horizontal, LN$_2$, LF$_0$ = 50 %"); ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("figs/p1_LN2_BOG.png", dpi=200); plt.close(fig)

# Nivel de líquido y área de la interfase
fig, ax1 = plt.subplots()
ax1.plot(th, d["z"] * 100, color="C0")
ax1.set_xlabel("Tiempo / h"); ax1.set_ylabel("Altura de líquido / cm", color="C0")
ax2 = ax1.twinx()
ax2.plot(th, d["A_T"], color="C1")
ax2.set_ylabel("Área de la interfase / m$^2$", color="C1")
ax1.grid(alpha=0.3); fig.tight_layout(); fig.savefig("figs/p1_LN2_nivel_area.png", dpi=200); plt.close(fig)

# Perfiles de temperatura del vapor
fig, ax = plt.subplots()
for i in np.linspace(0, len(t) - 1, 6, dtype=int):
    h = tank.z_grid * (d_i - d["z"][i]) + d["z"][i]   # altura física de cada nodo [m]
    ax.plot(tank.sol.y[1:, i], h * 100, label=f"{th[i]:.1f} h")
ax.axhline(d_i * 100, color="k", lw=0.8, ls="--")
ax.set_xlabel("Temperatura del vapor / K"); ax.set_ylabel("Altura / cm")
ax.legend(title="Tiempo"); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("figs/p1_LN2_perfiles_Tv.png", dpi=200); plt.close(fig)

# Balance de masa
fig, ax = plt.subplots()
ax.plot(th, desbalance * 1e3)
ax.set_xlabel("Tiempo / h"); ax.set_ylabel("Desbalance de masa / g")
ax.set_title(f"Error final: {err_masa:.3f} % del BOG acumulado"); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("figs/p1_LN2_balance_masa.png", dpi=200); plt.close(fig)

np.savez("resultados/prueba1_LN2.npz", t=t, V_L=d["V_L"], z=d["z"], A_T=d["A_T"],
         B_L=d["B_L"], BOG=d["BOG"], Tv_avg=d["Tv_avg"], desbalance=desbalance)
print("Listo: figuras en figs/ y datos en resultados/")
