<div align="center">

<img src="images/logo_UNALM.png" alt="Logo UNALM" width="130">

# 🌊 Impacto Climático del Fenómeno El Niño por Departamentos del Perú

**Pipeline ETL en Python · Integración de Datos Climáticos · Análisis Regional y Dashboard**

*Universidad Nacional Agraria La Molina*

*Facultad de Economía y Planificación · Departamento Académico de Estadística e Informática*

**Grupo 5 · La Molina, Lima, Perú**

</div>

## 📑 Contenido

1. [Descripción del proyecto](#-descripción-del-proyecto)

2. [Fuentes de información](#-fuentes-de-información)

3. [Equipo de trabajo y roles](#-equipo-de-trabajo-y-roles)

4. [Arquitectura del pipeline ETL](#-arquitectura-del-pipeline-etl)

5. [Estructura del repositorio](#-estructura-del-repositorio)

6. [Flujo de trabajo en GitHub (GitHub Flow)](#-flujo-de-trabajo-en-github-github-flow)

7. [Instalación y ejecución](#-instalación-y-ejecución)

8. [Resultados y visualización regional](#-resultados-y-visualización-regional)

9. [Conclusiones](#-conclusiones)

## 🎯 Descripción del proyecto

Este proyecto implementa un **flujo automatizado de extracción, depuración, integración y análisis de datos (ETL)** para cuantificar y comparar el **impacto climático del Fenómeno El Niño en los 24 departamentos del Perú y la Provincia Constitucional del Callao**.

A partir de indicadores oceánicos y atmosféricos históricos (anomalías térmicas y vientos alisios) cruzados con registros meteorológicos territoriales, el sistema permite analizar cómo varían las precipitaciones y temperaturas en cada región durante episodios históricos de El Niño.

### Objetivos

* 🌐 **Automatizar la adquisición de datos** desde múltiples portales científicos y meteorológicos oficiales (NOAA, IGP y SENAMHI).

* 🧹 **Depurar e integrar series espacio-temporales**, vinculando indicadores macro del Pacífico con variables climáticas por departamento y periodo (`año_mes`).

* 📊 **Cuantificar el impacto territorial**, clasificando anomalías regionales (exceso de lluvias, déficit hídrico/sequía, variaciones térmicas) y presentándolas en una vista interactiva.

* 🌿 **Colaborar mediante GitHub Flow**, desarrollando cada etapa del pipeline en ramas independientes integradas vía *Pull Requests*.

## 🛰️ Fuentes de información

| Fuente | Institución | Variables extraídas | Granularidad | 
| ----- | ----- | ----- | ----- | 
| [**NOAA CPC**](https://www.cpc.ncep.noaa.gov/data/indices/) | National Oceanic and Atmospheric Administration | Índices históricos de vientos alisios (zonal wind), TSM en regiones Niño (Niño 1+2, Niño 3.4) y ONI. | Mensual (Serie histórica) | 
| [**IGP**](http://met.igp.gob.pe/variabclim/indices.html) | Instituto Geofísico del Perú | Índice Costero El Niño (ICEN) e índices E y C para monitoreo de El Niño costero. | Mensual (Costa peruana) | 
| [**SENAMHI**](https://observatorio.senamhi.gob.pe) | Servicio Nacional de Meteorología e Hidrología del Perú | Registros y anomalías de precipitación y temperatura máxima/mínima por departamento. | Mensual / Regional (24 deptos. + Callao) | 

## 👥 Equipo de trabajo y roles

| N° | Integrante | Usuario GitHub | Rol en el pipeline ETL | 
| ----- | ----- | ----- | ----- | 
| 1 | Alva Aquino, Brian | `@blolchevere-ctrl` | Extracción y estructuración de índices oceánicos/atmosféricos (NOAA + IGP) | 
| 2 | Chavez Cuzcano, Victor Javier | `@jchest771-stack` | Extracción y estructuración de variables climáticas por departamento (SENAMHI) | 
| 3 | Meza Asto, Angel David | `@AngelMol0810` | Limpieza, estandarización e integración espacio-temporal (`merge` de fuentes) | 
| 4 | Huamaní Diestra, Miriam Vanessa | `@MVanessaHD` | Análisis comparativo regional, aplicación/dashboard interactivo y documentación | 

**Docente:** Vargas Paredes, Ana Cecilia

## 🏗️ Arquitectura del pipeline ETL

### Flujo de procesamiento

```mermaid
flowchart LR
    subgraph Fuentes["1. Fuentes Oficiales"]
        F1[🌐 NOAA CPC\nVientos alisios y TSM]
        F2[🌊 IGP\nÍndice Costero ICEN]
        F3[🌦️ SENAMHI\nClima por departamento]
    end

    subgraph ETL["2. Extracción, Limpieza e Integración"]
        E1[ingesta_oceanica.py]
        E2[ingesta_regional.py]
        E3{{integracion_datos.py\nCruce por anio_mes y depto}}
    end

    subgraph Salida["3. Producto Analítico"]
        D1[(dataset_peru_elnino.csv)]
        A1[📊 Análisis y App Regional\nComparación por departamentos]
    end

    F1 & F2 --> E1
    F3 --> E2
    E1 & E2 --> E3
    E3 --> D1
    D1 --> A1

```

### Módulos del sistema

| Módulo | Responsabilidad | Entrada | Salida | 
| ----- | ----- | ----- | ----- | 
| `etl/ingesta_oceanica.py` | Descarga y parseo de series históricas de NOAA e IGP. | URLs / Archivos CPC e IGP | `data/raw/oceanico_mensual.csv` | 
| `etl/ingesta_regional.py` | Extracción y estructuración de datos departamentales de SENAMHI. | Portal Observatorio SENAMHI | `data/raw/senamhi_departamentos.csv` | 
| `etl/integracion_datos.py` | Limpieza de nulos, homologación de departamentos y cruce (`merge`). | CSVs crudos en `data/raw/` | `data/processed/dataset_peru_elnino.csv` | 
| `app/dashboard_regiones.py` | Visualización interactiva por departamento y evento histórico. | `dataset_peru_elnino.csv` | Interfaz web / Reporte analítico | 

## 📁 Estructura del repositorio

## 📁 Estructura del repositorio

```text
LP2_Grupo5_AspectoClimatico/
├── data/
│   ├── config/
│   │   └── estaciones_senamhi.csv              # Catálogo de las 24 estaciones y región natural
│   ├── raw/                                    # Datos crudos de NOAA, IGP y caché local de SENAMHI
│   └── processed/
│       ├── indicadores_oceanicos_noaa_igp.csv  # Serie mensual oceánica y de vientos alisios
│       ├── clima_regional_senamhi.csv          # Series mensuales departamentales (2023–2024)
│       ├── comparacion_climatica_2024_2023.csv # Diferencias interanuales por departamento y mes
│       ├── cobertura_regional_senamhi.csv      # Porcentaje de disponibilidad de datos por región
│       └── dataset_peru_elnino.csv             # Dataset maestro integrado para el análisis
├── docs/
│   ├── diccionario_oceanico.md                 # Documentación de variables NOAA + IGP
│   ├── diccionario_regional.md                 # Metodología y variables regionales SENAMHI
│   └── integracion_regional.md                 # Guía de columnas y reglas de clasificación
├── etl/
│   ├── ingesta_oceanica.py                     # Extracción de vientos alisios, ONI e ICEN
│   ├── ingesta_regional.py                     # Extracción y agregación mensual SENAMHI
│   ├── integracion_datos.py                    # Cruce espacio-temporal y categorización
│   └── resumen_eventos_historicos.py           # Comparativo de picos históricos de El Niño
├── images/
│   ├── logo_UNALM.png                          # Logo institucional de la portada
│   ├── evolucion_oceanica_2023_2024.png        # Gráfico de ICEN, ONI y vientos alisios
│   ├── impacto_departamentos_2024_2023.png     # Ranking departamental de lluvia y temperatura
│   └── categorias_region_natural.png           # Distribución de impacto por región natural
├── tests/
│   ├── test_ingesta_oceanica.py                # Pruebas unitarias del módulo NOAA + IGP
│   ├── test_ingesta_regional.py                # Pruebas unitarias del módulo SENAMHI
│   └── test_integracion_datos.py               # Pruebas de integridad del dataset final
├── clasificar_estaciones.py                    # Asignación de región natural (Costa, Sierra, Selva)
├── cobertura_regional.py                       # Cálculo de cobertura de observaciones por región
├── comparacion_climatica.py                    # Cálculo de diferencias interanuales 2024 vs. 2023
├── descarga_prioritaria.py                     # Script de descarga controlada desde SENAMHI
├── reconstruir_regional.py                     # Reconstrucción desde caché local sin internet
├── validar_regional.py                         # Verificación de consistencia de tablas regionales
├── analisis_exploratorio.ipynb                 # Cuaderno principal de análisis y visualización
├── requirements.txt                            # Dependencias del proyecto en Python
└── README.md                                   # Documentación general del repositorio

```

## 🌿 Flujo de trabajo en GitHub (GitHub Flow)

Cada etapa del pipeline se desarrolla en su propia rama para evitar conflictos de código y mantener trazabilidad individual:

```mermaid
gitGraph
    commit id: "init: estructura + README"
    branch feature/ingesta-noaa-igp
    commit id: "feat: ingesta NOAA e IGP"
    checkout main
    branch feature/ingesta-senamhi
    commit id: "feat: ingesta SENAMHI"
    checkout main
    branch feature/etl-integracion
    commit id: "feat: limpieza y merge"
    checkout main
    merge feature/ingesta-noaa-igp id: "PR #1"
    merge feature/ingesta-senamhi id: "PR #2"
    merge feature/etl-integracion id: "PR #3"
    branch feature/app-regional
    commit id: "feat: analisis y dashboard"
    checkout main
    merge feature/app-regional id: "PR #4"

```

### Distribución de ramas

| Integrante | Rama de trabajo | Archivos principales | 
| ----- | ----- | ----- | 
| **Integrante 1** (`@blolchevere-ctrl`) | `feature/ingesta-noaa-igp` | `etl/ingesta_oceanica.py` | 
| **Integrante 2** (`@jchest771-stack`) | `feature/ingesta-senamhi` | `etl/ingesta_regional.py` | 
| **Integrante 3** (`@AngelMol0810`) | `feature/etl-integracion` | `etl/integracion_datos.py` | 
| **Integrante 4** (`@MVanessaHD`) | `feature/app-regional` | `app/dashboard_regiones.py`, `analisis_exploratorio.ipynb`, `README.md` | 

## 🚀 Instalación y ejecución

```
# 1. Clonar el repositorio (reemplaza con la URL real de tu repositorio)
git clone https://github.com/MVanessaHD/LP2_Grupo5_AspectoClimatico.git
cd LP2_Grupo5_AspectoClimatico

# 2. Instalar dependencias
pip install pandas requests beautifulsoup4 plotly dash

# 3. Ejecutar el pipeline ETL (en orden)
python etl/ingesta_oceanica.py
python etl/ingesta_regional.py
python etl/integracion_datos.py

# 4. Iniciar la aplicación regional
python app/dashboard_regiones.py

```

## 📊 Resultados y visualización regional

El pipeline consolidó **600 registros mensuales** (enero de 2023 a diciembre de 2024) para los **24 departamentos y el Callao**, logrando un **100 % de coincidencia temporal** con las series de NOAA e IGP, cero duplicados y **9 pruebas unitarias aprobadas**. De las 600 combinaciones departamento-mes, se obtuvieron **563 registros válidos** de temperatura máxima, **560** de temperatura mínima y **516** de precipitación acumulada (Callao se conserva en la estructura sin estación asignada).

### 1. Evolución de índices oceánicos y vientos alisios (NOAA + IGP)

<div align="center">
  <img src="images/evolucion_oceanica_2023_2024.png" alt="Evolución Oceánica 2023-2024" width="820">
</div>

* **Desfase entre el calentamiento costero y el Pacífico Central:** El Índice Costero El Niño (**ICEN**, IGP) superó el umbral de evento débil (`+0.4 °C`) desde febrero de 2023 y escaló rápidamente hasta superar el umbral fuerte (`+1.7 °C`) entre abril y noviembre de 2023, alcanzando su pico máximo en **julio–agosto de 2023 (`~+2.9 °C`)**. En contraste, el índice **ONI** (NOAA, Niño 3.4) mostró un desarrollo más gradual y alcanzó su máximo recién en **noviembre–diciembre de 2023 (`~+2.0 °C`)**.
* **Debilitamiento y recuperación de los vientos alisios:** El índice promedio de vientos alisios a 850 mb descendió desde `10.0` (enero de 2023) hasta sus valores mínimos de **`3.4 – 3.6` en octubre–noviembre de 2023**, coincidiendo con la fase madura del calentamiento en el Pacífico Central. Durante 2024, el ICEN descendió hasta valores negativos (`~-1.0 °C` en junio de 2024) mientras los vientos alisios recuperaron intensidad (`8.9 – 10.0` en el segundo semestre).

---

### 2. Variación interanual de precipitación y temperatura por departamento (2024 vs. 2023)

<div align="center">
  <img src="images/impacto_departamentos_2024_2023.png" alt="Impacto por Departamentos" width="850">
</div>

* **Contraste en precipitaciones (`dif_precip_mm`):** Al comparar el promedio mensual de 2024 frente a 2023, la costa norte y la sierra norte registraron las mayores reducciones de lluvia tras el retiro de El Niño Costero de 2023, destacando **Tumbes (`-60 mm/mes`)**, **Cajamarca (`-59 mm/mes`)**, **Lambayeque (`-49 mm/mes`)** y **La Libertad (`-44 mm/mes`)**, junto con reducciones en la selva centro-sur (**Madre de Dios `-47 mm/mes`**, **Ucayali `-39 mm/mes`**, **San Martín `-36 mm/mes`**). Por el contrario, se observaron fuertes incrementos en la selva norte (**Loreto `+98 mm/mes`**, **Amazonas `+41 mm/mes`**) y una recuperación hídrica en la sierra centro-sur (**Huancavelica `+29 mm/mes`**, **Puno `+27 mm/mes`**).
* **Comportamiento térmico (`dif_tmax_c`):** Mientras **20 de los 24 departamentos** evaluados presentaron temperaturas máximas promedio más altas en 2024 que en 2023 —encabezados por **Tumbes (`+1.35 °C`)**, **San Martín (`+0.84 °C`)** y **Cajamarca (`+0.84 °C`)**—, únicamente cuatro departamentos costeros mostraron un enfriamiento diurno asociado a la normalización térmica del mar: **Lima (`-1.75 °C`)**, **Ica (`-1.75 °C`)**, **Piura (`-1.16 °C`)** y **Áncash (`-0.23 °C`)**.

---

### 3. Clasificación de cambios de precipitación por región natural

<div align="center">
  <img src="images/categorias_region_natural.png" alt="Categorías por Región Natural" width="750">
</div>

* **Predominio del déficit relativo frente a 2023:** Entre los meses-departamento con comparación válida (referencia `2023 >= 10 mm`), la categoría **`Déficit relativo de lluvias`** (caída $\ge 20\%$) supera al **`Exceso relativo de lluvias`** (aumento $\ge 20\%$) en las tres regiones naturales: **Sierra** (41 frente a 33 casos en 13 estaciones), **Selva** (23 frente a 15 casos en 6 estaciones) y **Costa** (12 frente a 3 casos en 5 estaciones).
* **Peso de los meses secos y datos faltantes (`Sin comparación`):** En la **Costa**, aproximadamente el **75 %** de los meses-departamento cae en `Sin comparación` debido a que los meses secos de 2023 no superan el umbral mínimo de `10 mm` exigido para calcular variaciones porcentuales sin distorsiones, sumado a vacíos puntuales en los registros diarios de SENAMHI.

---

## ✅ Conclusiones

1. **Asincronía oceánica con impacto territorial diferenciado:** El calentamiento anómalo frente al litoral peruano (`ICEN`) precedió en casi cuatro meses al pico del Pacífico Central (`ONI`), explicando por qué el mayor exceso de lluvias en la costa norte ocurrió en 2023 y su disipación en 2024 generó caídas interanuales de hasta `-60 mm/mes` en Tumbes y `-49 mm/mes` en Lambayeque.
2. **Compensación hídrica en la sierra sur y contraste amazónico:** Mientras el norte costero redujo sus lluvias en 2024, departamentos altoandinos como **Puno (`+27 mm/mes`)** y **Huancavelica (`+29 mm/mes`)** revirtieron el déficit hídrico registrado durante 2023, evidenciando el comportamiento opuesto que El Niño induce entre la costa norte y el altiplano sur.
3. **Enfriamiento costero frente a persistencia cálida en el interior:** La transición del `ICEN` hacia condiciones neutras/frías en 2024 redujo de inmediato las temperaturas máximas en **Lima (`-1.75 °C`)**, **Ica (`-1.75 °C`)** y **Piura (`-1.16 °C`)**, mientras que la selva y la sierra mantuvieron promedios térmicos superiores al año previo.
4. **Reproducibilidad y calidad del flujo ETL:** La integración automatizada de NOAA, IGP y SENAMHI mediante llaves estandarizadas (`anio_mes`, `departamento`), respaldo en caché local y pruebas unitarias (`unittest`) garantiza un dataset auditado y reproducible sin depender de consultas en vivo.

### ⚠️ Alcance y limitaciones metodológicas

* **Representatividad muestral:** Cada departamento está representado por una estación meteorológica seleccionada en SENAMHI (5 en Costa, 13 en Sierra y 6 en Selva; Callao no cuenta con estación), por lo que los promedios describen dicha muestra y no la totalidad territorial de cada región.
* **Diferencias interanuales vs. anomalías climatológicas:** Las variaciones calculadas comparan 2024 contra 2023 (`valor_2024 - valor_2023`) y no respecto a una normal climatológica histórica de 30 años; los valores faltantes (`NaN`) se conservan sin imputación y las trazas (`T`) se aproximan a `0.05 mm`.

---

## Reproduccion del componente regional SENAMHI

### Datos utilizados

- Fuente: Observatorio SENAMHI.
- Periodo: enero de 2023 a diciembre de 2024.
- 24 estaciones meteorologicas.
- Costa: 5 estaciones.
- Sierra: 13 estaciones.
- Selva: 6 estaciones.

### Archivos principales

- data/config/estaciones_senamhi.csv
- data/processed/clima_regional_senamhi.csv
- etl/ingesta_regional.py
- docs/diccionario_regional.md

### Instrucciones de ejecucion

Desde la raiz del repositorio:

    pip install -r requirements.txt
    python comparacion_climatica.py
    python cobertura_regional.py
    python validar_regional.py
    python -m unittest discover -s tests

Estos comandos permiten reproducir el analisis desde
el CSV incluido en el repositorio, sin nuevas descargas.

Para reconstruir la base desde los registros diarios
originales almacenados en cache:

    python reconstruir_regional.py

La reconstruccion requiere los archivos diarios locales.

### Resultados de validacion

- 600 registros regionales.
- 300 comparaciones interanuales.
- 516 registros con precipitacion valida.
- 100% de coincidencia temporal con NOAA e IGP.
- Sin duplicados.
- 9 pruebas automatizadas aprobadas.

La reproduccion del analisis fue comprobada desde
una copia limpia del repositorio.

### Limitaciones

- Callao no presenta observaciones.
- Una estacion no representa todo un departamento.
- La clasificacion geografica es aproximada.
- Los datos faltantes no se reemplazan por cero.
- Se calculan diferencias interanuales, no anomalias
  climatologicas respecto a una normal historica.
- El permiso de publicacion publica de los datos
  no ha sido confirmado.

---

<div align="center">

**Universidad Nacional Agraria La Molina** · Lenguaje de Programación II · Grupo 5 · 2026-II

</div>
