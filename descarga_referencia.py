import pandas as pd
import requests
import time
from pathlib import Path

from etl.ingesta_regional import (
    obtener_periodos,
    obtener_registros_con_cache
)

INICIO = "201701"
FIN = "202212"

MAX_CONSULTAS = 30

RUTA_CACHE = Path("data/raw/senamhi/cache")

estaciones = pd.read_csv(
    "data/raw/senamhi/disponibilidad_historica.csv",
    dtype={"stationId": str}
)

consultas = 0
recuperados = 0

try:
    for _, estacion in estaciones.iterrows():

        codigo = estacion["stationId"]
        departamento = estacion["departamento"]

        if consultas >= MAX_CONSULTAS:
            break

        periodos = obtener_periodos(codigo)
        time.sleep(3)

        periodos = [
            p for p in periodos
            if INICIO <= p <= FIN
        ]

        for periodo in periodos:

            archivo = RUTA_CACHE / codigo / f"{periodo}.csv"

            if archivo.exists():
                recuperados += 1
                continue

            if consultas >= MAX_CONSULTAS:
                break

            consultas += 1

            registros = obtener_registros_con_cache(
                codigo, periodo
            )

            print(
                f"[{consultas}/{MAX_CONSULTAS}] "
                f"{departamento} - {periodo} - "
                f"{len(registros)} registros",
                flush=True
            )

            time.sleep(3)

except KeyboardInterrupt:
    print("\nDescarga interrumpida por el usuario.")

except (requests.RequestException, ValueError, KeyError) as error:
    print("\nDescarga detenida:", error)

finally:
    print("\nConsultas nuevas de mediciones:", consultas)
    print("Archivos reutilizados:", recuperados)
    print("Avance conservado en cache.")
