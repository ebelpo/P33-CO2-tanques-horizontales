

1. Sistema

El tanque es un cilindro horizontal de diámetro interno $d_i$, diámetro externo $d_o$ y largo $L$ fue considerado con con tapas planas, y el tanque almacena $CO_2$ a presión constante. El líquido ocupa el volumen $V_L$ hasta la altura $z_L$, y el vapor ocupa el resto, entre $z_L$ y $d_i$. La altura $z$ se mide respecto al contenido del tanque (diametro interno).

El calor entra desde exterior. Ese calor evapora líquido en la interfase y calienta el vapor que sube hacia el techo. El gas que sale por el venteo para mantener la $P$ cte es el BOG..

![Figura 1. Esquema del tanque horizontal y nomenclatura del modelo](figs/EsqTanqHorizontal.drawio.png)

**Figura 1.** Esquema del tanque horizontal Corte transversal. Hecho con Draw.io

2. Fenómenos considerados

2.1 Masa: El líquido se evapora en la interfase ($B_L$). El vapor sube con velocidad $v(z)$ y sale por el techo como BOG. Parte de lo evaporado se queda en el tanque y queda ocupando el volumen que se cambia de líquido a vapor.

2.2 Energía: El exterior entrega calor al líquido por la pared mojada ($Q_L$) y al vapor por la pared seca ($Q_V$). Una fracción de la pared seca ($\eta_w$) baja por la propia pared y llega al líquido ($Q_{\mathrm{wi}}$) y existe una cantidad que calienta el vapor (1-\eta_w$). El vapor está más caliente que el líquido esto significa que tambén le entrega calor por conducción ($Q_{VL}$).

3. Supuestos y su justificación

3.1 Presión constante: El BOG se retira en forma continua para mantener $P$ ya que es el fin del venteo es válido considerar el sistema como presión cte.

3.2 Líquido saturado y perfectamente mezclado a $T_{\mathrm{sat}}(P)$: Supuesto de CryoEvap y del modelo de Huerta y Vesovic (2019).

3.3 Vapor unidimensional: La temperatura del vapor solo depende de la altura, $T(z,t)$ siendo el promedio de cada capa horizontal.

3.4. Partición del calor de la pared seca: Una fracción $\eta_w = 0{,}963$ llega al líquido por conducción en la pared. Es el valor que utiliza CryoEvap (Huerta y Vesovic, 2025).

3.5 velocidad uniforme en cada sección: Es el utilizado por cryoevap tanto para tanque horizontal como vertical.


4. Modelo matemático

4.1 Geometría:

Con $R = d_i/2$, el volumen de líquido para una altura $z_L$ es el de un segmento circular de largo $L$:

```math
V_L = L\left[R^2 \arccos\left(\frac{R-z_L}{R}\right) - (R-z_L)\sqrt{2Rz_L - z_L^2}\right] \qquad (1)
```

En cada instante la ecuación (1) busca obtener $z_L$ a partir del valor conocido $V_L$. La sección horizontal a la altura $z$ y el área de la interfase son:

```math
A(z) = 2L\sqrt{d_i z - z^2}, \qquad A_T = A(z_L) \qquad (2)
```

Las áreas de pared mojada $A_L$ y seca $A_V$ se calculan con el diámetro externo ($R_o = d_o/2$, $h_o = z_L + (d_o-d_i)/2$, $\theta = \arccos[(R_o-h_o)/R_o]$):

```math
A_L = d_o L\,\theta + 2\left[R_o^2\,\theta - (R_o-h_o)\sqrt{2R_oh_o - h_o^2}\right], \qquad A_V = \pi d_o L + 2\pi R_o^2 - A_L \qquad (3)
```

Para el vapor importa cuánta pared rodea a cada capa. El área de pared (manto y tapas) por unidad de volumen de vapor a la altura $z$ es:

```math
a_w(z) = \frac{1}{A(z)}\frac{dA_w}{dz} = \frac{2}{L} + \frac{d_i}{2\,(d_i z - z^2)} \qquad (4)
```

La ecuación (4) usa $d_i$ y la (3) usa $d_o$. La diferencia es del orden del espesor de pared y es despreciable cuando $d_o - d_i \ll d_i$.

