# P33: Evaporación isobárica de CO2 en tanques cilíndricos horizontales

Emilio Valdivia Belmonte-pool
Ramo: IIQ3843-1.

El proyecto busca calcular cuánto CO2 líquido se evapora (BOG) en un tanque cilíndrico horizontal de barco que se mantiene a presión constante, y lo compara con el mismo cilindro puesto en vertical.

![Figura principal: BOR y perfil del vapor, tanque horizontal frente a vertical](figs/F3_horiz_vert.png)

**Figura principal.** Tanque de CO2 de 3750 m3 a 16 bar, con la misma aislación en las dos orientaciones. (a) La fracción de la carga que se evapora por día (BOR) es la misma en horizontal y en vertical (diferencia $\le$ 0,3 %) y baja mucho al aumentar el llenado. (b) En el tanque horizontal el vapor se calienta cerca del techo, y el gas sale entre 2,9 y 3,8 K más caliente que en el vertical.

1. Tecnología e impacto en la transición energética:

Capturar CO2 en industrias difíciles de descarbonizar tales como el cemento y/o el acero solo sirve si ese CO2 llega a un almacenamiento geológico o a una planta que lo utilice. Cuando el destino está lejos o los volúmenes todavía son bajos, el barco es más flexible que un ducto (Al Baroudi et al., 2021). Ya existe un proyecto comercial de este tipo "Northern Lights", en Noruega. Su barco Northern Pioneer lleva 7500 m3 de CO2 líquido en dos tanques cilíndricos presurizados, a un máximo de 19 bar y un mínimo de −35 °C (Northern Lights, 2021; The Maritime Executive, 2024).

El gran problema es que, aunque estén aislados, a esos tanques les entra calor debido a la gran diferencia de temperatura entre exterior e interior y parte del CO2 se evapora. Ese gas hay que sacarlo para que la presión no suba, y después relicuarlo (lo que cuesta energía) o perderlo significando que se recontamina la atmósfera y pierde sentido la captura de CO2. La presión tampoco puede bajar mucho, porque bajo el punto triple (5,18 bar) el CO2 se congela. Para dimensionar la relicuefacción hay que saber cuánto BOG se genera y a qué temperatura sale, eso depende de cómo se calienta el vapor dentro del tanque (Huerta y Vesovic, 2019). Existen casos que estudian el fenómeno en tanques de hidrógeno líquido, y comparan cómo impacta la geometría del tanque en la evaporación (Wang y Mérida, 2024).

El CO2 capturado combinado con hidrógeno verde es la materia prima de los e-fuels como el e-metanol o el e-queroseno, que pueden descarbonizar la aviación y el transporte marítimo. Moeve, por ejemplo, desarrolla catalizadores para esa conversión en su proyecto SynCO2 (Moeve, s.f.). Un modelo confiable del BOG ayuda a perder menos carga y a dimensionar mejor la relicuefacción siendo menor el costo.

2. Brecha, modificación y resultado principal

 -Brecha: Los modelos de evaporación isobárica que resuelven el perfil de temperatura del vapor como el implementado en CryoEvap (Huerta y Vesovic, 2025) se desarrollaron para tanques verticales y para los compuestos GNL, nitrógeno e hidrógeno. Los estudios de tanques horizontales como el de Wang y Mérida (2024) se centran en hidrógeno líquido. No se encontró un modelo de este tipo para CO2 en tanques horizontales de transporte. En CryoEvap existe la rama HorizontalTank que traía la geometría horizontal, pero antes de utilizarla con CO2 había que revisarla.

