"""
P33 - F2(c): convergencia de malla en el techo por extrapolacion de Richardson / GCI.

Uso (desde la raiz del repositorio):
    python scripts/richardson_techo.py --caso LN2 --nodos 21 41        # corre y guarda
    python scripts/richardson_techo.py --caso CO2 --nodos 21 41 81
    python scripts/richardson_techo.py --caso LN2 --nodos 21 --forzar  # recalcula
    python scripts/richardson_techo.py --analizar                      # Richardson + GCI

Entradas: ninguna para correr; --analizar lee resultados/richardson_<caso>_n<nz>.json.
Salidas: resultados/richardson_<caso>_n<nz>.json (caché: si existe, no se recalcula; --forzar lo ignora) y,
con --analizar, resultados/richardson_techo.csv (+ tabla en pantalla).
Tiempo por malla: LN2 21 nodos ~17 s, 41 nodos ~1,7 min, 81 nodos ~8,5 min;
CO2 < 20 s por malla; --analizar desde caché: segundos.
No modifica el modelo: usa crear_tanque_horizontal, simular y metricas de herramientas.py.

Casos:
  LN2: caso de verificacion_malla.py (nitrogen, 1 bar, d_i = 0,201, d_o = 0,204, L = 0,60,
       llenado 50 %, 4 h).
  CO2: caso de la prueba 9 de tests/test_tendencias.py (V = 3750 m3, L = 3 d_i, d_o = d_i + 0,1,
       16,01 bar(a), llenado 95 %, U_L = U_V = 0,13 W/m2/K, T_aire = 293,15 K, 24 h).

Supuestos del analisis:
  - Mallas uniformes con 20, 40 y 80 intervalos (n_z = 21, 41, 81): razon de refinamiento r = 2.
  - Se usan tres mallas consecutivas; e32 = f(41) - f(21), e21 = f(81) - f(41), R = e21/e32.
  - 0 < R < 1: convergencia monotona; p = ln(e32/e21)/ln 2 (orden observado),
    f_ext = f(81) + e21/(2^p - 1), GCI_fino = 1,25*|e21/f(81)|/(2^p - 1).
  - R < 0: oscilatoria; R >= 1: divergente (o R = 0 / indefinida). No se extrapola.
  - Las variables del vapor en el techo son sensibles a la singularidad de v_z(z) en el techo,
    por lo que el orden observado puede no ser el teorico; los resultados son diagnosticos.
  - El GCI relativo de T_techo y del sobrecalentamiento tiene el mismo valor absoluto (K);
    el relativo se calcula sobre el sobrecalentamiento (T - T_sat), no sobre T en K, que da
    cifras enganosamente pequenas.

Referencias del metodo: Roache, P. J. (1998), Verification and Validation in Computational
Science and Engineering, Hermosa; Celik, I. B. et al. (2008), "Procedure for estimation and
reporting of uncertainty due to discretization in CFD applications", ASME J. Fluids Eng.
130(7): 078001.
"""
import argparse
import csv
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from herramientas import crear_tanque_horizontal, simular, balance_masa, metricas  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR_RES = os.path.join(RAIZ, "resultados")
CASOS = ("LN2", "CO2")
MALLAS = (21, 41, 81)
VARIABLES = (  # (clave, etiqueta, unidad)
    ("T_techo_K", "T_techo", "K"),
    ("sobrecalentamiento_K", "sobrecalentamiento", "K"),
    ("BOG_g_h", "BOG", "g/h"),
)


def ruta_json(caso, nz):
    return os.path.join(DIR_RES, f"richardson_{caso}_n{nz}.json")


def crear_caso(caso):
    """Devuelve (tanque, t_f [s]) con los parametros exactos del caso."""
    if caso == "LN2":
        tank = crear_tanque_horizontal("nitrogen", 1e5, 0.201, 0.204, 0.60, 0.50)
        return tank, 4 * 3600
    V = 3750.0
    d_i = (4 * V / (3 * np.pi)) ** (1 / 3)
    tank = crear_tanque_horizontal("CO2", 16.01e5, d_i, d_i + 0.1, 3 * d_i, 0.95,
                                   U_L=0.13, U_V=0.13, T_air=293.15)
    return tank, 24 * 3600


