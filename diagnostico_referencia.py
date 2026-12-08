import pandas as pd
import requests
import time
from etl.ingesta_regional import obtener_periodos

estaciones = pd.read_csv(
    "data/raw/senamhi/disponibilidad_historica.csv",
    dtype={"stationId": str}
)

resultados = []

for _, estacion in estaciones.iterrows():

    codigo = estacion["stationId"]
    departamento = estacion["departamento"]

    try:
        periodos = obtener_periodos(codigo)

        fila = {
            "departamento": departamento,
            "stationId": codigo,
            "estacion": estacion["estacion"]
        }

        for anio in range(2017, 2023):
            fila[str(anio)] = sum(
                p.startswith(str(anio))
                for p in periodos
            )

        fila["total_meses"] = sum(
            fila[str(anio)]
            for anio in range(2017, 2023)
        )

        resultados.append(fila)

        print(
            departamento,
            "- Meses disponibles:",
            fila["total_meses"],
            "/ 72"
        )

    except (requests.RequestException, ValueError, KeyError) as error:
        print(departamento, "- Error:", error)

        respuesta = getattr(error, "response", None)

        if respuesta is not None:
            if respuesta.status_code in (403, 429):
                print("Consulta detenida por restriccion")
                break

    finally:
        time.sleep(2)

df = pd.DataFrame(resultados)

df.to_csv(
    "data/raw/senamhi/diagnostico_referencia.csv",
    index=False
)

if not df.empty:
    print("\nRESUMEN HISTORICO")
    print(df.to_string(index=False))

    print("\nTotal de meses disponibles:")
    print(df["total_meses"].sum())

print("\nDiagnostico finalizado")
