
"""Extraccion de datos meteorologicos del Observatorio SENAMHI."""

from pathlib import Path

import pandas as pd
import requests
import time

BASE_URL = "https://servicios.senamhi.gob.pe/api/station/stations"

RUTA_RAW = Path("data/raw/senamhi")

RUTA_CACHE = RUTA_RAW / "cache"
RUTA_PROCESADOS = Path("data/processed")

PERIODO_INICIO = "201701"
PERIODO_FIN = "202611"

DEPARTAMENTOS = {
    "01": "Amazonas",
    "02": "Ancash",
    "03": "Apurimac",
    "04": "Arequipa",
    "05": "Ayacucho",
    "06": "Cajamarca",
    "07": "Callao",
    "08": "Cusco",
    "09": "Huancavelica",
    "10": "Huanuco",
    "11": "Ica",
    "12": "Junin",
    "13": "La Libertad",
    "14": "Lambayeque",
    "15": "Lima",
    "16": "Loreto",
    "17": "Madre de Dios",
    "18": "Moquegua",
    "19": "Pasco",
    "20": "Piura",
    "21": "Puno",
    "22": "San Martin",
    "23": "Tacna",
    "24": "Tumbes",
    "25": "Ucayali",
}


def consultar_api(ruta):
    """Realiza una consulta y valida la respuesta."""

    respuesta = requests.get(
        f"{BASE_URL}/{ruta}",
        timeout=60
    )

    respuesta.raise_for_status()

    contenido = respuesta.json()

    if not contenido.get("status"):
        raise ValueError("SENAMHI devolvio una respuesta fallida")

    if "data" not in contenido:
        raise ValueError("La respuesta no contiene datos")

    return contenido["data"]


def obtener_estaciones():
    """Obtiene el catalogo de estaciones meteorologicas."""

    datos = consultar_api("actives")

    if not isinstance(datos, list) or not datos:
        raise ValueError("Catalogo vacio o formato inesperado")

    df = pd.DataFrame(datos)

    df = df[df["typeId"] == "M"].copy()

    df["departamento"] = df["departmentId"].map(
        DEPARTAMENTOS
    )

    columnas = [
        "stationId",
        "legacyStationId",
        "name",
        "departmentId",
        "departamento",
        "subTypeDescription",
        "categoryDescription",
        "latitude",
        "longitude",
        "altitude",
    ]

    df = df[columnas]

    return df


def seleccionar_estaciones(estaciones):
    """Selecciona estaciones candidatas para el analisis."""

    categorias = [
        "CLIMATOLOGICA ORDINARIA",
        "METEREOLOGICA AGRICOLA PRINCIPAL"
    ]

    seleccionadas = estaciones[
        estaciones["categoryDescription"].isin(categorias)
    ].copy()

    seleccionadas = seleccionadas.sort_values(
        ["departamento", "name", "stationId"]
    )

    return seleccionadas


def obtener_registros(codigo_estacion, periodo):
    """Descarga los registros diarios de una estacion."""

    url = (
        "https://servicios.senamhi.gob.pe/api/station/"
        f"stations/{codigo_estacion}/readings"
    )

    respuesta = requests.get(
        url,
        params={"period": periodo},
        timeout=60
    )

    respuesta.raise_for_status()

    contenido = respuesta.json()

    if contenido.get("status") is not True:
        raise ValueError("Respuesta incorrecta de SENAMHI")

    datos = contenido.get("data")

    if not isinstance(datos, dict):
        raise ValueError("Formato de datos inesperado")

    filas = []

    for registro in datos.get("readings", []):
        fila = {
            "stationId": codigo_estacion,
            "fecha": registro["date"]
        }

        for variable in registro["values"]:
            fila[variable["column"]] = variable["value"]

        filas.append(fila)

    return pd.DataFrame(filas)


def obtener_periodos(codigo_estacion):
    """Obtiene los meses disponibles de una estacion."""

    url = (
        "https://servicios.senamhi.gob.pe/api/station/"
        f"stations/{codigo_estacion}/periods"
    )

    respuesta = requests.get(url, timeout=60)
    respuesta.raise_for_status()

    contenido = respuesta.json()

    if contenido.get("status") is not True:
        raise ValueError("Respuesta incorrecta de SENAMHI")

    datos = contenido.get("data")

    if not isinstance(datos, list):
        raise ValueError("Formato de periodos inesperado")

    periodos = sorted(set(
        registro["id"] for registro in datos
    ))

    return periodos