def correr(caso, nz, forzar=False):
    ruta = ruta_json(caso, nz)
    if os.path.exists(ruta) and not forzar:
        print(f"[{caso} n={nz}] ya existe {os.path.relpath(ruta, RAIZ)}; no se recalcula")
        return
    tank, t_f = crear_caso(caso)
    t_calc = simular(tank, t_f, nz)
    m = metricas(tank)
    _, err_masa = balance_masa(tank)
    T_sat = float(tank.cryogen.T_sat)
    res = {
        "caso": caso, "n_z": nz, "t_final_h": t_f / 3600,
        "T_techo_K": float(m["T_techo_K"]), "T_sat": T_sat,
        "sobrecalentamiento_K": float(m["T_techo_K"]) - T_sat,
        "BOG_g_h": float(m["BOG_g_h"]), "BOR_pct_dia": float(m["BOR_pct_dia"]),
        "error_balance_masa_pct": float(err_masa), "t_calculo_s": float(t_calc),
    }
    os.makedirs(DIR_RES, exist_ok=True)
    with open(ruta, "w") as f:
        json.dump(res, f, indent=2)
    print(f"[{caso} n={nz}] T_techo = {res['T_techo_K']:.3f} K | sobrecal. = "
          f"{res['sobrecalentamiento_K']:.3f} K | BOG = {res['BOG_g_h']:.4f} g/h | "
          f"err masa = {err_masa:.4f} % | {t_calc:.1f} s")


def richardson(f21, f41, f81):
    """Devuelve dict con e32, e21, R, tipo, p, f_ext, GCI_abs, GCI_pct (r = 2)."""
    e32, e21 = f41 - f21, f81 - f41
    out = {"e32": e32, "e21": e21, "R": None, "tipo": "", "p": None,
           "f_ext": None, "GCI_abs": None, "GCI_pct": None}
    if e32 == 0 or e21 == 0:
        out["tipo"] = "indefinida (error nulo)"
        return out
    R = e21 / e32
    out["R"] = R
    if R < 0:
        out["tipo"] = "oscilatoria (sin extrapolar)"
    elif R >= 1:
        out["tipo"] = "divergente (sin extrapolar)"
    else:
        p = math.log(e32 / e21) / math.log(2)
        fac = 2 ** p - 1
        out.update(tipo="monotona", p=p, f_ext=f81 + e21 / fac,
                   GCI_abs=1.25 * abs(e21) / fac,
                   GCI_pct=1.25 * abs(e21 / f81) / fac * 100)
    return out


def analizar():
    filas = []
    for caso in CASOS:
        datos = {}
        for nz in MALLAS:
            if os.path.exists(ruta_json(caso, nz)):
                with open(ruta_json(caso, nz)) as f:
                    datos[nz] = json.load(f)
        faltan = [nz for nz in MALLAS if nz not in datos]
        if faltan:
            print(f"[{caso}] faltan mallas {faltan}: no se puede aplicar Richardson")
            continue
        for clave, etiqueta, unidad in VARIABLES:
            f = [datos[nz][clave] for nz in MALLAS]
            r = richardson(*f)
            if clave == "T_techo_K":
                # GCI relativo sobre el sobrecalentamiento, no sobre T absoluta (ver docstring)
                sob81 = datos[81]["sobrecalentamiento_K"]
                if r["GCI_abs"] is not None:
                    r["GCI_pct"] = r["GCI_abs"] / abs(sob81) * 100
            fila = {"caso": caso, "variable": etiqueta, "unidad": unidad,
                    "f21": f[0], "f41": f[1], "f81": f[2], "e32": r["e32"], "e21": r["e21"],
                    "R": r["R"], "convergencia": r["tipo"], "p": r["p"], "f_ext": r["f_ext"],
                    "GCI_fino_abs": r["GCI_abs"], "GCI_fino_pct": r["GCI_pct"]}
            filas.append(fila)
            fm = lambda v, fmt: "" if v is None else format(v, fmt)
            gci = "" if r["GCI_abs"] is None else f"{r['GCI_abs']:.3g} {unidad} ({r['GCI_pct']:.2f} %)"
            print(f"{caso:4s} {etiqueta:19s} [{unidad}] f21={f[0]:.4g} f41={f[1]:.4g} f81={f[2]:.4g} | "
                  f"R={fm(r['R'], '.3f')} | {r['tipo']} | p={fm(r['p'], '.2f')} | "
                  f"f_ext={fm(r['f_ext'], '.4g')} | GCI={gci}")
    if not filas:
        print("No hay casos con las 3 mallas (21, 41, 81): nada que analizar.")
        return
    ruta = os.path.join(DIR_RES, "richardson_techo.csv")
    with open(ruta, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
        w.writeheader()
        for fila in filas:
            w.writerow({k: ("" if v is None else v) for k, v in fila.items()})
    print(f"\nTabla guardada en {os.path.relpath(ruta, RAIZ)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--caso", choices=CASOS)
    ap.add_argument("--nodos", type=int, nargs="+")
    ap.add_argument("--forzar", action="store_true", help="recalcula aunque exista el json")
    ap.add_argument("--analizar", action="store_true", help="Richardson/GCI con los json disponibles")
    a = ap.parse_args()
    if a.analizar:
        analizar()
    elif a.caso and a.nodos:
        for nz in a.nodos:
            correr(a.caso, nz, a.forzar)
    else:
        ap.error("indica --analizar, o --caso y --nodos")
