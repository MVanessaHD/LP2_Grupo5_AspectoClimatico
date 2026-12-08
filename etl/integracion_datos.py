from pathlib import Path

import pandas as pd


PROCESADOS = Path(__file__).resolve().parents[1] / 'data' / 'processed'
RUTA_OCEANO = PROCESADOS / 'indicadores_oceanicos_noaa_igp.csv'
RUTA_REGIONAL = PROCESADOS / 'clima_regional_senamhi.csv'
RUTA_SALIDA = PROCESADOS / 'dataset_peru_elnino.csv'
CLIMA = ['precip_mm', 'tmax_c', 'tmin_c']
CLAVE_REGIONAL = ['departamento', 'anio_mes']
UMBRAL_PCT = 20
MIN_LLUVIA_REFERENCIA_MM = 10


def leer_csv(ruta, columnas, clave):
    if not ruta.is_file():
        raise FileNotFoundError(f'Coloca el archivo de entrada en {ruta}')

    datos = pd.read_csv(ruta, encoding='utf-8-sig', na_values=['S/D', 'SD', '-'])
    faltantes = set(columnas) - set(datos.columns)
    if faltantes or datos.empty:
        raise ValueError(f'{ruta.name}: tabla vacía o faltan columnas {sorted(faltantes)}')

    datos['anio_mes'] = datos['anio_mes'].astype('string').str.strip()
    periodo_valido = datos['anio_mes'].str.fullmatch(r'\d{4}-(0[1-9]|1[0-2])', na=False)
    if not periodo_valido.all():
        raise ValueError(f'{ruta.name}: anio_mes debe tener el formato AAAA-MM')

    if 'departamento' in clave:
        datos['departamento'] = (datos['departamento'].astype('string')
                                 .str.replace(r'\s+', ' ', regex=True).str.strip())
        if datos['departamento'].isna().any() or datos['departamento'].eq('').any():
            raise ValueError(f'{ruta.name}: hay departamentos vacíos')

    datos = datos.drop_duplicates()
    repetidos = datos.loc[datos.duplicated(clave, keep=False), clave].drop_duplicates()
    if not repetidos.empty:
        raise ValueError(f'{ruta.name}: claves repetidas\n{repetidos.head().to_string(index=False)}')
    return datos


def integrar(regional, oceano):
    regional = regional.copy()
    for columna in CLIMA + ['humedad_pct']:
        if columna in regional:
            regional[columna] = pd.to_numeric(regional[columna], errors='raise')
    regional['precip_mm'] = regional['precip_mm'].where(regional['precip_mm'].ge(0))

    periodo = pd.to_datetime(regional['anio_mes'], format='%Y-%m')
    regional['anio'] = periodo.dt.year
    regional['mes'] = periodo.dt.month
    datos = regional.merge(
        oceano.drop(columns=['anio', 'mes'], errors='ignore'),
        on='anio_mes', how='left', validate='many_to_one', indicator=True,
    )
    datos['coincide_oceano'] = datos.pop('_merge').eq('both')

    referencia = regional.loc[regional['anio'].eq(2023), ['departamento', 'mes'] + CLIMA]
    referencia = referencia.rename(columns={columna: f'{columna}_ref_2023' for columna in CLIMA})
    datos = datos.merge(referencia, on=['departamento', 'mes'], how='left', validate='many_to_one')
    es_2024 = datos['anio'].eq(2024)
    for columna in CLIMA:
        ref = f'{columna}_ref_2023'
        datos[ref] = datos[ref].where(es_2024)
        datos[f'dif_{columna}'] = (datos[columna] - datos[ref]).round(2)

    base = datos['precip_mm_ref_2023']
    pct = datos['dif_precip_mm'].div(base.where(base.ge(MIN_LLUVIA_REFERENCIA_MM))).mul(100)
    datos['variacion_precip_pct'] = pct.round(2)
    datos['categoria_precipitacion'] = 'Sin comparación'
    datos.loc[pct.notna(), 'categoria_precipitacion'] = 'Cerca de 2023'
    datos.loc[pct.ge(UMBRAL_PCT), 'categoria_precipitacion'] = 'Exceso relativo de lluvias'
    datos.loc[pct.le(-UMBRAL_PCT), 'categoria_precipitacion'] = 'Déficit relativo de lluvias'

    return datos.sort_values(CLAVE_REGIONAL).reset_index(drop=True)


def main():
    regional = leer_csv(RUTA_REGIONAL, CLAVE_REGIONAL + CLIMA, CLAVE_REGIONAL)
    oceano = leer_csv(RUTA_OCEANO, ['anio_mes', 'icen', 'oni'], ['anio_mes'])
    estaciones = pd.read_csv(PROCESADOS.parent / 'config' / 'estaciones_senamhi.csv',
                             dtype={'stationId': str})
    regional = regional.merge(estaciones, on='departamento', how='left', validate='many_to_one')
    if regional.loc[regional['departamento'].ne('Callao'), 'region_natural'].isna().any():
        raise ValueError('Revisa las estaciones sin región natural')
    datos = integrar(regional, oceano)
    if len(datos) != len(regional) or datos.duplicated(CLAVE_REGIONAL).any():
        raise ValueError('El cruce alteró la cantidad de filas o duplicó claves')
    if not datos['coincide_oceano'].any():
        raise ValueError('Las fuentes no coinciden en ningún mes')

    datos.to_csv(RUTA_SALIDA, index=False, encoding='utf-8-sig')
    print(f'Archivo generado: {RUTA_SALIDA}')
    print(f'Filas: {len(datos)} | Departamentos: {datos.departamento.nunique()}')
    print(f'Periodo: {datos.anio_mes.min()} a {datos.anio_mes.max()}')
    print(f'Filas sin mes oceánico: {(~datos.coincide_oceano).sum()}')
    print(datos['categoria_precipitacion'].value_counts().to_string())


if __name__ == '__main__':
    main()
