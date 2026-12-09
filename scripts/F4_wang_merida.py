"""F4: comparación entre modelos con Wang y Mérida (2024), Fig. 12 (LH2, 4,89 m3, vertical vs. horizontal).

No es una validación experimental: los puntos de W&M son curvas digitalizadas de OTRO modelo.

Fuente de las entradas: notebook Wang_Merida.ipynb del repositorio CryoEvap-HT (fuera de este repo; hidrógeno, P = 101 300 Pa,
T_aire = 293,15 K, V = 4,89 m3, d_i = d_o = 1,676 m, L = 2,217 m, llenado 30 %, q = 0,5 W/m2,
U = q/(T_aire - T_sat), eta_w = 0,97, vertical con Q_b_fixed=None, horizontal con Q_b_fixed=0, Q_roof=0).
Datos: datos/Data_wang_merida.xlsx (ver datos/README.md).

Diferencias con el notebook (declaradas):
 * Malla: 41 nodos (el notebook usa dz ~ 1 cm); el BOG converge con la malla, la T del techo no (metodos.md, sección 4).
 * Se construye Tank directamente con V = 4,89 m3 (como el notebook) y no con herramientas.crear_tanque_*,
   porque crear_tanque_horizontal calcula V = pi d_i^2 L/4 = 4,8911 m3 (0,02 % mayor). El constructor
   acepta 4,89 (tolerancia 1e-3 en V). Q_b_fixed=None en horizontal equivale a 0 (propiedad Q_b de tank.py);
   se usa 0 como el notebook. Se reutilizan simular() y balance_masa() de herramientas.py.

Variables guardadas por corrida (resultados/F4_<orientacion>.json), tiempo en h, masas en kg, tasas en kg/h:
 t_h, Tv_avg_K, LF_pct, mL_kg, dMLdt_kg_h, dMLdt_grad_kg_h, B_L_kg_h, BOG_kg_h, BOG_balance_kg_h, desbalance_kg.
 * dMLdt = -B_L (primaria): a presión constante rho_L es constante y el modelo integra
   dV_L/dt = -B_L/rho_L, así que dm_L/dt = -B_L exactamente, sin el error de diferencias finitas de
   np.gradient en los extremos (el notebook usa gradient). Se guarda también el gradient (dMLdt_grad) y la
   diferencia máxima se imprime. Signo negativo, como W&M.
 * BOG = tank.data["BOG"] (salida del modelo: B_L + rho_V dV_L/dt - (V-V_L) drho_V/dt); BOG_balance es
   -(dm_L/dt + dm_V/dt) por gradient, como el notebook (solo referencia).

Entradas: datos/Data_wang_merida.xlsx (puntos digitalizados de W&M) y la caché resultados/F4_<orientacion>.json
(si no existe o se usa --forzar, se simula; --metricas y --figura nunca simulan si la caché existe).
Salidas: resultados/F4_vertical.json y resultados/F4_horizontal.json (caché), resultados/F4_metricas.csv
(con --metricas; columnas tipo, variable, orientacion, t_h, cryoevap, wm, error_abs, error_rel_pct, nota)
y figs/F4_wang_merida.png/.pdf (con --figura).
Cómo se corre (desde la raíz del repositorio):
    python scripts/F4_wang_merida.py --orientacion vertical|horizontal|ambas [--forzar] [--metricas] [--figura]
    python scripts/F4_wang_merida.py --metricas --figura      # uso habitual, desde la caché
Tiempo: ~30 s sin caché (las dos orientaciones; medido el 08-12-2026); desde la caché, segundos.
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
from CoolProp.CoolProp import PropsSI
from matplotlib.lines import Line2D

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from herramientas import simular, balance_masa  # noqa: E402
from estilo_F3 import plt, COL_GEO, guardar  # noqa: E402
from cryoevap.storage_tanks import Tank  # noqa: E402
from cryoevap.cryogens import Cryogen  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados")
XLSX = os.path.join(RAIZ, "datos", "Data_wang_merida.xlsx")

# Entradas del notebook Wang_Merida.ipynb
P = 101_300.0
T_AIR = 293.15
V = 4.89
D_I = D_O = 1.676
L = 2.217
LF0 = 0.30
Q_OBJ = 0.5
ETA_W = 0.97
T_FIN_H = 160.0
N_Z = 41
DT_GUARDADO = 300


def hidrogeno():
    c = Cryogen(name="hydrogen")
    c.set_coolprops(P)
    return c


def u_equivalente():
    T_sat = hidrogeno().T_sat
    return Q_OBJ / (T_AIR - T_sat), T_sat


def construir(orientacion):
    U, _ = u_equivalente()
    if orientacion == "vertical":
        tank = Tank(d_i=D_I, d_o=D_O, V=V, vapour_geometry="cylindrical",
                    liquid_geometry="cylindrical", LF=LF0)
        Qb = None
    else:
        tank = Tank(d_i=D_I, d_o=D_O, V=V, vapour_geometry="horizontal",
                    liquid_geometry="horizontal", LF=LF0, L=L, head_type="flat")
        Qb = 0.0
    tank.cryogen = hidrogeno()
    tank.set_HeatTransProps(U_L=U, U_V=U, T_air=T_AIR, Q_b_fixed=Qb, Q_roof=0.0, eta_w=ETA_W)
    return tank


def ruta(o):
    return os.path.join(RES, f"F4_{o}.json")


def correr(orientacion, forzar=False):
    f = ruta(orientacion)
    if os.path.exists(f) and not forzar:
        print(f"[{orientacion}] cache: {f}")
        with open(f) as fh:
            return json.load(fh)
    tank = construir(orientacion)
    print(f"[{orientacion}] simulando {T_FIN_H:.0f} h, {N_Z} nodos, salida cada {DT_GUARDADO} s ...")
    t_calc = simular(tank, T_FIN_H * 3600, N_Z, dt_guardado=DT_GUARDADO)
    if not tank.sol.success:
        raise RuntimeError(f"fallo la integracion ({orientacion})")
    d = tank.data
    t_h = np.asarray(tank.sol.t) / 3600
    V_L = np.asarray(d["V_L"])
    m_L = tank.cryogen.rho_L * V_L
    m_V = np.asarray(d["rho_V_avg"]) * (tank.V - V_L)
    B_L = np.asarray(d["B_L"]) * 3600  # kg/s -> kg/h
    grad = np.gradient(m_L, t_h)
    bal_gr = -(grad + np.gradient(m_V, t_h))
    desb, desb_pct = balance_masa(tank)
    out = dict(
        meta=dict(orientacion=orientacion, t_calculo_s=t_calc, desbalance_final_pct=desb_pct,
                  n_z=N_Z, dt_guardado=DT_GUARDADO, V=tank.V, T_sat=tank.cryogen.T_sat,
                  U_equiv=u_equivalente()[0], max_dif_dMLdt_grad_vs_BL=float(np.max(np.abs(grad + B_L)))),
        t_h=t_h.tolist(), Tv_avg_K=np.asarray(d["Tv_avg"]).tolist(), LF_pct=(100 * np.asarray(d["LF"])).tolist(),
        mL_kg=m_L.tolist(), dMLdt_kg_h=(-B_L).tolist(), dMLdt_grad_kg_h=grad.tolist(),
        B_L_kg_h=B_L.tolist(), BOG_kg_h=(np.asarray(d["BOG"]) * 3600).tolist(),
        BOG_balance_kg_h=bal_gr.tolist(), desbalance_kg=np.asarray(desb).tolist())
    os.makedirs(RES, exist_ok=True)
    with open(f, "w") as fh:
        json.dump(out, fh)
    print(f"[{orientacion}] t_calculo = {t_calc:.1f} s; balance de masa = {desb_pct:.4f} %")
    return out


# ---------------------------------------------------------------- datos W&M
def _par(df, tc, vc):
    t = df[tc].to_numpy(float)
    y = df[vc].to_numpy(float)
    ok = np.isfinite(t) & np.isfinite(y)
    t, y = t[ok], y[ok]
    t = np.where(np.abs(t) < 1e-9, 0.0, t)  # la digitalización dejó tiempos ~ -7e-15 h: se fijan en 0
    i = np.argsort(t, kind="stable")
    return t[i], y[i]


def leer_wm():
    h = pd.read_excel(XLSX, sheet_name=None)
    wm = {}
    a, b, c, d, e = h["12a_T"], h["12b_LF"], h["12c_mL"], h["12d_dMLdt"], h["12e_BOG"]
    wm["Tv"] = {"vertical": _par(a, "t_Tv_vert_h", "Tv_vert_K"), "horizontal": _par(a, "t_Tv_horiz_h", "Tv_horiz_K")}
    wm["Tl"] = _par(a, "t_Tl_h", "Tl_K")
    wm["LF"] = {o: _par(b, "t_common_h", "LF_common_pct") for o in ("vertical", "horizontal")}
    wm["mL"] = {o: _par(c, "t_common_h", "mL_common_kg") for o in ("vertical", "horizontal")}
    wm["dMLdt"] = {"vertical": _par(d, "t_vert_h", "dMLdt_vert_kg_h"), "horizontal": _par(d, "t_horiz_h", "dMLdt_horiz_kg_h")}
    wm["BOG"] = {"vertical": _par(e, "t_vert_h", "BOG_vert_kg_h"), "horizontal": _par(e, "t_horiz_h", "BOG_horiz_kg_h")}
    return wm


VARS = [("Tv", "Tv_avg_K", "T media vapor [K]"), ("LF", "LF_pct", "llenado [%]"),
        ("mL", "mL_kg", "m_L [kg]"), ("dMLdt", "dMLdt_kg_h", "dm_L/dt [kg/h]"), ("BOG", "BOG_kg_h", "BOG [kg/h]")]


def metricas(res, wm):
    filas = []
    for v, clave, etiq in VARS:
        for o in ("vertical", "horizontal"):
            tw, yw = wm[v][o]
            t, y = np.array(res[o]["t_h"]), np.array(res[o][clave])
            for T in (5.0, 160.0):
                Te, nota = T, ""
                if T > tw[-1]:
                    Te, nota = tw[-1], f"{T:g} h fuera del rango W&M; ultimo punto en {tw[-1]:.2f} h"
                c, w = np.interp(Te, t, y), np.interp(Te, tw, yw)
                filas.append(dict(tipo="puntual", variable=etiq, orientacion=o, t_h=Te, cryoevap=c, wm=w,
                                  error_abs=c - w, error_rel_pct=100 * (c - w) / w, nota=nota))
            m = (tw >= t[0]) & (tw <= t[-1])
            dif = np.interp(tw[m], t, y) - yw[m]
            filas.append(dict(tipo="RMS", variable=etiq, orientacion=o, t_h=np.nan, cryoevap=np.nan, wm=np.nan,
                              error_abs=float(np.sqrt(np.mean(dif**2))),
                              error_rel_pct=float(100 * np.sqrt(np.mean((dif / yw[m])**2))),
                              nota=f"{m.sum()} puntos digitalizados con t en [{t[0]:.0f},{t[-1]:.0f}] h"))
            if v in ("BOG", "dMLdt"):
                m5 = (tw >= 5.0) & (tw <= 160.0)
                dif5 = np.interp(tw[m5], t, y) - yw[m5]
                filas.append(dict(tipo="RMS_t>=5h", variable=etiq, orientacion=o, t_h=np.nan, cryoevap=np.nan,
                                  wm=np.nan, error_abs=float(np.sqrt(np.mean(dif5**2))),
                                  error_rel_pct=float(100 * np.sqrt(np.mean((dif5 / yw[m5])**2))),
                                  nota=f"{m5.sum()} puntos digitalizados con 5 <= t <= 160 h"))
        for T in (5.0, 160.0):
            def val(modelo, o):
                if modelo == "cryo":
                    return np.interp(T, res[o]["t_h"], res[o][clave])
                tw, yw = wm[v][o]
                return np.interp(min(T, tw[-1]), tw, yw)
            dc = val("cryo", "horizontal") - val("cryo", "vertical")
            dw = val("wm", "horizontal") - val("wm", "vertical")
            nota = "W&M da una sola curva (comun): diferencia 0 por construccion" if v in ("LF", "mL") else ""
            filas.append(dict(tipo="horiz-vert", variable=etiq, orientacion="CryoEvap", t_h=T,
                              cryoevap=dc, wm=np.nan, error_abs=dc, error_rel_pct=np.nan, nota=nota))
            filas.append(dict(tipo="horiz-vert", variable=etiq, orientacion="W&M", t_h=T,
                              cryoevap=np.nan, wm=dw, error_abs=dw, error_rel_pct=np.nan, nota=nota))
    for o in ("vertical", "horizontal"):
        filas.append(dict(tipo="balance_masa", variable="desbalance final [% del BOG acumulado]", orientacion=o,
                          t_h=T_FIN_H, cryoevap=res[o]["meta"]["desbalance_final_pct"], wm=np.nan,
                          error_abs=np.nan, error_rel_pct=np.nan,
                          nota="OK (< 1 %)" if res[o]["meta"]["desbalance_final_pct"] < 1 else "FALLA (>= 1 %)"))
    # Chequeo energético: potencia de entrada q*A_total y BOG = Q/h_LV (normal-H2, CoolProp)
    A_tot = np.pi * D_I * L + 2 * np.pi * D_I**2 / 4
    Q_tot = Q_OBJ * A_tot
    h_LV = PropsSI("H", "P", P, "Q", 1, "hydrogen") - PropsSI("H", "P", P, "Q", 0, "hydrogen")
    bog_est = Q_tot / h_LV * 3600  # kg/h
    nota = f"A_total={A_tot:.4f} m2; Q_total={Q_tot:.4f} W; h_LV={h_LV/1e3:.3f} kJ/kg; BOG_est=Q/h_LV={bog_est:.5f} kg/h"
    filas.append(dict(tipo="energia", variable="BOG_estimado = q*A_total/h_LV [kg/h]", orientacion="ambas",
                      t_h=np.nan, cryoevap=bog_est, wm=np.nan, error_abs=np.nan, error_rel_pct=np.nan, nota=nota))
    for o in ("vertical", "horizontal"):
        bc = np.interp(160.0, res[o]["t_h"], res[o]["BOG_kg_h"])
        tw, yw = wm["BOG"][o]
        bw = np.interp(160.0, tw, yw)
        filas.append(dict(tipo="energia", variable="BOG(160 h)/BOG_estimado", orientacion=o, t_h=160.0,
                          cryoevap=bc / bog_est, wm=bw / bog_est, error_abs=np.nan, error_rel_pct=np.nan,
                          nota="cryoevap = BOG_CryoEvap/BOG_est; wm = BOG_W&M/BOG_est"))
    df = pd.DataFrame(filas)
    df.to_csv(os.path.join(RES, "F4_metricas.csv"), index=False, float_format="%.6g")
    print(df.to_string())
    return df


def figura(res, wm):
    fig, ax = plt.subplots(2, 3, figsize=(12, 7))
    ax = ax.ravel()
    for k, (v, clave, etiq) in enumerate(VARS):
        a = ax[k]
        for o in ("vertical", "horizontal"):
            a.plot(res[o]["t_h"], res[o][clave], color=COL_GEO[o], label=f"CryoEvap {o}")
            if v in ("LF", "mL"):
                continue
            tw, yw = wm[v][o]
            a.plot(tw, yw, "o", ms=4, mfc="none", color=COL_GEO[o], label=f"W&M {o}")
        if v in ("LF", "mL"):
            a.plot(*wm[v]["vertical"], "D", ms=4, mfc="none", color="0.45")
        if v == "Tv":
            a.plot(*wm["Tl"], "s", ms=4, mfc="none", color="#444444", label="W&M líquido")
        a.set_xlim(0, 160)
        a.set_xlabel("t [h]")
        a.set_ylabel(etiq)
        a.set_title(f"({'abcde'[k]})", loc="left")
        if v == "BOG":
            a.set_ylim(0, 0.2)
    h, l = ax[0].get_legend_handles_labels()
    h.append(Line2D([], [], marker="D", ls="", ms=4, mfc="none", color="0.45"))
    l.append("W&M (común)")
    ax[5].axis("off")
    ax[5].legend(h, l, loc="center", fontsize=9, title="Líneas: CryoEvap; puntos: Wang y Mérida (2024)")
    fig.tight_layout()
    guardar(fig, "F4_wang_merida")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--orientacion", choices=["vertical", "horizontal", "ambas"], default="ambas")
    ap.add_argument("--forzar", action="store_true")
    ap.add_argument("--metricas", action="store_true")
    ap.add_argument("--figura", action="store_true")
    a = ap.parse_args()
    U, T_sat = u_equivalente()
    print(f"T_sat = {T_sat:.6f} K; U equivalente = {U:.8f} W/(m2 K); V geom = {np.pi*D_I**2/4*L:.5f} m3 (dado {V})")
    ors = ["vertical", "horizontal"] if a.orientacion == "ambas" else [a.orientacion]
    res = {o: correr(o, a.forzar) for o in ors}
    for o in ors:
        m = res[o]["meta"]
        print(f"[{o}] max|gradient(mL) + B_L| = {m['max_dif_dMLdt_grad_vs_BL']:.3e} kg/h")
    if a.metricas or a.figura:
        res = {o: correr(o) for o in ("vertical", "horizontal")}
        wm = leer_wm()
        if a.metricas:
            metricas(res, wm)
        if a.figura:
            figura(res, wm)
