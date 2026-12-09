"""
P33 - F3: barridos de CO2 a escala de barco (V = 3750 m3, 72 h, 41 nodos).

Cómo se corre (desde la raíz del repositorio):
    python scripts/barrido_F3.py --barrido base          # un solo caso (16,01 bar(a), 95 %, L/D = 3, 72 h)
    python scripts/barrido_F3.py --barrido extremo       # un solo caso (8 bar(a), 20 %, L/D = 3, 72 h)
    python scripts/barrido_F3.py --barrido a|b|c|todos   # barridos completos
    python scripts/barrido_F3.py --barrido a --forzar    # recalcula (ignora caché)

Entradas: ninguna; lee la caché resultados/F3_cache/<clave>.json si existe (se omite con --forzar).
Salidas: resultados/F3_cache/<clave>.json (un caso por archivo: fila de resultados + perfil final T(z)),
  resultados/F3_llenado_presion.csv (a), resultados/F3_LD.csv (b), resultados/F3_horiz_vert.csv (c),
  resultados/F3_perfiles_horizontal.csv y resultados/F3_perfiles_vertical.csv (c).
Tiempo: cada caso ~10-24 s; todos los barridos sin caché ~6 min (28 casos distintos); desde la caché, segundos.
La caché evita repetir simulaciones al ajustar figuras: los CSV se reescriben desde ella.

Barridos (todos 72 h, 41 nodos, CO2, U_L = U_V = 0,13 W/m2/K, T_aire = 293,15 K, d_o = d_i + 0,1 m):
  a) llenado 20/40/60/80/95 % x P = 8/12/16/20 bar(a), horizontal, L/D = 3  -> F3_llenado_presion.csv
  b) L/D = 2/3/4/6 con V = 3750 m3 (16 bar(a), 95 %)                         -> F3_LD.csv
  c) horizontal vs. vertical (H/D = 3), llenado 20..95 % a 16 bar(a)         -> F3_horiz_vert.csv
     perfiles finales T(z) -> F3_perfiles_horizontal.csv, F3_perfiles_vertical.csv
eta_w = 0,963 fijo (valor por defecto de herramientas.py, tomado de CryoEvap); ver modelo.md.
Los barridos usan P = 16e5 Pa (16,00 bar(a)); el caso base de la prueba 9 usa 16,01e5 Pa.
Horizontal: tapas planas, d_i = (4V/(pi*L/D))^(1/3), L = (L/D) d_i.
Vertical: d_i = (4V/(3 pi))^(1/3), H = 3 d_i, fondo con U_L (Q_b_fixed=None).

Definiciones (por caso):
  BOR_viaje_pct_dia = (integral BOG dt) / m_L0 / 3 dias * 100   (trapecio sobre las 72 h)
  BOG_kg_h, B_L_kg_h = promedios del viaje completo (integral/72 h)
  frac_acum = (B_L - BOG)/B_L   (fraccion de la evaporacion acumulada en el vapor)
  Q_reliq_kW = BOG*(h_LV + cp_V*(T_techo - T_sat))/1000, h_LV y cp_V de CoolProp a P y (T_sat+T_techo)/2
  T_techo_K depende de la malla (ver metodos.md, sección 4): es indicativa, no convergida.
Cada caso se guarda en resultados/F3_cache/<clave>.json (si existe, no se recalcula).
"""
import argparse
import csv
import inspect
import json
import os
import sys

import numpy as np
from CoolProp.CoolProp import PropsSI

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from herramientas import (crear_tanque_horizontal, crear_tanque_vertical,  # noqa: E402
                          simular, balance_masa)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados")
CACHE = os.path.join(RES, "F3_cache")

V = 3750.0
U = 0.13
T_AIR = 293.15
T_F = 72 * 3600.0
NZ = 41
DO_MAS = 0.1
LLENADOS = [0.20, 0.40, 0.60, 0.80, 0.95]
PRESIONES_BAR = [8, 12, 16, 20]
LDS = [2, 3, 4, 6]

COLUMNAS = ["geometria", "P_bar_a", "llenado", "L/D", "d_i_m", "BOR_viaje_pct_dia", "BOG_kg_h",
            "B_L_kg_h", "frac_acum", "Tv_media_K", "T_techo_K", "T_sat_K", "Q_reliq_kW",
            "err_masa_pct", "t_calculo_s"]


def clave(geom, P_pa, LF, LD):
    return f"{geom}_P{P_pa / 1e5:.2f}_LF{LF:.2f}_LD{LD:g}"


