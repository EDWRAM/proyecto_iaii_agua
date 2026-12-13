import hashlib
import json
import math
import os
import time
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

import numpy as np
import tensorflow as tf
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from servicio.analitica import analitica
from servicio.chatbot import AquaBot


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

MODEL_PATH = Path(os.getenv("MODEL_PATH", BASE_DIR / "modelo_final.keras"))
PREPROCESS_PATH = Path(os.getenv("PREPROCESS_PATH", BASE_DIR / "preprocesamiento.json"))
SHA_PATH = Path(os.getenv("MODEL_SHA_PATH", BASE_DIR / "modelo_final.sha256"))
MODEL_VERSION = os.getenv("MODEL_VERSION", "v1.0")


def sha256_archivo(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloque in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloque)
    return h.hexdigest()


if not MODEL_PATH.exists():
    raise RuntimeError(f"No existe el modelo: {MODEL_PATH}")

if not PREPROCESS_PATH.exists():
    raise RuntimeError(f"No existe el preprocesamiento: {PREPROCESS_PATH}")

if not SHA_PATH.exists():
    raise RuntimeError(
        f"No existe la huella SHA-256: {SHA_PATH}. "
        "Ejecuta primero generar_sha256.py"
    )

sha_real = sha256_archivo(MODEL_PATH)
sha_esperado = SHA_PATH.read_text(encoding="utf-8").strip().split()[0]

if sha_real.lower() != sha_esperado.lower():
    raise RuntimeError(
        "La huella SHA-256 del modelo NO coincide. "
        "Se cancela la carga por seguridad."
    )

with open(PREPROCESS_PATH, "r", encoding="utf-8") as f:
    PRE = json.load(f)

WINDOW = int(PRE["window"])
ARQUITECTURA = str(PRE["arquitectura"]).upper()

hist_mean = float(PRE["hist_mean"])
hist_std = float(PRE["hist_std"])
y_mean = float(PRE["y_mean"])
y_std = float(PRE["y_std"])

exog_mean = np.asarray(PRE["exog_mean"], dtype=np.float32)
exog_std = np.asarray(PRE["exog_std"], dtype=np.float32)
exog_std[exog_std == 0] = 1.0

modelo = tf.keras.models.load_model(MODEL_PATH, compile=False)

# Precalentamiento único al arrancar para minimizar latencia p95 en la primera petición.
def _warmup_modelo() -> None:
    h_dummy = np.zeros((1, WINDOW), dtype=np.float32)
    e_dummy = np.zeros((1, len(exog_mean)), dtype=np.float32)
    if ARQUITECTURA == "MLP":
        x_dummy = np.hstack([h_dummy, e_dummy]).astype(np.float32)
        _ = modelo(tf.constant(x_dummy), training=False)
    elif ARQUITECTURA == "GRU":
        h_gru = h_dummy[..., np.newaxis].astype(np.float32)
        _ = modelo([tf.constant(h_gru), tf.constant(e_dummy)], training=False)


_warmup_modelo()

