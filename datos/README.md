# datos/

## Data_wang_merida.xlsx

Puntos digitalizados de la **Figura 12** de Wang y Mérida (2024): LH₂ en un tanque de 4,89 m³,
orientación vertical vs. horizontal, llenado inicial 30 %, q = 0,5 W/m², 101,3 kPa.

- Origen: repositorio de GitHub [felipehuerta17/CryoEvap](https://github.com/felipehuerta17/CryoEvap),
  rama `HorizontalTank`, commit `6d3506c`, archivo `data/Data_wang_merida.xlsx`. Copiado sin cambios el 07-12-2026.
  MD5: `3dc30892de22bea60fc0082813cf43de`.
- Las entradas del modelo y la lectura de las hojas siguen `notebooks/Wang_Merida.ipynb` del mismo repositorio y commit.
- Hojas usadas: `12a_T` (T del vapor; columnas de tiempo `t_Tl_h`, `t_Tv_vert_h`, `t_Tv_horiz_h`),
  `12b_LF` (llenado) y `12c_mL` (masa de líquido), ambas comunes a las dos orientaciones,
  `12d_dMLdt` (dm_L/dt) y `12e_BOG` (BOG). Las hojas `DatosExternos_*` no se usan.
- Son datos digitalizados de las curvas de **otro modelo** (Wang y Mérida), no mediciones: F4 es una
  comparación entre modelos, no una validación experimental.
- Referencia: Wang, Z. y Mérida, W. (2024). Thermal performance of cylindrical and spherical liquid hydrogen
  tanks. *Int. J. Hydrogen Energy* 53, 667. doi:10.1016/j.ijhydene.2023.11.287.
- Lo usa `scripts/F4_wang_merida.py`; leer el xlsx requiere `openpyxl`.
