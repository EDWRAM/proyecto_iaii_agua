# AquaForecast — Pronóstico de Demanda Diaria de Agua en Producción

**Proyecto Final — Inteligencia Artificial II (3331A3) · UPLA 2026-II**  
**Sector asignado:** Sector A — El Tambo (Huancayo)

Servicio contenerizado en producción con **FastAPI + TensorFlow/Keras (GRU)**, **verificación criptográfica SHA-256**, **versionado y rollback (`v1.0` / `v0.9`)**, **Dashboard ciudadano y operativo** y **asistente conversacional AquaBot** conectado en vivo al modelo.

---

## 1. Despliegue Rápido en Producción (Docker)

### Opción A — Docker Compose (recomendado para producción)

```powershell
docker compose up -d --build
```

Abrir en el navegador:
- **Dashboard Ciudadano + AquaBot:** `http://127.0.0.1:8000/`
- **Salud del servicio:** `http://127.0.0.1:8000/salud`
- **Documentación interactiva OpenAPI:** `http://127.0.0.1:8000/docs`

Detener el servicio:
```powershell
docker compose down
```

### Opción B — Docker build & run manual (v1.0)

```powershell
docker build -t iaii-agua:final .
docker run --rm -p 8000:8000 -e MODEL_PATH=/app/servicio/modelo_v1.0.keras -e MODEL_SHA_PATH=/app/servicio/modelo_v1.0.sha256 -e MODEL_VERSION=v1.0 iaii-agua:final
```

---

## 2. Demostración de Rollback (`v1.0` → `v0.9`) sin modificar código

Detén `v1.0` y levanta la versión anterior cambiando únicamente variables de entorno:

```powershell
docker run --rm -p 8000:8000 -e MODEL_PATH=/app/servicio/modelo_v0.9.keras -e MODEL_SHA_PATH=/app/servicio/modelo_v0.9.sha256 -e MODEL_VERSION=v0.9 iaii-agua:final
```

Verifica en `http://127.0.0.1:8000/salud`:
```json
{
  "estado": "ok",
  "modelo": "v0.9"
}
```

O con Docker Compose:
```powershell
$env:MODEL_VERSION="v0.9"; $env:MODEL_PATH="/app/servicio/modelo_v0.9.keras"; $env:MODEL_SHA_PATH="/app/servicio/modelo_v0.9.sha256"; docker compose up -d
```

---

## 3. Verificación del Contrato Oficial (15/15)

Con el servicio corriendo en el puerto `8000`:

```powershell
python autoverificar_contrato.py --url http://127.0.0.1:8000 --datos demanda_sectorA_2021_2025.csv
```

O ejecutándolo directamente dentro del contenedor en marcha:
```powershell
docker exec aquaforecast_el_tambo python autoverificar_contrato.py --url http://127.0.0.1:8000 --datos demanda_sectorA_2021_2025.csv
```

---

## 4. Endpoints Disponibles

### Contrato oficial evaluado
- `GET /salud` → `{"estado": "ok", "modelo": "v1.0"}`
- `POST /predecir` → recibe `{fecha, historial[28], temp_c, lluvia_mm >= 0, feriado 0|1}` y devuelve `{demanda_m3, modelo}`
- `POST /predecir_lote` → recibe `{casos: [1..256]}` y devuelve `{n, resultados: [{demanda_m3, modelo}, ...]}`

### Dashboard Ciudadano, Operativo y AquaBot
- `GET /` → Dashboard web interactivo (Panel ciudadano, Simulador *¿Qué pasa si...?*, Planificación 7 días + CSV/Impresión, Transparencia MLOps y Verificador en vivo)
- `GET /api/resumen` → KPIs, pronóstico destacado e interpretación ciudadana/operativa
- `GET /api/historico?dias=90` → Serie histórica (2021–2025) con cortes detectados causalmente
- `GET /api/modelos` → Comparación experimental, 12 corridas por semilla y `registro.json`
- `POST /api/simular` → Inferencia GRU + equivalencias ciudadanas y comparación contra líneas base
- `POST /api/pronostico_semana` → Proyección autorregresiva de 7 días para bombeo y reservorios
- `POST /api/chat` → Asistente **AquaBot** (funciona 100 % local con inferencia real GRU; opcionalmente acepta `GEMINI_API_KEY` para enriquecer redacción)

---

## 5. Estructura del Proyecto

```text
proyecto_iaii_agua/
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── requirements.txt
├── README.md
├── registro.json
├── demanda_sectorA_2021_2025.csv
├── autoverificar_contrato.py
├── notebook_IAII_agua.ipynb
├── artefactos/
│   ├── comparacion_modelos.csv
│   ├── resultados_por_semilla.csv
│   └── resumen_redes.csv
└── servicio/
    ├── __init__.py
    ├── servicio.py
    ├── analitica.py
    ├── chatbot.py
    ├── registro.json
    ├── preprocesamiento.json
    ├── modelo_final.keras / .sha256
    ├── modelo_v1.0.keras / .sha256
    ├── modelo_v0.9.keras / .sha256
    └── static/
        ├── index.html
        ├── styles.css
        ├── dashboard.js
        └── chatbot.js
```

---

## 6. Seguridad, Buenas Prácticas y Transparencia

- **Integridad del artefacto:** antes de cargar el archivo `.keras`, el servicio valida su huella **SHA-256**; si no coincide, cancela el arranque.
- **Dockerfile endurecido:** imagen base con versión fija (`python:3.13-slim`), `requirements.txt` copiado antes del código, usuario sin privilegios (`appuser`), `HEALTHCHECK` y `CMD` en forma exec.
- **Sin fuga temporal:** partición temporal estricta, limpieza causal de huecos y cortes (`< 70 %` de la mediana causal de 7 días) y normalización ajustada solo en entrenamiento.
- **Nota sobre datos sintéticos:** los datos corresponden al conjunto académico sintético del curso IA II (UPLA) y no deben emplearse para decisiones operativas reales.
