Métodos numéricos



1. Código de partida

No se programó el modelo desde cero ya que se utilizó CryoEvap (Huerta y Vesovic, 2025) que simula la evaporación isobárica de líquidos criogénicos en tanques. Se trabajó sobre la rama HorizontalTank del repositorio que ya traía la geometría horizontal. La versión de partida sin modificar es:

Huerta, F., y colaboradores (2026). *CryoEvap*, rama HorizontalTank, commit `f3c6380d68033f4681d09d9a65916c133c711095` (21 de agosto de 2026) [software]. GitHub. https://github.com/felipehuerta17/CryoEvap/tree/HorizontalTank

No se cambió ningún método numérico de esa versión. Lo que se agregó está en la sección 3 y en [MODIFICACIONES.md](MODIFICACIONES.md).

2. Cómo se resuelve cada ecuación

El código utiliza el método de líneas (Schiesser, 1991). La ecuación del vapor (11) depende de la altura y del tiempo por lo que la columna de vapor se divide en $n$ nodos y en cada nodo la ecuación queda como una EDO respecto al tiempo. Junto con la EDO del volumen de líquido (10) se forma un sistema de $n+1$ ecuaciones que se integra de una vez.

El código trabaja con la coordenada $\zeta = (z-z_L)/(d_i-z_L)$, que va de 0 en la interfase a 1 en el techo, con nodos equiespaciados. En cada evaluación recalcula la distancia real entre nodos con la siguiente ecuación:

```math
\Delta z = \Delta\zeta\,(d_i - z_L) \qquad (22)
```

La conducción se calcula con el nodo de abajo, el mismo y el de arriba, siendo una derivada de segundo orden. La advección y el término geométrico usan la primera derivada calculada solo con el nodo propio y el de abajo, de primer orden, así que cada nodo depende del de abajo (dado que el gas sube).

```math
\left.\frac{\partial^2 T}{\partial z^2}\right|_j \approx \frac{T_{j-1} - 2T_j + T_{j+1}}{\Delta z^2}, \qquad \left.\frac{\partial T}{\partial z}\right|_j \approx \frac{T_j - T_{j-1}}{\Delta z} \qquad (23)
```

En la interfase se fija $dT_0/dt = 0$, y así el primer nodo se queda en $T_{\mathrm{sat}}$. Como el techo no tiene nodo arriba, su temperatura se calcula a partir de los dos nodos de abajo:

```math
\frac{dT_n}{dt} = \frac{1}{3}\left(4\,\frac{dT_{n-1}}{dt} - \frac{dT_{n-2}}{dt}\right) \qquad (24)
```

El código, en cada paso, busca la altura del líquido (z_L) que según el volumen que tiene guardado (V_L). Como la ecuación (1) no se puede despejar, la encuentra por tanteo con el método de Brent. Con esa altura actualiza el área de la interfase, las áreas de pared mojada y seca y la separación entre nodos. Luego calcula el calor que pasa del vapor al líquido (Q_VL) con la pendiente de temperatura en la interfase, usando el nodo de la interfase y los dos de arriba para que sea más precisa:

```math
\left.\frac{\partial T}{\partial z}\right|_{z_L} \approx \frac{-3T_0 + 4T_1 - T_2}{2\,\Delta z} \qquad (25)
```

Con eso calcula $B_L$ y $dV_L/dt$ . Las propiedades del vapor las entrega CoolProp en cada nodo. El nodo de la interfase se evalúa a $T_{\mathrm{sat}} + 10^{-3}$ K, porque justo sobre la curva de saturación CoolProp puede no converger. El sistema se integra con `solve_ivp` de SciPy usando RK45

El BOG se calcula al final con la solución guardada, en cada instante se reconstruyen $B_L$ y $`\bar{\rho}_V`$, y las derivadas de la ecuación (17) se aproximan con diferencias centradas:

```math
\left.\frac{d\bar{\rho}_V}{dt}\right|_k \approx \frac{\bar{\rho}_{V,k+1} - \bar{\rho}_{V,k-1}}{2\,\Delta t}, \qquad \left.\frac{dV_L}{dt}\right|_k \approx \frac{V_{L,k+1} - V_{L,k-1}}{2\,\Delta t} \qquad (26)
```

3. La geometría horizontal y lo que se agregó:

La geometría horizontal ya venía en la rama. Numéricamente cambia respecto del tanque vertical la altura $z_L$, que se obtiene con Brent en vez de despejarse, cada nodo tiene su propia área $A(z)$, su velocidad $v_0A_T/A(z)$ y su área de pared por volumen $a_w(z)$, además aparece el término geométrico $`\alpha\,(A'/A)\,\partial T/\partial z`$, discretizado con la misma diferencia de nodos aguas arriba, y los promedios se ponderan por $A(z)$. .

