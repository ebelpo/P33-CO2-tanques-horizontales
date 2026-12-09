"""Tests de geometría del tanque horizontal con tapas planas (no requieren simular)."""
import numpy as np
import pytest

from conftest import CASO_HORIZONTAL
from herramientas import crear_tanque_horizontal


@pytest.fixture
def tanque():
    return crear_tanque_horizontal(**CASO_HORIZONTAL)


def test_volumen_lleno(tanque):
    """Con el tanque lleno (h = d_i), el volumen del segmento circular debe ser V."""
    assert abs(tanque.calculate_z_height(tanque.d_i, tanque.V)) / tanque.V < 1e-12


def test_llenado_50_por_ciento(tanque):
    """Al 50 %, la altura es el radio y la interfase mide d_i x L."""
    R, L = tanque.d_i / 2, tanque.L
    assert tanque.z == pytest.approx(R, rel=1e-8)
    assert tanque.A_T == pytest.approx(tanque.d_i * L, rel=1e-8)


def test_volumen_monotono_en_altura(tanque):
    """V_L(h) debe crecer estrictamente con h entre 0 y d_i."""
    h = np.linspace(1e-4, tanque.d_i, 200)
    V_L = np.array([tanque.calculate_z_height(hi, 0.0) for hi in h])
    assert np.all(np.diff(V_L) > 0)


@pytest.mark.parametrize("h_frac", [0.1, 0.3, 0.5, 0.7, 0.9])
def test_areas_mojada_mas_seca_igual_total(tanque, h_frac):
    """Área de pared mojada + seca = área exterior total (cilindro + 2 tapas planas)."""
    tanque.z = h_frac * tanque.d_i
    R_o = tanque.d_o / 2
    A_total = np.pi * tanque.d_o * tanque.L + 2 * np.pi * R_o**2
    assert tanque.A_L + tanque.A_V == pytest.approx(A_total, rel=1e-12)


# ---------------------------------------------------------------------------
# Validación de V, L y LF en el constructor (F2b)
# ---------------------------------------------------------------------------
from cryoevap.storage_tanks import Tank  # noqa: E402

_D_I, _D_O, _L = CASO_HORIZONTAL["d_i"], CASO_HORIZONTAL["d_o"], CASO_HORIZONTAL["L"]
_V_FLAT = np.pi * _D_I**2 * _L / 4
_V_HEMI = _V_FLAT + np.pi * _D_I**3 / 6


def _tank(V, head_type="flat", L=_L):
    return Tank(_D_I, _D_O, V, vapour_geometry="horizontal", liquid_geometry="horizontal",
                LF=0.5, L=L, head_type=head_type)


@pytest.mark.parametrize("head_type,V_ok", [("flat", _V_FLAT), ("hemispherical", _V_HEMI)])
def test_V_5_por_ciento_mayor_falla(head_type, V_ok):
    """V 5 % sobre el consistente supera con holgura la tolerancia 1e-3 -> ValueError."""
    with pytest.raises(ValueError, match="consistente"):
        _tank(1.05 * V_ok, head_type)


def test_hemispherical_con_V_consistente_construye():
    """V = cilindro + esfera (dos semiesferas) es aceptado."""
    tk = _tank(_V_HEMI, "hemispherical")
    assert tk.V == pytest.approx(_V_HEMI, rel=1e-12)


def test_V_con_flat_y_V_hemisferico_falla():
    """El V de tapas semiesféricas es inconsistente con head_type='flat'."""
    with pytest.raises(ValueError, match="consistente"):
        _tank(_V_HEMI, "flat")


def test_V_dentro_de_tolerancia_construye():
    """Error relativo 5e-4 < RTOL_VOLUMEN = 1e-3 (V redondeado a 3 cifras): sin error."""
    _tank((1 + 5e-4) * _V_FLAT)


@pytest.mark.parametrize("L", [None, 0, -0.6, float("nan"), float("inf")])
def test_L_invalido_en_horizontal_falla(L):
    with pytest.raises(ValueError, match=r"L debe ser"):
        _tank(_V_FLAT, L=L)


@pytest.mark.parametrize("signo,tol_ok", [(+1, False), (-1, False)])
def test_V_frontera_de_tolerancia_falla(signo, tol_ok):
    """Error relativo 2e-3 (el doble de RTOL_VOLUMEN = 1e-3) en ambos sentidos -> ValueError."""
    with pytest.raises(ValueError, match="consistente"):
        _tank((1 + signo * 2e-3) * _V_FLAT)


def test_V_95_por_ciento_falla():
    with pytest.raises(ValueError, match="consistente"):
        _tank(0.95 * _V_FLAT)


@pytest.mark.parametrize("V", [float("nan"), float("inf"), 0.0, -1e-3])
def test_V_no_finito_o_no_positivo_falla(V):
    with pytest.raises(ValueError, match="V debe ser"):
        _tank(V)


def test_volumen_lleno_hemisferico():
    """Con tapas semiesféricas y h = d_i, calculate_z_height(d_i, V_hemi) = 0 (como test_volumen_lleno)."""
    tk = _tank(_V_HEMI, "hemispherical")
    assert abs(tk.calculate_z_height(tk.d_i, tk.V)) / tk.V < 1e-12


@pytest.mark.parametrize("d_i", [0.0, -0.201])
def test_d_i_no_positivo_falla(d_i):
    with pytest.raises(ValueError, match="d_i"):
        Tank(d_i, _D_O, _V_FLAT, vapour_geometry="horizontal", liquid_geometry="horizontal",
             LF=0.5, L=_L, head_type="flat")


def test_d_o_menor_que_d_i_falla():
    with pytest.raises(ValueError, match="d_o"):
        Tank(_D_I, 0.9 * _D_I, _V_FLAT, vapour_geometry="horizontal", liquid_geometry="horizontal",
             LF=0.5, L=_L, head_type="flat")


def test_LF_posicional_falla():
    """Tank(d_i, d_o, V, 0.5) asigna 0.5 a vapour_geometry: debe fallar claramente."""
    with pytest.raises(ValueError, match="LF"):
        Tank(_D_I, _D_O, _V_FLAT, 0.5)
