import pandas as pd

ruta = "data/config/estaciones_senamhi.csv"

estaciones = pd.read_csv(
    ruta,
    dtype={"stationId": str}
)

catalogo = pd.read_csv(
    "data/raw/senamhi/catalogo_estaciones.csv",
    dtype={"stationId": str}
)

estaciones = estaciones[
    ["departamento", "stationId", "estacion"]
]

estaciones = estaciones.merge(
    catalogo[[
        "stationId",
        "latitude",
        "longitude",
        "altitude"
    ]],
    on="stationId",
    how="left",
    validate="one_to_one"
)

regiones = {
    "105075": "Selva",
    "109016": "Sierra",
    "113025": "Sierra",
    "115085": "Sierra",
    "113101": "Sierra",
    "107018": "Sierra",
    "113122": "Sierra",
    "112067": "Sierra",
    "108033": "Selva",
    "100043": "Costa",
    "111174": "Sierra",
    "108045": "Sierra",
    "106047": "Costa",
    "111004": "Costa",
    "103057": "Selva",
    "110129": "Selva",
    "116025": "Sierra",
    "110037": "Sierra",
    "105012": "Costa",
    "115035": "Sierra",
    "106092": "Selva",
    "117054": "Sierra",
    "103043": "Costa",
    "108028": "Selva"
}

estaciones["region_natural"] = (
    estaciones["stationId"].map(regiones)
)

assert len(estaciones) == 24
assert not estaciones.isna().any().any()

estaciones.to_csv(ruta, index=False)

print(estaciones.to_string(index=False))

print("\nEstaciones por region natural:")
print(estaciones["region_natural"].value_counts())

print("\nCatalogo actualizado correctamente.")
