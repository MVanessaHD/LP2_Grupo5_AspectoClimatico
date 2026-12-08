<div align="center">

<img src="images/logo_UNALM.png" alt="Logo UNALM" width="130">

# 🌊 Impacto Climático del Fenómeno El Niño por Departamentos del Perú

**Pipeline ETL en Python · Integración de Datos Climáticos · Análisis Regional y Visualización**

*Universidad Nacional Agraria La Molina*  
*Facultad de Economía y Planificación · Departamento Académico de Estadística e Informática*

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Datos-Pandas-150458?logo=pandas&logoColor=white)
![ETL](https://img.shields.io/badge/Arquitectura-Pipeline%20ETL-006432)
![GitHub Flow](https://img.shields.io/badge/Flujo-GitHub%20Flow-181717?logo=github&logoColor=white)
![Curso](https://img.shields.io/badge/Curso-Lenguaje%20de%20Programaci%C3%B3n%20II-orange)
![Ciclo](https://img.shields.io/badge/Ciclo-2026--II-blue)

**Grupo 5 · La Molina, Lima, Perú**

</div>

---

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

---

## 🎯 Descripción del proyecto

Este proyecto implementa un **flujo automatizado de extracción, depuración, integración y análisis de datos (ETL)** para cuantificar y comparar el **impacto climático del Fenómeno El Niño en los 24 departamentos del Perú y la Provincia Constitucional del Callao**.

A partir de indicadores oceánicos y atmosféricos históricos (anomalías térmicas y vientos alisios) cruzados con registros meteorológicos territoriales de 2023 y 2024, el sistema permite analizar cómo varían las precipitaciones y temperaturas en cada región durante la evolución y disipación de un episodio de El Niño.

### Objetivos

* 🌐 **Automatizar la adquisición de datos** desde múltiples portales científicos y meteorológicos oficiales (NOAA, IGP y SENAMHI).
* 🧹 **Depurar e integrar series espacio-temporales**, vinculando indicadores macro del Pacífico con variables climáticas por departamento y periodo (`anio_mes`).
* 📊 **Cuantificar el impacto territorial**, clasificando variaciones interanuales (exceso relativo de lluvias, déficit relativo de lluvias, variaciones térmicas) y presentándolas en un cuaderno reproducible.
* 🌿 **Colaborar mediante GitHub Flow**, desarrollando cada etapa del pipeline en ramas independientes integradas vía *Pull Requests* con pruebas unitarias automatizadas.

---

## 🛰️ Fuentes de información

| Fuente | Institución | Variables extraídas | Granularidad |
| :--- | :--- | :--- | :--- |
| [**NOAA CPC**](https://www.cpc.ncep.noaa.gov/data/indices/) | National Oceanic and Atmospheric Administration | Índices históricos de vientos alisios a 850 mb (`wpac850`, `cpac850`, `epac850`), TSM en regiones Niño (`Niño 1+2`, `Niño 3.4`) y ONI. | Mensual (1950–2026) |
| [**IGP**](http://met.igp.gob.pe/variabclim/indices.html) | Instituto Geofísico del Perú | Índice Costero El Niño (ICEN) y clasificación oficial ENFEN de magnitud térmica costera. | Mensual (Costa peruana) |
| [**SENAMHI**](https://observatorio.senamhi.gob.pe) | Servicio Nacional de Meteorología e Hidrología del Perú | Registros mensuales de precipitación acumulada, temperatura máxima, temperatura mínima y humedad relativa por departamento. | Mensual / Regional (2023–2024, 24 deptos. + Callao) |

---

## 👥 Equipo de trabajo y roles

| N° | Integrante | Usuario GitHub | Rol en el pipeline ETL |
| :-: | :--- | :---: | :--- |
| 1 | Alva Aquino, Brian | `@blolchevere-ctrl` | Extracción y estructuración de índices oceánicos/atmosféricos (NOAA + IGP) |
| 2 | Chavez Cuzcano, Victor Javier | `@jchest771-stack` | Extracción, validación y estructuración de variables climáticas por departamento (SENAMHI) |
| 3 | Meza Asto, Angel David | `@AngelMol0810` | Limpieza, estandarización e integración espacio-temporal (`merge` de fuentes) |
| 4 | Huamaní Diestra, Miriam Vanessa | `@MVanessaHD` | Análisis comparativo regional en Jupyter Notebook, visualizaciones y documentación |

**Docente:** Vargas Paredes, Ana Cecilia

---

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
        E1[etl/ingesta_oceanica.py]
        E2[etl/ingesta_regional.py]
        E3{{etl/integracion_datos.py\nCruce por anio_mes y depto}}
    end

    subgraph Salida["3. Producto Analítico"]
        D1[(dataset_peru_elnino.csv)]
        A1[📊 analisis_exploratorio.ipynb\nComparación por departamentos]
    end

    F1 & F2 --> E1
    F3 --> E2
    E1 & E2 --> E3
    E3 --> D1
    D1 --> A1
```

### Módulos del sistema

| Módulo | Responsabilidad | Entrada | Salida |
| :--- | :--- | :--- | :--- |
| `etl/ingesta_oceanica.py` | Descarga y parseo de series históricas de NOAA e IGP. | URLs / Archivos CPC e IGP | `data/processed/indicadores_oceanicos_noaa_igp.csv` |
| `etl/ingesta_regional.py` | Extracción y agregación mensual de estaciones SENAMHI. | API Observatorio SENAMHI | `data/processed/clima_regional_senamhi.csv` |
| `etl/integracion_datos.py` | Limpieza de nulos, homologación y cruce (`merge`). | CSVs en `data/processed/` | `data/processed/dataset_peru_elnino.csv` |
| `analisis_exploratorio.ipynb` | Análisis estadístico comparativo y generación de gráficos. | `dataset_peru_elnino.csv` | Tablas y figuras en `images/` |

---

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
├── cobertura_regional.py                     # Cálculo de cobertura de observaciones por región
├── comparacion_climatica.py                    # Cálculo de diferencias interanuales 2024 vs. 2023
├── descarga_prioritaria.py                     # Script de descarga controlada desde SENAMHI
├── reconstruir_regional.py                     # Reconstrucción desde caché local sin internet
├── validar_regional.py                         # Verificación de consistencia de tablas regionales
├── analisis_exploratorio.ipynb                 # Cuaderno principal de análisis y visualización
├── requirements.txt                            # Dependencias del proyecto en Python
└── README.md                                   # Documentación general del repositorio
```

---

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
    commit id: "feat: analisis y graficos"
    checkout main
    merge feature/app-regional id: "PR #4"
```

### Distribución de ramas

| Integrante | Rama de trabajo | Archivos principales |
| :--- | :--- | :--- |
| **Integrante 1** (`@blolchevere-ctrl`) | `feature/ingesta-noaa-igp` | `etl/ingesta_oceanica.py`, `etl/resumen_eventos_historicos.py`, `tests/test_ingesta_oceanica.py` |
| **Integrante 2** (`@jchest771-stack`) | `feature/ingesta-senamhi` | `etl/ingesta_regional.py`, `comparacion_climatica.py`, `cobertura_regional.py`, `tests/test_ingesta_regional.py` |
| **Integrante 3** (`@AngelMol0810`) | `feature/etl-integracion` | `etl/integracion_datos.py`, `tests/test_integracion_datos.py` |
| **Integrante 4** (`@MVanessaHD`) | `feature/app-regional` | `analisis_exploratorio.ipynb`, `images/*.png`, `README.md` |

---

## 🚀 Instalación y ejecución

### 1. Clonar el repositorio e instalar dependencias

Desde la raíz del proyecto en Git Bash o terminal, instala las librerías listadas en `requirements.txt`:

```bash
git clone https://github.com/MVanessaHD/LP2_Grupo5_AspectoClimatico.git
cd LP2_Grupo5_AspectoClimatico
pip install -r requirements.txt
```

### 2. Reproducir cálculos, integración y pruebas (sin nuevas descargas)

El repositorio ya incluye los archivos procesados en `data/processed/`, por lo que puedes verificar toda la comparación interanual, el cruce de fuentes y las pruebas automatizadas sin volver a consultar las APIs externas:

```bash
# Generar tablas de comparación interanual y cobertura
python comparacion_climatica.py
python cobertura_regional.py

# Ejecutar el cruce maestro (NOAA + IGP + SENAMHI)
python etl/integracion_datos.py

# Validar consistencia de tablas y correr las pruebas unitarias
python validar_regional.py
python -m unittest discover -s tests
```

### 3. Ejecutar el análisis regional en Jupyter Notebook

Para visualizar las tablas comparativas y generar los gráficos por departamento y región natural:

```bash
jupyter notebook analisis_exploratorio.ipynb
```

### 4. Reconstrucción completa desde fuentes o caché local (opcional)

* **Desde internet (APIs de NOAA, IGP y SENAMHI):**
  ```bash
  python etl/ingesta_oceanica.py
  python descarga_prioritaria.py
  python etl/integracion_datos.py
  ```
* **Desde caché local sin conexión (requiere registros diarios en `data/raw/senamhi/cache/`):**
  ```bash
  python reconstruir_regional.py
  ```

---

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

<div align="center">

**Universidad Nacional Agraria La Molina** · Lenguaje de Programación II · Grupo 5 · 2026-II

</div>
