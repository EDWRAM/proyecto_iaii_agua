"""Módulo de analítica histórica, interpretación ciudadana/operativa y metadatos MLOps.

Carga el conjunto público del Sector A (El Tambo, Huancayo) y los artefactos de evaluación
para alimentar el Dashboard de usuarios y el asistente AquaBot sin alterar el contrato API.
"""
from __future__ import annotations

import json
import math
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

DATA_PATH = ROOT_DIR / "demanda_sectorA_2021_2025.csv"
ARTEFACTOS_DIR = ROOT_DIR / "artefactos"

DIAS_SEMANA_ES = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES_ES = [
    "Ene", "Feb", "Mar", "Abr", "May", "Jun",
    "Jul", "Ago", "Sep", "Oct", "Nov", "Dic",
]


class AnaliticaAgua:
    """Gestiona datos históricos, limpieza causal para visualización y reportes MLOps."""

    def __init__(self) -> None:
        self.df: pd.DataFrame | None = None
        self.resumen_datos: dict[str, Any] = {}
        self.patron_semanal: list[dict[str, Any]] = []
        self.patron_mensual: list[dict[str, Any]] = []
        self.comparacion_modelos: list[dict[str, Any]] = []
        self.resumen_redes: list[dict[str, Any]] = []
        self.resultados_semillas: list[dict[str, Any]] = []
        self.registro: dict[str, Any] = {}
        self._cargar_todo()

    def _cargar_todo(self) -> None:
        self._cargar_datos_historicos()
        self._cargar_artefactos()
        self._cargar_registro()

    def _cargar_datos_historicos(self) -> None:
        if not DATA_PATH.exists():
            return

        df = pd.read_csv(DATA_PATH, parse_dates=["fecha"]).sort_values("fecha").reset_index(drop=True)
        df["es_hueco"] = df["demanda_m3"].isna()

        # Detección causal de cortes de servicio (idéntica al preprocesamiento del proyecto):
        # demanda < 0.70 * mediana causal de los 7 días anteriores
        mediana_causal_7d = df["demanda_m3"].shift(1).rolling(window=7, min_periods=3).median()
        df["es_corte"] = (~df["es_hueco"]) & mediana_causal_7d.notna() & (
            df["demanda_m3"] < 0.70 * mediana_causal_7d
        )

        # Serie limpia causal (sin fuga futura): reemplaza huecos y cortes con mediana causal / ffill
        limpia = df["demanda_m3"].copy()
        limpia[df["es_corte"]] = np.nan
        # Para visualización e imputación causal del historial operativo
        mediana_relleno = limpia.shift(1).rolling(window=7, min_periods=1).median()
        limpia = limpia.fillna(mediana_relleno).ffill().bfill()
        df["demanda_limpia"] = limpia.astype(float)

        df["dow"] = df["fecha"].dt.dayofweek
        df["mes"] = df["fecha"].dt.month
        df["anio"] = df["fecha"].dt.year

        self.df = df

        validos = df.loc[~df["es_hueco"] & ~df["es_corte"], "demanda_m3"]
        con_feriado = df.loc[(~df["es_hueco"]) & (~df["es_corte"]) & (df["feriado"] == 1), "demanda_m3"]
        sin_feriado = df.loc[(~df["es_hueco"]) & (~df["es_corte"]) & (df["feriado"] == 0), "demanda_m3"]
        con_lluvia = df.loc[(~df["es_hueco"]) & (~df["es_corte"]) & (df["lluvia_mm"] > 2.0), "demanda_m3"]
        sin_lluvia = df.loc[(~df["es_hueco"]) & (~df["es_corte"]) & (df["lluvia_mm"] <= 0.1), "demanda_m3"]

        idx_max = validos.idxmax()
        idx_min = validos.idxmin()

        por_anio = {}
        for anio, grp in df.groupby("anio"):
            vals = grp.loc[~grp["es_hueco"] & ~grp["es_corte"], "demanda_m3"]
            por_anio[str(int(anio))] = {
                "promedio_m3": round(float(vals.mean()), 1),
                "max_m3": round(float(vals.max()), 1),
                "min_m3": round(float(vals.min()), 1),
                "dias": int(len(grp)),
                "cortes": int(grp["es_corte"].sum()),
                "huecos": int(grp["es_hueco"].sum()),
            }

        self.resumen_datos = {
            "sector": "Sector A · El Tambo (Huancayo)",
            "fecha_inicio": df["fecha"].iloc[0].strftime("%Y-%m-%d"),
            "fecha_fin": df["fecha"].iloc[-1].strftime("%Y-%m-%d"),
            "total_dias": int(len(df)),
            "huecos_detectados": int(df["es_hueco"].sum()),
            "cortes_detectados": int(df["es_corte"].sum()),
            "promedio_m3": round(float(validos.mean()), 1),
            "mediana_m3": round(float(validos.median()), 1),
            "desv_std_m3": round(float(validos.std()), 1),
            "p25_m3": round(float(validos.quantile(0.25)), 1),
            "p75_m3": round(float(validos.quantile(0.75)), 1),
            "p90_m3": round(float(validos.quantile(0.90)), 1),
            "max_normal_m3": round(float(validos.max()), 1),
            "fecha_max_normal": df.loc[idx_max, "fecha"].strftime("%Y-%m-%d"),
            "min_normal_m3": round(float(validos.min()), 1),
            "fecha_min_normal": df.loc[idx_min, "fecha"].strftime("%Y-%m-%d"),
            "temp_promedio_c": round(float(df["temp_c"].mean()), 1),
            "temp_min_c": round(float(df["temp_c"].min()), 1),
            "temp_max_c": round(float(df["temp_c"].max()), 1),
            "lluvia_promedio_mm": round(float(df["lluvia_mm"].mean()), 2),
            "dias_lluvia": int((df["lluvia_mm"] > 0).sum()),
            "dias_feriado": int((df["feriado"] == 1).sum()),
            "promedio_feriado_m3": round(float(con_feriado.mean()), 1) if len(con_feriado) else None,
            "promedio_laborable_m3": round(float(sin_feriado.mean()), 1) if len(sin_feriado) else None,
            "promedio_lluvioso_m3": round(float(con_lluvia.mean()), 1) if len(con_lluvia) else None,
            "promedio_seco_m3": round(float(sin_lluvia.mean()), 1) if len(sin_lluvia) else None,
            "corr_temp_demanda": round(float(df.loc[validos.index, ["temp_c", "demanda_m3"]].corr().iloc[0, 1]), 3),
            "corr_lluvia_demanda": round(float(df.loc[validos.index, ["lluvia_mm", "demanda_m3"]].corr().iloc[0, 1]), 3),
            "por_anio": por_anio,
        }

        # Patrón semanal
        sem = df.loc[~df["es_hueco"] & ~df["es_corte"]].groupby("dow")["demanda_m3"].agg(["mean", "std"]).reset_index()
        self.patron_semanal = [
            {
                "dia_idx": int(row["dow"]),
                "dia": DIAS_SEMANA_ES[int(row["dow"])],
                "promedio_m3": round(float(row["mean"]), 1),
                "std_m3": round(float(row["std"]), 1),
            }
            for _, row in sem.iterrows()
        ]

        # Patrón mensual
        men = df.loc[~df["es_hueco"] & ~df["es_corte"]].groupby("mes").agg(
            demanda_m3=("demanda_m3", "mean"),
            temp_c=("temp_c", "mean"),
            lluvia_mm=("lluvia_mm", "mean"),
        ).reset_index()
        self.patron_mensual = [
            {
                "mes_idx": int(row["mes"]),
                "mes": MESES_ES[int(row["mes"]) - 1],
                "promedio_m3": round(float(row["demanda_m3"]), 1),
                "temp_c": round(float(row["temp_c"]), 1),
                "lluvia_mm": round(float(row["lluvia_mm"]), 2),
            }
            for _, row in men.iterrows()
        ]

    def _cargar_artefactos(self) -> None:
        comp_path = ARTEFACTOS_DIR / "comparacion_modelos.csv"
        if comp_path.exists():
            cdf = pd.read_csv(comp_path)
            self.comparacion_modelos = [
                {
                    "modelo": str(r["modelo"]),
                    "rmse_media": round(float(r["RMSE_media"]), 2),
                    "rmse_std": None if pd.isna(r["RMSE_std"]) else round(float(r["RMSE_std"]), 2),
                    "mae_media": round(float(r["MAE_media"]), 2),
                    "mae_std": None if pd.isna(r["MAE_std"]) else round(float(r["MAE_std"]), 2),
                }
                for _, r in cdf.iterrows()
            ]

        redes_path = ARTEFACTOS_DIR / "resumen_redes.csv"
        if redes_path.exists():
            rdf = pd.read_csv(redes_path)
            self.resumen_redes = [
                {
                    "arquitectura": str(r["arquitectura"]),
                    "config": str(r["config"]),
                    "units": int(r["units"]),
                    "learning_rate": float(r["learning_rate"]),
                    "batch": int(r["batch"]),
                    "rmse_media": round(float(r["RMSE_media"]), 2),
                    "rmse_std": round(float(r["RMSE_std"]), 2),
                    "mae_media": round(float(r["MAE_media"]), 2),
                    "mae_std": round(float(r["MAE_std"]), 2),
                    "semillas": int(r["semillas"]),
                }
                for _, r in rdf.iterrows()
            ]

        sem_path = ARTEFACTOS_DIR / "resultados_por_semilla.csv"
        if sem_path.exists():
            sdf = pd.read_csv(sem_path)
            self.resultados_semillas = [
                {
                    "arquitectura": str(r["arquitectura"]),
                    "config": str(r["config"]),
                    "units": int(r["units"]),
                    "learning_rate": float(r["learning_rate"]),
                    "semilla": int(r["semilla"]),
                    "epocas": int(r["epocas_ejecutadas"]),
                    "rmse": round(float(r["RMSE"]), 2),
                    "mae": round(float(r["MAE"]), 2),
                }
                for _, r in sdf.iterrows()
            ]

    def _cargar_registro(self) -> None:
        for cand in [BASE_DIR / "registro.json", ROOT_DIR / "registro.json"]:
            if cand.exists():
                with open(cand, "r", encoding="utf-8") as f:
                    self.registro = json.load(f)
                return

    def obtener_ventana_reciente(self, fecha_fin: str | None = None) -> dict[str, Any]:
        """Devuelve los 28 días limpios más recientes (o hasta fecha_fin) para predecir el día siguiente."""
        if self.df is None or len(self.df) < 28:
            base = [5350.0] * 28
            hoy = date.today()
            return {
                "fecha_sugerida": (hoy + timedelta(days=1)).isoformat(),
                "historial": base,
                "fechas_historial": [(hoy - timedelta(days=27 - i)).isoformat() for i in range(28)],
                "temp_sugerida": 12.0,
                "lluvia_sugerida": 0.0,
                "feriado_sugerido": 0,
            }

        sub = self.df
        if fecha_fin:
            ts = pd.Timestamp(fecha_fin)
            filtrado = self.df[self.df["fecha"] < ts]
            if len(filtrado) >= 28:
                sub = filtrado

        ventana = sub.tail(28)
        ultima_fecha = ventana["fecha"].iloc[-1].date()
        siguiente_fecha = ultima_fecha + timedelta(days=1)

        # Si fecha_fin está en el dataset, usamos su clima real como sugerencia inicial
        temp_sug = round(float(ventana["temp_c"].tail(7).mean()), 1)
        lluvia_sug = round(float(ventana["lluvia_mm"].tail(7).mean()), 1)
        feriado_sug = 0
        demanda_real = None

        if fecha_fin:
            exacta = self.df[self.df["fecha"] == pd.Timestamp(fecha_fin)]
            if not exacta.empty:
                r = exacta.iloc[0]
                siguiente_fecha = r["fecha"].date()
                temp_sug = round(float(r["temp_c"]), 1)
                lluvia_sug = round(float(r["lluvia_mm"]), 1)
                feriado_sug = int(r["feriado"])
                if pd.notna(r["demanda_m3"]):
                    demanda_real = round(float(r["demanda_m3"]), 1)

        return {
            "fecha_sugerida": siguiente_fecha.isoformat(),
            "historial": [round(float(v), 1) for v in ventana["demanda_limpia"].values],
            "fechas_historial": [d.strftime("%Y-%m-%d") for d in ventana["fecha"]],
            "temp_sugerida": temp_sug,
            "lluvia_sugerida": lluvia_sug,
            "feriado_sugerido": feriado_sug,
            "demanda_real": demanda_real,
        }

    def obtener_serie_historica(self, dias: int = 90) -> dict[str, Any]:
        if self.df is None:
            return {"dias": 0, "registros": []}
        dias_clamped = max(14, min(int(dias), len(self.df)))
        sub = self.df.tail(dias_clamped)
        registros = []
        for _, r in sub.iterrows():
            registros.append({
                "fecha": r["fecha"].strftime("%Y-%m-%d"),
                "demanda_raw": None if pd.isna(r["demanda_m3"]) else round(float(r["demanda_m3"]), 1),
                "demanda_limpia": round(float(r["demanda_limpia"]), 1),
                "temp_c": round(float(r["temp_c"]), 1),
                "lluvia_mm": round(float(r["lluvia_mm"]), 1),
                "feriado": int(r["feriado"]),
                "es_hueco": bool(r["es_hueco"]),
                "es_corte": bool(r["es_corte"]),
            })
        return {
            "dias": len(registros),
            "cortes_en_periodo": int(sub["es_corte"].sum()),
            "huecos_en_periodo": int(sub["es_hueco"].sum()),
            "registros": registros,
        }

    def interpretar_demanda(
        self,
        demanda_m3: float,
        historial: list[float],
        temp_c: float,
        lluvia_mm: float,
        feriado: int,
        fecha_obj: date,
        mae_ref: float = 112.0,
        rmse_ref: float = 141.0,
    ) -> dict[str, Any]:
        """Traduce un pronóstico técnico (m³) en información útil para ciudadanos y operadores."""
        hist_arr = np.asarray(historial, dtype=float)
        prom_7d = float(np.mean(hist_arr[-7:])) if len(hist_arr) >= 7 else float(np.mean(hist_arr))
        prom_28d = float(np.mean(hist_arr))
        ayer = float(hist_arr[-1])
        hace_7d = float(hist_arr[-7]) if len(hist_arr) >= 7 else ayer

        prom_hist = float(self.resumen_datos.get("promedio_m3", 5450.0))
        p25 = float(self.resumen_datos.get("p25_m3", 5180.0))
        p75 = float(self.resumen_datos.get("p75_m3", 5700.0))
        p90 = float(self.resumen_datos.get("p90_m3", 5920.0))

        delta_7d_pct = ((demanda_m3 - prom_7d) / prom_7d) * 100.0 if prom_7d > 0 else 0.0
        delta_hist_pct = ((demanda_m3 - prom_hist) / prom_hist) * 100.0 if prom_hist > 0 else 0.0

        # Nivel de alerta comprensible para cualquier persona
        if demanda_m3 >= p90:
            nivel = "muy_alta"
            etiqueta = "Demanda Muy Alta"
            color = "danger"
            resumen_ciudadano = (
                "Se espera un pico elevado de consumo en El Tambo. Conviene evitar riego de jardines, "
                "lavado de autos y acumular agua solo si el reservorio de tu zona suele bajar presión en horas punta."
            )
            accion_operativa = (
                "Activar bombeo a máxima capacidad en horas valle (madrugada), verificar válvulas reguladoras "
                "y mantener reserva de seguridad en reservorios cabecera."
            )
            horas_bombeo = 22
        elif demanda_m3 >= p75:
            nivel = "alta"
            etiqueta = "Demanda Alta"
            color = "warning"
            resumen_ciudadano = (
                "El consumo proyectado está por encima del promedio habitual. Prioriza el uso doméstico esencial "
                "y programa el lavado de ropa temprano por la mañana o en la noche."
            )
            accion_operativa = (
                "Reforzar el turno de bombeo vespertino (+10 % de caudal) y monitorear presión en zonas altas del sector."
            )
            horas_bombeo = 20
        elif demanda_m3 <= p25:
            nivel = "baja"
            etiqueta = "Demanda Baja"
            color = "info"
            resumen_ciudadano = (
                "Se prevé un consumo tranquilo en el sector, con presión estable durante todo el día."
            )
            accion_operativa = (
                "Ventana ideal para mantenimiento preventivo de bombas, purga de redes y optimización energética."
            )
            horas_bombeo = 16
        else:
            nivel = "normal"
            etiqueta = "Demanda Normal"
            color = "success"
            resumen_ciudadano = (
                "El abastecimiento estimado se encuentra dentro del rango normal del Sector A (El Tambo). "
                "Mantén hábitos regulares de consumo responsable."
            )
            accion_operativa = (
                "Operación estándar de bombeo y nivel nominal en reservorios con seguimiento habitual."
            )
            horas_bombeo = 18

        # Equivalencias cotidianas (muy útiles para el usuario común)
        litros = demanda_m3 * 1000.0
        tanques_1100l = int(round(litros / 1100.0))
        familias_aprox = int(round(litros / 800.0))  # ~4 personas x 200 L/persona/día
        piscinas_olimpicas = round(demanda_m3 / 2500.0, 2)
        reserva_recomendada_m3 = round(demanda_m3 * 1.15 + mae_ref, 1)

        # Factores explicativos
        factores = []
        if temp_c >= 14.5:
            factores.append(f"Temperatura elevada ({temp_c:.1f} °C): suele incrementar el consumo domiciliario.")
        elif temp_c <= 9.0:
            factores.append(f"Temperatura fría ({temp_c:.1f} °C): tiende a moderar la demanda de agua.")
        else:
            factores.append(f"Temperatura templada ({temp_c:.1f} °C): impacto moderado sobre el consumo.")

        if lluvia_mm >= 5.0:
            factores.append(f"Lluvia pronosticada ({lluvia_mm:.1f} mm): reduce riego y consumo exterior.")
        elif lluvia_mm == 0:
            factores.append("Día seco (0 mm de lluvia): mayor probabilidad de consumo en limpieza y riego.")
        else:
            factores.append(f"Llovizna ligera ({lluvia_mm:.1f} mm): efecto leve en la demanda.")

        dia_nombre = DIAS_SEMANA_ES[fecha_obj.weekday()]
        if feriado == 1:
            factores.append(f"{dia_nombre} feriado: cambia la rutina diaria de hogares y comercios.")
        elif fecha_obj.weekday() >= 5:
            factores.append(f"Fin de semana ({dia_nombre}): suele concentrar mayor uso doméstico en casa.")
        else:
            factores.append(f"Día laborable ({dia_nombre}): patrón regular residencial y comercial.")

        consejos = [
            "Cierra el caño al cepillarte o enjabonar platos: ahorras hasta 12 litros por minuto.",
            "Revisa periódicamente la cisterna, inodoro y llaves para detectar fugas silenciosas.",
        ]
        if nivel in ("alta", "muy_alta"):
            consejos.insert(0, "Evita regar jardines o lavar vehículos entre las 10:00 y 16:00 horas.")
            consejos.append("Usa la lavadora con carga completa preferiblemente en horario nocturno.")
        elif lluvia_mm >= 5.0:
            consejos.insert(0, "Aprovecha la lluvia prevista para suspender el riego de plantas y áreas verdes.")
        else:
            consejos.append("Reutiliza el agua del último enjuague para limpieza de patios o pisos.")

        return {
            "nivel_alerta": nivel,
            "etiqueta_alerta": etiqueta,
            "color": color,
            "dia_semana": dia_nombre,
            "rango_estimado_m3": {
                "min": round(max(1.0, demanda_m3 - rmse_ref), 1),
                "max": round(demanda_m3 + rmse_ref, 1),
                "margen_mae": round(mae_ref, 1),
                "margen_rmse": round(rmse_ref, 1),
            },
            "comparacion": {
                "promedio_7d_m3": round(prom_7d, 1),
                "promedio_28d_m3": round(prom_28d, 1),
                "persistencia_ayer_m3": round(ayer, 1),
                "estacional_7d_m3": round(hace_7d, 1),
                "promedio_historico_m3": round(prom_hist, 1),
                "variacion_vs_7d_pct": round(delta_7d_pct, 2),
                "variacion_vs_hist_pct": round(delta_hist_pct, 2),
            },
            "equivalencias_ciudadanas": {
                "litros_totales": int(round(litros)),
                "tanques_domesticos_1100l": tanques_1100l,
                "familias_abastecidas_aprox": familias_aprox,
                "piscinas_olimpicas": piscinas_olimpicas,
            },
            "operacion": {
                "reserva_recomendada_m3": reserva_recomendada_m3,
                "horas_bombeo_sugeridas": horas_bombeo,
                "accion_operativa": accion_operativa,
            },
            "resumen_ciudadano": resumen_ciudadano,
            "factores": factores,
            "consejos_ahorro": consejos,
            "aviso_datos_sinteticos": (
                "Nota transparente: este pronóstico utiliza datos sintéticos del curso IA II (UPLA) "
                "y modela demanda normal (no predice cortes imprevistos por rotura de tuberías)."
            ),
        }


analitica = AnaliticaAgua()
