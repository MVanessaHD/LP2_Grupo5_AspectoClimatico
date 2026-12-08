import pandas as pd

ruta = "data/processed/clima_regional_senamhi.csv"

df = pd.read_csv(ruta)

df["anio"] = df["anio_mes"].str[:4].astype(int)
df["mes"] = df["anio_mes"].str[5:7].astype(int)

variables = ["tmax_c", "tmin_c", "precip_mm"]

referencia = df[df["anio"] == 2023][
    ["departamento", "mes"] + variables
].copy()

referencia = referencia.rename(columns={
    "tmax_c": "tmax_ref_2023",
    "tmin_c": "tmin_ref_2023",
    "precip_mm": "precip_ref_2023"
})

comparacion = df[df["anio"] == 2024].merge(
    referencia,
    on=["departamento", "mes"],
    how="left",
    validate="one_to_one"
)

comparacion["dif_tmax_c"] = (
    comparacion["tmax_c"] - comparacion["tmax_ref_2023"]
)

comparacion["dif_tmin_c"] = (
    comparacion["tmin_c"] - comparacion["tmin_ref_2023"]
)

comparacion["dif_precip_mm"] = (
    comparacion["precip_mm"] - comparacion["precip_ref_2023"]
)

comparacion = comparacion.round(2)

comparacion.to_csv(
    "data/processed/comparacion_climatica_2024_2023.csv",
    index=False
)

print("Dimensiones:", comparacion.shape)

print("\nComparacion de Piura:")

print(comparacion[
    comparacion["departamento"] == "Piura"
][[
    "anio_mes",
    "dif_tmax_c",
    "dif_tmin_c",
    "dif_precip_mm"
]].to_string(index=False))

print("\nCantidad de diferencias validas:")

print(comparacion[[
    "dif_tmax_c",
    "dif_tmin_c",
    "dif_precip_mm"
]].count())

print("\nArchivo generado correctamente")
