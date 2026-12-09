"""
Configuración común de pytest para el P33.
Simulaciones cortas (2 h, 21 nodos) para que la suite completa tarde menos de un minuto.
"""
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

from herramientas import crear_tanque_horizontal, crear_tanque_vertical, simular  # noqa: E402

# Casos de referencia: el horizontal es el de scripts/prueba1_horizontal_LN2.py; el vertical, el ejemplo original de CryoEvap
CASO_HORIZONTAL = dict(fluido="nitrogen", P=1e5, d_i=0.201, d_o=0.204, L=0.60, LF0=0.50)
CASO_VERTICAL = dict(fluido="nitrogen", P=1e5, d_i=0.201, d_o=0.204, V=6.75e-3, LF0=0.278)
CASO_HORIZONTAL_CO2 = dict(fluido="CO2", P=8e5, d_i=0.201, d_o=0.204, L=0.60, LF0=0.50)
T_F = 2 * 3600      # s
N_Z = 21            # nodos en el vapor


@pytest.fixture(scope="session")
def tanque_horizontal_n2():
    """Tanque horizontal con tapas planas, LN2 al 50 %, ya simulado."""
    tank = crear_tanque_horizontal(**CASO_HORIZONTAL)
    simular(tank, T_F, N_Z)
    return tank


@pytest.fixture(scope="session")
def tanque_vertical_n2():
    """Tanque vertical de laboratorio (ejemplo del README de CryoEvap), ya simulado."""
    tank = crear_tanque_vertical(**CASO_VERTICAL)
    simular(tank, T_F, N_Z)
    return tank


@pytest.fixture(scope="session")
def tanque_horizontal_co2():
    """Tanque horizontal con tapas planas, CO2 a 8 bar(a), al 50 %, ya simulado."""
    tank = crear_tanque_horizontal(**CASO_HORIZONTAL_CO2)
    simular(tank, T_F, N_Z)
    return tank