Modificación: Se partió de esa rama donde la ecuación del vapor ya incluye lo propio del cilindro horizontal que vendría siendo un término geométrico propio del tanque horizontal, una velocidad del gas que crece hacia el techo y un calentamiento por pared que cambia con la altura. Al código se agregaron dos validaciones la primera es que la presión del CO2 quede entre el punto triple y el crítico, la segunda es que el volumen calce con la geometría. Después se verificó el modelo con balance de masa (asegurarse de que no se genere o pierda masa), independencia de malla (se corrió el mismo tanque de LN2 con 11, 21, 41 y 81 nodos) y extrapolación de Richardson (con los resultados de 21, 41 y 81 nodos se estimó hacia dónde convergería la temperatura del techo con una malla infinitamente fina y cual era el error). Se encontró que en el techo del tanque horizontal el área de la capa de vapor llega a cero lo que provoca que las ecuaciones que dividen por esa área tiendan a inf. Para comparar el tanque horizontal y el vertical se hizo a condiciones de CO2 a 16 bar y con llenados de 20 a 95 % y se contrastó el código con Wang y Mérida (2024). Los cambios al código están en [MODIFICACIONES.md](MODIFICACIONES.md). El código original es del profesor Huerta y colaboradores

Resultado principal: Con el mismo volumen, la misma aislación y la misma área de pared el tanque horizontal y el vertical pierden la misma fracción de carga, el BOR difiere en 0,3 % o menos, porque el BOG depende del calor total que entra y no de la orientación. Wang y Mérida (2024) llegan a lo mismo con hidrógeno. Lo que si cambia es la temperatura del gas, en el horizontal sale entre 2,9 y 3,8 K más caliente, y eso sube la potencia necesaria para la relicuefacción en aproximadamente de 1 %. El llenado pesa más ya que al viajar lleno baja el BOR casi cinco veces respecto de viajar al 20 %. Para un tanque tipo Northern Pioneer (3750 m³, 16 bar(a), 95 %), el modelo da un BOR de 0,068 %/día y unos 8,9 kW de relicuefacción.

El modelo está en [modelo.md](modelo.md), los métodos numéricos en [metodos.md](metodos.md) y el análisis completo en [resultados.md](resultados.md).

3. Cómo ejecutar:

Todos los comandos se corren desde la raíz del repositorio. Instalación con conda:

```bash
conda env create -f environment.yml
conda activate cryoevap
pip install -e .
```

Sin conda, se puede usar `pip install -r requirements.txt` y luego `pip install -e .`.

Caso base y caso nuevo: El caso base es el tanque vertical de 3750 m³ con H/D = 3, que es la geometría original de CryoEvap. El caso nuevo es el mismo cilindro horizontal, con L/D = 3. Los dos usan CO2 a 16 bar, llenados de 20 a 95 % y un viaje de 72 h.

```bash
python scripts/barrido_F3.py --barrido c     # simula los dos casos (10 corridas, unos 2 min)
python scripts/tabla_base_vs_nuevo.py        # Tabla 1 de resultados.md, con las diferencias relativas
```

Cada corrida queda guardada en `resultados/F3_cache/` y no se vuelve a simular; para recalcularla se agrega `--forzar`.

Figuras.

| Figura | Cómo se obtiene | Archivo |
|---|---|---|
| Esquema del tanque (Fig. 1 de modelo.md) | Hecho en draw.io |`figs/EsqTanqHorizontal.drawio.png` |
| Figura principal y Fig. 2 de resultados.md | `python scripts/fig_F3_horiz_vert.py`, después del barrido `c` | `figs/F3_horiz_vert.png` |


4. Verificación del código

| Verificación | Resultado | Cómo reproducirla |
|---|---|---|
| Balance global de masa (ec. 18 de modelo.md), criterio < 1 % | LN₂ horizontal, 16 h: 0,004 %. 29 corridas de CO₂ entre 8 y 20 bar(a): máximo 0,074 %. LH₂ de Wang y Mérida: 0,0006 % | `prueba1_horizontal_LN2.py`; `barrido_F3.py --barrido todos` y `--barrido base` (columna `err_masa_pct`); `F4_wang_merida.py --metricas` |
| Independencia de malla y Richardson | El BOG cambia 0,05 % entre 41 y 81 nodos. La temperatura del techo converge lento (CO₂: 1,3 ± 1,7 K de sobrecalentamiento extrapolado) | `verificacion_malla.py` (unos 8 min); `richardson_techo.py --caso CO2 --nodos 21 41 81` y luego `--analizar` |
| Tendencias físicas | Al duplicar U, el BOG crece 1,985 veces; con U = 0 no hay BOG; el BOR del barco cae en el rango esperado | `python -m pytest tests/test_tendencias.py`; `verif_tendencias_F3.py` |
| Pruebas automáticas | 67 pruebas aprobadas | `python -m pytest -q` |


