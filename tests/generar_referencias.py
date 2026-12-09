"""
Congela la línea base para los tests de regresión (tests/referencias.json).

Correr UNA VEZ antes de modificar cryoevap/, desde la raíz del repositorio:
    python tests/generar_referencias.py
Volver a generarlas solo con aprobación de Emilio: si cambian, deben explicarse en el reporte.
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import CASO_HORIZONTAL, CASO_VERTICAL, T_F, N_Z  # noqa: E402
from herramientas import crear_tanque_horizontal, crear_tanque_vertical, simular, metricas  # noqa: E402


def a_float(m):
    return {k: float(v) for k, v in m.items()}


horizontal = crear_tanque_horizontal(**CASO_HORIZONTAL)
simular(horizontal, T_F, N_Z)
vertical = crear_tanque_vertical(**CASO_VERTICAL)
simular(vertical, T_F, N_Z)

ref = {
    "fecha": date.today().isoformat(),
    "nota": "Línea base antes de modificar cryoevap/. No regenerar sin aprobación.",
    "horizontal_LN2": a_float(metricas(horizontal)),
    "vertical_LN2": a_float(metricas(vertical)),
}
destino = Path(__file__).resolve().parent / "referencias.json"
destino.write_text(json.dumps(ref, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Referencias guardadas en {destino}")
print(json.dumps(ref, indent=2, ensure_ascii=False))