4.2 Modelos de transf. de calor:

```math
Q_L = U_L A_L\,(T_{\mathrm{aire}} - T_{\mathrm{sat}}) \qquad (5)
```

```math
Q_V = U_V A_V\,(T_{\mathrm{aire}} - \bar{T}_V), \qquad Q_{\mathrm{wi}} = \eta_w\,Q_V \qquad (6)
```

```math
Q_{VL} = \bar{k}_V\,A_T \left.\frac{\partial T}{\partial z}\right|_{z=z_L} \qquad (7)
```

```math
q_V(z,t) = (1-\eta_w)\,U_V\,a_w(z)\,\big(T_{\mathrm{aire}} - T(z,t)\big) \qquad (8)
```

Las ecuaciones (5) y (6) son el calor que entra por la pared mojada y por la pared seca. La (7) es la ley de Fourier en la interfase. La ecuación (8) reparte entre las capas de vapor el porcentaje de calor de la pared seca que no baja al líquido.

4.3 Conservación en el líquido:

Como el líquido está saturado todo el calor que recibe se utiliza para transformar líquido a vapor. El balance de energía da la tasa de evaporación y el de masa entrega la información acerca de cómo baja el volumen de líquido:

```math
B_L = \frac{Q_L + Q_{VL} + Q_{\mathrm{wi}}}{\Delta h_{LV}}, \qquad \Delta h_{LV} = h_V - h_L \qquad (9)
```

```math
\frac{dV_L}{dt} = -\frac{B_L}{\rho_L} \qquad (10)
```

4.4 Conservación de energía en el vapor:

Para una capa horizontal de área $A(z)$ y espesor $dz$, el balance de energía es $`\bar{\rho}_V\bar{c}_{p,V}A\left[\partial_t T + (v-v_{\mathrm{int}})\,\partial_z T\right] = \partial_z\left(\bar{k}_V A\,\partial_z T\right) + q_V A`$. Al dividir por $`\bar{\rho}_V\bar{c}_{p,V}A`$ queda:

```math
\frac{\partial T}{\partial t} = \alpha\frac{\partial^2 T}{\partial z^2} + \alpha\,\frac{1}{A}\frac{dA}{dz}\frac{\partial T}{\partial z} - \big(v(z) - v_{\mathrm{int}}\big)\frac{\partial T}{\partial z} + \frac{q_V(z,t)}{\bar{\rho}_V\,\bar{c}_{p,V}}, \qquad z_L < z < d_i \qquad (11)
```

```math
\alpha = \frac{\bar{k}_V}{\bar{\rho}_V\,\bar{c}_{p,V}}, \qquad \frac{1}{A}\frac{dA}{dz} = \frac{d_i - 2z}{2\,(d_i z - z^2)} \qquad (12)
```

Los términos de (11) son: acumulación, conducción, término geométrico, advección y calentamiento por la pared (respectivamente). El término geométrico aparece porque el área de cada capa cambia con la altura y es el gran cambio entre un tanque vertical y uno horizontal.


```math
v(z) = v_0\,\frac{A_T}{A(z)}, \qquad v_0 = \frac{B_{L,0}}{\rho_{V,\mathrm{sat}}\,A_T}, \qquad B_{L,0} = \frac{Q_L + Q_{\mathrm{wi}}}{\Delta h_{LV}} \qquad (13)
```

```math
v_{\mathrm{int}} = v_0\,\frac{\bar{\rho}_V}{\rho_L} \qquad (14)
```

$v_{\mathrm{int}}$ corrige por el movimiento de la interfase, que baja a medida que el líquido se evapora. Las condiciones de borde e iniciales son:

```math
T(z_L,t) = T_{\mathrm{sat}}(P), \qquad \left.\frac{\partial T}{\partial z}\right|_{z=d_i} = 0 \qquad (15)
```

```math
V_L(0) = LF_0\,V, \qquad T(z,0) = T_{\mathrm{sat}}(P) \qquad (16)
```

En la interfase el vapor está saturado (condición de Dirichlet) y en el techo el gradiente es nulo (Neumann). El vapor parte a $T_{\mathrm{sat}}$ en toda su altura.

