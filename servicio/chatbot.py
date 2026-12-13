"""AquaBot: Asistente conversacional híbrido para AquaForecast (Sector A - El Tambo).

Funciona 100 % en local sin depender de APIs externas (con inferencia real del modelo GRU
y consultas directas a los datos históricos y artefactos MLOps). Opcionalmente, si se define
la variable de entorno GEMINI_API_KEY, enriquece la redacción usando Gemini manteniendo los
datos calculados reales como única fuente de verdad.
"""
from __future__ import annotations

import os
import re
import unicodedata
from datetime import date, timedelta
from typing import Any, Callable

import httpx

from servicio.analitica import DIAS_SEMANA_ES, AnaliticaAgua


def _normalizar(texto: str) -> str:
    s = unicodedata.normalize("NFD", texto.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", s).strip()


def _extraer_parametros_escenario(texto_norm: str, ventana: dict[str, Any]) -> dict[str, Any]:
    """Extrae fecha, temperatura, lluvia y feriado desde lenguaje natural en español."""
    fecha_str = ventana["fecha_sugerida"]
    temp_c = float(ventana["temp_sugerida"])
    lluvia_mm = float(ventana["lluvia_sugerida"])
    feriado = int(ventana["feriado_sugerido"])

    # Fecha explícita YYYY-MM-DD
    m_fecha = re.search(r"\b(202\d-\d{2}-\d{2})\b", texto_norm)
    if m_fecha:
        try:
            date.fromisoformat(m_fecha.group(1))
            fecha_str = m_fecha.group(1)
        except ValueError:
            pass
    else:
        # Día de la semana mencionado (ej. "domingo", "sabado")
        dias_map = {
            "lunes": 0, "martes": 1, "miercoles": 2, "jueves": 3,
            "viernes": 4, "sabado": 5, "domingo": 6,
        }
        base_d = date.fromisoformat(fecha_str)
        for nombre, idx in dias_map.items():
            if re.search(rf"\b{nombre}\b", texto_norm):
                delta = (idx - base_d.weekday()) % 7
                fecha_str = (base_d + timedelta(days=delta)).isoformat()
                break

    # Temperatura explícita (ej. "16 grados", "18.5°c", "15 c", "temp 14")
    m_temp = re.search(r"(-?\d+(?:[.,]\d+)?)\s*(?:°\s*c|grados?\b|°\b|\bc\b)", texto_norm)
    if not m_temp:
        m_temp = re.search(r"(?:temperatura|temp)\s*(?:de|=|:)?\s*(-?\d+(?:[.,]\d+)?)", texto_norm)
    if m_temp:
        temp_c = max(0.0, min(35.0, float(m_temp.group(1).replace(",", "."))))
    elif any(p in texto_norm for p in ["calor", "caluroso", "soleado", "bochorno"]):
        temp_c = 17.5
    elif any(p in texto_norm for p in ["frio", "helada", "helado"]):
        temp_c = 7.5

    # Lluvia explícita (ej. "12 mm", "lluvia de 8")
    m_lluvia = re.search(r"(\d+(?:[.,]\d+)?)\s*mm\b", texto_norm)
    if not m_lluvia:
        m_lluvia = re.search(r"lluvia\s*(?:de|=|:)?\s*(\d+(?:[.,]\d+)?)", texto_norm)
    if m_lluvia:
        lluvia_mm = max(0.0, min(100.0, float(m_lluvia.group(1).replace(",", "."))))
    elif any(p in texto_norm for p in ["sin lluvia", "seco", "no llueve", "nada de lluvia"]):
        lluvia_mm = 0.0
    elif any(p in texto_norm for p in ["lluvia fuerte", "tormenta", "aguacero"]):
        lluvia_mm = 18.0
    elif any(p in texto_norm for p in ["llueve", "lluvioso", "lluvia", "llovizna"]):
        lluvia_mm = 8.5

    # Feriado
    if any(p in texto_norm for p in ["no feriado", "no es feriado", "laborable", "dia normal"]):
        feriado = 0
    elif any(p in texto_norm for p in ["feriado", "semana santa", "festivo", "fiestas patrias", "navidad", "ano nuevo"]):
        feriado = 1

    return {
        "fecha": fecha_str,
        "temp_c": round(temp_c, 1),
        "lluvia_mm": round(lluvia_mm, 1),
        "feriado": feriado,
    }


async def _enriquecer_con_gemini(
    pregunta: str,
    respuesta_base: str,
    contexto_datos: str,
) -> str | None:
    """Opcional: si existe GEMINI_API_KEY, redacta una respuesta más natural con Gemini."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    modelo_gemini = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{modelo_gemini}:generateContent?key={api_key}"
    )
    prompt = (
        "Eres AquaBot, el asistente virtual de AquaForecast (pronóstico diario de agua potable "
        "para el Sector A - El Tambo, Huancayo, proyecto de Inteligencia Artificial II - UPLA).\n"
        "Reglas estrictas:\n"
        "1. Responde en español claro, cordial y útil para un usuario común.\n"
        "2. Usa ÚNICAMENTE los números y hechos del bloque de DATOS REALES; no inventes métricas.\n"
        "3. Sé conciso (máximo 140 palabras) y usa viñetas cuando ayude.\n\n"
        f"DATOS REALES:\n{contexto_datos}\n\n"
        f"RESPUESTA BASE:\n{respuesta_base}\n\n"
        f"PREGUNTA DEL USUARIO:\n{pregunta}"
    )

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.post(
                url,
                json={"contents": [{"parts": [{"text": prompt}]}]},
            )
            if resp.status_code != 200:
                return None
            data = resp.json()
            cands = data.get("candidates") or []
            if not cands:
                return None
            parts = cands[0].get("content", {}).get("parts", [])
            texto = "".join(p.get("text", "") for p in parts).strip()
            return texto or None
    except Exception:
        return None


class AquaBot:
    """Motor conversacional conectado en vivo a la red neuronal GRU y a la analítica."""

    def __init__(
        self,
        analitica: AnaliticaAgua,
        predecir_fn: Callable[[str, list[float], float, float, int], float],
        obtener_estado_fn: Callable[[], dict[str, Any]],
    ) -> None:
        self.analitica = analitica
        self.predecir_fn = predecir_fn
        self.obtener_estado_fn = obtener_estado_fn

    async def responder(self, mensaje: str) -> dict[str, Any]:
        norm = _normalizar(mensaje)
        estado = self.obtener_estado_fn()
        resumen = self.analitica.resumen_datos
        prediccion_payload: dict[str, Any] | None = None
        intencion = "general"
        sugerencias = [
            "¿Cuánta agua se necesitará mañana con 16°C y sin lluvia?",
            "¿Qué día de la semana se consume más agua?",
            "¿Por qué se eligió el modelo GRU?",
            "Dame consejos para ahorrar agua en casa",
        ]

        # 1. Saludo / Bienvenida
        if re.fullmatch(r"(hola+|buenas?(?: dias| tardes| noches)?|hey|saludos|que tal|ayuda|menu)", norm):
            intencion = "saludo"
            respuesta = (
                f"¡Hola! Soy **AquaBot**, tu asistente inteligente de **AquaForecast El Tambo** "
                f"(modelo **{estado['modelo']}** activo y verificado con SHA-256).\n\n"
                "Puedo ayudarte con:\n"
                "• **Pronósticos en vivo:** dime temperatura, lluvia o si es feriado y calculo la demanda con la red GRU.\n"
                "• **Datos históricos (2021–2025):** promedios, picos, meses críticos y cortes detectados.\n"
                "• **Consejos ciudadanos:** cómo impacta la demanda en tu hogar y cómo ahorrar agua.\n"
                "• **Detalle técnico / defensa UPLA:** comparación de modelos, seguridad SHA-256 y rollback Docker."
            )

        # 2. Pronóstico en vivo con el modelo GRU
        elif any(
            p in norm
            for p in [
                "pronostic", "predec", "predic", "cuanta agua", "demanda para",
                "manana", "si hace", "si llueve", "simula", "escenario",
                "grados", "feriado con", "semana santa",
            ]
        ) and not any(p in norm for p in ["por que", "como funciona", "como se entreno", "que modelo", "arquitectura"]):
            intencion = "prediccion_en_vivo"
            ventana = self.analitica.obtener_ventana_reciente()
            params = _extraer_parametros_escenario(norm, ventana)
            valor_m3 = float(
                self.predecir_fn(
                    params["fecha"],
                    ventana["historial"],
                    params["temp_c"],
                    params["lluvia_mm"],
                    params["feriado"],
                )
            )
            fecha_obj = date.fromisoformat(params["fecha"])
            interp = self.analitica.interpretar_demanda(
                demanda_m3=valor_m3,
                historial=ventana["historial"],
                temp_c=params["temp_c"],
                lluvia_mm=params["lluvia_mm"],
                feriado=params["feriado"],
                fecha_obj=fecha_obj,
            )
            eq = interp["equivalencias_ciudadanas"]
            op = interp["operacion"]
            comp = interp["comparacion"]
            signo = "+" if comp["variacion_vs_7d_pct"] >= 0 else ""

            respuesta = (
                f"**Pronóstico en vivo ({params['fecha']} · {interp['dia_semana']}):**\n"
                f"• **Demanda estimada:** **{valor_m3:,.1f} m³** (rango ±RMSE: {interp['rango_estimado_m3']['min']:,.0f} – {interp['rango_estimado_m3']['max']:,.0f} m³)\n"
                f"• **Nivel:** **{interp['etiqueta_alerta']}** ({signo}{comp['variacion_vs_7d_pct']:.1f}% vs. últimos 7 días)\n"
                f"• **Escenario usado:** {params['temp_c']} °C · {params['lluvia_mm']} mm de lluvia · "
                f"{'Feriado' if params['feriado'] == 1 else 'Laborable'}\n"
                f"• **En términos cotidianos:** equivale a ~**{eq['familias_abastecidas_aprox']:,} familias** "
                f"o **{eq['tanques_domesticos_1100l']:,} tanques** de 1,100 L.\n"
                f"• **Recomendación:** {interp['resumen_ciudadano']}\n"
                f"• **Operación sugerida:** reserva recomendada de **{op['reserva_recomendada_m3']:,.0f} m³** "
                f"(~{op['horas_bombeo_sugeridas']} h de bombeo)."
            )
            prediccion_payload = {
                "fecha": params["fecha"],
                "dia_semana": interp["dia_semana"],
                "demanda_m3": round(valor_m3, 1),
                "modelo": estado["modelo"],
                "etiqueta_alerta": interp["etiqueta_alerta"],
                "color": interp["color"],
                "temp_c": params["temp_c"],
                "lluvia_mm": params["lluvia_mm"],
                "feriado": params["feriado"],
                "familias": eq["familias_abastecidas_aprox"],
                "reserva_m3": op["reserva_recomendada_m3"],
            }
            sugerencias = [
                "¿Y si llueve fuerte (18 mm) y hace 8°C?",
                "¿Qué pasa si es feriado caluroso con 18°C?",
                "¿Cuál fue el día con mayor demanda histórica?",
            ]

        # 3. Consultas sobre cortes de agua (para usuario común vs. limpieza de datos)
        elif any(p in norm for p in ["corte", "cortes", "hueco", "huecos", "limpieza", "sin agua", "se va el agua"]):
            intencion = "cortes_y_limpieza"
            respuesta = (
                "En el histórico público de El Tambo (2021–2025) detectamos:\n"
                f"• **{resumen.get('huecos_detectados', 25)} huecos** (días sin medición).\n"
                f"• **{resumen.get('cortes_detectados', 0)} cortes de servicio** (caídas bruscas menores al **70 %** de la mediana causal de los 7 días previos).\n\n"
                "**¿Qué significa para ti como ciudadano?**\n"
                "El modelo predice la **demanda normal esperada** para programar bombeo y reservorios; "
                "**no predice cortes imprevistos** por rotura de tuberías o mantenimiento de emergencia. "
                "En el entrenamiento, los cortes se trataron de forma **causal** (solo usando el pasado) para que la red no confunda un corte con baja demanda."
            )
            sugerencias = [
                "¿Cuánta agua se necesitará mañana?",
                "¿Cómo evitaron la fuga de datos?",
                "Dame consejos para ahorrar agua en casa",
            ]

        # 4. Patrón semanal / días de mayor consumo
        elif any(p in norm for p in ["dia de la semana", "dias de la semana", "fin de semana", "sabado", "domingo", "que dia"]):
            intencion = "patron_semanal"
            ordenados = sorted(self.analitica.patron_semanal, key=lambda x: x["promedio_m3"], reverse=True)
            top = ordenados[0] if ordenados else {"dia": "Domingo", "promedio_m3": 0}
            low = ordenados[-1] if ordenados else {"dia": "Miércoles", "promedio_m3": 0}
            lista = "\n".join(
                f"• **{d['dia']}:** {d['promedio_m3']:,.1f} m³/día" for d in self.analitica.patron_semanal
            )
            respuesta = (
                f"Según los 5 años de registros del Sector A (El Tambo), el día de **mayor consumo** es el "
                f"**{top['dia']}** ({top['promedio_m3']:,.1f} m³) y el de **menor consumo** es el "
                f"**{low['dia']}** ({low['promedio_m3']:,.1f} m³):\n\n{lista}"
            )
            sugerencias = [
                "¿En qué meses se consume más agua?",
                "Pronostica el próximo domingo con 15°C",
                "¿Cómo influye la lluvia y el calor?",
            ]

        # 5. Patrón mensual / estacionalidad
        elif any(p in norm for p in ["mes", "meses", "temporada", "estacion", "epoca", "anual", "anio", "ano"]):
            intencion = "patron_mensual"
            orden_m = sorted(self.analitica.patron_mensual, key=lambda x: x["promedio_m3"], reverse=True)
            top3 = ", ".join(f"**{m['mes']}** ({m['promedio_m3']:,.0f} m³)" for m in orden_m[:3])
            low3 = ", ".join(f"**{m['mes']}** ({m['promedio_m3']:,.0f} m³)" for m in orden_m[-3:])
            por_anio = resumen.get("por_anio", {})
            anios_txt = " · ".join(f"{a}: {v['promedio_m3']:,.0f} m³" for a, v in sorted(por_anio.items()))
            respuesta = (
                "**Estacionalidad en El Tambo (2021–2025):**\n"
                f"• **Meses de mayor demanda:** {top3}.\n"
                f"• **Meses de menor demanda:** {low3}.\n"
                f"• **Promedio anual:** {anios_txt}.\n\n"
                "En época seca y con mayor temperatura aumenta el consumo domiciliario, mientras que los meses lluviosos moderan la demanda."
            )
            sugerencias = [
                "¿Qué día de la semana se consume más agua?",
                "¿Cómo influye la lluvia y el calor?",
                "¿Cuánta agua se necesitará mañana?",
            ]

        # 6. Estadísticas históricas / máximo / mínimo / promedio
        elif any(p in norm for p in ["promedio", "media", "maximo", "minimo", "pico", "record", "estadistica", "historico", "datos"]):
            intencion = "estadisticas"
            respuesta = (
                "**Resumen histórico del Sector A · El Tambo (2021–2025):**\n"
                f"• **Periodo analizado:** {resumen.get('fecha_inicio')} al {resumen.get('fecha_fin')} ({resumen.get('total_dias'):,} días).\n"
                f"• **Demanda promedio normal:** **{resumen.get('promedio_m3'):,.1f} m³/día** (mediana: {resumen.get('mediana_m3'):,.1f} m³).\n"
                f"• **Pico máximo normal:** **{resumen.get('max_normal_m3'):,.1f} m³** (el {resumen.get('fecha_max_normal')}).\n"
                f"• **Mínimo normal (sin cortes):** **{resumen.get('min_normal_m3'):,.1f} m³** (el {resumen.get('fecha_min_normal')}).\n"
                f"• **Clima medio:** {resumen.get('temp_promedio_c')} °C (rango {resumen.get('temp_min_c')}–{resumen.get('temp_max_c')} °C) y {resumen.get('dias_lluvia')} días con lluvia."
            )
            sugerencias = [
                "¿Qué día de la semana se consume más agua?",
                "¿Cuántos cortes de servicio hubo?",
                "¿Cómo influye la lluvia y el calor?",
            ]

        # 7. Clima (temperatura / lluvia / feriados)
        elif any(p in norm for p in ["clima", "lluvia", "temperatura", "influye", "afecta", "feriado"]):
            intencion = "clima_impacto"
            respuesta = (
                "**Impacto del clima y calendario en El Tambo:**\n"
                f"• **Temperatura:** correlación positiva (**r = {resumen.get('corr_temp_demanda')}**); a mayor calor, sube el consumo.\n"
                f"• **Lluvia:** correlación negativa (**r = {resumen.get('corr_lluvia_demanda')}**); días lluviosos (>2 mm) promedian "
                f"**{resumen.get('promedio_lluvioso_m3'):,.1f} m³** frente a **{resumen.get('promedio_seco_m3'):,.1f} m³** en días secos.\n"
                f"• **Feriados ({resumen.get('dias_feriado')} días):** promedian **{resumen.get('promedio_feriado_m3'):,.1f} m³** "
                f"vs. **{resumen.get('promedio_laborable_m3'):,.1f} m³** en días laborables."
            )
            sugerencias = [
                "Pronostica un día caluroso de 18°C sin lluvia",
                "Pronostica un día lluvioso de 15 mm y 9°C",
                "¿Por qué se eligió el modelo GRU?",
            ]

        # 8. Comparación de modelos, GRU, hiperparámetros, validación y fuga
        elif any(
            p in norm
            for p in [
                "modelo", "gru", "mlp", "ridge", "persistencia", "linea base", "rmse", "mae",
                "comparacion", "semilla", "validacion", "fuga", "leakage", "arquitectura", "hiperparametro",
            ]
        ):
            intencion = "modelos_y_metodologia"
            filas = "\n".join(
                f"• **{m['modelo']}:** RMSE {m['rmse_media']:.2f}"
                + (f" ± {m['rmse_std']:.2f}" if m["rmse_std"] is not None else "")
                + f" m³ | MAE {m['mae_media']:.2f} m³"
                for m in self.analitica.comparacion_modelos
            )
            respuesta = (
                "**Selección del modelo por validación temporal (2025):**\n"
                f"{filas}\n\n"
                f"**¿Por qué se eligió GRU_B ({estado['modelo']})?**\n"
                "Obtuvo el menor RMSE medio en 3 semillas (**141.02 ± 2.11 m³**), superando ampliamente las líneas base "
                "(~41 % menos error que Persistencia) y ligeramente a MLP_B y Ridge, con arquitectura secuencial de 64 unidades, "
                "LR=0.0005 y normalización calculada **exclusivamente con entrenamiento** (cero fuga temporal)."
            )
            sugerencias = [
                "¿Cómo funciona la seguridad SHA-256?",
                "¿Cómo se hace rollback a v0.9 en Docker?",
                "¿Qué endpoints expone la API?",
            ]

        # 9. Seguridad SHA-256, Docker, Rollback y MLOps
        elif any(p in norm for p in ["sha", "256", "seguridad", "docker", "rollback", "version", "v0.9", "v1.0", "registro", "contenedor", "produccion"]):
            intencion = "seguridad_mlops"
            sha_corto = estado.get("sha256", "")[:16]
            respuesta = (
                "**Seguridad e infraestructura MLOps en producción:**\n"
                f"• **Integridad SHA-256:** antes de cargar el archivo `.keras`, el servicio calcula su hash y lo compara contra `.sha256` "
                f"(activo: `{sha_corto}…`). Si fue alterado o corrompido, aborta el arranque.\n"
                "• **Contenedor endurecido:** imagen `python:3.13-slim` fija, usuario sin privilegios (`appuser`), `requirements.txt` antes del código y `CMD` en forma exec.\n"
                "• **Versionado y Rollback:** `registro.json` mantiene **v1.0** (activa, semilla 22) y **v0.9** (respaldo, semilla 11). "
                "El rollback se hace cambiando solo variables de entorno (`MODEL_PATH`, `MODEL_SHA_PATH`, `MODEL_VERSION`), sin tocar código."
            )
            sugerencias = [
                "¿Qué endpoints expone la API?",
                "¿Por qué se eligió el modelo GRU?",
                "¿Cuánta agua se necesitará mañana?",
            ]

        # 10. API / Contrato / OpenAPI
        elif any(p in norm for p in ["api", "endpoint", "contrato", "predecir_lote", "salud", "openapi", "latencia", "p95"]):
            intencion = "api_contrato"
            respuesta = (
                "**Contrato REST API de producción (15/15 comprobaciones):**\n"
                "• `GET /salud` → estado operativo y versión activa (`{\"estado\": \"ok\", \"modelo\": \""
                + estado["modelo"]
                + "\"}`).\n"
                "• `POST /predecir` → recibe `fecha`, `historial` (exactamente 28 valores), `temp_c`, `lluvia_mm >= 0`, `feriado (0|1)`.\n"
                "• `POST /predecir_lote` → procesa de **1 a 256 casos** en lote con consistencia ≤ 1 m³ respecto a `/predecir`.\n"
                "• **Documentación interactiva:** disponible en `/docs` y `/openapi.json`, con latencia p95 muy por debajo de 500 ms."
            )
            sugerencias = [
                "¿Cómo funciona la seguridad SHA-256?",
                "¿Cuánta agua se necesitará mañana?",
                "Dame consejos para ahorrar agua en casa",
            ]

        # 11. Consejos ciudadanos de ahorro de agua
        elif any(p in norm for p in ["ahorr", "consej", "tip", "casa", "hogar", "cuidar", "consumo responsable"]):
            intencion = "ahorro_agua"
            respuesta = (
                "**Consejos prácticos para ahorrar agua en casa (Sector A · El Tambo):**\n"
                "1. **Detecta fugas silenciosas:** un inodoro con fuga pierde hasta 200 L/día (casi el consumo de una persona).\n"
                "2. **Horarios inteligentes:** riega plantas o lava ropa temprano o en la noche para evitar picos de presión.\n"
                "3. **Duchas de 5 minutos:** ahorra hasta 60 litros diarios por persona.\n"
                "4. **Aprovecha la lluvia:** en Huancayo llueve ~114 días al año; recolecta agua de lluvia para limpieza exterior y riego.\n"
                "5. **Revisa el semáforo diario** en este dashboard para saber cuándo el sector enfrenta demanda alta."
            )
            sugerencias = [
                "¿Cuánta agua se necesitará mañana?",
                "¿Qué día de la semana se consume más agua?",
                "¿En qué meses se consume más agua?",
            ]

        # 12. Fallback útil
        else:
            intencion = "guia"
            respuesta = (
                "No identifiqué una consulta específica, pero puedo ayudarte de inmediato con:\n"
                "• **Pronosticar la demanda:** por ejemplo, *\"¿Cuánta agua se necesitará mañana con 16°C y sin lluvia?\"*\n"
                "• **Consultar estadísticas:** *\"¿Cuál es la demanda promedio?\"*, *\"¿Qué mes se consume más?\"*\n"
                "• **Explicar el sistema IA/MLOps:** *\"¿Por qué ganó GRU?\"*, *\"¿Cómo funciona SHA-256 y rollback?\"*\n"
                "• **Consejos ciudadanos:** *\"¿Cómo ahorrar agua en casa?\"*"
            )

        # Enriquecimiento opcional con Gemini si GEMINI_API_KEY está configurada
        fuente = "motor_local_gru"
        contexto_datos = f"Modelo activo: {estado['modelo']} | Sector: {resumen.get('sector')} | Promedio: {resumen.get('promedio_m3')} m3"
        gemini_resp = await _enriquecer_con_gemini(mensaje, respuesta, contexto_datos)
        if gemini_resp:
            respuesta = gemini_resp
            fuente = "gemini_con_datos_reales"

        return {
            "respuesta": respuesta,
            "intencion": intencion,
            "sugerencias": sugerencias,
            "prediccion": prediccion_payload,
            "fuente": fuente,
            "modelo_activo": estado["modelo"],
        }