def calcular_indicadores_mensuales(registros):
    """Transforma registros diarios en indicadores mensuales."""

    if registros.empty:
        return pd.DataFrame()

    df = registros.copy()

    df["fecha"] = pd.to_datetime(df["fecha"])
    df["anio_mes"] = df["fecha"].dt.strftime("%Y-%m")

    variables = [
        "TEMPERATURA_MAXIMA",
        "TEMPERATURA_MINIMA",
        "PRECIPITACION",
        "HUMEDAD_RELATIVA"
    ]

    # T: traza de precipitacion menor de 0.1 mm.
    # Se aproxima mediante el punto medio: 0.05 mm.
    if "PRECIPITACION" in df.columns:
        df["PRECIPITACION"] = df["PRECIPITACION"].replace(
            "T", 0.05
        )

    for variable in variables:
        if variable not in df.columns:
            df[variable] = float("nan")

        df[variable] = pd.to_numeric(
            df[variable], errors="coerce"
        )

    # Evitar contar dos veces una misma fecha
    df = df.drop_duplicates(
        subset=["stationId", "fecha"]
    )

    mensual = df.groupby(
        ["stationId", "anio_mes"]
    ).agg(
        tmax_c=("TEMPERATURA_MAXIMA", "mean"),
        tmin_c=("TEMPERATURA_MINIMA", "mean"),
        precip_mm=("PRECIPITACION",
                   lambda x: x.sum(min_count=1)),
        humedad_pct=("HUMEDAD_RELATIVA", "mean"),
        dias_tmax=("TEMPERATURA_MAXIMA", "count"),
        dias_tmin=("TEMPERATURA_MINIMA", "count"),
        dias_precip=("PRECIPITACION", "count"),
        dias_humedad=("HUMEDAD_RELATIVA", "count")
    ).reset_index()

    mensual["dias_mes"] = pd.to_datetime(
        mensual["anio_mes"] + "-01"
    ).dt.days_in_month

    # Exigir al menos 80% de dias validos
    controles = {
        "tmax_c": "dias_tmax",
        "tmin_c": "dias_tmin",
        "humedad_pct": "dias_humedad"
    }

    for variable, dias in controles.items():
        insuficiente = (
            mensual[dias] / mensual["dias_mes"] < 0.8
        )
        mensual.loc[insuficiente, variable] = float("nan")

    # La lluvia acumulada exige todos los dias
    incompleto = (
        mensual["dias_precip"] < mensual["dias_mes"]
    )
    mensual.loc[incompleto, "precip_mm"] = float("nan")

    return mensual.round(2)


def descargar_datos_nacionales(periodo, max_estaciones=3):
    """Realiza una extraccion piloto por departamento."""

    estaciones = seleccionar_estaciones(
        obtener_estaciones()
    )

    seleccionadas = (
        estaciones.groupby("departamento")
        .head(max_estaciones)
    )

    resultados = []

    total = len(seleccionadas)

    for numero, (_, estacion) in enumerate(
        seleccionadas.iterrows(), start=1
    ):
        codigo = estacion["stationId"]
        nombre = estacion["name"]
        departamento = estacion["departamento"]

        print(
            f"[{numero}/{total}] "
            f"{departamento} - {nombre}"
        )

        try:
            periodos = obtener_periodos(codigo)

            if periodo in periodos:
                registros = obtener_registros(
                    codigo, periodo
                )

                mensual = calcular_indicadores_mensuales(
                    registros
                )

                if not mensual.empty:
                    mensual["departamento"] = departamento
                    mensual["estacion"] = nombre

                    resultados.append(mensual)

            else:
                print("Periodo no disponible")

        except (
            requests.RequestException,
            ValueError,
            KeyError
        ) as error:
            print("Error:", error)

            respuesta = getattr(error, "response", None)

            if respuesta is not None:
                if respuesta.status_code in (403, 429):
                    print("Descarga detenida por restriccion")
                    break

        finally:
            time.sleep(2)

    if not resultados:
        return pd.DataFrame()

    return pd.concat(resultados, ignore_index=True)


