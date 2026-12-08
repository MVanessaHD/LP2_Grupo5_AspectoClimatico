import pandas as pd

df = pd.read_csv(
    "data/processed/clima_regional_senamhi.csv"
)

cobertura = df.groupby("departamento").agg(
    meses_totales=("anio_mes", "size"),
    meses_con_registros=("n_estaciones", lambda x: (x > 0).sum()),
    meses_tmax=("tmax_c", "count"),
    meses_tmin=("tmin_c", "count"),
    meses_precip=("precip_mm", "count"),
    meses_humedad=("humedad_pct", "count")
).reset_index()

cobertura["meses_sin_precip"] = (
    cobertura["meses_totales"]
    - cobertura["meses_precip"]
)

cobertura["cobertura_precip_pct"] = (
    100 * cobertura["meses_precip"]
    / cobertura["meses_totales"]
).round(2)

cobertura.to_csv(
    "data/processed/cobertura_regional_senamhi.csv",
    index=False
)

print(cobertura.to_string(index=False))

print("\nCobertura generada correctamente.")
