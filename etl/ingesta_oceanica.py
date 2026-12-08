import json
import os
import re
from datetime import datetime
from typing import Dict, List, Optional
from urllib.parse import urljoin

import numpy as np
import pandas as pd
import requests
import urllib3
from bs4 import BeautifulSoup

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class IngestaOceanicaAtmosferica:
    """
    Integrante 1 — Módulo de ingesta y estandarización de indicadores oceánicos y atmosféricos
    desde NOAA CPC (vientos alisios 850 mb, ONI, SST Niño 1+2/3.4) e IGP (ICEN oficial).
    """

    MAPA_TRIMESTRES_ONI = {
        "DJF": 1, "JFM": 2, "FMA": 3, "MAM": 4,
        "AMJ": 5, "MJJ": 6, "JJA": 7, "JAS": 8,
        "ASO": 9, "SON": 10, "OND": 11, "NDJ": 12,
    }

    def __init__(
        self,
        ruta_raw: str = "data/raw",
        ruta_processed: str = "data/processed",
        timeout: int = 25,
    ):
        self.ruta_raw = ruta_raw
        self.ruta_processed = ruta_processed
        self.timeout = timeout
        os.makedirs(self.ruta_raw, exist_ok=True)
        os.makedirs(self.ruta_processed, exist_ok=True)
        self.metadatos: List[Dict] = []
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) LP2-UNALM-Grupo5/1.0"
        }

    def _registrar_metadato(
        self,
        fuente: str,
        url: str,
        parametros: Optional[Dict],
        condiciones_uso: str,
        estado: str,
        detalle: str = "",
    ) -> None:
        self.metadatos.append(
            {
                "fuente": fuente,
                "url": url,
                "fecha_consulta": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "parametros": parametros or {},
                "condiciones_uso": condiciones_uso,
                "estado": estado,
                "detalle": detalle,
            }
        )

    def _descargar_texto(
        self,
        fuente: str,
        url: str,
        condiciones_uso: str,
        params: Optional[Dict] = None,
        verify_ssl: bool = True,
    ) -> Optional[str]:
        """Realiza solicitud HTTP GET con validación de parámetros y manejo de excepciones."""
        if not isinstance(url, str) or not re.match(r"^https?://", url):
            self._registrar_metadato(fuente, str(url), params, condiciones_uso, "ERROR_PARAMETRO", "URL inválida")
            raise ValueError(f"[{fuente}] URL inválida: {url}")

        if params is not None and not isinstance(params, dict):
            self._registrar_metadato(fuente, url, None, condiciones_uso, "ERROR_PARAMETRO", "params no es dict")
            raise ValueError(f"[{fuente}] Los parámetros deben enviarse como diccionario.")

        try:
            resp = requests.get(
                url,
                params=params,
                headers=self.headers,
                timeout=self.timeout,
                verify=verify_ssl,
            )

            if resp.status_code != 200:
                print(f"[{fuente}] Error HTTP {resp.status_code}")
                self._registrar_metadato(fuente, url, params, condiciones_uso, "ERROR_HTTP", f"HTTP {resp.status_code}")
                return None

            resp.encoding = resp.apparent_encoding or "utf-8"
            contenido = resp.text

            if not contenido or not contenido.strip():
                print(f"[{fuente}] Respuesta vacía del servidor.")
                self._registrar_metadato(fuente, url, params, condiciones_uso, "RESPUESTA_VACIA", "Cuerpo vacío")
                return None

            self._registrar_metadato(fuente, url, params, condiciones_uso, "OK", f"{len(contenido)} caracteres")
            return contenido

        except requests.exceptions.Timeout:
            print(f"[{fuente}] Error: Tiempo de espera agotado ({self.timeout}s).")
            self._registrar_metadato(fuente, url, params, condiciones_uso, "TIMEOUT", "Tiempo agotado")
        except requests.exceptions.ConnectionError:
            print(f"[{fuente}] Error: No se pudo conectar con {url}.")
            self._registrar_metadato(fuente, url, params, condiciones_uso, "CONNECTION_ERROR", "Fallo de red")
        except requests.exceptions.RequestException as exc:
            print(f"[{fuente}] Error inesperado: {exc}")
            self._registrar_metadato(fuente, url, params, condiciones_uso, "REQUEST_ERROR", str(exc))

        return None

    @staticmethod
    def estandarizar_anio_mes(anio: int, mes: int) -> str:
        """Construye y valida la llave temporal YYYY-MM mediante expresión regular."""
        etiqueta = f"{int(anio):04d}-{int(mes):02d}"
        if not re.match(r"^\d{4}-(0[1-9]|1[0-2])$", etiqueta):
            raise ValueError(f"Fecha fuera de rango estándar YYYY-MM: {etiqueta}")
        return etiqueta

    # ------------------------------------------------------------------
    # 1. NOAA CPC: Vientos Alisios 850 mb (wpac850, cpac850, epac850)
    # ------------------------------------------------------------------
    def obtener_vientos_alisios_noaa(self) -> pd.DataFrame:
        base_url = "https://www.cpc.ncep.noaa.gov/data/indices/"
        condiciones = "NOAA Climate Prediction Center (Dominio público del Gobierno de EE. UU.)."
        archivos = {
            "wpac850": "alisi_oeste_850",
            "cpac850": "alisi_centro_850",
            "epac850": "alisi_este_850",
        }

        df_vientos: Optional[pd.DataFrame] = None

        for archivo, col_salida in archivos.items():
            texto = self._descargar_texto(f"NOAA CPC - {archivo}", urljoin(base_url, archivo), condiciones)
            if not texto:
                continue

            with open(os.path.join(self.ruta_raw, f"noaa_{archivo}.txt"), "w", encoding="utf-8") as f:
                f.write(texto)

            registros = []
            for linea in texto.splitlines():
                match_anio = re.match(r"^\s*(19\d{2}|20\d{2})\s+(.+)$", linea)
                if not match_anio:
                    continue

                anio = int(match_anio.group(1))
                tokens = re.findall(r"[-+]?\d+(?:\.\d+)?", match_anio.group(2))
                if len(tokens) < 12:
                    continue

                for mes_idx, val_str in enumerate(tokens[:12], start=1):
                    valor = float(val_str)
                    if abs(valor) >= 50.0:
                        valor = np.nan
                    registros.append(
                        {
                            "anio_mes": self.estandarizar_anio_mes(anio, mes_idx),
                            col_salida: valor,
                        }
                    )

            df_temp = pd.DataFrame(registros).drop_duplicates(subset=["anio_mes"])
            print(f"[NOAA {archivo}] Registros mensuales parseados: {len(df_temp)}")

            if df_vientos is None:
                df_vientos = df_temp
            else:
                df_vientos = pd.merge(df_vientos, df_temp, on="anio_mes", how="outer")

        if df_vientos is None or df_vientos.empty:
            return pd.DataFrame(columns=["anio_mes", "alisi_oeste_850", "alisi_centro_850", "alisi_este_850"])

        cols_alisios = [c for c in ["alisi_oeste_850", "alisi_centro_850", "alisi_este_850"] if c in df_vientos.columns]
        df_vientos["alisi_promedio_pacifico"] = df_vientos[cols_alisios].mean(axis=1).round(3)
        return df_vientos.sort_values("anio_mes").reset_index(drop=True)

    # ------------------------------------------------------------------
    # 2. NOAA CPC: Anomalías Térmicas (sstoi.indices) y ONI (oni.ascii.txt)
    # ------------------------------------------------------------------
    def obtener_anomalias_pacifico_noaa(self) -> pd.DataFrame:
        base_url = "https://www.cpc.ncep.noaa.gov/data/indices/"
        condiciones = "NOAA Climate Prediction Center (Dominio público del Gobierno de EE. UU.)."

        texto_sst = self._descargar_texto("NOAA CPC - sstoi.indices", urljoin(base_url, "sstoi.indices"), condiciones)
        registros_sst = []
        if texto_sst:
            with open(os.path.join(self.ruta_raw, "noaa_sstoi.indices.txt"), "w", encoding="utf-8") as f:
                f.write(texto_sst)

            for linea in texto_sst.splitlines():
                if not re.match(r"^\s*(19\d{2}|20\d{2})\s+\d{1,2}\s+", linea):
                    continue
                partes = linea.split()
                if len(partes) < 10:
                    continue
                anio, mes = int(partes[0]), int(partes[1])
                sst_12, anom_12 = float(partes[2]), float(partes[3])
                sst_34, anom_34 = float(partes[8]), float(partes[9])

                registros_sst.append(
                    {
                        "anio_mes": self.estandarizar_anio_mes(anio, mes),
                        "sst_nino12": np.nan if abs(sst_12) >= 90 else sst_12,
                        "anom_nino12": np.nan if abs(anom_12) >= 90 else anom_12,
                        "sst_nino34": np.nan if abs(sst_34) >= 90 else sst_34,
                        "anom_nino34": np.nan if abs(anom_34) >= 90 else anom_34,
                    }
                )

        df_sst = pd.DataFrame(registros_sst).drop_duplicates(subset=["anio_mes"])
        print(f"[NOAA sstoi.indices] Registros mensuales parseados: {len(df_sst)}")

        texto_oni = self._descargar_texto("NOAA CPC - oni.ascii.txt", urljoin(base_url, "oni.ascii.txt"), condiciones)
        registros_oni = []
        if texto_oni:
            with open(os.path.join(self.ruta_raw, "noaa_oni.ascii.txt"), "w", encoding="utf-8") as f:
                f.write(texto_oni)

            for linea in texto_oni.splitlines():
                match_oni = re.match(
                    r"^\s*([A-Z]{3})\s+(19\d{2}|20\d{2})\s+([-+]?\d+\.\d+)\s+([-+]?\d+\.\d+)",
                    linea,
                )
                if not match_oni:
                    continue
                seas, anio, anom_oni = match_oni.group(1), int(match_oni.group(2)), float(match_oni.group(4))
                mes = self.MAPA_TRIMESTRES_ONI.get(seas)
                if mes is None:
                    continue
                registros_oni.append(
                    {
                        "anio_mes": self.estandarizar_anio_mes(anio, mes),
                        "trimestre_oni": seas,
                        "oni": np.nan if abs(anom_oni) >= 90 else anom_oni,
                    }
                )

        df_oni = pd.DataFrame(registros_oni).drop_duplicates(subset=["anio_mes"])
        print(f"[NOAA oni.ascii.txt] Registros mensuales parseados: {len(df_oni)}")

        if df_sst.empty:
            return df_oni
        if df_oni.empty:
            return df_sst

        return pd.merge(df_sst, df_oni, on="anio_mes", how="outer").sort_values("anio_mes").reset_index(drop=True)

    # ------------------------------------------------------------------
    # 3. IGP: Web Scraping y lectura del Índice Costero El Niño (ICEN)
    # ------------------------------------------------------------------
    @staticmethod
    def clasificar_icen(valor: float) -> str:
        if pd.isna(valor):
            return "Sin dato"
        if valor >= 1.7:
            return "El Niño Costero Fuerte/Extraordinario"
        if valor >= 1.0:
            return "El Niño Costero Moderado"
        if valor >= 0.4:
            return "El Niño Costero Débil"
        if valor <= -1.0:
            return "La Niña Costera"
        return "Condición Neutra"

    def obtener_icen_igp(
        self, url_portal: str = "http://met.igp.gob.pe/variabclim/indices.html"
    ) -> pd.DataFrame:
        condiciones = "Instituto Geofísico del Perú (IGP) — Monitoreo oficial ENFEN. Uso libre con atribución."
        html_portal = self._descargar_texto("IGP - Portal Índices", url_portal, condiciones, verify_ssl=False)
        if not html_portal:
            return pd.DataFrame(columns=["anio_mes", "icen", "categoria_icen"])

        soup = BeautifulSoup(html_portal, "lxml")
        enlaces_candidatos: List[str] = []

        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            texto_link = a.get_text(" ", strip=True)
            if re.search(r"icen", href, re.IGNORECASE) or re.search(r"valores\s+del\s+icen", texto_link, re.IGNORECASE):
                if re.search(r"\.(txt|dat|csv)$", href, re.IGNORECASE):
                    enlaces_candidatos.append(urljoin(url_portal, href))

        url_respaldo = urljoin(url_portal, "datos/icen.txt")
        if url_respaldo not in enlaces_candidatos:
            enlaces_candidatos.append(url_respaldo)

        registros_icen = []
        for url_txt in enlaces_candidatos:
            texto_icen = self._descargar_texto("IGP - Archivo ICEN", url_txt, condiciones, verify_ssl=False)
            if not texto_icen:
                continue

            nombre_arch = os.path.basename(url_txt.split("?")[0]) or "icen.txt"
            with open(os.path.join(self.ruta_raw, f"igp_{nombre_arch}"), "w", encoding="utf-8") as f:
                f.write(texto_icen)

            for linea in texto_icen.splitlines():
                match_fila = re.match(
                    r"^\s*(19\d{2}|20\d{2})[\s\-/]+(0?[1-9]|1[0-2])\s+([-+]?\d+(?:\.\d+)?)",
                    linea,
                )
                if not match_fila:
                    continue
                anio = int(match_fila.group(1))
                mes = int(match_fila.group(2))
                valor_icen = float(match_fila.group(3))
                if abs(valor_icen) >= 50:
                    valor_icen = np.nan

                registros_icen.append(
                    {
                        "anio_mes": self.estandarizar_anio_mes(anio, mes),
                        "icen": valor_icen,
                    }
                )

            if registros_icen:
                print(f"[IGP ICEN] Archivo descargado desde {url_txt} ({len(registros_icen)} registros)")
                break

        if not registros_icen:
            print("[IGP ICEN] Advertencia: No se pudieron extraer filas numéricas del ICEN.")
            return pd.DataFrame(columns=["anio_mes", "icen", "categoria_icen"])

        df_icen = pd.DataFrame(registros_icen).drop_duplicates(subset=["anio_mes"], keep="last")
        df_icen["categoria_icen"] = df_icen["icen"].apply(self.clasificar_icen)
        return df_icen.sort_values("anio_mes").reset_index(drop=True)

    # ------------------------------------------------------------------
    # 4. Integración y exportación del Dataset Oceánico-Atmosférico Maestro
    # ------------------------------------------------------------------
    def ejecutar_pipeline_oceanico(
        self, nombre_csv_salida: str = "indicadores_oceanicos_noaa_igp.csv"
    ) -> pd.DataFrame:
        print("=== INICIANDO INGESTA OCEÁNICA Y ATMOSFÉRICA (NOAA + IGP) ===")
        df_alisios = self.obtener_vientos_alisios_noaa()
        df_pacifico = self.obtener_anomalias_pacifico_noaa()
        df_icen = self.obtener_icen_igp()

        df_maestro = pd.merge(df_pacifico, df_alisios, on="anio_mes", how="outer")
        df_maestro = pd.merge(df_maestro, df_icen, on="anio_mes", how="outer")

        df_maestro = df_maestro[
            df_maestro["anio_mes"].astype(str).str.match(r"^\d{4}-(0[1-9]|1[0-2])$")
        ].copy()

        df_maestro["anio"] = df_maestro["anio_mes"].str.slice(0, 4).astype(int)
        df_maestro["mes"] = df_maestro["anio_mes"].str.slice(5, 7).astype(int)
        df_maestro = df_maestro.sort_values("anio_mes").reset_index(drop=True)

        cols_prioritarias = [
            "anio_mes", "anio", "mes",
            "icen", "categoria_icen",
            "oni", "trimestre_oni",
            "sst_nino12", "anom_nino12",
            "sst_nino34", "anom_nino34",
            "alisi_oeste_850", "alisi_centro_850", "alisi_este_850", "alisi_promedio_pacifico",
        ]
        cols_finales = [c for c in cols_prioritarias if c in df_maestro.columns]
        df_maestro = df_maestro[cols_finales]

        ruta_csv = os.path.join(self.ruta_processed, nombre_csv_salida)
        df_maestro.to_csv(ruta_csv, index=False, encoding="utf-8-sig")

        ruta_meta = os.path.join(self.ruta_raw, "metadatos_ingesta_oceanica.json")
        with open(ruta_meta, "w", encoding="utf-8") as f:
            json.dump(self.metadatos, f, indent=2, ensure_ascii=False)

        print(f"\n[ÉXITO] Dataset maestro guardado en: {ruta_csv}")
        print(f"[ÉXITO] Total de meses consolidados: {len(df_maestro)} ({df_maestro['anio_mes'].min()} a {df_maestro['anio_mes'].max()})")
        print(f"[ÉXITO] Metadatos registrados en: {ruta_meta}")
        return df_maestro


if __name__ == "__main__":
    ingesta = IngestaOceanicaAtmosferica()
    df_resultado = ingesta.ejecutar_pipeline_oceanico()
    print("\n=== ÚLTIMOS 10 MESES INTEGRADOS (NOAA + IGP) ===")
    print(df_resultado.tail(10).to_string(index=False))