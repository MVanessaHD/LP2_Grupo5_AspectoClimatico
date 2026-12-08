
"""Extraccion de datos meteorologicos del Observatorio SENAMHI."""

from pathlib import Path

import pandas as pd
import requests


BASE_URL = "https://servicios.senamhi.gob.pe/api/station/stations"

RUTA_RAW = Path("data/raw/senamhi")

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
