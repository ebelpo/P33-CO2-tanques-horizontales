"""Tests de conservación y coherencia física (tanque horizontal, LN2)."""
import numpy as np

from herramientas import balance_masa


def test_balance_de_masa(tanque_horizontal_n2):
    """Líquido + vapor + BOG acumulado debe conservarse: error < 1 % del BOG acumulado."""
    _, err = balance_masa(tanque_horizontal_n2)
    assert err < 1.0, f"Error de masa {err:.3f} % (criterio < 1 %)"


def test_evaporacion_integrador_vs_reconstruccion(tanque_horizontal_n2):
    """La evaporación del integrador (-rho_L dV_L/dt) debe coincidir con B_L reconstruida (< 0,5 %)."""
    tk = tanque_horizontal_n2
    d = tk.data
    evap_ode = -tk.cryogen.rho_L * np.gradient(d["V_L"], d["Time"])
    rel = np.abs(evap_ode[2:-2] - d["B_L"][2:-2]) / d["B_L"][2:-2]
    assert rel.max() < 5e-3, f"Diferencia máxima {rel.max()*100:.3f} %"


def test_vapor_no_mas_frio_que_saturacion(tanque_horizontal_n2):
    """Con entrada de calor desde el ambiente, el vapor nunca está bajo T_sat."""
    tk = tanque_horizontal_n2
    assert tk.sol.y[1:].min() >= tk.cryogen.T_sat - 1e-6


def test_estratificacion_estable(tanque_horizontal_n2):
    """Al final, la temperatura del vapor no disminuye con la altura (gas caliente arriba)."""
    T_final = tanque_horizontal_n2.sol.y[1:, -1]
    assert np.all(np.diff(T_final) >= -1e-6)


def test_bog_positivo(tanque_horizontal_n2):
    """A presión constante y con entrada de calor, el BOG es positivo."""
    assert np.all(tanque_horizontal_n2.data["BOG"][1:] > 0)