Se agregaron dos validaciones para asegurarse que los resultados del código estuvieran en el rango de operación con sentido físico. La primera detiene el cálculo si la presión queda bajo 0,5 bar o llega a la presión crítica del CO2 (cerca del punto triple CoolProp puede fallar y sobre el crítico no hay líquido). La segunda rechaza el volumen si no calza con $d_i$ y $L$ (tolerancia de 0,1 %). No se cambió ningun método numéricos de CryoEvap .

4. Estabilidad y precisión

-Precisión en el techo: En la capa más alta el área es casi cero lo que genera que la velocidad crezca como $(d_iz-z^2)^{-1/2}$, y el término geométrico y el calor de pared como $(d_iz-z^2)^{-1}$. Ahí las diferencias finitas pierden precisión y la temperatura del techo depende de la malla.

Para medir el error en el techo se corrió la simulación con 21, 41 y 81 nodos y se aplicó la extrapolación de Richardson con el índice GCI (Grid convergence index). El orden de convergencia $p$ fue 0,6 en LN2 y 0,9 en el CO2 del barco, mientras que si fuera 1 o más significaría que a mayor cant. de nodos el error disminuye mucho más. Con mallas cada vez más finas, el sobrecalentamiento del techo tendería a 2,3 &Plusms;3,3 K en LN2 y a 1,3 &Plusms;1,7 K en CO2, pero como $p$ es bajo esos valores son solo una referencia. También se probó otra condición de borde en el techo (Robin), y la temperatura cambió apenas 0,03 K, lo que hace pensar que el problema no es el borde sino la forma del tanque.

No se cambió el método. Se utilizan 41 nodos porque el BOG y el BOR que son los resultados principales, sí convergen (0,05 % de diferencia entre 41 y 81 nodos). 

-Estabilidad y tiempo de cálculo: No se identificaron problemas de estabilidad. El costo es el tiempo de cálculo ya que con 81 nodos, el tanque de laboratorio tarda unos 8 minutos por cada 4 h simuladas. En el tanque del barco los nodos quedan mucho más separados, el paso puede ser miles de veces mayor y las 29 simulaciones de 72 h tomaron unos 6 minutos en total.

-Conservación: Como el BOG se calcula después de integrar, se revisa el balance global de masa. El error fue de 0,004 % en LN2 (16 h), de 0,074 % como máximo en las 29 corridas de CO2 y de 0,0006 % en las corridas de LH2 de la comparación con Wang y Mérida. Todos quedan bajo el criterio de 1 %.

Referencias:

Bell, I. H., Wronski, J., Quoilin, S., & Lemort, V. (2014). Pure and pseudo-pure fluid thermophysical property evaluation and the open-source thermophysical property library CoolProp. *Industrial & Engineering Chemistry Research*, 53(6), 2498–2508. https://doi.org/10.1021/ie4033999

Brent, R. P. (1973). *Algorithms for minimization without derivatives*. Prentice-Hall.

Celik, I. B., Ghia, U., Roache, P. J., Freitas, C. J., Coleman, H., & Raad, P. E. (2008). Procedure for estimation and reporting of uncertainty due to discretization in CFD applications. *Journal of Fluids Engineering*, 130(7), 078001. https://doi.org/10.1115/1.2960953

Dormand, J. R., & Prince, P. J. (1980). A family of embedded Runge-Kutta formulae. *Journal of Computational and Applied Mathematics*, 6(1), 19–26. https://doi.org/10.1016/0771-050X(80)90013-3

Huerta, F., & Vesovic, V. (2025). CryoEvap: An open-source software to simulate the evaporation of cryogenic liquids in vertically orientated storage tanks. *SoftwareX*, 30, 102099. https://doi.org/10.1016/j.softx.2025.102099

Huerta, F., y colaboradores (2026). *CryoEvap*, rama HorizontalTank, commit f3c6380 [software]. GitHub. https://github.com/felipehuerta17/CryoEvap/tree/HorizontalTank

Roache, P. J. (1994). Perspective: A method for uniform reporting of grid refinement studies. *Journal of Fluids Engineering*, 116(3), 405–413. https://doi.org/10.1115/1.2910291

Schiesser, W. E. (1991). *The numerical method of lines: Integration of partial differential equations*. Academic Press.

Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods*, 17, 261–272. https://doi.org/10.1038/s41592-019-0686-2
