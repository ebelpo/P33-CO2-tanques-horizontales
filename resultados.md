Resultados y conclusiones

1. Casos estudiados

El tanque representa uno de los dos tanques del *Northern Pioneer* de Northern Lights, un barco que lleva 7500 m3 de CO2 líquido en dos tanques cilíndricos presurizados, a un máximo de 19 bar y un mínimo de −35 °C (Northern Lights, 2021; The Maritime Executive, 2024). Por eso cada caso tiene 3750 m3.

El caso base es el utilizado en CryoEvap, un tanque en posición vertical, con H/D = 3 (geometría original de CryoEvap). El caso nuevo es el mismo cilindro pero acostado, con L/D = 3. Todo lo demás es igual, d_i = 11,68 m, tapas planas, CO2 a 16 bar (T_sat = −26,6 °C), llenados de 20 a 95 %, U_L = U_V = 0,13 W m^(-2) K^(-1), aire a 20 °C, n_w = 0,963, vapor inicial a T_sat, viaje de 72 h y 41 nodos.

Las métricas de rendimiento son el BOR, la fracción de la carga que se pierde por día (ec. 20), y la carga de relicuefacción $Q_{\mathrm{reliq}}$, el calor que hay que retirar para devolver el BOG al tanque (ec. 21). Todas las corridas cierran el balance de masa con un error menor que 0,08 %, y el BOG cambia menos de 0,05 % entre 41 y 81 nodos. La temperatura del techo tiene una incertidumbre de más o menos 1,7 K ([metodos.md](metodos.md), sección 4).

2. Caso base frente a caso nuevo

![Figura 2. BOR y perfiles de temperatura del vapor: tanque horizontal frente a vertical](figs/F3_horiz_vert.png)

**Figura 2.** (a) BOR del viaje de 72 h frente al llenado inicial, para el tanque vertical (caso base) y el horizontal (caso nuevo), con el mismo volumen, la misma aislación y 16 bar. (b) Perfil de temperatura del vapor al final del viaje, con 20 y 95 % de llenado.

**Tabla 1.** Caso base (vertical) frente a caso nuevo (horizontal), 16 bar. Diferencia relativa = (nuevo − base)/base. El sobrecalentamiento es $T(d_i) - T_{\mathrm{sat}}$, la temperatura del gas que sale por el techo.

| Llenado | BOR base (%/día) | BOR nuevo (%/día) | Dif. BOR | Sobrecal. base (K) | Sobrecal. nuevo (K) | $Q_{\mathrm{reliq}}$ base (kW) | $Q_{\mathrm{reliq}}$ nuevo (kW) | Dif. $Q_{\mathrm{reliq}}$ |
|---|---|---|---|---|---|---|---|---|
| 20 % | 0,3277 | 0,3267 | −0,30 % | 0,41 | 3,26 | 8,96 | 9,04 | 0,82 % |
| 40 % | 0,1629 | 0,1626 | −0,18 % | 0,41 | 3,38 | 8,91 | 9,00 | 0,99 % |
| 60 % | 0,1080 | 0,1080 | −0,04 % | 0,41 | 3,52 | 8,86 | 8,97 | 1,19 % |
| 80 % | 0,0806 | 0,0806 | +0,06 % | 0,41 | 3,76 | 8,82 | 8,94 | 1,38 % |
| 95 % | 0,0676 | 0,0676 | +0,00 % | 0,36 | 4,18 | 8,78 | 8,91 | 1,50 % |

El BOR varía menos de 0,3 % entre vertical y horizontal. Es el mismo cilindro girado, así que tiene casi la misma área de pared (1514 m2 en horizontal y 1512 m2 en vertical), la misma aislación y la misma diferencia de temperatura con el aire. Entra el mismo calor, U*A*&Delta;T, y por eso se evapora lo mismo.


En el horizontal, la capa que está justo bajo el techo es muy angosta y tiene mucha pared alrededor para su volumen (ec. 4), así que ahí el gas se calienta bastante, el BOG sale entre 3,3 y 4,2 K sobre la saturación. En el vertical todas las capas son iguales, el vapor se calienta parejo. El gas más caliente es el que se requiere relicuar, esto significa que la potencia de relicuefacción sube entre 0,8 y 1,5 % siendo un mayor gasto y mostrando la importancia del proyecto.

En los dos casos el BOR baja de 0,327 a 0,068 %/día al pasar de 20 a 95 % de llenado, porque la pérdida en kg/h casi no cambia (de 108 a 106 kg/h) y se reparte en una cantidad de CO2 mucho mayor.


3. Conclusiones

Con el mismo volumen, la misma aislación y la misma área de pared, un tanque de dióxido de carbono horizontal y uno vertical pierden la misma fracción de carga, el BOR varía en 0,3 % o menos. El BOG lo fija el calor total que entra, U*A*&Delta;T, y no la orientación. La orientación sí cambia la temperatura del gas que sale. En el horizontal el BOG sale entre 2,9 y 3,8 K más caliente que en el vertical, y eso sube la carga de relicuefacción en cerca de 1 %.
Para un tanque tipo *Northern Pioneer* (3750 m3, 16 bar, 95 % llenado), el modelo predice un BOR de 0,068 %/día y unos 8,9 kW de relicuefacción por tanque. Viajar lleno conviene ya que con 20 % de llenado se pierde, por tonelada, casi cinco veces más.
El código cierra el balance de masa con un error menor que 0,08 % y el BOG converge con la malla.

4. Limitaciones

η_w = 0,963 viene de CryoEvap y no está calibrado para un tanque de barco, y se supuso U_L = U_V. La igualdad del BOR entre orientaciones depende de esos dos supuestos. Los tanques de este tipo reales tienen tapas semiesféricas y acá se usaron tapas planas. El líquido se trata como isotérmico y bien mezclado, el vapor como unidimensional y la presión como constante, así que no se modela la presurización. La temperatura del techo no está convergida. No hay datos medidos de CO2 para validar. Tampoco se consideran el movimiento del barco, la radiación solar.

5. Trabajo futuro

Lo primero es tratar la singularidad del techo, por ejemplo con volúmenes finitos, para tener una temperatura del BOG convergida. Después conviene implementar tapas semiesféricas, y calibrar η_w y U con datos de tanques horizontales, primero con nitrógeno líquido y luego con CO2. Una vez modelado lo anterior se puede agregar las consideraciones del movimiento del barco y radiación solar.

Referencias

- Northern Lights. (2021, 4 de marzo). *What it takes to ship CO₂*. https://norlights.com/?p=35
- The Maritime Executive. (2024). *First liquid CO₂ carrier for CCS ready for delivery in China*. https://maritime-executive.com/article/first-liquid-co2-carrier-for-ccs-ready-for-delivery-in-china

