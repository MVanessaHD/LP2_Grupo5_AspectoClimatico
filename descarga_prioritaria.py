import pandas as pd
import requests
import time

from etl.ingesta_regional import (
    obtener_periodos,
    obtener_registros_con_cache,
    calcular_indicadores_mensuales,
    calcular_indicadores_departamentales
)

estaciones = pd.read_csv(
    "data/raw/senamhi/disponibilidad_historica.csv",
    dtype={"stationId": str}
)

resultados = []

def guardar_avance():
    if resultados:
        datos = pd.concat(resultados, ignore_index=True)

        datos.to_csv(
            "data/raw/senamhi/historico_estaciones.csv",
            index=False
        )

        regional = calcular_indicadores_departamentales(datos)

        regional.to_csv(
            "data/processed/clima_regional_senamhi.csv",
            index=False
        )

try:
    for _, estacion in estaciones.iterrows():

        codigo = estacion["stationId"]
        departamento = estacion["departamento"]

        print(f"\nProcesando {departamento}", flush=True)

        periodos = obtener_periodos(codigo)
        time.sleep(2)

        periodos = [
            p for p in periodos
            if "202301" <= p <= "202412"
        ]

        for periodo in periodos:

            registros = obtener_registros_con_cache(
                codigo, periodo
            )

            mensual = calcular_indicadores_mensuales(registros)

            if not mensual.empty:
                mensual["departamento"] = departamento
                mensual["estacion"] = estacion["estacion"]
                resultados.append(mensual)

            print(f"{departamento} - {periodo} - OK", flush=True)

            guardar_avance()

except KeyboardInterrupt:
    print("\nProceso interrumpido. Guardando avance.")

except (requests.RequestException, ValueError, KeyError) as error:
    print("\nProceso detenido:", error)

finally:
    guardar_avance()
    print("\nAvance guardado.")
