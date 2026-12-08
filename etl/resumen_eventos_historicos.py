import pandas as pd


def generar_comparativo_eventos(
    ruta_csv: str = "data/processed/indicadores_oceanicos_noaa_igp.csv",
) -> pd.DataFrame:
    """Lee el dataset maestro (solo lectura) y resume los picos de eventos El Niño históricos."""
    df = pd.read_csv(ruta_csv)

    eventos = {
        "Mega Niño 1982-83": ("1982-05", "1983-06"),
        "Mega Niño 1997-98": ("1997-05", "1998-06"),
        "Niño Costero 2017": ("2017-01", "2017-05"),
        "Evento 2026": ("2026-03", "2026-11"),
    }

    filas = []
    for nombre, (inicio, fin) in eventos.items():
        sub = df[(df["anio_mes"] >= inicio) & (df["anio_mes"] <= fin)]
        filas.append(
            {
                "evento": nombre,
                "periodo": f"{inicio} a {fin}",
                "icen_max": round(sub["icen"].max(), 2),
                "oni_max": round(sub["oni"].max(), 2),
                "anom_nino12_max": round(sub["anom_nino12"].max(), 2),
                "alisios_min": round(sub["alisi_promedio_pacifico"].min(), 3),
            }
        )

    return pd.DataFrame(filas)


if __name__ == "__main__":
    resumen = generar_comparativo_eventos()
    print("=== COMPARATIVO DE EVENTOS HISTÓRICOS EL NIÑO (NOAA + IGP) ===")
    print(resumen.to_string(index=False))