def calcular_indicadores_departamentales(datos):
    """Agrupa los indicadores mensuales por departamento."""

    regional = datos.groupby(
        ["anio_mes", "departamento"]
    ).agg(
        tmax_c=("tmax_c", "mean"),
        tmin_c=("tmin_c", "mean"),
        precip_mm=("precip_mm", "mean"),
        humedad_pct=("humedad_pct", "mean"),
        n_estaciones=("stationId", "nunique"),
        n_estaciones_tmax=("tmax_c", "count"),
        n_estaciones_tmin=("tmin_c", "count"),
        n_estaciones_precip=("precip_mm", "count"),
        n_estaciones_humedad=("humedad_pct", "count")
    ).reset_index()

    indice = pd.MultiIndex.from_product(
        [
            sorted(datos["anio_mes"].unique()),
            DEPARTAMENTOS.values()
        ],
        names=["anio_mes", "departamento"]
    )

    regional = (
        regional.set_index(["anio_mes", "departamento"])
        .reindex(indice)
        .reset_index()
    )

    columnas_conteo = [
        c for c in regional.columns
        if c.startswith("n_estaciones")
    ]

    regional[columnas_conteo] = (
        regional[columnas_conteo].fillna(0).astype(int)
    )

    return regional.round(2)


def obtener_registros_con_cache(codigo_estacion, periodo):
    """Recupera datos locales o los descarga de SENAMHI."""

    carpeta = RUTA_CACHE / str(codigo_estacion)
    carpeta.mkdir(parents=True, exist_ok=True)

    archivo = carpeta / f"{periodo}.csv"

    # Si ya existe, no volvemos a consultar SENAMHI
    if archivo.exists():
        return pd.read_csv(
            archivo,
            dtype={"stationId": str}
        )

    # Descargar si todavia no existe
    registros = obtener_registros(
        codigo_estacion, periodo
    )

    if not registros.empty:
        temporal = archivo.with_suffix(".tmp")

        registros.to_csv(temporal, index=False)
        temporal.replace(archivo)

    time.sleep(2)

    return registros


def descargar_historico(inicio, fin, max_consultas=10):
    """Descarga datos historicos con almacenamiento local."""

    piloto = pd.read_csv(
        RUTA_RAW / "piloto_nacional.csv",
        dtype={"stationId": str}
    )

    estaciones = piloto[
        ["stationId", "departamento", "estacion"]
    ].drop_duplicates()

    resultados = []
    consultas = 0

    for _, estacion in estaciones.iterrows():

        codigo = estacion["stationId"]
        departamento = estacion["departamento"]
        nombre = estacion["estacion"]

        print(f"\n{departamento} - {nombre}")

        try:
            periodos = obtener_periodos(codigo)
            time.sleep(2)

            periodos = [
                p for p in periodos
                if inicio <= p <= fin
            ]

            for periodo in periodos:

                archivo = (
                    RUTA_CACHE / codigo / f"{periodo}.csv"
                )

                if not archivo.exists():

                    if consultas >= max_consultas:
                        continue

                    consultas += 1

                print(f"Procesando {periodo}")

                registros = obtener_registros_con_cache(
                    codigo, periodo
                )

                mensual = calcular_indicadores_mensuales(
                    registros
                )

                if not mensual.empty:
                    mensual["departamento"] = departamento
                    mensual["estacion"] = nombre

                    resultados.append(mensual)

        except (
            requests.RequestException,
            ValueError,
            KeyError
        ) as error:

            print("Error:", error)

            respuesta = getattr(error, "response", None)

            if respuesta is not None:
                if respuesta.status_code in (403, 429):
                    print("Descarga detenida por restriccion")
                    break

            time.sleep(2)

    print("Consultas nuevas de registros:", consultas)

    if not resultados:
        return pd.DataFrame()

    return pd.concat(resultados, ignore_index=True)


def main():
    try:
        RUTA_RAW.mkdir(parents=True, exist_ok=True)

        estaciones = obtener_estaciones()

        ruta = RUTA_RAW / "catalogo_estaciones.csv"

        estaciones.to_csv(
            ruta,
            index=False,
            encoding="utf-8"
        )

        print("Catalogo descargado correctamente")
        print("Total de estaciones:", len(estaciones))
        print("\nEstaciones por departamento:")

        print(
            estaciones.groupby("departamento")
            .size()
            .to_string()
        )

        disponibles = set(estaciones["departamento"].dropna())
        faltantes = set(DEPARTAMENTOS.values()) - disponibles

        print("\nDepartamentos sin estaciones:", faltantes)
        print("\nArchivo generado:", ruta)

    except (requests.RequestException, ValueError, KeyError) as error:
        print("Error durante la extraccion:", error)


if __name__ == "__main__":
    main()