def correr_caso(geom, P_pa, LF, LD, forzar=False, clave_extra=""):
    """Corre (o lee de cache) un caso. Devuelve dict con la fila y el perfil final T(z)."""
    os.makedirs(CACHE, exist_ok=True)
    k = clave(geom, P_pa, LF, LD) + clave_extra
    ruta = os.path.join(CACHE, k + ".json")
    if os.path.exists(ruta) and not forzar:
        with open(ruta) as f:
            return json.load(f)

    d_i = (4 * V / (np.pi * LD)) ** (1 / 3)   # V fijo y L = LD·d_i con tapas planas: V = pi d_i^3 LD/4
    d_o = d_i + DO_MAS
    if geom == "horizontal":
        tank = crear_tanque_horizontal("CO2", P_pa, d_i, d_o, LD * d_i, LF,
                                       U_L=U, U_V=U, T_air=T_AIR)
        H_tot = d_i            # el vapor del horizontal ocupa hasta el techo, a d_i del fondo
    else:
        if "Q_b_fixed" not in inspect.signature(crear_tanque_vertical).parameters:
            raise RuntimeError("crear_tanque_vertical aun no acepta Q_b_fixed; no se puede correr el vertical")
        # Q_b_fixed=None: el fondo recibe calor con U_L (como una pared mojada más), igual que el
        # horizontal, donde el fondo va dentro de Q_L; con 0 (README de CryoEvap) el vertical no tendría calor por el fondo.
        tank = crear_tanque_vertical("CO2", P_pa, d_i, d_o, V, LF,
                                     U_L=U, U_V=U, T_air=T_AIR, Q_b_fixed=None)
        H_tot = tank.l         # en el vertical la altura total es la del cilindro (H = 3 d_i), no d_i
    t_calc = simular(tank, T_F, NZ)

    d = tank.data
    t = d["Time"]
    m_L0 = tank.cryogen.rho_L * d["V_L"][0]
    dur = t[-1] - t[0]
    # Promedios de viaje por integral (no media aritmética): la salida no está igualmente espaciada
    m_BOG = np.trapezoid(d["BOG"], t)
    m_BL = np.trapezoid(d["B_L"], t)
    BOG = m_BOG / dur
    B_L = m_BL / dur
    T_techo = float(tank.sol.y[-1, -1])
    T_sat = float(tank.cryogen.T_sat)
    h_LV = PropsSI("H", "P", P_pa, "Q", 1, "CO2") - PropsSI("H", "P", P_pa, "Q", 0, "CO2")
    cp = PropsSI("C", "P", P_pa, "T", 0.5 * (T_sat + T_techo), "CO2")
    fila = {
        "geometria": geom, "P_bar_a": P_pa / 1e5, "llenado": LF, "L/D": LD, "d_i_m": float(d_i),
        "BOR_viaje_pct_dia": m_BOG / m_L0 / (dur / 86400) * 100,
        "BOG_kg_h": BOG * 3600, "B_L_kg_h": B_L * 3600,
        "frac_acum": (B_L - BOG) / B_L,
        "Tv_media_K": float(d["Tv_avg"][-1]), "T_techo_K": T_techo, "T_sat_K": T_sat,
        "Q_reliq_kW": BOG * (h_LV + cp * (T_techo - T_sat)) / 1000,
        "err_masa_pct": float(balance_masa(tank)[1]), "t_calculo_s": t_calc,
    }
    # perfil final del vapor en altura fisica desde el fondo del recipiente [m]
    l_L = float(d["z"][-1])
    zg = np.asarray(tank.z_grid)
    perfil = {"z_m": (l_L + zg * (H_tot - l_L)).tolist(),
              "T_K": [float(x) for x in tank.sol.y[1:, -1]]}
    out = {"fila": fila, "perfil": perfil}
    with open(ruta, "w") as f:
        json.dump(out, f)
    print(f"[{k}] {t_calc:.0f} s, BOR={fila['BOR_viaje_pct_dia']:.4f} %/dia, "
          f"BOG={fila['BOG_kg_h']:.1f} kg/h, T_techo={T_techo:.2f} K", flush=True)
    return out


def escribir_csv(nombre, filas):
    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, nombre), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNAS)
        for r in filas:
            w.writerow([r[c] for c in COLUMNAS])


def barrido_a(forzar):
    filas = [correr_caso("horizontal", p * 1e5, lf, 3, forzar)["fila"]
             for p in PRESIONES_BAR for lf in LLENADOS]
    escribir_csv("F3_llenado_presion.csv", filas)


def barrido_b(forzar):
    filas = [correr_caso("horizontal", 16e5, 0.95, ld, forzar)["fila"] for ld in LDS]
    escribir_csv("F3_LD.csv", filas)


def barrido_c(forzar):
    filas = []
    for geom in ("horizontal", "vertical"):
        res = [correr_caso(geom, 16e5, lf, 3, forzar) for lf in LLENADOS]
        filas += [r["fila"] for r in res]
        with open(os.path.join(RES, f"F3_perfiles_{geom}.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["llenado", "z_m", "T_K"])
            for lf, r in zip(LLENADOS, res):
                for z, T in zip(r["perfil"]["z_m"], r["perfil"]["T_K"]):
                    w.writerow([lf, z, T])
    escribir_csv("F3_horiz_vert.csv", filas)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--barrido", default="base", choices=["base", "extremo", "a", "b", "c", "todos"])
    ap.add_argument("--forzar", action="store_true")
    a = ap.parse_args()
    if a.barrido == "base":
        r = correr_caso("horizontal", 16.01e5, 0.95, 3, a.forzar)["fila"]
        print(json.dumps(r, indent=1))
    elif a.barrido == "extremo":
        r = correr_caso("horizontal", 8e5, 0.20, 3, a.forzar)["fila"]
        print(json.dumps(r, indent=1))
    else:
        if a.barrido in ("a", "todos"):
            barrido_a(a.forzar)
        if a.barrido in ("b", "todos"):
            barrido_b(a.forzar)
        if a.barrido in ("c", "todos"):
            barrido_c(a.forzar)