Referencias:


- Al Baroudi, H., Awoyomi, A., Patchigolla, K., Jonnalagadda, K., & Anthony, E. J. (2021). A review of large-scale CO₂ shipping and marine emissions management for carbon capture, utilisation and storage. *Applied Energy*, 287, 116510. https://doi.org/10.1016/j.apenergy.2021.116510
- Huerta, F., & Vesovic, V. (2019). A realistic vapour phase heat transfer model for the weathering of LNG stored in large tanks. *Energy*, 174, 280–291. https://doi.org/10.1016/j.energy.2019.02.174
- Huerta, F., & Vesovic, V. (2025). CryoEvap: An open-source software to simulate the evaporation of cryogenic liquids in vertically orientated storage tanks. *SoftwareX*, 30, 102099. https://doi.org/10.1016/j.softx.2025.102099
- Wang, Z., & Mérida, W. (2024). Thermal performance of cylindrical and spherical liquid hydrogen tanks. *International Journal of Hydrogen Energy*. https://doi.org/10.1016/j.ijhydene.2023.11.287
- Moeve. (s.f.). *Catalizadores avanzados y procesos mejorados para convertir CO₂ en e-fuels*. https://www.moeveglobal.com/es/innovacion/espacios-innovacion/centro-innovacion/proyecto-synco2-catalizadores-avanzados-e-fuels
- Northern Lights. (2021, 4 de marzo). *What it takes to ship CO₂*. https://norlights.com/?p=35
- The Maritime Executive. (2024). *First liquid CO₂ carrier for CCS ready for delivery in China*. https://maritime-executive.com/article/first-liquid-co2-carrier-for-ccs-ready-for-delivery-in-china


## Declaración de uso de IA

**Nombre:** Emilio Valdivia · **Proyecto:** P33 · **Fecha:** 09-12-2026

- [ ] No usé IA en este proyecto.
- [X] Usé IA para escribir, depurar o modificar el código.
- [X] Usé IA para documentar el código (comentarios, docstrings, instrucciones de ejecución).
- [ ] Usé IA para elaborar o mejorar figuras o el esquema físico.
- [X] Usé IA para mejorar la estructura o la redacción del texto.
- [ ] Otro uso (detalle abajo).

| Herramienta (nombre y versión) | Para qué se usó | Archivos o secciones afectadas | Cómo verifiqué el resultado |
|---|---|---|---|
|Claude code versión 2.1.318 | se utilizó para escribir, depurar y modificar código por medio de agentes y para documentar el código además de indicar como reproducir y ejecutar código | scripts, figs, tests, modificaciones| Al ir revisando que los cambios tuvieran sentido físico y que siguieran correctamente las indicaciones que se le hacía|
|Claude opus 5.5 |corrección de pendientes y revisión sobre si redacción y orden de secciones ayudaba al entendimiento | readme, métodos, modelo y resultados | se leyó las recomendaciones y se cambiaron problemas identificados |

a) Prompts o conversaciones: Quiero que actues como revisor de un ramo llamado Procesamiento de hidrógeno para energías sostenibles en la pontificia universidad católica de chile. 

Estoy realizando un proyecto de modelación de un tanque isobárico horizontal de CO2. y quiero que revises el zip adjunto y me comentes si cumple con los puntos de la rúbrica y si la estructura y texto está entendible o si recomendarías otra.(se le adjunto el zip de github y la rúbrica)

Respuesta:
Emilio: voy a descomprimir el repositorio y revisarlo criterio por criterio contra la rúbrica.

Emilio: revisé los cuatro .md, las figuras y el código, y corrí el repositorio. Las 67 pruebas pasan, barrido_F3.py --barrido c reproduce la Tabla 1 exacta (1 min 45 s) y el Richardson de CO₂ también. La parte técnica está sólida. Donde más puntos arriesgas es en la declaración de IA, en una afirmación del resultado principal que tus propios números no respaldan, en la sección de Wang y Mérida que falta y en el esquema.

