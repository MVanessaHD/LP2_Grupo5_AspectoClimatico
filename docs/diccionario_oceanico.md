# Diccionario de Datos — Indicadores Oceánicos y Atmosféricos (NOAA + IGP)

Archivo de referencia: `data/processed/indicadores_oceanicos_noaa_igp.csv`  
Cobertura temporal: **1950-01 a 2026-12** (924 registros mensuales).

## Estructura de columnas

| Columna | Tipo | Fuente | Descripción técnica |
| :--- | :--- | :--- | :--- |
| `anio_mes` | `str` | Llave temporal | Periodo mensual en formato `YYYY-MM` para cruce (`merge`) con SENAMHI. |
| `anio`, `mes` | `int` | Derivada | Año y mes numéricos para filtros por temporada o evento histórico. |
| `icen` | `float` | IGP | Índice Costero El Niño (°C). Media móvil trimestral en la región Niño 1+2. |
| `categoria_icen` | `str` | IGP / ENFEN | Clasificación de magnitud térmica costera (`Débil`, `Moderado`, `Fuerte/Extraordinario`, `Neutra`, `La Niña`). |
| `oni` | `float` | NOAA CPC | *Oceanic Niño Index* (°C). Media móvil trimestral en la región Niño 3.4 (Pacífico Central). |
| `trimestre_oni` | `str` | NOAA CPC | Código de trimestre móvil asociado al índice ONI (`DJF`, `JFM`, ..., `NDJ`). |
| `sst_nino12` | `float` | NOAA CPC | Temperatura superficial del mar (°C) en la región Niño 1+2 (costa de Perú y Ecuador). |
| `anom_nino12` | `float` | NOAA CPC | Anomalía térmica mensual (°C) en Niño 1+2 respecto al promedio histórico. |
| `sst_nino34` | `float` | NOAA CPC | Temperatura superficial del mar (°C) en la región Niño 3.4. |
| `anom_nino34` | `float` | NOAA CPC | Anomalía térmica mensual (°C) en Niño 3.4. |
| `alisi_oeste_850` | `float` | NOAA CPC | Índice estandarizado de vientos alisios a 850 mb en el Pacífico Oeste (`wpac850`). |
| `alisi_centro_850` | `float` | NOAA CPC | Índice estandarizado de vientos alisios a 850 mb en el Pacífico Central (`cpac850`). |
| `alisi_este_850` | `float` | NOAA CPC | Índice estandarizado de vientos alisios a 850 mb en el Pacífico Este (`epac850`). |
| `alisi_promedio_pacifico` | `float` | Derivada | Promedio zonal de los tres transectos de vientos alisios; valores negativos indican debilitamiento. |

## Notas para la integración (Integrantes 3 y 4)
* **Valores `NaN` en los últimos meses de 2026:** Tanto `icen` como `oni` son promedios móviles de 3 meses, por lo que requieren el cierre del mes siguiente para calcularse. Los datos mensuales directos (`sst_nino12`, `anom_nino12` y vientos alisios) sí están disponibles hasta el último mes cerrado.