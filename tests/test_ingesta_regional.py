import unittest
import pandas as pd

from etl.ingesta_regional import (
    calcular_indicadores_mensuales,
    calcular_indicadores_departamentales
)


class TestIngestaRegional(unittest.TestCase):

    def setUp(self):
        self.datos = pd.DataFrame({
            "stationId": ["105012"] * 31,
            "fecha": pd.date_range("2023-01-01", periods=31),
            "TEMPERATURA_MAXIMA": [30.0] * 31,
            "TEMPERATURA_MINIMA": [20.0] * 31,
            "PRECIPITACION": [2.0] * 31,
            "HUMEDAD_RELATIVA": [80.0] * 31
        })

    def test_temperaturas_mensuales(self):
        resultado = calcular_indicadores_mensuales(self.datos)

        self.assertEqual(resultado.iloc[0]["tmax_c"], 30.0)
        self.assertEqual(resultado.iloc[0]["tmin_c"], 20.0)

    def test_precipitacion_mensual(self):
        resultado = calcular_indicadores_mensuales(self.datos)

        self.assertEqual(resultado.iloc[0]["precip_mm"], 62.0)

    def test_trazas_precipitacion(self):
        self.datos["PRECIPITACION"] = (
            self.datos["PRECIPITACION"].astype(object)
        )

        self.datos.loc[0, "PRECIPITACION"] = "T"

        resultado = calcular_indicadores_mensuales(self.datos)

        self.assertAlmostEqual(
            resultado.iloc[0]["precip_mm"], 60.05
        )

    def test_datos_faltantes(self):
        self.datos.loc[0:9, "TEMPERATURA_MAXIMA"] = None
        self.datos.loc[0, "PRECIPITACION"] = None

        resultado = calcular_indicadores_mensuales(self.datos)

        self.assertTrue(pd.isna(resultado.iloc[0]["tmax_c"]))
        self.assertTrue(pd.isna(resultado.iloc[0]["precip_mm"]))

    def test_consolidacion_departamental(self):
        mensual = calcular_indicadores_mensuales(self.datos)
        mensual["departamento"] = "Piura"

        regional = calcular_indicadores_departamentales(mensual)

        self.assertEqual(len(regional), 25)

        piura = regional[regional["departamento"] == "Piura"]
        callao = regional[regional["departamento"] == "Callao"]

        self.assertEqual(piura.iloc[0]["tmax_c"], 30.0)
        self.assertEqual(callao.iloc[0]["n_estaciones"], 0)
        self.assertTrue(pd.isna(callao.iloc[0]["precip_mm"]))


if __name__ == "__main__":
    unittest.main()