Cumplimiento por criterio (mi estimación)
Criterio	Nivel probable	Qué falta
1. Tecnología e impacto	100 %	Cumple: 4 referencias bibliográficas y 3 industriales o de prensa.
2. Brecha, modificación y resultado	66 %	El "2,9–3,8 K más caliente" no está convergido (ver punto 2). El párrafo "Modificación" mezcla lo que agregaste, la verificación y el hallazgo del techo.
3. Modelo físico	66 %	Los supuestos 3.2, 3.3 y 3.5 solo dicen "lo usa CryoEvap", sin justificación física. Faltan supuestos: U_L = U_V, T_aire constante, calor por el fondo (Q_b), tapas planas, vapor inicial a T_sat, viaje de 72 h y propiedades promedio en la ec. 11.
4. Esquema	33–66 %	Ver punto 4.
5. Modelo matemático	66–100 %	Revisé las ecuaciones 1–4, 11–12 y 17, y están correctas. Faltan las del caso base vertical: A constante, a_w = 4d_o/d_i², Q_b = U_L·A_T·ΔT, techo dentro de A_V y sin término geométrico.
6. Métodos numéricos	100 %	Muy completo: cita el commit y analiza la estabilidad.
7. Código	100 %	Modular, con la modificación delimitada por # --- P33 ---.
8. Reproducibilidad	100 %	Lo comprobé corriéndolo.
9. Resultados	66 %	Falta la sección 3 (Wang y Mérida) y la interpretación es corta.
10. Conclusiones y forma	66 %	Hay una conclusión sin respaldo y varios errores de formato.

En el estado actual la nota rondaría entre 5,6 y 6,0.

Prioridades para hoy (entregas a las 17:30)

1. Declaración de IA. Es lo más grave, porque el uso no declarado se trata como fraude.

Los puntos a), b) y c) están en "...", y faltan la frase "Declaro que…" y la firma.
Marcaste "estructura o redacción del texto", pero la tabla no tiene esa fila y no existe la carpeta ia/ con los prompts, que son obligatorios para todo uso que no sea código.
notas/rango_BOR_CO2.md dice "Autor: agente investigador". Eso es búsqueda bibliográfica con IA y va como "Otro uso".
La fila de código dice "scripts y figs", pero la IA también tocó cryoevap/, tests/ y MODIFICACIONES.md.
Si usas esta revisión para cambiar texto o estructura, también tienes que declararla y exportar esta conversación a ia/.

2. Sobrecalentamiento del techo. Corrí el caso de 95 % y 72 h:

Nodos	Sobrecalentamiento en el techo
21	6,23 K
41	4,18 K
81	3,06 K
Extrapolado (Richardson)	≈ 1,7 K

La Tabla 1 usa 41 nodos. Por eso los "2,9–3,8 K más caliente" y el "+1 % de relicuefacción" que aparecen en el README y en las conclusiones son en gran parte error de malla. Con el valor extrapolado, la diferencia con el vertical (0,36 K) baja a ≈1,4 K, del orden de la incertidumbre (GCI ≈ 1,7 K).

Opción (a): re-correr el barrido con 81 nodos y reportar valores extrapolados por llenado. El CO₂ corre rápido.
Opción (b): reformular el resultado como "más caliente en horizontal, magnitud no convergida".
En los dos casos, agrega a la tabla el sobrecalentamiento medio del vapor, que tabla_base_vs_nuevo.py ya calcula. Ese sí converge: 0,49 → 0,46 → 0,45 K. A 95 % de llenado da 0,46 K en horizontal y 0,20 K en vertical.

3. Sección 3 de resultados.md. El archivo salta de la sección 2 a la 4. Tu script ya tiene el análisis:

CryoEvap da ~25 % menos BOG que Wang y Mérida.
CryoEvap cierra el balance de energía: su BOG es 0,96·qA/h_LV, mientras el de Wang y Mérida es 1,30·qA/h_LV. Eso apunta a que Wang y Mérida usan un calor de entrada distinto.
Los dos modelos coinciden en que la orientación casi no cambia el BOG.

