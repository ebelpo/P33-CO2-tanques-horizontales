"""Tests de tendencias con el coeficiente global U (tanque horizontal, LN2, 2 h, 21 nodos)."""
import numpy as np
import pytest

from conftest import CASO_HORIZONTAL, N_Z, T_F
from herramientas import crear_tanque_horizontal, metricas, simular

U_BASE = 0.026  # W m^-2 K^-1, valor por defecto de crear_tanque_horizontal


def _promedio_segunda_hora(tank, clave):
    """Promedio temporal de data[clave] [kg/s] en t >= 1 h, convertido a g/h."""
    d = tank.data
    mask = d["Time"] >= T_F / 2
    return np.mean(d[clave][mask]) * 3.6e6  # kg/s -> g/h (1 kg/s = 1e3 g * 3600 s/h)


@pytest.fixture(scope="module")
def tanque_2U():
    """Mismo caso horizontal de LN2 con U_L = U_V duplicados."""
    tank = crear_tanque_horizontal(**CASO_HORIZONTAL, U_L=2 * U_BASE, U_V=2 * U_BASE)
    simular(tank, T_F, N_Z)
    return tank


@pytest.fixture(scope="module")
def tanque_U0():
    """Mismo caso con aislación perfecta (U_L = U_V = 0)."""
    tank = crear_tanque_horizontal(**CASO_HORIZONTAL, U_L=0.0, U_V=0.0)
    simular(tank, T_F, N_Z)
    return tank


@pytest.mark.parametrize("clave", ["B_L", "BOG"])
def test_razon_al_duplicar_U(tanque_horizontal_n2, tanque_2U, clave):
    """Al duplicar U_L = U_V, B_L y BOG (promedio de la 2a hora) casi se duplican.

    Justificación: el calor que entra es U*A*(T_aire - T) y T_aire - T_sat ~ 221 K es
    mucho mayor que el sobrecalentamiento del vapor (6-11 K), así que el calor es casi
    lineal en U. Calibración 20-11-2026: razón = 1,985. Tolerancia [1,95; 2,05]: +-2,5 %
    en torno a 2, que cubre la corrección por sobrecalentamiento y no admite un
    escalamiento distinto de lineal (p. ej. sqrt(2) = 1,41 o 4).
    """
    razon = _promedio_segunda_hora(tanque_2U, clave) / _promedio_segunda_hora(tanque_horizontal_n2, clave)
    print(f"razon {clave}(2U)/{clave}(U) = {razon:.4f}")
    assert 1.95 <= razon <= 2.05, f"Razón {clave} = {razon:.4f} fuera de [1,95; 2,05]"


def test_aislacion_perfecta_sin_bog(tanque_U0):
    """Con U_L = U_V = 0 no entra calor: |BOG| < 1e-6 g/h en todo instante.

    Calibración: 2e-13 g/h (ruido numérico). La cota 1e-6 g/h deja 7 órdenes de
    margen, pero un BOG real la violaría de lejos.
    """
    bog_g_h = np.abs(tanque_U0.data["BOG"]) * 3.6e6  # kg/s -> g/h
    print(f"max|BOG| con U=0: {bog_g_h.max():.3e} g/h")
    assert bog_g_h.max() < 1e-6, f"max|BOG| = {bog_g_h.max():.3e} g/h"


def test_bor_co2_orden_de_magnitud():
    """El BOR de un tanque de barco de CO2 cae en el orden de magnitud publicado.

    Supuestos fijados por Emilio: V = 3750 m3, L/D = 3, tapas planas, d_o = d_i + 0,1 m
    con d_i = (4V/(3 pi))^(1/3) = 11,67 m (V = pi d_i^2 L/4, L = 3 d_i); CO2 a
    P = 16,01 bar(a), llenado 95 %, U_L = U_V = 0,13 W/m2/K, T_aire = 293,15 K (argumento
    T_air de crear_tanque_horizontal); 24 h simuladas, 21 nodos. BOR = metricas(tank)["BOR_pct_dia"]
    (promedio de la segunda mitad de la simulación, sobre la masa inicial de líquido).

    Cota [0,02; 0,30] %/día. Justificación: rango publicado de diseño 0,10-0,15 %/día
    (notas/rango_BOR_CO2.md; son supuestos de diseño, no mediciones) y estimación por
    conducción 0,07-0,29 %/día (nota corregida: A/V = 4,67/D). Para este mismo caso, la
    estimación 1D a mano (CoolProp, notas/calc_BOR_seccion32.py) da 0,0699 %/día; el modelo
    (0,0677) difiere 3 % de ella. La cota admite un factor ~2 sobre el rango de diseño y
    rechaza errores de orden de magnitud (p. ej. 1 %/día de un tanque de laboratorio,
    o 10x por unidades).

    Calibración 04-12-2026: BOR = 0,0677 %/día, tiempo de ejecución 9,8 s (sin marcador slow).
    """
    V = 3750.0
    d_i = (4 * V / (3 * np.pi)) ** (1 / 3)
    tank = crear_tanque_horizontal("CO2", 16.01e5, d_i, d_i + 0.1, 3 * d_i, 0.95,
                                   U_L=0.13, U_V=0.13, T_air=293.15)
    simular(tank, 24 * 3600, 21)
    bor = metricas(tank)["BOR_pct_dia"]
    print(f"BOR CO2 = {bor:.4f} %/dia")
    assert 0.02 <= bor <= 0.30, f"BOR = {bor:.4f} %/día fuera de [0,02; 0,30]"
