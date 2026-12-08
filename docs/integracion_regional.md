# Datos para el dashboard regional

Desde la raíz del proyecto, ejecutar en Git Bash:

```bash
python -m pip install -r requirements.txt
python etl/integracion_datos.py
python -m unittest discover -s tests
```

La aplicación puede leer directamente `data/processed/dataset_peru_elnino.csv` con pandas. Cada fila corresponde a un departamento y mes. Las observaciones corresponden a la estación seleccionada en cada departamento.

| Uso | Columnas y criterio |
|---|---|
| Filtros | `anio_mes`, `departamento`, `region_natural`, `estacion`, `stationId`. Callao conserva 24 filas sin estación. |
| Clima | `precip_mm` es el total mensual. `tmax_c` y `tmin_c` son promedios mensuales de máximas y mínimas diarias. Los valores vacíos indican datos insuficientes. |
| Océano | `icen`, `oni`, `anom_nino12` y `alisi_promedio_pacifico` se repiten por departamento para el mismo mes. Para graficar la serie oceánica usar una fila por mes. |
| Comparación | `dif_precip_mm`, `dif_tmax_c` y `dif_tmin_c` restan al mes de 2024 el mismo mes de 2023 en el departamento. |
| Clasificación | `variacion_precip_pct` divide la diferencia de lluvia por la referencia de 2023 y multiplica por 100. Requiere al menos 10 mm de referencia y ambas observaciones. `categoria_precipitacion` distingue aumento de al menos 20 %, caída de al menos 20 %, valores intermedios y casos sin comparación. |

Los umbrales son criterios descriptivos del equipo para comparar dos años. Para diagnosticar sequía o validar predicciones se requiere una referencia histórica más larga. Al resumir por región, indicar cuántas estaciones aportaron observaciones. Una media entre estaciones describe esa muestra.
