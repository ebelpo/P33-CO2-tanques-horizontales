"""
Tests de regresión (regla de oro del taller): los casos base deben reproducir
la línea base congelada en tests/referencias.json.

Si el archivo no existe, primero correr:  python tests/generar_referencias.py
"""
import json
from pathlib import Path

import pytest

from herramientas import metricas

RUTA = Path(__file__).resolve().parent / "referencias.json"
RTOL = 1e-6

if not RUTA.exists():
    pytest.skip("Falta tests/referencias.json: correr python tests/generar_referencias.py",
                allow_module_level=True)

REF = json.loads(RUTA.read_text(encoding="utf-8"))


@pytest.mark.parametrize("clave", ["BOG_g_h", "B_L_g_h", "T_techo_K", "Tv_avg_K"])
def test_regresion_horizontal(tanque_horizontal_n2, clave):
    """El caso horizontal con LN2 debe reproducir la línea base."""
    assert metricas(tanque_horizontal_n2)[clave] == pytest.approx(REF["horizontal_LN2"][clave], rel=RTOL)


@pytest.mark.parametrize("clave", ["BOG_g_h", "B_L_g_h", "T_techo_K", "Tv_avg_K"])
def test_regresion_vertical(tanque_vertical_n2, clave):
    """Con la geometría vertical (función nueva apagada) se reproduce el CryoEvap original."""
    assert metricas(tanque_vertical_n2)[clave] == pytest.approx(REF["vertical_LN2"][clave], rel=RTOL)
