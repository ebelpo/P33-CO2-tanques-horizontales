"""F3: verificación numérica de las tendencias de los barridos de CO2.

Qué hace: recalcula, solo con los CSV, CoolProp y la geometría (sin simulaciones), las relaciones
que explican las tendencias del barrido F3 (BOR*llenado ~ cte, BOG vs. P, L/D, horizontal vs. vertical,
fracción acumulada vs. rho_V/rho_L, carga de relicuefacción). Los números de la sección "F3" del
reporte salen de su salida de texto.
Entradas: resultados/F3_llenado_presion.csv, F3_LD.csv, F3_horiz_vert.csv y F3_perfiles_horizontal.csv.
Salidas: texto en pantalla; para guardarlo como lo usa el reporte:
    python scripts/verif_tendencias_F3.py > resultados/F3_verificacion_tendencias.txt
Cómo se corre (desde la raíz del repositorio): python scripts/verif_tendencias_F3.py
Tiempo: segundos.
"""
import os
import sys

import numpy as np
import pandas as pd
from CoolProp.CoolProp import PropsSI

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo_F3 import leer  # noqa: E402
from herramientas import crear_tanque_horizontal, crear_tanque_vertical  # noqa: E402

# Parámetros de barrido_F3.py
U_W_M2K = 0.13        # coeficiente global U_L = U_V [W/m2/K]
T_AIRE_K = 293.15
V_M3 = 3750.0
HORAS_VIAJE = 72
DO_MAS_M = 0.1        # d_o = d_i + 0,1 m


def calor_latente_J_kg(P_pa):
    """h_LV del CO2 saturado a P [J/kg] (CoolProp)."""
    return PropsSI("H", "P", P_pa, "Q", 1, "CO2") - PropsSI("H", "P", P_pa, "Q", 0, "CO2")


def razon_densidades_sat(P_pa):
    """rho_V/rho_L del CO2 saturado a P [-]."""
    return PropsSI("D", "P", P_pa, "Q", 1, "CO2") / PropsSI("D", "P", P_pa, "Q", 0, "CO2")


llenado_presion = leer("F3_llenado_presion.csv")
barrido_LD = leer("F3_LD.csv")
horiz_vert = leer("F3_horiz_vert.csv")
pd.set_option("display.width", 200)

print("== 1. BOG vs llenado (BOR*llenado ~ cte)")
for P_bar, caso in llenado_presion.groupby("P_bar_a"):
    print(f"P={P_bar:.0f}: BOG min/max = {caso.BOG_kg_h.min():.2f}/{caso.BOG_kg_h.max():.2f} kg/h "
          f"(variacion {100*(caso.BOG_kg_h.max()/caso.BOG_kg_h.min()-1):.2f} %); "
          f"BOR*llenado = {np.round((caso.BOR_viaje_pct_dia*caso.llenado).values, 5)}")
caso_16bar = llenado_presion[llenado_presion.P_bar_a == 16]
print("BOR(20%)/BOR(95%) =",
      round(caso_16bar.BOR_viaje_pct_dia.iloc[0]/caso_16bar.BOR_viaje_pct_dia.iloc[-1], 3), " vs 0.95/0.20 =", 4.75)

print("\n== 2. BOG vs P")
llenado95_por_P = llenado_presion[llenado_presion.llenado == 0.95].set_index("P_bar_a")
for llenado in (0.2, 0.95):
    por_P = llenado_presion[llenado_presion.llenado == llenado].set_index("P_bar_a")
    razon_BOG_20_8 = por_P.BOG_kg_h[20] / por_P.BOG_kg_h[8]
    # BOG ~ U·A·(T_aire - T_sat)/h_LV: la razón 20/8 bar sale del salto de T y del calor latente
    razon_dT_20_8 = (T_AIRE_K - por_P.T_sat_K[20]) / (T_AIRE_K - por_P.T_sat_K[8])
    razon_hLV_8_20 = calor_latente_J_kg(8e5) / calor_latente_J_kg(20e5)
    print(f"llenado {llenado}: BOG20/BOG8 = {razon_BOG_20_8:.4f}; dT20/dT8 = {razon_dT_20_8:.4f}; "
          f"hLV8/hLV20 = {razon_hLV_8_20:.4f}; "
          f"producto = {razon_dT_20_8*razon_hLV_8_20:.4f}; "
          f"diferencia {100*(razon_dT_20_8*razon_hLV_8_20/razon_BOG_20_8-1):+.2f} %")
    # BOG = B_L (1 - frac_acum): se corrige por la fracción de evaporación que queda en el vapor
    correccion_acumulacion = (1 - por_P.frac_acum[20]) / (1 - por_P.frac_acum[8])
    prediccion = razon_dT_20_8 * razon_hLV_8_20 * correccion_acumulacion
    print(f"   con correccion por acumulacion (1-f20)/(1-f8) = {correccion_acumulacion:.4f}: "
          f"prediccion = {prediccion:.4f} "
          f"(diferencia {100*(prediccion/razon_BOG_20_8-1):+.2f} %)")
