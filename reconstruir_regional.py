import pandas as pd
from pathlib import Path

from etl.ingesta_regional import (
    calcular_indicadores_mensuales,
    calcular_indicadores_departamentales
)

estaciones = pd.read_csv(
    "data/raw/senamhi/disponibilidad_historica.csv",
    dtype={"stationId": str}
)

resultados = []

for _, estacion in estaciones.iterrows():

    codigo = estacion["stationId"]
    departamento = estacion["departamento"]

    carpeta = Path("data/raw/senamhi/cache") / codigo

    archivos = sorted(carpeta.glob("*.csv"))

    for archivo in archivos:

        if not "202301" <= archivo.stem <= "202412":
            continue

        df = pd.read_csv(
            archivo,
            dtype={"stationId": str}
        )

        mensual = calcular_indicadores_mensuales(df)

        if not mensual.empty:
            mensual["departamento"] = departamento
            mensual["estacion"] = estacion["estacion"]
            resultados.append(mensual)

    print(departamento, "- Procesado")

if not resultados:
    raise ValueError("No se encontraron datos")

datos = pd.concat(resultados, ignore_index=True)

regional = calcular_indicadores_departamentales(datos)

datos.to_csv(
    "data/raw/senamhi/historico_reconstruido.csv",
    index=False
)

regional.to_csv(
    "data/processed/clima_regional_reconstruido.csv",
    index=False
)

print("\nDimensiones:", regional.shape)

print("\nCobertura por departamento:")

print(regional.groupby("departamento")[
    ["tmax_c", "tmin_c", "precip_mm"]
].count())

print("\nDatos faltantes:")
print(regional.isna().sum())

print("\nReconstruccion finalizada")
