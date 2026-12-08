"""Controles del archivo que consume el dashboard del Grupo 5."""
import unittest

import pandas as pd

from etl import integracion_datos as etl


class TestIntegracion(unittest.TestCase):
    def test_csv_publicado_reproduce_las_tres_fuentes(self):
        clima = pd.read_csv(etl.RUTA_REGIONAL)
        oceanos = pd.read_csv(etl.RUTA_OCEANO)
        estaciones = pd.read_csv(etl.PROCESADOS.parent / "config/estaciones_senamhi.csv")
        esperado = (
            clima.merge(estaciones, on="departamento", how="left", validate="many_to_one")
            .merge(oceanos, on="anio_mes", how="left", validate="many_to_one")
            .set_index(etl.CLAVE_REGIONAL).sort_index()
        )
        publicado = pd.read_csv(etl.RUTA_SALIDA).set_index(etl.CLAVE_REGIONAL).sort_index()
        pd.testing.assert_frame_equal(publicado[esperado.columns], esperado)
        self.assertTrue(publicado["coincide_oceano"].all())

    def test_diferencias_y_clasificacion(self):
        datos = pd.read_csv(etl.RUTA_SALIDA)
        claves = ["departamento", "mes"]
        anterior = datos.loc[datos.anio.eq(2023)].set_index(claves)
        actual = datos.loc[datos.anio.eq(2024)].set_index(claves)
        for columna in etl.CLIMA:
            diferencia = (actual[columna] - anterior[columna]).round(2)
            pd.testing.assert_series_equal(actual["dif_" + columna], diferencia, check_names=False)

        for fila in datos.itertuples():
            ref = fila.precip_mm_ref_2023
            if fila.anio != 2024 or pd.isna(fila.precip_mm) or pd.isna(ref) or ref < 10:
                self.assertEqual(fila.categoria_precipitacion, "Sin comparación")
                self.assertTrue(pd.isna(fila.variacion_precip_pct))
                continue
            cambio = round(fila.precip_mm - ref, 2) / ref * 100
            self.assertAlmostEqual(fila.variacion_precip_pct, cambio, delta=0.00501)
            if cambio >= 20:
                categoria = "Exceso relativo de lluvias"
            elif cambio <= -20:
                categoria = "Déficit relativo de lluvias"
            else:
                categoria = "Cerca de 2023"
            self.assertEqual(fila.categoria_precipitacion, categoria)
