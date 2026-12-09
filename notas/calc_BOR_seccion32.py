"""Recalculo de la seccion 3.2 de notas/rango_BOR_CO2.md con CoolProp.
Uso (desde la raiz, entorno cryoevap):  python notas/calc_BOR_seccion32.py
BOR = U*A*(T_aire - T_sat)/(h_LV*rho_L*V_L)*86400*100  [%/dia]
Cilindro tapas planas, L = 3 D: A = 3,5*pi*D^2, V = 0,75*pi*D^3, A/V = 4,667/D.
"""
import math
from CoolProp.CoolProp import PropsSI

BAR = 1e5
T_AIRE = 293.15


def sat(p):
    t = PropsSI('T', 'P', p, 'Q', 0, 'CO2')
    rho = PropsSI('D', 'P', p, 'Q', 0, 'CO2')
    hlv = PropsSI('H', 'P', p, 'Q', 1, 'CO2') - PropsSI('H', 'P', p, 'Q', 0, 'CO2')
    return t, rho, hlv


def bor(D, p, U, fill, ld=3.0):
    t, rho, hlv = sat(p)
    L = ld * D
    A = math.pi * D * L + 2 * math.pi * D**2 / 4
    V = math.pi * D**2 * L / 4
    VL = fill * V
    Q = U * A * (T_AIRE - t)
    return dict(D=D, A=A, V=V, AV=A / V, dT=T_AIRE - t, Q_kW=Q / 1e3,
                BOR=Q / (hlv * rho * VL) * 86400 * 100)


print('--- Propiedades saturadas CO2 (CoolProp) ---')
for nombre, p in [('15 bar(g) = 16,013 bar(a)', 15 * BAR + 101325),
                  ('16,01 bar(a) (test 9)', 16.01 * BAR),
                  ('6 bar(a) (Nam 2024)', 6 * BAR)]:
    t, rho, hlv = sat(p)
    print(f'{nombre}: T_sat={t:.2f} K ({t-273.15:.2f} C), rho_L={rho:.1f} kg/m3, '
          f'h_LV={hlv:.1f} J/kg, rho_L*h_LV={rho*hlv:.3e} J/m3')

print('\n--- Casos de la seccion (llenado 100 %, L/D=3, tapas planas) ---')
for p in (15 * BAR + 101325, 16.01 * BAR):
    for U in (0.13, 0.173):
        for D in (10.0, 3.5):
            r = bor(D, p, U, 1.0)
            print(f'P={p/BAR:.3f} bar(a) U={U} D={D}: ' +
                  ', '.join(f'{k}={v:.4g}' for k, v in r.items()))

print('\n--- Test 9: V=3750 m3, L/D=3, llenado 95 %, U=0,13, P=16,01 bar(a) ---')
V = 3750.0
D = (4 * V / (3 * math.pi))**(1 / 3)
print(f'D = {D:.3f} m, L = {3*D:.3f} m')
r = bor(D, 16.01 * BAR, 0.13, 0.95)
print(', '.join(f'{k}={v:.5g}' for k, v in r.items()))