Cerca del techo $d_i z - z^2 \to 0$, esto provoca que $v$ crezca como $(d_iz-z^2)^{-1/2}$, y el término geométrico y $a_w$ (cant de pared que rodea cada capa de vapor) como $(d_iz-z^2)^{-1}$. Son singularidades geométricas: el área de la última capa tiende a cero. Hacen que la temperatura del techo dependa de la malla, pero no el BOG ([metodos.md](metodos.md), sección 4).

4.5 Conservación de masa en el vapo (BOG):

La masa de vapor es $m_V = \bar{\rho}_V (V - V_L)$, y su balance es $dm_V/dt = B_L - \mathrm{BOG}$. De ahí:

```math
\mathrm{BOG} = B_L + \bar{\rho}_V\,\frac{dV_L}{dt} - (V - V_L)\,\frac{d\bar{\rho}_V}{dt} \qquad (17)
```

El BOG es lo que se evapora menos lo que se queda en el tanque. El tercer término es el vapor que se expande al calentarse ($d\bar{\rho}_V/dt<0$). quedando el balance de masa global como:

```math
m_L(t) + m_V(t) + \int_0^t \mathrm{BOG}\,dt' = m_L(0) + m_V(0) \qquad (18)
```

4.6 Propiedades:

Las propiedades de saturación a la presión $P$ ($T_{\mathrm{sat}}$, $\rho_L$, $\rho_{V,\mathrm{sat}}$, $h_L$, $h_V$) y las del vapor en cada nodo ($\rho_V$, $k_V$ y $c_{p,V}$, en función de $P$ y $T$) se obtienen de CoolProp. Los valores promedio del vapor se calculan pesando cada capa por su área:

```math
\bar{\phi}(t) = \frac{\int_{z_L}^{d_i} \phi\big(P, T(z,t)\big)\,A(z)\,dz}{\int_{z_L}^{d_i} A(z)\,dz}, \qquad \phi \in \{\rho_V,\ k_V,\ c_{p,V},\ T\} \qquad (19)
```

Para que exista líquido, la presión debe quedar entre el punto triple y el crítico. Se agregó al código los límites $p_{\mathrm{tr}} + 0{,}5\ \text{bar} \le P < p_c$, es decir, $5{,}68 \le P < 73{,}8$ bar(a) para el CO2.

4.7 Indicadores de rendimiento:

```math
\mathrm{BOR} = \frac{\int_0^{t_f}\mathrm{BOG}\,dt}{m_L(0)\; t_f} \times 100\,\% \quad [\%/\text{día},\ t_f \text{ en días}] \qquad (20)
```

```math
Q_{\mathrm{reliq}} = \mathrm{BOG}\left[\Delta h_{LV} + c_{p,V}\big(T(d_i) - T_{\mathrm{sat}}\big)\right] \qquad (21)
```

el BOR indica cuánta carga del gas se pierde por día y Q_reliq cuánta potencia se requiere para recuperarla.




Referencias:

- Bell, I. H., Wronski, J., Quoilin, S., & Lemort, V. (2014). Pure and pseudo-pure fluid thermophysical property evaluation and the open-source thermophysical property library CoolProp. *Industrial & Engineering Chemistry Research*, 53(6), 2498–2508. https://doi.org/10.1021/ie4033999
- Huerta, F., & Vesovic, V. (2019). A realistic vapour phase heat transfer model for the weathering of LNG stored in large tanks. *Energy*, 174, 280–291. https://doi.org/10.1016/j.energy.2019.02.174
- Huerta, F., & Vesovic, V. (2025). CryoEvap: An open-source software to simulate the evaporation of cryogenic liquids in vertically orientated storage tanks. *SoftwareX*, 30, 102099. https://doi.org/10.1016/j.softx.2025.102099
- Span, R., & Wagner, W. (1996). A new equation of state for carbon dioxide covering the fluid region from the triple-point temperature to 1100 K at pressures up to 800 MPa. *Journal of Physical and Chemical Reference Data*, 25(6), 1509–1596. https://doi.org/10.1063/1.555991
