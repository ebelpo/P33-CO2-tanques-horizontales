"""
Tabla 1 de resultados.md: comparación cuantitativa del caso base y el caso nuevo.

Caso base : tanque cilíndrico VERTICAL (geometría original de CryoEvap), CO2, V = 3750 m3, H/D = 3.
Caso nuevo: el mismo cilindro en posición HORIZONTAL (L/D = 3), con las mismas condiciones.
Ambos: 16 bar(a), U_L = U_V = 0,13 W/m2/K en todas las superficies, T_aire = 293,15 K, viaje de 72 h, 41 nodos.

Entrada (la genera scripts/barrido_F3.py; no se simula nada aquí):
    resultados/F3_horiz_vert.csv        barrido c: horizontal y vertical, llenado 20-95 %
Salidas:
    resultados/tabla_base_vs_nuevo.csv  y la tabla en Markdown impresa en pantalla.

Cómo se corre (desde la raíz del repositorio):
    python scripts/barrido_F3.py --barrido c       # solo si falta el CSV
    python scripts/tabla_base_vs_nuevo.py
Tiempo: segundos (solo lee CSV).
"""
import os

import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTADOS = os.path.join(RAIZ, "resultados")


def a_markdown(tabla, decimales):
    """Tabla de pandas como tabla Markdown (sin depender del paquete tabulate)."""
    tabla = tabla.round(decimales)
    lineas = ["| " + " | ".join(map(str, tabla.columns)) + " |",
              "|" + "---|" * len(tabla.columns)]
    for _, fila in tabla.iterrows():
        lineas.append("| " + " | ".join(f"{v:g}" if isinstance(v, float) else str(v) for v in fila) + " |")
    return "\n".join(lineas)


def leer_csv(nombre):
    return pd.read_csv(os.path.join(RESULTADOS, nombre))


def diferencia_relativa_pct(nuevo, base):
    """Diferencia relativa (nuevo - base)/base en %."""
    return 100.0 * (nuevo - base) / base


def tabla_base_vs_nuevo():
    """Una fila por llenado: caso base (vertical), caso nuevo (horizontal) y su diferencia relativa."""
    datos = leer_csv("F3_horiz_vert.csv")
    base = datos[datos.geometria == "vertical"].set_index("llenado")
    nuevo = datos[datos.geometria == "horizontal"].set_index("llenado")
    tabla = pd.DataFrame({
        "llenado_pct": 100 * base.index,
        "BOR_base_pct_dia": base.BOR_viaje_pct_dia,
        "BOR_nuevo_pct_dia": nuevo.BOR_viaje_pct_dia,
        "dif_BOR_pct": diferencia_relativa_pct(nuevo.BOR_viaje_pct_dia, base.BOR_viaje_pct_dia),
        "BOG_base_kg_h": base.BOG_kg_h,
        "BOG_nuevo_kg_h": nuevo.BOG_kg_h,
        "sobrecal_media_base_K": base.Tv_media_K - base.T_sat_K,
        "sobrecal_media_nuevo_K": nuevo.Tv_media_K - nuevo.T_sat_K,
        "sobrecal_techo_base_K": base.T_techo_K - base.T_sat_K,
        "sobrecal_techo_nuevo_K": nuevo.T_techo_K - nuevo.T_sat_K,
        "Q_reliq_base_kW": base.Q_reliq_kW,
        "Q_reliq_nuevo_kW": nuevo.Q_reliq_kW,
        "dif_Q_reliq_pct": diferencia_relativa_pct(nuevo.Q_reliq_kW, base.Q_reliq_kW),
        "err_masa_max_pct": pd.concat([base.err_masa_pct, nuevo.err_masa_pct], axis=1).max(axis=1),
    })
    return tabla.reset_index(drop=True)


if __name__ == "__main__":
    comparacion = tabla_base_vs_nuevo()
    comparacion.to_csv(os.path.join(RESULTADOS, "tabla_base_vs_nuevo.csv"), index=False)
    print("== Caso base (vertical) vs. caso nuevo (horizontal), 16 bar(a)\n")
    print(a_markdown(comparacion, 4))
    print("\nGuardada resultados/tabla_base_vs_nuevo.csv")