for P_bar in (8, 12, 16, 20):
    print(f"  P={P_bar}: T_sat={llenado95_por_P.T_sat_K[P_bar]:.2f} K, "
          f"dT={T_AIRE_K-llenado95_por_P.T_sat_K[P_bar]:.2f} K, "
          f"hLV={calor_latente_J_kg(P_bar*1e5)/1e3:.1f} kJ/kg")

print("\n== 3. L/D (V fijo, 16 bar(a), 95 %)")
L_sobre_D = barrido_LD["L/D"].values
d_i_csv = barrido_LD.d_i_m.values
area_total = np.pi * d_i_csv**2 * (L_sobre_D + 0.5)   # cilindro + 2 tapas planas, con d_i [m2]
print(pd.DataFrame({"L/D": L_sobre_D, "D_m": d_i_csv, "A_m2": area_total,
                    "BOG_kg_h": barrido_LD.BOG_kg_h, "BOR": barrido_LD.BOR_viaje_pct_dia}).round(4))
d_i_formula = (4*V_M3/(np.pi*L_sobre_D))**(1/3)
print("D formula vs CSV (max rel):", np.max(np.abs(d_i_formula/d_i_csv-1)))
print(f"A(6)/A(2) = {area_total[-1]/area_total[0]:.4f}; "
      f"BOG(6)/BOG(2) = {barrido_LD.BOG_kg_h.iloc[-1]/barrido_LD.BOG_kg_h.iloc[0]:.4f}; "
      f"BOR(6)/BOR(2) = {barrido_LD.BOR_viaje_pct_dia.iloc[-1]/barrido_LD.BOR_viaje_pct_dia.iloc[0]:.4f}")
print("BOG/A [g/h/m2]:", np.round(barrido_LD.BOG_kg_h.values/area_total*1e3, 4),
      "; B_L/A:", np.round(barrido_LD.B_L_kg_h.values/area_total*1e3, 4))

print("\n== 4. horizontal vs vertical (16 bar(a))")
horizontal = horiz_vert[horiz_vert.geometria == "horizontal"].reset_index(drop=True)
vertical = horiz_vert[horiz_vert.geometria == "vertical"].reset_index(drop=True)
print("dif BOR rel [%]:",
      np.round(100*(vertical.BOR_viaje_pct_dia/horizontal.BOR_viaje_pct_dia-1).values, 3))
print("dif BOG rel [%]:", np.round(100*(vertical.BOG_kg_h/horizontal.BOG_kg_h-1).values, 3))
print("sobrecalentamiento techo horizontal [K]:",
      np.round((horizontal.T_techo_K-horizontal.T_sat_K).values, 2))
print("sobrecalentamiento techo vertical   [K]:",
      np.round((vertical.T_techo_K-vertical.T_sat_K).values, 3))
print("T_techo vertical [K]:", np.round(vertical.T_techo_K.values, 3))
# Áreas del modelo (A_L + A_V, más el fondo A_T en el vertical) a 95 % y 20 %: el vertical suma el
# fondo como área mojada con U_L (Q_b_fixed=None), por eso las áreas totales difieren.
d_i_base = float(horizontal.d_i_m[0])
for llenado in (0.95, 0.2):
    tanque_h = crear_tanque_horizontal("CO2", 16e5, d_i_base, d_i_base+DO_MAS_M, 3*d_i_base, llenado,
                                       U_L=U_W_M2K, U_V=U_W_M2K, T_air=T_AIRE_K)
    tanque_v = crear_tanque_vertical("CO2", 16e5, d_i_base, d_i_base+DO_MAS_M, V_M3, llenado,
                                     U_L=U_W_M2K, U_V=U_W_M2K, T_air=T_AIRE_K, Q_b_fixed=None)
    area_horizontal = tanque_h.A_L + tanque_h.A_V
    area_vertical = tanque_v.A_L + tanque_v.A_V + tanque_v.A_T
    print(f"llenado {llenado}: area modelo horiz (A_L+A_V) = {area_horizontal:.1f}, "
          f"vert (A_L+A_V+fondo A_T) = {area_vertical:.1f} m2 "
          f"(dif {100*(area_vertical/area_horizontal-1):+.2f} %); "
          f"A_V horiz {tanque_h.A_V:.1f} vs vert {tanque_v.A_V:.1f}; "
          f"pi*d_o^2*3.5 = {np.pi*(d_i_base+DO_MAS_M)**2*3.5:.1f}, "
          f"pi*d_i^2*3.5 = {np.pi*d_i_base**2*3.5:.1f}")
