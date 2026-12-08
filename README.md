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

```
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

```
impacto-elnino-peru/
├── data/
│   ├── raw/                        # Datos crudos descargados de NOAA, IGP y SENAMHI
│   └── processed/                  # Dataset limpio e integrado listo para análisis
├── etl/
│   ├── ingesta_oceanica.py         # Módulo 1: Extracción NOAA + IGP
│   ├── ingesta_regional.py         # Módulo 2: Extracción regional SENAMHI
│   └── integracion_datos.py        # Módulo 3: Depuración, cruce y clasificación
├── app/
│   └── dashboard_regiones.py       # Módulo 4: App interactiva por departamentos
├── images/
│   └── logo_UNALM.png              # Logo institucional
├── analisis_exploratorio.ipynb     # Notebook con análisis estadístico y pruebas
└── README.md                       # Documentación del proyecto

```

## 🌿 Flujo de trabajo en GitHub (GitHub Flow)

Cada etapa del pipeline se desarrolla en su propia rama para evitar conflictos de código y mantener trazabilidad individual:

```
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

*(Sección en actualización: aquí se incorporarán los hallazgos comparativos por departamento y las capturas de la aplicación interactiva una vez integrado el dataset final).*

## ✅ Conclusiones

*(Se completará tras el análisis comparativo de los episodios históricos de El Niño en los departamentos del Perú).*

**Universidad Nacional Agraria La Molina** · Lenguaje de Programación II · Grupo 5 · 2026-II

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

