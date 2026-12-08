import pandas as pd
from pathlib import Path

from etl.ingesta_regional import (
    calcular_indicadores_mensuales
)

RUTA_CACHE = Path("data/raw/senamhi/cache")
RUTA_SALIDA = Path("data/processed")
MIN_ANIOS = 3

estaciones = pd.read_csv(
    "data/raw/senamhi/disponibilidad_historica.csv",
    dtype={"stationId": str}
)

resultados = []

for _, estacion in estaciones.iterrows():

    codigo = estacion["stationId"]
    carpeta = RUTA_CACHE / codigo

    for archivo in sorted(carpeta.glob("*.csv")):

        if not "201701" <= archivo.stem <= "202212":
            continue

        registros = pd.read_csv(
            archivo,
            dtype={"stationId": str}
        )

        mensual = calcular_indicadores_mensuales(registros)

        if not mensual.empty:
            mensual["departamento"] = estacion["departamento"]
            resultados.append(mensual)

if not resultados:
    print("Todavia no hay datos historicos en la cache.")
    raise SystemExit(0)

historico = pd.concat(resultados, ignore_index=True)

historico["mes"] = historico["anio_mes"].str[5:7].astype(int)

historico = historico.drop_duplicates(
    subset=["stationId", "anio_mes"]
)

referencia = historico.groupby(
    ["departamento", "mes"]
).agg(
    ref_tmax_c=("tmax_c", "mean"),
    ref_tmin_c=("tmin_c", "mean"),
    ref_precip_mm=("precip_mm", "mean"),
    anios_tmax=("tmax_c", "count"),
    anios_tmin=("tmin_c", "count"),
    anios_precip=("precip_mm", "count")
).reset_index()

for variable in ["tmax", "tmin", "precip"]:

    unidad = "mm" if variable == "precip" else "c"

    referencia.loc[
        referencia[f"anios_{variable}"] < MIN_ANIOS,
        f"ref_{variable}_{unidad}"
    ] = float("nan")

observados = pd.read_csv(
    RUTA_SALIDA / "clima_regional_senamhi.csv"
)

observados["mes"] = (
    observados["anio_mes"].str[5:7].astype(int)
)

df = observados.merge(
    referencia,
    on=["departamento", "mes"],
    how="left",
    validate="many_to_one"
)

df["anom_tmax_c"] = df["tmax_c"] - df["ref_tmax_c"]

df["anom_tmin_c"] = df["tmin_c"] - df["ref_tmin_c"]

df["anom_precip_mm"] = (
    df["precip_mm"] - df["ref_precip_mm"]
)

referencia.round(2).to_csv(
    RUTA_SALIDA / "referencia_historica_senamhi.csv",
    index=False
)

df.round(2).to_csv(
    RUTA_SALIDA / "anomalias_regionales_senamhi.csv",
    index=False
)

print("Dimensiones:", df.shape)

print("\nAnomalias validas:")
print(df[[
    "anom_tmax_c",
    "anom_tmin_c",
    "anom_precip_mm"
]].count())

print("\nProceso finalizado.")
