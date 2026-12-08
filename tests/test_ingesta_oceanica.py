import os
import unittest
import pandas as pd
from etl.ingesta_oceanica import IngestaOceanicaAtmosferica


class TestIngestaOceanica(unittest.TestCase):
    """Pruebas unitarias y de integridad sobre el dataset NOAA + IGP (solo lectura)."""

    RUTA_CSV = "data/processed/indicadores_oceanicos_noaa_igp.csv"

    def test_estandarizacion_fecha_valida(self):
        self.assertEqual(IngestaOceanicaAtmosferica.estandarizar_anio_mes(1998, 1), "1998-01")
        self.assertEqual(IngestaOceanicaAtmosferica.estandarizar_anio_mes(2026, 12), "2026-12")

    def test_estandarizacion_fecha_invalida(self):
        with self.assertRaises(ValueError):
            IngestaOceanicaAtmosferica.estandarizar_anio_mes(2026, 13)
        with self.assertRaises(ValueError):
            IngestaOceanicaAtmosferica.estandarizar_anio_mes(2026, 0)

    def test_clasificacion_icen_enfen(self):
        self.assertEqual(
            IngestaOceanicaAtmosferica.clasificar_icen(2.5),
            "El Niño Costero Fuerte/Extraordinario",
        )
        self.assertEqual(IngestaOceanicaAtmosferica.clasificar_icen(1.2), "El Niño Costero Moderado")
        self.assertEqual(IngestaOceanicaAtmosferica.clasificar_icen(0.5), "El Niño Costero Débil")
        self.assertEqual(IngestaOceanicaAtmosferica.clasificar_icen(0.0), "Condición Neutra")
        self.assertEqual(IngestaOceanicaAtmosferica.clasificar_icen(-1.3), "La Niña Costera")

    def test_integridad_csv_maestro(self):
        self.assertTrue(os.path.exists(self.RUTA_CSV), "No se encontró el CSV maestro en data/processed/")
        df = pd.read_csv(self.RUTA_CSV)

        columnas_esperadas = {
            "anio_mes", "anio", "mes", "icen", "categoria_icen",
            "oni", "sst_nino12", "anom_nino12", "sst_nino34", "anom_nino34",
            "alisi_oeste_850", "alisi_centro_850", "alisi_este_850", "alisi_promedio_pacifico",
        }
        self.assertTrue(columnas_esperadas.issubset(set(df.columns)))
        self.assertEqual(df["anio_mes"].duplicated().sum(), 0, "Existen fechas duplicadas en anio_mes")
        self.assertTrue(df["anio_mes"].str.match(r"^\d{4}-(0[1-9]|1[0-2])$").all())


if __name__ == "__main__":
    unittest.main()