app = FastAPI(
    title="IA II - Pronóstico de demanda de agua (AquaForecast El Tambo)",
    description=(
        "Servicio en producción de pronóstico diario de demanda de agua potable para el "
        "Sector A (El Tambo, Huancayo) con red neuronal GRU verificada por SHA-256, "
        "dashboard ciudadano/operativo y asistente AquaBot."
    ),
    version=MODEL_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class CasoPrediccion(BaseModel):
    fecha: date
    historial: list[float] = Field(min_length=28, max_length=28)
    temp_c: float
    lluvia_mm: float = Field(ge=0)
    feriado: Literal[0, 1]

    @field_validator("historial")
    @classmethod
    def validar_historial(cls, valores):
        if len(valores) != 28:
            raise ValueError("El historial debe contener exactamente 28 valores")
        arr = np.asarray(valores, dtype=float)
        if not np.isfinite(arr).all():
            raise ValueError("El historial contiene valores no finitos")
        if np.any(arr <= 0):
            raise ValueError("El historial debe contener demandas positivas")
        return valores

    @field_validator("temp_c")
    @classmethod
    def validar_temp(cls, valor):
        if not np.isfinite(valor):
            raise ValueError("temp_c debe ser finito")
        return valor


class LotePrediccion(BaseModel):
    casos: list[CasoPrediccion] = Field(min_length=1, max_length=256)


class DiaEscenario(BaseModel):
    fecha: date
    temp_c: float
    lluvia_mm: float = Field(ge=0)
    feriado: Literal[0, 1]


class SolicitudSemana(BaseModel):
    historial_inicial: list[float] = Field(min_length=28, max_length=28)
    dias: list[DiaEscenario] = Field(min_length=1, max_length=14)


class MensajeChat(BaseModel):
    mensaje: str = Field(min_length=1, max_length=1000)


def variables_calendario(fecha_obj: date) -> list[float]:
    # Equivalente exacto a pd.Timestamp.dayofweek (0=lun..6=dom) y dayofyear (1..366), sin sobrecosto.
    dow = fecha_obj.weekday()
    doy = fecha_obj.timetuple().tm_yday

    return [
        math.sin(2.0 * math.pi * dow / 7.0),
        math.cos(2.0 * math.pi * dow / 7.0),
        math.sin(2.0 * math.pi * doy / 365.25),
        math.cos(2.0 * math.pi * doy / 365.25),
    ]


def preparar(casos: list[CasoPrediccion]):
    H = []
    E = []

    for c in casos:
        hist = np.asarray(c.historial, dtype=np.float32)

        exog = np.asarray(
            [
                float(c.temp_c),
                float(c.lluvia_mm),
                float(c.feriado),
                *variables_calendario(c.fecha),
            ],
            dtype=np.float32,
        )

        H.append(hist)
        E.append(exog)

    H = np.asarray(H, dtype=np.float32)
    E = np.asarray(E, dtype=np.float32)

    Hn = (H - hist_mean) / hist_std
    En = (E - exog_mean) / exog_std

    return Hn, En


def inferir(casos: list[CasoPrediccion]) -> np.ndarray:
    Hn, En = preparar(casos)

    if ARQUITECTURA == "MLP":
        X = np.hstack([Hn, En]).astype(np.float32)
        pred_n = modelo(tf.constant(X), training=False).numpy().reshape(-1)

    elif ARQUITECTURA == "GRU":
        Hgru = Hn[..., np.newaxis].astype(np.float32)
        pred_n = modelo([tf.constant(Hgru), tf.constant(En)], training=False).numpy().reshape(-1)

    else:
        raise RuntimeError(f"Arquitectura no soportada: {ARQUITECTURA}")

    pred = pred_n * y_std + y_mean

    # Garantía mínima de salida válida y positiva.
    pred = np.maximum(pred, 1.0)

    return pred.astype(float)


def _estado_detallado() -> dict:
    return {
        "estado": "ok",
        "modelo": MODEL_VERSION,
        "arquitectura": ARQUITECTURA,
        "config": PRE.get("config", "GRU_B"),
        "archivo_modelo": MODEL_PATH.name,
        "sha256": sha_real,
        "sha256_verificado": True,
        "ventana_dias": WINDOW,
        "rmse_validacion": round(float(PRE.get("rmse_validacion_modelo_representativo", 141.78)), 2),
        "mae_validacion": round(float(PRE.get("mae_validacion_modelo_representativo", 111.96)), 2),
    }


def _predecir_simple(
    fecha_str: str,
    historial: list[float],
    temp_c: float,
    lluvia_mm: float,
    feriado: int,
) -> float:
    caso = CasoPrediccion(
        fecha=date.fromisoformat(fecha_str),
        historial=historial,
        temp_c=temp_c,
        lluvia_mm=lluvia_mm,
        feriado=1 if int(feriado) == 1 else 0,
    )
    return float(inferir([caso])[0])


aquabot = AquaBot(
    analitica=analitica,
    predecir_fn=_predecir_simple,
    obtener_estado_fn=_estado_detallado,
)


# ==============================================================================
# CONTRATO OFICIAL EVALUADO POR autoverificar_contrato.py (NO MODIFICAR ESQUEMA)
# ==============================================================================

@app.get("/salud")
def salud():
    return {
        "estado": "ok",
        "modelo": MODEL_VERSION,
    }


@app.post("/predecir")
def predecir(caso: CasoPrediccion):
    valor = float(inferir([caso])[0])

    return {
        "demanda_m3": valor,
        "modelo": MODEL_VERSION,
    }


@app.post("/predecir_lote")
def predecir_lote(lote: LotePrediccion):
    pred = inferir(lote.casos)

    resultados = [
        {
            "demanda_m3": float(v),
            "modelo": MODEL_VERSION,
        }
        for v in pred
    ]

    return {
        "n": len(resultados),
        "resultados": resultados,
    }


# ==============================================================================
# DASHBOARD CIUDADANO/OPERATIVO Y CHATBOT AQUABOT
# ==============================================================================

@app.get("/", include_in_schema=False)
def dashboard_home():
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {
        "mensaje": "API AquaForecast activa. Consulta /docs o /salud.",
        "modelo": MODEL_VERSION,
    }


@app.get("/api/resumen", tags=["Dashboard"])
def api_resumen(fecha_ref: str | None = Query(default=None)):
    ventana = analitica.obtener_ventana_reciente(fecha_fin=fecha_ref)
    t0 = time.perf_counter()
    valor = _predecir_simple(
        ventana["fecha_sugerida"],
        ventana["historial"],
        ventana["temp_sugerida"],
        ventana["lluvia_sugerida"],
        ventana["feriado_sugerido"],
    )
    latencia_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    interp = analitica.interpretar_demanda(
        demanda_m3=valor,
        historial=ventana["historial"],
        temp_c=ventana["temp_sugerida"],
        lluvia_mm=ventana["lluvia_sugerida"],
        feriado=ventana["feriado_sugerido"],
        fecha_obj=date.fromisoformat(ventana["fecha_sugerida"]),
        mae_ref=float(PRE.get("mae_validacion_modelo_representativo", 111.96)),
        rmse_ref=float(PRE.get("rmse_validacion_modelo_representativo", 141.78)),
    )

    return {
        "servicio": _estado_detallado(),
        "pronostico_destacado": {
            "fecha": ventana["fecha_sugerida"],
            "demanda_m3": round(valor, 1),
            "demanda_real": ventana.get("demanda_real"),
            "temp_c": ventana["temp_sugerida"],
            "lluvia_mm": ventana["lluvia_sugerida"],
            "feriado": ventana["feriado_sugerido"],
            "latencia_ms": latencia_ms,
            "interpretacion": interp,
        },
        "ventana_reciente": ventana,
        "resumen_datos": analitica.resumen_datos,
        "patron_semanal": analitica.patron_semanal,
        "patron_mensual": analitica.patron_mensual,
    }


@app.get("/api/historico", tags=["Dashboard"])
def api_historico(dias: int = Query(default=90, ge=14, le=1826)):
    return analitica.obtener_serie_historica(dias=dias)


@app.get("/api/modelos", tags=["MLOps"])
def api_modelos():
    return {
        "servicio": _estado_detallado(),
        "preprocesamiento": {
            "window": WINDOW,
            "fecha_corte": PRE.get("fecha_corte"),
            "arquitectura": ARQUITECTURA,
            "config": PRE.get("config"),
            "criterio_corte": PRE.get("criterio_corte"),
            "exog_order": PRE.get("exog_order", []),
            "rmse_medio_configuracion": round(float(PRE.get("rmse_medio_configuracion", 141.02)), 2),
            "rmse_std_configuracion": round(float(PRE.get("rmse_std_configuracion", 2.11)), 2),
        },
        "comparacion_modelos": analitica.comparacion_modelos,
        "resumen_redes": analitica.resumen_redes,
        "resultados_semillas": analitica.resultados_semillas,
        "registro": analitica.registro,
    }


@app.post("/api/simular", tags=["Dashboard"])
def api_simular(caso: CasoPrediccion):
    t0 = time.perf_counter()
    valor = float(inferir([caso])[0])
    latencia_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    interp = analitica.interpretar_demanda(
        demanda_m3=valor,
        historial=caso.historial,
        temp_c=caso.temp_c,
        lluvia_mm=caso.lluvia_mm,
        feriado=caso.feriado,
        fecha_obj=caso.fecha,
        mae_ref=float(PRE.get("mae_validacion_modelo_representativo", 111.96)),
        rmse_ref=float(PRE.get("rmse_validacion_modelo_representativo", 141.78)),
    )

    return {
        "demanda_m3": round(valor, 2),
        "modelo": MODEL_VERSION,
        "latencia_ms": latencia_ms,
        "entrada": caso.model_dump(mode="json"),
        "interpretacion": interp,
    }


@app.post("/api/pronostico_semana", tags=["Dashboard"])
def api_pronostico_semana(solicitud: SolicitudSemana):
    ventana_actual = [float(v) for v in solicitud.historial_inicial]
    resultados = []
    t_total = time.perf_counter()

    for d in solicitud.dias:
        caso = CasoPrediccion(
            fecha=d.fecha,
            historial=ventana_actual[-28:],
            temp_c=d.temp_c,
            lluvia_mm=d.lluvia_mm,
            feriado=d.feriado,
        )
        pred = float(inferir([caso])[0])
        interp = analitica.interpretar_demanda(
            demanda_m3=pred,
            historial=ventana_actual[-28:],
            temp_c=d.temp_c,
            lluvia_mm=d.lluvia_mm,
            feriado=d.feriado,
            fecha_obj=d.fecha,
        )
        resultados.append({
            "fecha": d.fecha.isoformat(),
            "dia_semana": interp["dia_semana"],
            "temp_c": d.temp_c,
            "lluvia_mm": d.lluvia_mm,
            "feriado": d.feriado,
            "demanda_m3": round(pred, 1),
            "reserva_recomendada_m3": interp["operacion"]["reserva_recomendada_m3"],
            "horas_bombeo": interp["operacion"]["horas_bombeo_sugeridas"],
            "etiqueta_alerta": interp["etiqueta_alerta"],
            "color": interp["color"],
            "familias": interp["equivalencias_ciudadanas"]["familias_abastecidas_aprox"],
        })
        # Alimentación autorregresiva para proyectar los días siguientes
        ventana_actual.append(pred)

    demandas = [r["demanda_m3"] for r in resultados]
    return {
        "modelo": MODEL_VERSION,
        "latencia_total_ms": round((time.perf_counter() - t_total) * 1000.0, 2),
        "total_periodo_m3": round(sum(demandas), 1),
        "promedio_diario_m3": round(float(np.mean(demandas)), 1),
        "pico_dia": max(resultados, key=lambda x: x["demanda_m3"]),
        "dias": resultados,
    }


@app.post("/api/autoverificar", tags=["MLOps"])
def api_autoverificar():
    """Ejecuta una verificación rápida del contrato y mide la latencia p95 real."""
    ventana = analitica.obtener_ventana_reciente()
    caso_ej = CasoPrediccion(
        fecha=date.fromisoformat(ventana["fecha_sugerida"]),
        historial=ventana["historial"],
        temp_c=ventana["temp_sugerida"],
        lluvia_mm=ventana["lluvia_sugerida"],
        feriado=ventana["feriado_sugerido"],
    )

    latencias = []
    for _ in range(25):
        t0 = time.perf_counter()
        val = float(inferir([caso_ej])[0])
        latencias.append((time.perf_counter() - t0) * 1000.0)

    p50 = round(float(np.percentile(latencias, 50)), 2)
    p95 = round(float(np.percentile(latencias, 95)), 2)

    # Consistencia individual vs lote
    lote_casos = [
        CasoPrediccion(
            fecha=date.fromisoformat(ventana["fecha_sugerida"]) + timedelta(days=i),
            historial=ventana["historial"],
            temp_c=ventana["temp_sugerida"] + (i - 1) * 0.5,
            lluvia_mm=max(0.0, ventana["lluvia_sugerida"]),
            feriado=ventana["feriado_sugerido"],
        )
        for i in range(5)
    ]
    preds_lote = inferir(lote_casos)
    preds_ind = [float(inferir([c])[0]) for c in lote_casos]
    diff_max = round(float(max(abs(a - b) for a, b in zip(preds_lote, preds_ind))), 5)

    return {
        "ok": bool(math.isfinite(val) and val > 0 and p95 < 500 and diff_max <= 1.0),
        "modelo": MODEL_VERSION,
        "sha256_verificado": True,
        "prediccion_muestra_m3": round(val, 2),
        "latencia_p50_ms": p50,
        "latencia_p95_ms": p95,
        "cumple_p95_500ms": p95 < 500.0,
        "diferencia_lote_vs_individual_m3": diff_max,
        "cumple_consistencia_1m3": diff_max <= 1.0,
    }


@app.post("/api/chat", tags=["AquaBot"])
async def api_chat(req: MensajeChat):
    return await aquabot.responder(req.mensaje)
