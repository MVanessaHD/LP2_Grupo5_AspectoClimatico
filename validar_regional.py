import pandas as pd

regional = pd.read_csv(
    "data/processed/clima_regional_senamhi.csv"
)

comparacion = pd.read_csv(
    "data/processed/comparacion_climatica_2024_2023.csv"
)

oceanico = pd.read_csv(
    "data/processed/indicadores_oceanicos_noaa_igp.csv"
)

assert len(regional) == 600
assert len(comparacion) == 300

assert regional["anio_mes"].nunique() == 24
assert regional["departamento"].nunique() == 25

assert not regional.duplicated(
    ["anio_mes", "departamento"]
).any()

assert not comparacion.duplicated(
    ["departamento", "mes"]
).any()

variables = [
    ("tmax_c", "tmax_ref_2023", "dif_tmax_c"),
    ("tmin_c", "tmin_ref_2023", "dif_tmin_c"),
    ("precip_mm", "precip_ref_2023", "dif_precip_mm")
]

for actual, referencia, diferencia in variables:

    esperado = (
        comparacion[actual] - comparacion[referencia]
    ).round(2)

    pd.testing.assert_series_equal(
        esperado,
        comparacion[diferencia],
        check_names=False,
        check_dtype=False
    )

integrado = regional.merge(
    oceanico,
    on="anio_mes",
    how="left",
    validate="many_to_one",
    indicator=True
)

assert len(integrado) == 600
assert integrado["_merge"].eq("both").all()

print("VALIDACION FINAL CORRECTA")

print("\nFilas regionales:", len(regional))
print("Filas de comparacion:", len(comparacion))
print("Meses:", regional["anio_mes"].nunique())

print("\nCobertura de datos:")
print(regional[[
    "tmax_c",
    "tmin_c",
    "precip_mm",
    "humedad_pct"
]].count())

print("\nDiferencias interanuales validas:")
print(comparacion[[
    "dif_tmax_c",
    "dif_tmin_c",
    "dif_precip_mm"
]].count())

print("\nCoincidencia con NOAA e IGP: 100%")
print("Sin duplicados.")
print("Calculos verificados.")