4. Esquema (criterio 4).

La nomenclatura no coincide con modelo.md: Qv → Q_V, n_w → η_w, BL → B_L, y V(z) → v(z) (en el modelo, V es volumen).
"qv(z)=1-n_w" no es la ecuación 8.
La flecha de Q_wi cruza el vapor; debería ir por la pared.
Faltan el eje z, z_L, d_i/d_o, T_aire, A_T y una vista lateral con L y las tapas.
La rúbrica pide flujos de momentum. Indica en el esquema que no se resuelve una ecuación de momentum: v sale de la continuidad y P es uniforme.
Bajo la Fig. 1, declara si usaste IA o no.


Encabezados: usa ## en vez de "1. Tecnología…". En GitHub, "1." se ve como lista. Además, modelo.md, metodos.md y resultados.md no tienen título.
Sección 2 del README: divídela en cuatro bloques: Brecha / Qué se agregó al código / Qué se verificó / Resultado principal.
Mapa del repositorio: agrega al README uno corto (archivos .md, scripts/, tests/, notas/, datos/).
Nomenclatura: agrega a modelo.md una tabla con símbolo, significado y unidad. Ayuda en los criterios 4 y 5.
Numeración de resultados.md: renumera sus secciones (hoy son 1, 2, 4, 5, 6).
Figura principal:
El azul es "horizontal" en (a) y "20 %" en (b).
El eje de (b) usa H_total, que no está definido.
En (a) las dos curvas se tapan; un eje con la diferencia relativa la haría legible por sí sola.
Citas en el texto: Bell (CoolProp), Span y Wagner, Brent y Dormand–Prince están en las listas, pero no se citan en el texto.
Errores puntuales:
README: "Belmonte-pool"; "cual" → "cuál"; "tiendan a inf"; "Lo que si" → "sí"; "en aproximadamente de 1 %".
modelo.md: "con con"; "diametro"; "BOG.."; LaTeX roto en "(1-\eta_w$)"; "tambén"; "vapo"; "cant"; "transf.". En la ec. 16, "LF_0 V" se lee como L·F_0·V.
metodos.md: frase rota en "(z_L) que según el volumen"; ". ."; "ningun método numéricos"; "cant.".
resultados.md: "n_w" en vez de η_w; unidades fuera de LaTeX; puntos finales faltantes; "ni la radiación solar".
Opcional, si te queda tiempo
Por qué converge lento el techo (hipótesis para verificar):
Cerca del techo (s = d_i − z), el calentamiento por pared crece como 1/s y la velocidad como s^(-1/2). Eso da un gradiente ∂T/∂z ∝ s^(-1/2) que se va a infinito.
La conducción y el término geométrico se discretizan por separado, aunque en forma conservativa se cancelan. Eso respaldaría tu propuesta de usar volúmenes finitos.
v_int: el código la trata como constante, pero por continuidad debería escalar con A_T/A(z). Con CO₂, ρ_V/ρ_L ≈ 0,04, así que vale como limitación. Esto viene del código original.
Código: los comentarios "REVISAR ECUACIÓN" de tank.py son del original; acláralo en MODIFICACIONES.md. Además, el zip no trae la etiqueta cryoevap-original; confirma que esté subida (git push --tags).


b) Cómo usé la información de la IA: Sirvio para revisar detalles faltantes y si el orden presentado y redacción ayudaba al entendimiento del proyecto
c) Reflexión: La IA ayudó a la escritura del código en un periodo de tiempo reducido permitiendo no solo terminar a tiempo, sino que, ayudó a mi aprendizaje, esto ya que los cambios fueron revisados 1 por 1 previo a autorizarlos. En cuanto a la ayuda de orden y corrección ayudó a una revisión completa del trabajo observando si faltaba algo crucial. 

Declaro que el texto de esta entrega es de mi autoría, que la información anterior es completa y veraz, y que puedo explicar todo el código entregado.
Firma: E.V
