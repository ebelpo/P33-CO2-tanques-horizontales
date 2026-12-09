"""Funciones comunes del proyecto P33 (tanque horizontal, rama HorizontalTank de CryoEvap).

Qué hace: construye tanques (horizontal con tapas planas y vertical), integra la evaporación
con una malla de n_z nodos, y calcula el balance de masa y las métricas de comparación (BOG, BOR,
temperaturas). No es un script ejecutable: lo importan los demás scripts de scripts/ con
`from herramientas import ...` (agregan scripts/ a sys.path).
Entradas: ninguna (solo argumentos de las funciones; propiedades del fluido vía CoolProp).
Salidas: no escribe archivos.
Cómo se corre: no se corre; se importa. Una simulación de 72 h con 41 nodos tarda ~10-24 s.
"""
import time

import numpy as np
from scipy.integrate import cumulative_trapezoid

from cryoevap.storage_tanks import Tank
from cryoevap.cryogens import Cryogen


def crear_tanque_horizontal(fluido, P, d_i, d_o, L, LF0,
                            U_L=0.026, U_V=0.026, T_air=298.15, eta_w=0.963):
    """Crea un tanque cilíndrico horizontal con tapas planas y su criógeno.

    El volumen se calcula desde d_i y L para que sea consistente con la geometría.
    fluido: nombre de CoolProp ("nitrogen", "CO2", "hydrogen", ...); P en Pa.
    """
    V = np.pi * d_i**2 / 4 * L
    tank = Tank(d_i, d_o, V,
                vapour_geometry="horizontal", liquid_geometry="horizontal",
                LF=LF0, L=L, head_type="flat")
    tank.set_HeatTransProps(U_L, U_V, T_air, Q_b_fixed=None, Q_roof=0, eta_w=eta_w)
    cryo = Cryogen(name=fluido)
    cryo.set_coolprops(P)
    tank.cryogen = cryo
    return tank


def crear_tanque_vertical(fluido, P, d_i, d_o, V, LF0,
                          U_L=0.026, U_V=0.026, T_air=298.15, eta_w=0.963,
                          Q_b_fixed=0):
    """Crea un tanque cilíndrico vertical (geometría original de CryoEvap) y su criógeno.

    Q_b_fixed: calor fijo al fondo [W]. Por defecto 0 (fondo sin calor, como el ejemplo del
    README de CryoEvap; es la línea base de tests/referencias.json). Con None el modelo calcula
    el fondo con U_L: Q_b = U_L·A_T·(T_aire − T_sat). Los barridos F3 usan None para que el vertical
    reciba el mismo calor por unidad de área mojada que el horizontal (en éste el fondo va en Q_L).
    """
    tank = Tank(d_i, d_o, V, LF=LF0)
    # Q_b_fixed=0 (por defecto): fondo sin calor extra, como el ejemplo del README de CryoEvap.
    # En el horizontal Q_b = 0 (tank.py, propiedad Q_b): no hay fondo plano, su calor ya entra por la pared mojada (Q_L).
    tank.set_HeatTransProps(U_L, U_V, T_air, Q_b_fixed=Q_b_fixed, Q_roof=0, eta_w=eta_w)
    tank.U_roof = 0
    cryo = Cryogen(name=fluido)
    cryo.set_coolprops(P)
    tank.cryogen = cryo
    return tank


def simular(tank, t_f, n_z, dt_guardado=60):
    """Fija la malla del vapor (n_z nodos), integra hasta t_f [s] y devuelve el tiempo de cálculo [s]."""
    tank.z_grid = np.linspace(0, 1, n_z)
    tank.time_interval = dt_guardado
    t0 = time.time()
    tank.evaporate(t_f)
    return time.time() - t0


def balance_masa(tank):
    """Desbalance de masa (líquido + vapor + BOG acumulado) en el tiempo [kg]
    y su valor final como % del BOG acumulado."""
    d = tank.data
    # rho_L es constante porque P es constante (isobárico); el vapor usa la densidad media.
    m_L = tank.cryogen.rho_L * d["V_L"]
    m_V = d["rho_V_avg"] * (tank.V - d["V_L"])
    m_out = cumulative_trapezoid(d["BOG"], d["Time"], initial=0)
    desbalance = (m_L + m_V + m_out) - (m_L[0] + m_V[0])
    return desbalance, abs(desbalance[-1]) / m_out[-1] * 100


def metricas(tank):
    """Indicadores para comparar casos (promedios sobre la segunda mitad de la simulación)."""
    d = tank.data
    mitad = len(d["Time"]) // 2   # se descarta el transitorio inicial
    m_L0 = tank.cryogen.rho_L * d["V_L"][0]
    BOG = np.mean(d["BOG"][mitad:])
    return {
        "BOG_g_h": BOG * 3.6e6,                          # caudal de BOG [g/h]
        "B_L_g_h": np.mean(d["B_L"][mitad:]) * 3.6e6,    # evaporación [g/h]
        "BOR_pct_dia": BOG * 86400 / m_L0 * 100,         # tasa de evaporación [%/día]
        "T_techo_K": tank.sol.y[-1, -1],                 # T del vapor en el techo (salida del BOG) [K]
        "Tv_avg_K": d["Tv_avg"][-1],                     # T media del vapor al final [K]
    }