# Meseta del vertical: calentamiento volumétrico del vapor por la fracción (1 - eta_w) del calor de pared seca
# durante las 72 h (fuente por unidad de volumen de vapor: 4·U·d_o/d_i^2·(T_aire - T)·(1 - eta_w))
T_sat_K = float(horizontal.T_sat_K[0])
P_pa = 16e5
for etiqueta, T_K in (("T_sat+0.05", T_sat_K+0.05), ("T_sat+0.4", T_sat_K+0.4)):
    rho = PropsSI("D", "P", P_pa, "T", T_K, "CO2")
    cp = PropsSI("C", "P", P_pa, "T", T_K, "CO2")
    for eta_w in (0.963, 0.0):
        fuente_W_m3 = 4*U_W_M2K*(d_i_base+DO_MAS_M)/d_i_base**2*(T_AIRE_K-T_K)*(1-eta_w)
        dT_dt = fuente_W_m3/(rho*cp)
        print(f"  {etiqueta}: rho={rho:.2f} kg/m3, cp={cp:.1f} J/kg/K, eta_w={eta_w}: dT/dt={dT_dt:.3e} K/s -> "
              f"{dT_dt*HORAS_VIAJE*3600:.3f} K en 72 h")
print("  meseta observada (vertical, 20 %): T_techo - T_sat =",
      round(float(vertical.T_techo_K[0]-vertical.T_sat_K[0]), 3), "K")
# dA/dV del horizontal: diverge en el techo (z -> d_i); por eso se compara la interfase con el último nodo finito
np.seterr(divide='ignore')
for llenado in (0.2, 0.95):
    perfiles = leer("F3_perfiles_horizontal.csv")
    perfil = perfiles[np.isclose(perfiles.llenado, llenado)]
    z = perfil.z_m.values
    d_i_cil = d_i_base
    L_cil = 3*d_i_base
    dA_dV = (4*np.sqrt(d_i_cil*z-z**2)+d_i_cil*L_cil/np.sqrt(d_i_cil*z-z**2)) / (2*L_cil*np.sqrt(d_i_cil*z-z**2))
    print(f"  dA/dV horizontal (llenado {llenado}): interfase {dA_dV[0]:.3f}, ultimo nodo {dA_dV[-2]:.3f} 1/m "
          f"(ratio {dA_dV[-2]/dA_dV[0]:.1f}); vertical 4*d_o/d_i^2 = {4*(d_i_base+DO_MAS_M)/d_i_base**2:.3f} 1/m")

print("\n== 5. (B_L-BOG)/B_L vs rho_V/rho_L")
filas = []
for _, caso in llenado_presion.iterrows():
    P_pa = caso.P_bar_a*1e5
    razon_rho = razon_densidades_sat(P_pa)
    # masa 'acumulada de más' por calentamiento del vapor: residuo * B_L * 72 h / V_vapor_inicial
    residuo = caso.frac_acum - razon_rho
    V_vapor_inicial = V_M3*(1-caso.llenado)
    drho_implicito = -residuo*caso.B_L_kg_h*HORAS_VIAJE/V_vapor_inicial       # kg/m3 (caída implícita de densidad)
    drho_coolprop = (PropsSI("D", "P", P_pa, "Q", 1, "CO2")
                     - PropsSI("D", "P", P_pa, "T", caso.Tv_media_K, "CO2"))
    filas.append((caso.P_bar_a, caso.llenado, 100*caso.frac_acum, 100*razon_rho, 100*residuo,
                  drho_implicito, drho_coolprop))
print(pd.DataFrame(filas, columns=["P", "LF", "frac_%", "rhoV/rhoL_%", "residuo_%", "drho_implicito",
                                   "drho_CoolProp(Tv_media)"]).round(3).to_string(index=False))

print("\n== 6. Q_reliq vs U*A*(T_aire-T_sat)")
for P_bar, caso_P in llenado_presion.groupby("P_bar_a"):
    T_sat_P = caso_P.T_sat_K.iloc[0]
    for diametro, nombre in ((d_i_base, "d_i"), (d_i_base+DO_MAS_M, "d_o")):
        Q_calor_kW = U_W_M2K*np.pi*diametro**2*3.5*(T_AIRE_K-T_sat_P)/1e3
        print(f"P={P_bar:.0f}: A({nombre})={np.pi*diametro**2*3.5:.1f} m2, Q_calor={Q_calor_kW:.3f} kW; "
              f"Q_reliq min/max={caso_P.Q_reliq_kW.min():.3f}/{caso_P.Q_reliq_kW.max():.3f}; "
              f"cociente (20%..95%) = {caso_P.Q_reliq_kW.iloc[0]/Q_calor_kW:.4f}..{caso_P.Q_reliq_kW.iloc[-1]/Q_calor_kW:.4f}")
