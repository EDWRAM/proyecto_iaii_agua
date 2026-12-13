# Proyecto Final — Inteligencia Artificial II

## Pronóstico de demanda diaria de agua como servicio en producción

**Universidad Peruana Los Andes — UPLA**  
**Sector:** A — El Tambo  
**Periodo:** 2026-II  

---

## 1. Descripción

Este proyecto pronostica la demanda diaria de agua potable del día siguiente utilizando:

- Historial de los 28 días anteriores.
- Temperatura del día a predecir.
- Lluvia del día a predecir.
- Indicador de feriado.
- Variables de calendario.

Se compararon:

- Línea base de persistencia.
- Línea base estacional de 7 días.
- Ridge Regression.
- MLP.
- GRU.

Las redes neuronales fueron evaluadas con varias configuraciones y 3 semillas por configuración.

La versión final del servicio utiliza una red GRU seleccionada por validación temporal.

---

## 2. Estructura del proyecto

```text
proyecto_iaii_agua/
│
├── notebook_IAII_agua.ipynb
├── demanda_sectorA_2021_2025.csv
├── autoverificar_contrato.py
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── registro.json
├── README.md
│
├── artefactos/
│   ├── comparacion_modelos.csv
│   ├── resultados_por_semilla.csv
│   ├── resumen_redes.csv
│   └── candidatos/
│
└── servicio/
    ├── servicio.py
    ├── modelo_final.keras
    ├── modelo_final.sha256
    ├── modelo_v0.9.keras
    ├── modelo_v0.9.sha256
    ├── modelo_v1.0.keras
    ├── modelo_v1.0.sha256
    └── preprocesamiento.json
```

---

## 3. Requisitos

- Python 3.13
- Docker Desktop
- TensorFlow 2.22
- FastAPI
- Uvicorn

Instalar dependencias:

```powershell
python -m pip install -r requirements.txt
```

---

## 4. Ejecutar el servicio sin Docker

Generar o verificar la huella SHA-256:

```powershell
python generar_sha256.py
```

Levantar la API:

```powershell
python -m uvicorn servicio.servicio:app --host 127.0.0.1 --port 8000
```

Comprobar salud del servicio:

```text
http://127.0.0.1:8000/salud
```

Respuesta esperada:

```json
{
  "estado": "ok",
  "modelo": "v1.0"
}
```

---

## 5. Ejecutar el autoverificador

Con el servicio funcionando:

```powershell
python autoverificar_contrato.py --url http://127.0.0.1:8000 --datos demanda_sectorA_2021_2025.csv
```

Resultado obtenido:

```text
Comprobaciones superadas: 15/15
```

El servicio cumple:

- `GET /salud`
- `POST /predecir`
- `POST /predecir_lote`
- Errores 422 para entradas inválidas.
- Error 404 para ruta inexistente.
- Error 405 para método incorrecto.
- OpenAPI disponible.
- Lotes entre 1 y 256 casos.
- Consistencia entre predicción individual y por lote.
- p95 menor a 500 ms.

---

## 6. Construcción con Docker

Verificar que Docker Desktop esté iniciado:

```powershell
docker info
```

Construir la imagen:

```powershell
docker build -t iaii-agua:final .
```

---

## 7. Ejecutar versión final v1.0

```powershell
docker run --rm -p 8000:8000 -e MODEL_PATH=/app/servicio/modelo_v1.0.keras -e MODEL_SHA_PATH=/app/servicio/modelo_v1.0.sha256 -e MODEL_VERSION=v1.0 iaii-agua:final
```

Abrir:

```text
http://127.0.0.1:8000/salud
```

Respuesta:

```json
{
  "estado": "ok",
  "modelo": "v1.0"
}
```

---

## 8. Demostración de rollback

Detener v1.0 con:

```text
Ctrl + C
```

Levantar la versión anterior:

```powershell
docker run --rm -p 8000:8000 -e MODEL_PATH=/app/servicio/modelo_v0.9.keras -e MODEL_SHA_PATH=/app/servicio/modelo_v0.9.sha256 -e MODEL_VERSION=v0.9 iaii-agua:final
```

Abrir:

```text
http://127.0.0.1:8000/salud
```

Respuesta:

```json
{
  "estado": "ok",
  "modelo": "v0.9"
}
```

La versión v0.9 también fue comprobada con:

```powershell
python autoverificar_contrato.py --url http://127.0.0.1:8000 --datos demanda_sectorA_2021_2025.csv
```

Resultado:

```text
Comprobaciones superadas: 15/15
```

Después de demostrar el rollback, detener v0.9 y volver a levantar v1.0.

---

## 9. Resultados públicos observados

### Línea base de persistencia

- RMSE: 236.0 m³/día
- MAE: 188.0 m³/día

### Línea base estacional de 7 días

- RMSE: 245.9 m³/día
- MAE: 195.3 m³/día

### Servicio v1.0

- RMSE público aproximado: 126.24 m³/día
- MAE público aproximado: 103.25 m³/día
- MAPE aproximado: 1.87 %
- RMSE / mejor línea base: 0.535
- Contrato: 15/15 comprobaciones

### Servicio v0.9 durante la demostración de rollback

- RMSE público aproximado: 121.03 m³/día
- MAE público aproximado: 99.06 m³/día
- MAPE aproximado: 1.80 %
- RMSE / mejor línea base: 0.513
- Contrato: 15/15 comprobaciones

> Nota: la versión final no se seleccionó usando estas métricas del autoverificador. La selección se realizó previamente mediante validación temporal en el notebook, evitando ajustar el modelo al conjunto utilizado para comprobar el servicio.

---

## 10. Seguridad e integridad del modelo

Antes de cargar cada modelo, el servicio comprueba su huella SHA-256.

Si la huella almacenada no coincide con el archivo del modelo, la aplicación cancela la carga.

Esto reduce el riesgo de cargar un artefacto modificado o corrupto.

---

## 11. Versionado

El archivo `registro.json` contiene al menos dos versiones:

- v0.9
- v1.0

Cada versión registra:

- Arquitectura.
- Configuración.
- Semilla.
- Hiperparámetros.
- Métricas de validación.
- Archivo del modelo.
- Huella SHA-256.

La versión activa final es **v1.0**.

---

## 12. API

### GET `/salud`

Devuelve el estado y la versión del modelo.

### POST `/predecir`

Entrada esperada:

```json
{
  "fecha": "2026-02-01",
  "historial": [28 valores numéricos],
  "temp_c": 13.2,
  "lluvia_mm": 0.0,
  "feriado": 0
}
```

Salida:

```json
{
  "demanda_m3": 5000.0,
  "modelo": "v1.0"
}
```

### POST `/predecir_lote`

Acepta entre 1 y 256 casos.

---

## 13. Nota metodológica

Los datos fueron separados temporalmente.

El entrenamiento utiliza el pasado y la validación un periodo posterior.

Los estadísticos de normalización se calcularon únicamente con entrenamiento.

Los huecos y cortes de servicio fueron tratados de forma causal para evitar utilizar información futura.

El conjunto oculto del docente no fue utilizado para seleccionar ni ajustar modelos.
