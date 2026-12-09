# Modificaciones respecto del código original

## a) Código de partida

Este repositorio tiene dos commits:

1. **Código original** (etiqueta `cryoevap-original`): el paquete `cryoevap/`, `LICENSE` y `setup.py`, copiados sin cambios de la rama **HorizontalTank** de
   [felipehuerta17/CryoEvap](https://github.com/felipehuerta17/CryoEvap/tree/HorizontalTank), commit `f3c6380`
   (21-08-2026), con licencia GPL-3.0 (Huerta y Vesovic). Ver la sección 1 de [metodos.md](metodos.md).
2. **Proyecto P33**: las validaciones agregadas a `cryoevap/` (sección b) y todos los archivos nuevos (sección c).

Esa rama **ya traía** la geometría horizontal; este proyecto no la implementó:

| Aporte en la rama HorizontalTank | Autor | Commit en el repositorio original |
|---|---|---|
| Implementación del tanque horizontal dentro de la clase `Tank` (`vapour_geometry="horizontal"`, `liquid_geometry="horizontal"`) | Ignacio-TG (2025) | `c869d56` |
| Actualización del modelo de tanque horizontal | Javier Corbella (2025) | `fc41172` |
| Resultado de ambos: nivel y área de la interfase, término geométrico, `v_z(z)` y calentamiento por pared que depende de la altura en la ecuación del vapor | Ignacio-TG y Javier Corbella | `c869d56`, `fc41172` |
| Parámetro `head_type` (tapas planas o semiesféricas) para tanques horizontales | FabianGA (2026) | `6d3506c` |
| Corrección de `Q_b`: `Q_b_fixed` vale 0 por defecto en geometrías horizontal y esférica | Felipe Huerta (2026) | `63c1f7a` |
| Modelo base de CryoEvap (tanque vertical, perfil de temperatura del vapor), geometría esférica y módulo `optimize` (JAX/Diffrax) | Felipe Huerta y colaboradores (2023–2026) | anteriores a `f3c6380` |

## b) Cambios al paquete `cryoevap/`

Etapas del proyecto: **F1** = límites de presión del CO₂; **F2(b)** = validación de la geometría y el volumen; **F2(c)** = tratamiento del techo (Richardson); **F3** = caso de estudio de CO₂ a escala de barco; **F4** = comparación con Wang y Mérida (2024).

Solo se **agregaron** líneas: ninguna línea existente se borró ni se modificó, y no cambia ningún método numérico.
Cada bloque está delimitado en el código por `# --- P33 (inicio): ... ---` y `# --- P33 (fin) ---`.

| Archivo | Función o lugar | Líneas (+/−) | Qué hace | Por qué | Etapa |
|---|---|---|---|---|---|
| `cryoevap/cryogens/cryogen.py` | nivel de módulo: `MARGEN_PUNTO_TRIPLE`, `CAS_CO2`, `_es_co2()` | +18 / −0 | Define el margen de 0,5 bar sobre el punto triple y detecta el CO₂ por su número CAS, sin importar el alias (`"CO2"`, `"CarbonDioxide"`, `"R744"`, `"HEOS::CO2"`) | Aplicar el control de presión a cualquier nombre del CO₂ (F1) | F1 |
| `cryoevap/cryogens/cryogen.py` | `Cryogen.set_coolprops()` | +28 / −0 | Para CO₂ exige p_triple + 0,5 bar ≤ P < p_crítica, con un error claro, antes de llamar a CoolProp; rechaza mezclas que contienen CO₂ | Bajo el punto triple se forma CO₂ sólido (hielo seco) y sobre la presión crítica no hay interfase líquido-vapor (F1) | F1 |
| `cryoevap/storage_tanks/tank.py` | nivel de módulo: `RTOL_VOLUMEN`, `GEOMETRIAS_VALIDAS` | +9 / −0 | Tolerancia relativa de 1e-3 para el volumen y lista de geometrías válidas | Constantes de la validación F2(b) | F2(b) |
| `cryoevap/storage_tanks/tank.py` | `Tank.__init__()`, inicio | +11 / −0 | Rechaza `vapour_geometry` o `liquid_geometry` desconocidas | `Tank(d_i, d_o, V, LF)` con LF por posición asignaba LF a `vapour_geometry` sin aviso (F2b) | F2(b) |
| `cryoevap/storage_tanks/tank.py` | `Tank.__init__()`, rama `horizontal` | +32 / −0 | Valida que L, d_i, d_o y V sean finitos y positivos, que d_o ≥ d_i y que V coincida con π·d_i²·L/4 (más π·d_i³/6 con tapas semiesféricas) | El constructor aceptaba un V inconsistente con d_i y L (F2b) | F2(b) |
| ambos | marcas `# --- P33 ---` | +10 / −0 | Comentarios que delimitan los bloques anteriores | Hacer identificable la modificación | F1 y F2(b) |

Total: 98 líneas de código y comentarios (52 en `tank.py` y 46 en `cryogen.py`) más 10 líneas de marcas.

## c) Archivos nuevos del proyecto

Fuera de `cryoevap/`, el proyecto agregó estos archivos.

**Funciones comunes y casos de partida (`scripts/`)**
| Archivo | Contenido |
|---|---|
| `scripts/herramientas.py` | API común: `crear_tanque_horizontal`, `crear_tanque_vertical` (con `Q_b_fixed`), `simular`, `balance_masa`, `metricas` |
| `scripts/prueba1_horizontal_LN2.py` | Prueba 1: tanque horizontal de LN₂, balance de masa |

**Verificación numérica (`scripts/`)**
| Archivo | Contenido |
|---|---|
| `scripts/verificacion_malla.py` | Independencia de malla con 11, 21, 41 y 81 nodos (LN₂, 4 h) |
| `scripts/richardson_techo.py` | Extrapolación de Richardson e índice GCI de la temperatura del techo y del BOG |
| `scripts/verif_tendencias_F3.py` | Comprobación numérica de las tendencias de F3, sin simular |

**Caso de estudio de CO₂ a escala de barco, F3 (`scripts/`)**
| Archivo | Contenido |
|---|---|
| `scripts/barrido_F3.py` | Barridos de llenado × presión, L/D y horizontal frente a vertical (72 h, 41 nodos) |
| `scripts/estilo_F3.py` | Paleta y utilidades comunes de las figuras |
| `scripts/fig_F3_horiz_vert.py` | Figura: horizontal frente a vertical |
| `scripts/tabla_base_vs_nuevo.py` | Tabla del caso base (vertical) frente al caso nuevo (horizontal) |
| `figs/EsqTanqHorizontal.drawio.png` | Esquema del modelo (Fig. 1 de `modelo.md`), hecho en draw.io; el PNG se puede abrir y editar en draw.io |

**Comparación con Wang y Mérida (2024), F4**
| Archivo | Contenido |
|---|---|
| `scripts/F4_wang_merida.py` | Simulación, métricas y figura de la comparación |
| `datos/Data_wang_merida.xlsx` | Puntos digitalizados de la Fig. 12 de Wang y Mérida (2024) |
| `datos/README.md` | Origen de los datos |

**Pruebas (`tests/`, 67 pruebas)**
| Archivo | Contenido |
|---|---|
| `tests/conftest.py` | Casos y fixtures comunes |
| `tests/generar_referencias.py` | Genera la línea base de regresión |
| `tests/referencias.json` | Línea base de regresión congelada |
| `tests/test_regresion.py` | Regresión contra la línea base |
| `tests/test_conservacion.py` | Balance de masa |
| `tests/test_geometria.py` | Geometría y validación de V (F2b) |
| `tests/test_co2.py` | Límites de presión del CO₂ (F1) |
| `tests/test_tendencias.py` | Tendencias con U, aislación perfecta y BOR de un tanque de barco |

**Notas de literatura (`notas/`)**
| Archivo | Contenido |
|---|---|
| `notas/calc_BOR_seccion32.py` | Cálculo con CoolProp que respalda esa nota |

**Documentos y entorno**
| Archivo | Contenido |
|---|---|
| `README.md` | Presentación, ejecución y estructura (reemplaza el README original de CryoEvap) |
| `modelo.md`, `metodos.md`, `resultados.md` | Modelo, métodos numéricos y resultados |
| `MODIFICACIONES.md` | Este documento |
| `environment.yml`, `requirements.txt` | Entorno reproducible |
| `pytest.ini` | Configuración de pytest |

Las figuras de `figs/` las generan los scripts anteriores; la tabla de figuras del [README](README.md) indica el comando de cada una.

## d) Cómo ver la diferencia

```bash
git diff cryoevap-original -- cryoevap/
```

La etiqueta `cryoevap-original` apunta al primer commit de este repositorio, que es el código de partida sin cambios.
