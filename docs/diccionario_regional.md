# Diccionario de datos regionales SENAMHI

## Fuente de informacion

Observatorio Nacional del Tiempo, Agua y Clima:
https://observatorio.senamhi.gob.pe/

Servicio utilizado:
https://servicios.senamhi.gob.pe/api/station/stations

## Cobertura

- Periodo: enero de 2023 a diciembre de 2024.
- Frecuencia: mensual.
- Cobertura: 24 departamentos del Peru.
- Una estacion meteorologica seleccionada por departamento.
- Callao se incluye sin mediciones disponibles.
- Total: 600 filas.

## Archivo principal

data/processed/clima_regional_senamhi.csv

| Variable | Descripcion |
|---|---|
| anio_mes | Periodo en formato AAAA-MM |
| departamento | Departamento de la estacion |
| tmax_c | Promedio mensual de temperaturas maximas diarias en Celsius |
| tmin_c | Promedio mensual de temperaturas minimas diarias en Celsius |
| precip_mm | Precipitacion acumulada mensual en milimetros |
| humedad_pct | Humedad relativa promedio mensual |
| n_estaciones | Numero de estaciones con registros |
| n_estaciones_tmax | Estaciones con temperatura maxima valida |
| n_estaciones_tmin | Estaciones con temperatura minima valida |
| n_estaciones_precip | Estaciones con precipitacion valida |
| n_estaciones_humedad | Estaciones con humedad valida |

## Metodologia

1. Extraccion mediante requests.
2. Almacenamiento local mediante archivos CSV.
3. Procesamiento y agrupacion mensual con pandas.
4. Temperatura y humedad: minimo 80% de dias validos.
5. Precipitacion: se requiere el mes completo.
6. Las trazas T se aproximan mediante 0.05 mm.
7. Los datos faltantes se conservan como NaN.
8. Integracion con NOAA e IGP mediante anio_mes.

## Comparacion interanual

Archivo:
data/processed/comparacion_climatica_2024_2023.csv

- dif_tmax_c: diferencia de temperatura maxima.
- dif_tmin_c: diferencia de temperatura minima.
- dif_precip_mm: diferencia de precipitacion.

Las diferencias se calculan restando el valor de 2023
al valor del mismo mes de 2024.

## Reproduccion

Los programas de reconstruccion requieren:

- data/raw/senamhi/disponibilidad_historica.csv
- data/raw/senamhi/cache/
- etl/ingesta_regional.py

Ejecutar con los datos locales disponibles:

python reconstruir_regional.py

Actualizar el archivo principal con el CSV reconstruido
y ejecutar:

python comparacion_climatica.py

## Limitaciones

- Una estacion no representa todo un departamento.
- Los datos originales pueden contener errores de medicion.
- Los criterios de completitud son decisiones del proyecto.
- Las trazas son aproximaciones, no mediciones exactas.
- Las diferencias interanuales no son anomalias climatologicas.
- No se puede establecer causalidad solamente con estas diferencias.
- Pendiente confirmar condiciones de redistribucion de SENAMHI.
- Pendiente incorporar una referencia climatologica adecuada.

## Aviso oficial del Observatorio SENAMHI

- Fecha de consulta: 08/12/2026.
- Los datos se proporcionan sin control de calidad.
- Su uso es responsabilidad de quien los descarga.
- S/D significa sin datos.
- T significa precipitacion menor de 0.1 mm/dia.
- El proyecto aproxima las trazas a 0.05 mm.
- Fuente: https://observatorio.senamhi.gob.pe/

## Alcance definitivo del analisis regional

El periodo de estudio comprende enero de 2023 a diciembre de 2024.

Se utilizaron 24 estaciones meteorologicas, una por cada
departamento con disponibilidad de datos. Callao se conserva
en la estructura de la base, pero no presenta mediciones.

Las estaciones utilizadas se encuentran identificadas en:
data/config/estaciones_senamhi.csv

La comparacion climatica se realiza mediante diferencias
interanuales entre el mismo mes de 2024 y 2023.

Diferencia = valor de 2024 - valor de 2023.

Estas diferencias no constituyen anomalias climatologicas
respecto a una normal historica.

## Validacion final

- 600 registros regionales.
- 300 registros de comparacion interanual.
- 24 meses de estudio.
- Sin duplicados por departamento y periodo.
- 100% de coincidencia temporal con NOAA e IGP.
- 277 diferencias validas de temperatura maxima.
- 274 diferencias validas de temperatura minima.
- 240 diferencias validas de precipitacion.

## Reproduccion del analisis

Desde la raiz del repositorio:

python comparacion_climatica.py
python validar_regional.py
python -m unittest discover -s tests

La comparacion puede reproducirse sin nuevas consultas a SENAMHI.
La reconstruccion desde datos diarios requiere la cache local.

## Limitaciones

Una estacion no representa necesariamente todo el departamento.
Los datos faltantes se conservan sin imputacion.
El analisis es exploratorio y no demuestra causalidad.
No se dispone de una normal climatologica historica.
El permiso de publicacion publica de los datos no ha sido confirmado.


## Clasificacion por regiones naturales

El archivo data/config/estaciones_senamhi.csv contiene
las 24 estaciones utilizadas, sus identificadores,
coordenadas, altitud y region natural.

Distribucion:
- Costa: 5 estaciones.
- Sierra: 13 estaciones.
- Selva: 6 estaciones.

La clasificacion se asigno individualmente considerando
la ubicacion geografica, altitud y contexto territorial
de cada estacion, no solamente su departamento.

Es una clasificacion operativa aproximada, no validada
mediante cartografia oficial de regiones naturales.

Callao no tiene estacion seleccionada ni mediciones.

## Cobertura efectiva de las observaciones

El archivo cobertura_regional_senamhi.csv se genera
ejecutando python cobertura_regional.py.

De las 600 combinaciones departamento-mes:
- 563 tienen temperatura maxima valida.
- 560 tienen temperatura minima valida.
- 516 tienen precipitacion valida.
- 562 tienen humedad relativa valida.

Apurimac tiene 15 meses con registros y 14 meses
con precipitacion valida.

Ayacucho tiene 23 meses con registros.
Callao no tiene observaciones.
Amazonas tiene 7 meses con precipitacion valida.

Los valores NaN representan datos faltantes y no
deben interpretarse como precipitacion de 0 mm.

La cantidad de estaciones por region natural es
desigual. Los resultados describen las estaciones
seleccionadas y no necesariamente toda la region.

