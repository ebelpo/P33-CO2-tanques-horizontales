"""Tests de CO2: control de rango de presión (F1) y coherencia de la simulación a 8 bar(a)."""
import CoolProp.CoolProp as CP
import numpy as np
import pytest

from cryoevap.cryogens import Cryogen
from herramientas import balance_masa

P_TRIPLE = CP.PropsSI("ptriple", "CO2")
P_CRIT = CP.PropsSI("pcrit", "CO2")
T_TRIPLE = CP.PropsSI("Ttriple", "CO2")
P_MIN = P_TRIPLE + 0.5e5


def test_ancla_punto_triple_literal():
    """Ancla independiente de CoolProp: p_triple ~ 5,18 bar(a) (Span y Wagner, 1996).
    rel=1e-2 (0,05 bar) cubre el redondeo a 3 cifras del valor citado."""
    assert P_TRIPLE == pytest.approx(5.18e5, rel=1e-2)


def _set(nombre, p):
    c = Cryogen(name=nombre)
    c.set_coolprops(p)
    return c


@pytest.mark.parametrize("nombre", ["CO2", "CarbonDioxide"])
@pytest.mark.parametrize("p", [5.0e5, P_TRIPLE + 0.4e5])
def test_presion_bajo_minimo_falla(nombre, p):
    """P < p_triple + 0,5 bar (5,18 + 0,5 = 5,68 bar(a)) debe lanzar ValueError explícito."""
    with pytest.raises(ValueError, match="triple"):
        _set(nombre, p)


def test_frontera_exacta_punto_triple():
    """P_MIN = p_triple + 0,5e5 exacto pasa; un pascal menos falla (frontera inclusiva)."""
    _set("CO2", P_MIN)
    with pytest.raises(ValueError, match="triple"):
        _set("CO2", P_MIN - 1)


def test_prefijo_backend_HEOS_se_reconoce_como_CO2():
    """"HEOS::CO2" a 5 bar(a) debe fallar igual que "CO2" (no eludir el control con el prefijo)."""
    with pytest.raises(ValueError, match="triple"):
        _set("HEOS::CO2", 5e5)


def test_mezcla_con_CO2_falla():
    """El control solo existe para CO2 puro: una mezcla con CO2 se rechaza explícitamente."""
    with pytest.raises(ValueError):
        _set("CO2&Nitrogen", 8e5)


def test_presion_en_el_minimo_ok():
    """Un pascal sobre el mínimo: sin error."""
    _set("CO2", P_MIN + 1)


def test_8_bar_ok_y_Tsat_sobre_triple():
    c = _set("CO2", 8e5)
    assert c.T_sat > T_TRIPLE


def test_Tsat_sobre_triple_en_el_minimo():
    assert _set("CO2", P_MIN + 1).T_sat > T_TRIPLE


@pytest.mark.parametrize("p", [P_CRIT, P_CRIT + 1e5])
def test_presion_critica_o_mayor_falla(p):
    with pytest.raises(ValueError, match="crítica"):
        _set("CO2", p)


@pytest.mark.parametrize("p", [20e5, P_CRIT - 1e5])
def test_presion_alta_valida_ok(p):
    _set("CO2", p)


def test_nitrogeno_a_1_bar_sin_error():
    """El control es solo para CO2: N2 a 1 bar sigue funcionando."""
    _set("nitrogen", 1e5)


def test_balance_de_masa_co2(tanque_horizontal_co2):
    """Líquido + vapor + BOG acumulado conservado: error < 1 % del BOG acumulado (criterio del proyecto, metodos.md).

    Nota: el error observado (~0,077 % a 2 h y 21 nodos) proviene del posprocesado con trapecios
    de un BOG muestreado cada 60 s durante el transitorio inicial (con 15 s baja a ~0,014 %),
    no de una no conservación del modelo. El criterio del test es el 1 % usado en todo el proyecto (metodos.md).
    """
    _, err = balance_masa(tanque_horizontal_co2)
    assert err < 1.0, f"Error de masa {err:.3f} % (criterio < 1 %)"


def test_bog_positivo_co2(tanque_horizontal_co2):
    assert np.all(tanque_horizontal_co2.data["BOG"][1:] > 0)


def test_vapor_no_mas_frio_que_saturacion_co2(tanque_horizontal_co2):
    tk = tanque_horizontal_co2
    assert tk.sol.y[1:].min() >= tk.cryogen.T_sat - 1e-6


def test_evaporacion_integrador_vs_reconstruccion_co2(tanque_horizontal_co2):
    """-rho_L dV_L/dt vs. B_L reconstruida: < 0,5 % (mismo criterio que LN2)."""
    tk = tanque_horizontal_co2
    d = tk.data
    evap_ode = -tk.cryogen.rho_L * np.gradient(d["V_L"], d["Time"])
    rel = np.abs(evap_ode[2:-2] - d["B_L"][2:-2]) / d["B_L"][2:-2]
    assert rel.max() < 5e-3, f"Diferencia máxima {rel.max()*100:.3f} %"
