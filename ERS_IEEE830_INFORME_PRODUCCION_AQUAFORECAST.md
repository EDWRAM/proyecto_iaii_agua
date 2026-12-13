# Informe Técnico Integral y Especificación de Requisitos de Software (ERS) — Estándar ANSI/IEEE 830

**Sistema:** AquaForecast El Tambo — Pronóstico Inteligente de Demanda Diaria de Agua Potable en Producción  
**Versión del Documento:** 1.0  
**Fecha:** 12/12/2026  
**Curso:** Inteligencia Artificial II (3331A3) — Periodo 2026-II  
**Institución:** Universidad Peruana Los Andes (UPLA) — Huancayo, Perú  
**Sector de Estudio:** Sector A — El Tambo (Huancayo)

---

## Hoja de Control

| Organismo | Proyecto | Entregable | Estándar Aplicado | Versión | Estado |
| :--- | :--- | :--- | :--- | :---: | :---: |
| Universidad Peruana Los Andes (UPLA) | AquaForecast El Tambo (`proyecto_iaii_agua`) | Informe Técnico Integral + Especificación de Requisitos de Software (ERS) | ANSI/IEEE Std 830-1998 | 1.0 | Producción Verificada |

## Registro de Cambios

| Versión | Causa del Cambio | Responsable | Fecha |
| :---: | :--- | :--- | :---: |
| 0.9 | Entrenamiento comparativo inicial, generación de artefacto `GRU_B` semilla 11 y verificación SHA-256 base. | Equipo de Desarrollo IA II | 09/12/2026 |
| 1.0 | Liberación a producción en Docker: API FastAPI optimizada (`p95 = 97 ms`), Dashboard ciudadano/operativo, Chatbot híbrido AquaBot, versionado con rollback (`v1.0` ↔ `v0.9`) y elaboración de la ERS ANSI/IEEE 830 completa. | Equipo de Desarrollo IA II | 12/12/2026 |

## Control de Distribución

| Destinatario | Rol / Categoría | Propósito de Entrega |
| :--- | :--- | :--- |
| Msc. Jaime Antonio Huaytalla Pariona | Docente Evaluador — IA II (UPLA) | Revisión académica, verificación del contrato API (15/15) y evaluación en vivo sobre el conjunto oculto. |
| Integrantes del Grupo (Sección 1) | Desarrolladores / Expositores | Guía maestra para sustentación técnica individual, operación Docker y defensa de arquitectura. |
| Operadores y Ciudadanos (Escenario Aplicado) | Usuarios Finales | Referencia de uso del Dashboard, simulador, planificación semanal y asistente AquaBot. |

---

## Tabla de Contenido

1. **INTRODUCCIÓN (ANSI/IEEE 830 — SECCIÓN 1)**
   - 1.1 Propósito
   - 1.2 Alcance del Producto
   - 1.3 Personal Involucrado (Stakeholders)
   - 1.4 Definiciones, Siglas y Abreviaturas
   - 1.5 Referencias
   - 1.6 Visión General del Documento
2. **DESCRIPCIÓN GENERAL DEL PRODUCTO (ANSI/IEEE 830 — SECCIÓN 2)**
   - 2.1 Perspectiva del Producto y Arquitectura Técnica
   - 2.2 Inventario Completo del Software (Todo lo que Contiene el Proyecto)
   - 2.3 Funcionalidad del Producto (Resumen de Módulos)
   - 2.4 Características de los Usuarios
   - 2.5 Propuesta de Valor: Beneficios y Qué Ofrece a Cada Usuario
   - 2.6 Restricciones de Diseño y Operación
   - 2.7 Suposiciones, Dependencias y Límites Honestos
3. **ESPECIFICACIÓN DE REQUISITOS DEL SISTEMA (ANSI/IEEE 830 — SECCIÓN 3)**
   - 3.1 Requisitos de Interfaces Externas (Usuario, Hardware, Software y Comunicaciones)
   - 3.2 Catálogo de Requisitos Funcionales (RF) e Historias de Usuario
   - 3.3 Catálogo de Requisitos No Funcionales (RNF)
   - 3.4 Requisitos de Datos, Ciencia de Datos y Modelado IA (Sin Fuga Temporal)
   - 3.5 Requisitos de Seguridad, Integridad Criptográfica y MLOps
   - 3.6 Requisitos de Integración y Contrato API Oficial
   - 3.7 Matriz de Trazabilidad (Consigna UPLA ↔ Requisitos ↔ Implementación ↔ Verificación)
4. **IMPLEMENTACIÓN PASO A PASO A PRODUCCIÓN (GUÍA OPERATIVA COMPLETA)**
   - 4.1 Fase 1: Prerrequisitos del Entorno
   - 4.2 Fase 2: Preparación de Artefactos, Versionado y Huellas SHA-256
   - 4.3 Fase 3: Contenerización Endurecida (`Dockerfile` y `.dockerignore`)
   - 4.4 Fase 4: Orquestación en Producción con Docker Compose y Variables de Entorno
   - 4.5 Fase 5: Verificación Automatizada del Contrato (15/15) y Latencia
   - 4.6 Fase 6: Pruebas de Seguridad SHA-256 y Demostración de Rollback (`v1.0` ↔ `v0.9`)
   - 4.7 Fase 7: Validación Funcional y Visual del Dashboard y AquaBot
   - 4.8 Fase 8: Escalamiento a Servidor Productivo (VPS / Nube con HTTPS)
5. **ANEXOS TÉCNICOS**
   - Anexo A: Evidencia de Resultados Experimentales (5 Modelos y 12 Corridas por Semilla)
   - Anexo B: Registro de Versiones (`registro.json`) y Huellas SHA-256 Verificadas
   - Anexo C: Evidencia Real de Ejecución en Docker (v1.0, Rollback v0.9 y Bloqueo SHA-256)
   - Anexo D: Lista de Verificación Previa a la Presentación Final

---

# 1. INTRODUCCIÓN (ANSI/IEEE 830 — SECCIÓN 1)

## 1.1 Propósito

El presente documento establece la **Especificación de Requisitos de Software (ERS)** bajo los lineamientos del estándar **ANSI/IEEE 830-1998**, integrada con el **Informe Técnico y Guía de Despliegue a Producción**, del sistema **AquaForecast El Tambo**.

Su propósito es doble:
1. **Formalizar de manera completa, no ambigua y verificable** todos los requisitos funcionales, no funcionales, de interfaces externas, de seguridad criptográfica, de modelado de Inteligencia Artificial y de operación en contenedores del sistema.
2. **Servir como manual técnico integral** que detalla cada componente del software construido, los beneficios concretos que entrega a ciudadanos y operadores de agua potable, y el procedimiento paso a paso para construir, verificar, desplegar, monitorear y revertir (rollback) el sistema en producción mediante **Docker**.

## 1.2 Alcance del Producto

**AquaForecast El Tambo** es una plataforma web y API REST en producción orientada al **pronóstico diario de demanda de agua potable (en $\text{m}^3/\text{día}$)** para el **Sector A — El Tambo (Huancayo)**. A partir del historial de demanda de los **28 días anteriores** y de las variables conocidas o pronosticadas del día objetivo (**fecha, temperatura media en °C, lluvia en mm e indicador de feriado**), el sistema calcula la demanda esperada del día siguiente utilizando una **red neuronal recurrente GRU (`GRU_B`)** seleccionada mediante validación temporal rigurosa.

El producto integra en un único servicio contenerizado de alta eficiencia:
- **Motor de Inferencia IA verificado criptográficamente:** validación obligatoria de huella **SHA-256** antes de cargar el modelo `.keras` en memoria, con soporte nativo para versionado (`v1.0` activa y `v0.9` de respaldo) y **rollback inmediato por variables de entorno**.
- **API REST de Contrato Estricto:** cumplimiento exacto de `GET /salud`, `POST /predecir` y `POST /predecir_lote` (1 a 256 casos), documentación OpenAPI (`/docs`, `/openapi.json`) y latencia medida `p95 = 97 ms` (muy inferior al umbral exigido de `500 ms`).
- **Dashboard Interactivo Ciudadano y Operativo (`GET /`):** interfaz web responsiva (modo claro y oscuro) diseñada para que tanto un **usuario común** como un **operador de reservorios** interpreten los pronósticos sin conocimientos de ciencia de datos, con simulador *"¿Qué pasa si...?"*, planificador semanal de 7 días exportable a CSV/impresión y módulo de transparencia MLOps.
- **Asistente Conversacional Híbrido (`AquaBot` — `POST /api/chat`):** widget de chat integrado en la interfaz que entiende preguntas en lenguaje natural en español, ejecuta **pronósticos reales en vivo** con la red GRU, consulta estadísticas históricas (2021–2025), brinda consejos de ahorro de agua y funciona **100 % local sin dependencia de APIs externas** (con enriquecimiento opcional mediante `GEMINI_API_KEY`).

## 1.3 Personal Involucrado (Stakeholders)

| Stakeholder | Rol | Categoría | Responsabilidades e Interés en el Sistema |
| :--- | :--- | :--- | :--- |
| **Docente de IA II (UPLA)** | Evaluador / Cliente Académico | Especialista en IA / MLOps | Validar el rigor metodológico (sin fuga temporal), ejecutar el verificador oficial sobre el conjunto oculto (90 días) y calificar la rúbrica de 20 puntos. |
| **Equipo de Desarrollo (Sección 1)** | Ingenieros de ML / Full-Stack / DevOps | Estudiantes de Ingeniería | Entrenar y comparar modelos, construir la API, Dashboard y AquaBot, contenerizar en Docker, demostrar rollback y sustentar individualmente cada archivo. |
| **Ciudadano / Vecino de El Tambo** | Usuario Final Común | Público General (no técnico) | Consultar si habrá demanda alta o normal, entender el impacto en su hogar (familias/tanques), recibir consejos de ahorro y conversar con AquaBot. |
| **Operador de Agua / Reservorios** | Usuario Operativo | Técnico de Infraestructura Hídrica | Programar turnos de bombeo, calcular reservas de seguridad (+15 %), proyectar la semana (7 días), simular escenarios climáticos y descargar reportes CSV. |
| **Administrador MLOps / TI** | Operador de Producción | DevOps / SRE | Construir y desplegar el contenedor Docker, auditar la integridad SHA-256, monitorear salud (`HEALTHCHECK`), verificar latencia `p95` y ejecutar rollbacks. |

## 1.4 Definiciones, Siglas y Abreviaturas

| Término / Sigla | Definición |
| :--- | :--- |
| **ERS / SRS** | Especificación de Requisitos de Software (*Software Requirements Specification*), regulada por ANSI/IEEE 830. |
| **GRU** | *Gated Recurrent Unit*. Arquitectura de red neuronal recurrente optimizada para series temporales que modela dependencias secuenciales evitando el desvanecimiento del gradiente. |
| **MLP** | *Multilayer Perceptron* (Perceptrón Multicapa). Red neuronal densa totalmente conectada usada como modelo comparador. |
| **Ridge** | Regresión lineal con regularización L2 empleada como modelo clásico de referencia. |
| **RMSE** | *Root Mean Squared Error* (Raíz del Error Cuadrático Medio), medida en $\text{m}^3/\text{día}$; penaliza más los errores grandes. |
| **MAE** | *Mean Absolute Error* (Error Absoluto Medio), medida en $\text{m}^3/\text{día}$; representa la desviación promedio directa. |
| **MAPE** | *Mean Absolute Percentage Error* (Error Porcentual Absoluto Medio), expresado en porcentaje (%). |
| **p95** | Percentil 95 de latencia: el 95 % de las peticiones HTTP responden en un tiempo igual o inferior a este valor. |
| **SHA-256** | Algoritmo de hash criptográfico de 256 bits utilizado para verificar que el archivo del modelo `.keras` no haya sido alterado ni corrompido antes de cargarse. |
| **MLOps** | Conjunto de prácticas para desplegar, versionar, monitorear, asegurar y revertir modelos de aprendizaje automático en producción. |
| **Rollback** | Reversión controlada hacia una versión estable anterior del modelo (`v1.0` → `v0.9`) sin modificar código fuente. |
| **Fuga Temporal (Data Leakage)** | Error metodológico que ocurre cuando información del futuro (validación o prueba) se filtra en el entrenamiento o en el cálculo de estadísticos de normalización. |
| **Corte de Servicio** | Caída abrupta de la demanda registrada (30 %–60 % durante 1–2 días) causada por interrupción del suministro y no por baja demanda real. |
| **API REST / OpenAPI** | Interfaz web basada en HTTP/JSON documentada automáticamente bajo el estándar OpenAPI 3.1. |

## 1.5 Referencias

1. **IEEE Std 830-1998:** *IEEE Recommended Practice for Software Requirements Specifications*. Institute of Electrical and Electronics Engineers.
2. **Universidad Peruana Los Andes (UPLA), 2026-II:** *Consigna del Proyecto Final — Pronóstico de Demanda de Agua como Servicio en Producción (IA II — 3331A3)* (`Consigna_Proyecto_Final_IAII.pdf`).
3. **UPLA — Material de Cátedra IA II (Cuaderno IA 2):** *Del Notebook a Producción*, *MLOps y Contenedores*, *Procesamiento Secuencial (RNN/LSTM/GRU)*, *Atención y Servicio* y *Sílabo Oficial IA II 2026-II*.
4. **Autoverificador Oficial del Contrato:** Script `autoverificar_contrato.py` (15 comprobaciones automáticas de contrato, validación HTTP, consistencia por lote y latencia `p95`).
5. **Documentación Oficial de Tecnologías:** FastAPI 0.128, Pydantic 2.12, TensorFlow/Keras 2.22, Uvicorn 0.40, Chart.js 4.4 y Docker Engine 29.

## 1.6 Visión General del Documento

- La **Sección 2** describe la arquitectura completa del sistema, el inventario detallado de cada archivo del proyecto, los perfiles de usuario y los beneficios concretos que aporta el software.
- La **Sección 3** formaliza el catálogo completo de requisitos (interfaces externas, requisitos funcionales, no funcionales, modelado IA, seguridad y trazabilidad) conforme a **ANSI/IEEE 830**.
- La **Sección 4** constituye la **guía práctica paso a paso de implementación y operación en producción con Docker**, incluyendo comandos exactos de despliegue, pruebas 15/15, validación SHA-256 y rollback.
- La **Sección 5 (Anexos)** recopila la evidencia cuantitativa verificada del proyecto (tablas experimentales, `registro.json`, salidas reales de terminal y lista de verificación final).

---

# 2. DESCRIPCIÓN GENERAL DEL PRODUCTO (ANSI/IEEE 830 — SECCIÓN 2)

## 2.1 Perspectiva del Producto y Arquitectura Técnica

**AquaForecast El Tambo** es un sistema **monocontenedor full-stack desacoplado por capas**, diseñado para minimizar la latencia y simplificar el despliegue en producción sin requerir infraestructura externa obligatoria (sin base de datos externa ni servicios de pago obligatorios).

Todo el servicio se ejecuta dentro de un contenedor Docker hardened (`python:3.13-slim`, usuario `appuser`) exponiendo el puerto `8000` mediante **Uvicorn + FastAPI**, el cual atiende simultáneamente:
1. **Capa de Contrato ML Oficial (`/salud`, `/predecir`, `/predecir_lote`, `/openapi.json`)**: consumida por evaluadores automatizados o sistemas SCADA/ERP externos.
2. **Capa de Analítica y Dashboard (`/`, `/static/*`, `/api/resumen`, `/api/historico`, `/api/modelos`, `/api/simular`, `/api/pronostico_semana`, `/api/autoverificar`)**: consumida por navegadores web modernos.
3. **Capa Conversacional Híbrida (`/api/chat`)**: motor **AquaBot** conectado en memoria al mismo objeto `inferir()` de la red GRU y a la analítica histórica, con puente opcional a Gemini API si existe `GEMINI_API_KEY`.

```mermaid
flowchart LR
    U1["Ciudadano / Operador (Navegador)"] -->|"HTTP GET / · /static/*"| UI["Dashboard Web + Widget AquaBot"]
    U2["Verificador / Cliente Externo"] -->|"HTTP POST /predecir · /predecir_lote"| API["FastAPI (servicio.py)"]
    UI -->|"JSON /api/resumen · /api/simular · /api/pronostico_semana"| API
    UI -->|"JSON /api/chat"| BOT["AquaBot Híbrido (chatbot.py)"]

    subgraph CONT["Contenedor Docker (iaii-agua:final · appuser · puerto 8000)"]
        API --> VER["Verificador SHA-256 al Arranque"]
        VER -->|"Hash coincide ✔"| GRU["Modelo GRU_B v1.0 / v0.9 (.keras)"]
        VER -->|"Hash alterado ✘"| ABORT["Cancela Arranque (Exit 1)"]
        API --> ANA["Módulo Analítica (analitica.py)"]
        BOT --> GRU
        BOT --> ANA
        ANA --> CSV["demanda_sectorA_2021_2025.csv"]
        ANA --> ART["artefactos/*.csv + registro.json"]
        GRU --> PRE["preprocesamiento.json"]
    end

    BOT -.->|"Opcional si existe GEMINI_API_KEY"| GEM["Google Gemini API"]
```

## 2.2 Inventario Completo del Software (Todo lo que Contiene el Proyecto)

A continuación se detalla cada directorio y archivo que conforma el sistema en producción y sus entregables académicos:

### A. Núcleo del Servicio en Producción (`servicio/`)

| Archivo | Tipo | Responsabilidad Técnica Exacta |
| :--- | :--- | :--- |
| `servicio/__init__.py` | Módulo Python | Inicializa el paquete Python `servicio` para importación limpia desde Uvicorn y scripts. |
| `servicio/servicio.py` | API FastAPI + Inferencia | Punto de entrada principal (`servicio.servicio:app`). Lee variables de entorno (`MODEL_PATH`, `PREPROCESS_PATH`, `MODEL_SHA_PATH`, `MODEL_VERSION`), verifica la huella **SHA-256** antes de cargar el `.keras`, ejecuta un *warmup* único en arranque, valida entradas con Pydantic v2, ejecuta inferencia rápida con TensorFlow (`training=False`), expone los 3 endpoints del contrato oficial y los 7 endpoints del Dashboard/AquaBot, y sirve el frontend en `/` y `/static`. |
| `servicio/analitica.py` | Motor Analítico | Carga `demanda_sectorA_2021_2025.csv` una sola vez en memoria, detecta causalmente huecos y cortes (`< 0.70 * mediana causal 7d`), genera la serie limpia sin fuga futura, calcula estadísticas anuales/mensuales/semanales y correlaciones climáticas, lee los artefactos experimentales y `registro.json`, y traduce los $\text{m}^3$ pronosticados a semáforo ciudadano, equivalencias (familias, tanques 1,100 L, piscinas olímpicas), reserva (+15 %) y horas de bombeo. |
| `servicio/chatbot.py` | Motor AquaBot | Asistente conversacional en español. Normaliza texto (sin tildes), extrae automáticamente parámetros del mensaje (fechas, días de la semana, temperatura °C, lluvia mm, feriados), enruta 12 intenciones (pronóstico en vivo con la red GRU, cortes/huecos, patrón semanal, estacionalidad mensual, estadísticas históricas, impacto del clima, comparación de modelos, seguridad SHA-256/Docker/rollback, contrato API y consejos de ahorro) y soporta enriquecimiento opcional vía `GEMINI_API_KEY` con *fallback* automático al motor local. |
| `servicio/modelo_v1.0.keras` | Artefacto ML (Activo) | Red neuronal `GRU_B` (semilla 22, 64 unidades, `lr=0.0005`, `batch=32`, 60 épocas) seleccionada como versión activa en producción. |
| `servicio/modelo_v1.0.sha256` | Huella Criptográfica | Hash SHA-256 oficial de `modelo_v1.0.keras`. |
| `servicio/modelo_v0.9.keras` | Artefacto ML (Respaldo) | Red neuronal `GRU_B` (semilla 11, 64 unidades, `lr=0.0005`, `batch=32`, 62 épocas) lista para demostración de rollback inmediato. |
| `servicio/modelo_v0.9.sha256` | Huella Criptográfica | Hash SHA-256 oficial de `modelo_v0.9.keras`. |
| `servicio/modelo_final.keras` y `.sha256` | Artefacto por Defecto | Copia sincronizada de la versión activa (`v1.0`) para compatibilidad con arranque sin variables personalizadas. |
| `servicio/preprocesamiento.json` | Parámetros de Escalado | Almacena ventana (`28`), fecha de corte (`2025-01-01`), medias y desviaciones estándar calculadas **solo con entrenamiento**, orden de variables exógenas y criterio causal de cortes. |
| `servicio/registro.json` | Registro de Versiones | Catálogo formal con `v1.0` y `v0.9` (arquitectura, semilla, hiperparámetros, RMSE/MAE de validación, ruta de archivo y SHA-256). Sincronizado con `registro.json` en la raíz. |

### B. Interfaz Web Ciudadana, Operativa y Chatbot (`servicio/static/`)

| Archivo | Tecnología | Contenido y Funciones |
| :--- | :--- | :--- |
| `servicio/static/index.html` | HTML5 Semántico + Chart.js 4.4 | Maquetación responsiva de 4 vistas principales: **Panel Ciudadano**, **Simulador**, **Plan 7 Días & Lote** y **Modelos & MLOps**, barra de estado conectada a `/salud`, botón de tema claro/oscuro, enlace directo a `/docs` y contenedor raíz de AquaBot. |
| `servicio/static/styles.css` | CSS3 (Variables, Grid, Flexbox, Print) | Sistema visual profesional con paleta hidrológica, soporte completo de modo claro/oscuro (`data-theme`), tarjetas elevadas, tablas responsivas, estilos de impresión (`@media print`) para reportes operativos y diseño completo del widget flotante de AquaBot. |
| `servicio/static/dashboard.js` | JavaScript ES6 Modular | Controlador de la aplicación: consulta `/salud`, `/api/resumen`, `/api/historico`, `/api/modelos`, `/api/simular`, `/api/pronostico_semana`, `/predecir_lote` y `/api/autoverificar`; gestiona 6 gráficas dinámicas Chart.js, presets climáticos, exportación de reportes CSV y actualización reactiva de temas. |
| `servicio/static/chatbot.js` | JavaScript ES6 (IIFE) | Widget flotante de **AquaBot** (botón inferior derecho, ventana desplegable, historial de mensajes, formato markdown, tarjetas KPI integradas cuando el bot ejecuta una predicción real, chips de sugerencias dinámicas y reinicio de conversación). |

### C. Infraestructura, Automatización, Datos y Entregables Académicos (Raíz y `artefactos/`)

| Archivo / Carpeta | Propósito |
| :--- | :--- |
| `Dockerfile` | Receta de construcción endurecida que cumple las 4 reglas de `revisar()` (Lab 13 Ej. 10): `FROM python:3.13-slim` fijo, `COPY requirements.txt` antes del código, `USER appuser` sin privilegios, `HEALTHCHECK` y `CMD` en forma exec. |
| `docker-compose.yml` | Orquestación de producción en un solo comando (`docker compose up -d --build`) con variables de entorno parametrizables (`MODEL_VERSION`, `MODEL_PATH`, `MODEL_SHA_PATH`, `PORT`, `GEMINI_API_KEY`), política `restart: unless-stopped` y `healthcheck`. |
| `.dockerignore` | Excluye `.venv`, cachés, candidatos sin usar, PDFs, PPTX y notebook del contexto de construcción para mantener una imagen limpia y rápida (`~25 kB` de contexto incremental). |
| `requirements.txt` | Dependencias Python fijadas con versión exacta (`fastapi==0.128.0`, `uvicorn[standard]==0.40.0`, `pydantic==2.12.5`, `numpy==2.5.5`, `pandas==3.1.2`, `tensorflow==2.22.0`, `httpx==0.28.1`). |
| `autoverificar_contrato.py` | Verificador automático de las 15 comprobaciones de contrato, consistencia lote/individual y latencia `p95`. |
| `preparar_versionado.py` y `generar_sha256.py` | Utilidades reproducibles para empaquetar versiones `v0.9` y `v1.0`, generar archivos `.sha256` y actualizar `registro.json`. |
| `demanda_sectorA_2021_2025.csv` | Conjunto público de 1,826 días (`2021-01-01` a `2025-12-31`) del Sector A — El Tambo. |
| `artefactos/` | Tablas experimentales (`comparacion_modelos.csv`, `resumen_redes.csv`, `resultados_por_semilla.csv`) y los 12 modelos candidatos entrenados (`artefactos/candidatos/*.keras`). |
| `notebook_IAII_agua.ipynb` | Cuaderno completo de exploración, limpieza causal, validación temporal, entrenamiento multi-semilla y exportación de artefactos. |
| `README.md` y `PASOS_ROLLBACK.txt` | Documentación de comandos copiar-y-pegar para ejecución, verificación y rollback. |
| `Informe_Final_*.pdf` y `presentacion.pptx` | Entregables académicos de exposición y reporte ejecutivo. |

## 2.3 Funcionalidad del Producto (Resumen de Módulos)

| ID | Módulo / Función | Descripción Resumida | Estado |
| :---: | :--- | :--- | :---: |
| **F01** | **Contrato API de Pronóstico** | Endpoints `GET /salud`, `POST /predecir` y `POST /predecir_lote` con validación estricta Pydantic (422), 404/405 correctos y OpenAPI. | Implementado y Verificado (15/15) |
| **F02** | **Seguridad Criptográfica y Versionado** | Verificación SHA-256 obligatoria antes de cargar el modelo, registro `registro.json` con `v1.0`/`v0.9` y rollback por variables de entorno. | Implementado y Verificado |
| **F03** | **Panel Ciudadano y Operativo** | Visualización clara del pronóstico del día, semáforo de alerta, equivalencias cotidianas, serie histórica interactiva y patrones semanal/mensual. | Implementado y Verificado |
| **F04** | **Simulador Interactivo ("¿Qué pasa si...?")** | Ajuste en tiempo real de fecha, temperatura, lluvia, feriado e historial de 28 días con presets, comparativa contra líneas base e inspector JSON. | Implementado y Verificado |
| **F05** | **Planificador Semanal (7d) y Lote** | Proyección autorregresiva de 7 días editable para bombeo y reservorios, exportación CSV, reporte imprimible y prueba en vivo de `/predecir_lote`. | Implementado y Verificado |
| **F06** | **Asistente Conversacional AquaBot** | Chatbot flotante en español conectado en vivo al modelo GRU, estadísticas 2021–2025, consejos de ahorro y soporte opcional Gemini API. | Implementado y Verificado |
| **F07** | **Transparencia MLOps y Autoverificación UI** | Comparación visual de los 5 modelos, tabla de 12 corridas por semilla, estado de versiones y botón de auditoría en vivo desde el navegador. | Implementado y Verificado |

## 2.4 Características de los Usuarios

| Tipo de Usuario | Nivel Técnico | Frecuencia de Uso | Actividades Principales |
| :--- | :--- | :--- | :--- |
| **Ciudadano / Usuario Común** | Básico (sin formación en IA) | Diaria / Ocasional | Consultar el semáforo de demanda de mañana, leer consejos de ahorro, entender el consumo en familias/tanques y hacer preguntas simples a AquaBot. |
| **Operador de Servicio de Agua** | Intermedio (gestión operativa) | Diaria / Semanal | Simular escenarios de calor/lluvia/feriados, generar el plan de bombeo de 7 días, calcular reserva +15 %, descargar CSV e imprimir reportes de turno. |
| **Administrador MLOps / DevOps** | Avanzado (Docker, APIs, ML) | Despliegue / Monitoreo | Construir imágenes Docker, configurar variables de entorno, auditar SHA-256, medir `p95`, supervisar `HEALTHCHECK` y ejecutar rollback `v1.0` ↔ `v0.9`. |
| **Evaluador / Sistema Externo** | Avanzado (Automatizado) | Evaluación / Integración | Invocar `/salud`, `/predecir`, `/predecir_lote` y `/openapi.json` mediante clientes HTTP o `autoverificar_contrato.py`. |

## 2.5 Propuesta de Valor: Beneficios y Qué Ofrece a Cada Usuario

### Para el Usuario Común (Ciudadano de El Tambo)
- **Información técnica traducida a lenguaje cotidiano:** en lugar de mostrar solo un número crudo (`5,559.6 m³`), el sistema explica inmediatamente que equivale a **~6,949 familias** o **5,054 tanques domésticos de 1,100 L**, con un semáforo intuitivo (*Demanda Baja / Normal / Alta / Muy Alta*).
- **Anticipación práctica en el hogar:** si se proyecta un pico de consumo por calor seco o fin de semana, recomienda horarios convenientes de lavado y uso responsable para cuidar la presión del sector.
- **Asistente conversacional 24/7 (AquaBot):** cualquier persona puede escribir en español natural (*"¿Cuánta agua se necesitará mañana si hace 18 grados?"* o *"¿Qué día se consume más agua?"*) y obtener respuestas inmediatas basadas en datos reales.
- **Transparencia honesta:** declara explícitamente que el modelo estima demanda normal con datos académicos sintéticos y no reemplaza avisos oficiales de cortes imprevistos por roturas.

### Para el Operador de Planta y Reservorios
- **Reducción del error de planificación en ~46 %:** frente a métodos tradicionales empíricos como repetir el consumo de ayer (Persistencia: `RMSE 236.0 m³`) o el de hace una semana (Estacional 7d: `RMSE 245.9 m³`), el modelo GRU reduce el error a **`126.24 m³` (`MAPE 1.87 %`)** en el tramo público, permitiendo ajustar bombeo con mayor precisión.
- **Cálculo automático de reserva operativa y bombeo:** cada pronóstico sugiere una reserva de seguridad (`+15 % + margen MAE`) y horas recomendadas de bombeo.
- **Simulación "What-If" y Plan Semanal exportable:** permite anticipar olas de calor, lluvias intensas de sierra o feriados (como Semana Santa), descargar el plan semanal en **CSV** e imprimir reportes listos para sala de control.

### Para la Organización, Equipo Técnico y Evaluación Académica
- **Listo para producción en un solo comando:** empaquetado con Docker + Docker Compose, sin instalación manual de TensorFlow en la máquina anfitriona.
- **Seguridad verificable contra manipulación de modelos:** bloqueo automático si el archivo `.keras` no coincide con su huella SHA-256, mitigando riesgos de ejecución de artefactos alterados.
- **Continuidad operativa (Rollback en segundos):** permite alternar entre `v1.0` y `v0.9` cambiando solo variables de entorno, sin reconstruir código.
- **Sustentación respaldada por evidencia en vivo:** incluye pestaña MLOps y botón de autoverificación para demostrar rendimiento, latencia y trazabilidad durante presentaciones.

## 2.6 Restricciones de Diseño y Operación

1. **Contrato API Inmutable:** Los esquemas de entrada/salida y códigos HTTP de `/salud`, `/predecir` y `/predecir_lote` deben respetarse al 100 % sin alteraciones que rompan `autoverificar_contrato.py` ni el evaluador oculto del docente.
2. **Carga Única del Modelo:** El artefacto `.keras` debe cargarse una sola vez al iniciar el proceso servidor, nunca por petición.
3. **Configuración Externa:** Rutas de modelo, preprocesamiento, huella SHA-256 y etiqueta de versión deben leerse mediante variables de entorno.
4. **Prohibición de Fuga de Datos:** Ninguna observación de validación ni del futuro puede intervenir en limpieza, imputación ni normalización.
5. **Cumplimiento del Dockerfile (`revisar()`):** Imagen base con etiqueta fija (no `latest`), `requirements.txt` copiado antes del código fuente, ejecución bajo usuario no privilegiado (`appuser`) y `CMD` en forma *exec*.
6. **Independencia Offline del Chatbot:** AquaBot debe operar completamente en local sin requerir conexión obligatoria a LLMs externos ni claves pagas.
7. **Uso Exclusivo del Sector Asignado:** Solo se emplean datos de `demanda_sectorA_2021_2025.csv` (Sección 1 — El Tambo); queda estrictamente prohibido usar datos de otras secciones o intentar reconstruir el conjunto oculto.

## 2.7 Suposiciones, Dependencias y Límites Honestos

- **Naturaleza de los datos:** Los registros históricos son sintéticos con fines académicos (UPLA 2026-II); los resultados no deben utilizarse para decisiones operativas reales de una EPS.
- **Dependencia del pronóstico meteorológico:** En producción real, la exactitud del pronóstico depende de contar con pronósticos confiables de `temp_c` y `lluvia_mm` para el día siguiente.
- **Ámbito de predicción:** El modelo estima **demanda normal esperada** (sin cortes). No predice fallas mecánicas, roturas de tubería ni cortes no programados.
- **Incertidumbre en horizontes largos:** El modelo está entrenado y evaluado para horizonte `t + 1` (día siguiente). En el planificador de 7 días se usa alimentación autorregresiva con fines de planificación orientativa, acumulando incertidumbre conforme aumenta el horizonte.
- **Dependencia de CDN para gráficas/fuentes:** `Chart.js 4.4` e `Inter` se cargan vía CDN en el navegador del cliente; la API REST, el HTML y AquaBot siguen funcionando incluso sin acceso a internet.

---

# 3. ESPECIFICACIÓN DE REQUISITOS DEL SISTEMA (ANSI/IEEE 830 — SECCIÓN 3)

## 3.1 Requisitos de Interfaces Externas

### 3.1.1 Interfaces de Usuario (UI)
- **Dashboard Web Responsivo (`GET /`):** compatible con resoluciones de escritorio (≥1280 px para proyección en aula/sala de control), tablet y móvil (≥360 px).
- **Navegación por 4 pestañas claras:** *Panel Ciudadano*, *Simulador*, *Plan 7 Días & Lote* y *Modelos & MLOps*.
- **Indicador permanente de salud:** cápsula superior sincronizada con `GET /salud` mostrando versión activa y estado SHA-256.
- **Widget conversacional flotante (`AquaBot IA`):** accesible desde cualquier pestaña en la esquina inferior derecha, con chips de preguntas sugeridas y tarjetas visuales de predicción embebidas.
- **Accesibilidad visual y tema adaptable:** conmutador de modo claro/oscuro persistido en `localStorage` y hoja de estilos de impresión (`@media print`).

### 3.1.2 Interfaces de Hardware
- **Servidor / Host de Contenedores:** CPU x86_64 o ARM64 (mínimo 2 núcleos), memoria RAM ≥ 2 GB (recomendado 4 GB para carga cómoda de TensorFlow 2.22), espacio en disco ≥ 2.5 GB para imagen Docker y capas Python.
- **Dispositivo Cliente:** Computadora, tablet o smartphone con navegador moderno compatible con HTML5, CSS3 y ES6 (Chrome, Edge, Firefox, Safari).

### 3.1.3 Interfaces de Software
- **Sistema Operativo del Contenedor:** Linux Debian Slim (`python:3.13-slim`).
- **Runtime y Frameworks Backend:** Python 3.13, FastAPI 0.128.0, Uvicorn 0.40.0, Pydantic 2.12.5, TensorFlow/Keras 2.22.0, NumPy 2.5.5, Pandas 3.1.2, HTTPX 0.28.1.
- **Orquestación:** Docker Engine / Docker Desktop y Docker Compose v2.
- **Almacenamiento en Archivos Locales:** lectura de `modelo_v1.0.keras`, `modelo_v0.9.keras`, `*.sha256`, `preprocesamiento.json`, `registro.json`, `demanda_sectorA_2021_2025.csv` y `artefactos/*.csv`.

### 3.1.4 Interfaces de Comunicación
- **Protocolo:** HTTP/1.1 sobre TCP en el puerto `8000` (configurable mediante variable `PORT` en `docker-compose.yml`; en producción pública debe exponerse detrás de proxy inverso HTTPS/TLS).
- **Formato de Intercambio:** `application/json; charset=utf-8` para todas las rutas API y `text/html`, `text/css`, `application/javascript` para el Dashboard.
- **CORS:** Habilitado mediante `CORSMiddleware` para permitir consumo desde clientes web o integraciones externas.
- **Integración Opcional Externa:** HTTPS saliente hacia `generativelanguage.googleapis.com` únicamente cuando el operador configura `GEMINI_API_KEY` (timeout estricto de 8 s con degradación segura a motor local).

---

## 3.2 Catálogo de Requisitos Funcionales (RF)

| ID | Requisito Funcional | Descripción Detallada | Prioridad | Criterio de Aceptación |
| :---: | :--- | :--- | :---: | :--- |
| **RF-01** | **Verificación de Salud del Servicio** | El sistema debe exponer `GET /salud` retornando código `200` y JSON `{"estado": "ok", "modelo": "<versión>"}`. | Alta | Respuesta HTTP `200` con la versión activa configurada por `MODEL_VERSION`. |
| **RF-02** | **Pronóstico Individual (`t+1`)** | El sistema debe exponer `POST /predecir` aceptando `fecha` (ISO `AAAA-MM-DD`), `historial` (exactamente 28 números finitos positivos), `temp_c` (finito), `lluvia_mm` ($\ge 0$) y `feriado` (`0` o `1`), devolviendo `{"demanda_m3": float > 0, "modelo": str}`. | Alta | HTTP `200` con valor finito positivo; HTTP `422` ante cualquier violación de esquema o rango. |
| **RF-03** | **Pronóstico por Lote (Batch)** | El sistema debe exponer `POST /predecir_lote` aceptando `{"casos": [...]}` con entre **1 y 256** casos válidos, devolviendo `{"n": int, "resultados": [...]}`. | Alta | HTTP `200` con `n == len(resultados)` y diferencia máxima $\le 1.0\text{ m}^3$ respecto a `/predecir`; HTTP `422` si la lista tiene 0 o >256 elementos. |
| **RF-04** | **Manejo Semántico de Errores HTTP** | El sistema debe retornar `404` para rutas inexistentes, `405` para métodos HTTP no permitidos (ej. `GET /predecir`) y `200` en `/openapi.json`. | Alta | Verificado automáticamente en `autoverificar_contrato.py` (15/15). |
| **RF-05** | **Verificación Criptográfica SHA-256 al Arranque** | Antes de ejecutar `load_model()`, el sistema debe calcular el hash SHA-256 del archivo en `MODEL_PATH` y compararlo contra `MODEL_SHA_PATH`. Si difiere o falta, debe abortar el arranque con excepción. | Alta | Prueba de huella alterada finaliza con código de salida `1` y mensaje de cancelación por seguridad. |
| **RF-06** | **Cambio de Versión y Rollback sin Código** | El servicio debe permitir seleccionar el modelo (`v1.0` o `v0.9`) exclusivamente vía variables de entorno (`MODEL_PATH`, `MODEL_SHA_PATH`, `MODEL_VERSION`). | Alta | Levantar contenedor con `v0.9` reporta `"modelo": "v0.9"` en `/salud` y pasa 15/15 comprobaciones. |
| **RF-07** | **Resumen e Interpretación Ciudadana** | El endpoint `GET /api/resumen` y la pestaña *Panel Ciudadano* deben mostrar el pronóstico destacado, semáforo de alerta, rango $\pm\text{RMSE}$, equivalencias cotidianas (familias, tanques 1,100 L, piscinas olímpicas), reserva +15 %, horas de bombeo y consejos de ahorro. | Alta | Todos los KPI y textos se renderizan dinámicamente con datos reales de la red GRU. |
| **RF-08** | **Exploración de Serie Histórica y Patrones** | `GET /api/historico?dias=N` debe servir entre 14 y 1,826 días con demanda cruda, demanda limpia causal, cortes detectados y huecos, junto con patrones promedio por día de semana y mes. | Media | Selector `30d / 90d / 1 año / 5 años` actualiza la gráfica sin errores en consola. |
| **RF-09** | **Simulador Interactivo de Escenarios** | `POST /api/simular` y la pestaña *Simulador* deben permitir modificar fecha, temperatura, lluvia, feriado e historial de 28 días, aplicar presets rápidos, comparar contra persistencia/estacional y visualizar el JSON exacto del contrato. | Alta | Al activar preset *Calor seco* (18 °C, 0 mm), la demanda y el JSON se actualizan en tiempo real. |
| **RF-10** | **Planificador Semanal (7 Días) y Exportación** | `POST /api/pronostico_semana` debe proyectar hasta 14 días (7 por defecto) de forma autorregresiva con tabla editable, gráfico demanda vs. reserva, descarga en formato CSV e impresión limpia. | Media | Tabla, resumen semanal, gráfico y archivo `.csv` generados correctamente. |
| **RF-11** | **Prueba de Lote desde Interfaz Web** | La pestaña *Plan 7 Días & Lote* debe permitir enviar lotes reales de 10, 45 o 90 casos directamente a `POST /predecir_lote` y reportar HTTP 200, cantidad `n` y latencia total. | Media | Envío de 90 casos devuelve `HTTP 200 OK`, `n = 90` y estadísticas de predicción. |
| **RF-12** | **Asistente Conversacional AquaBot** | `POST /api/chat` y el widget flotante deben procesar consultas en español sobre pronósticos en vivo (extrayendo clima/fecha/feriado y ejecutando la red GRU), estadísticas históricas, cortes, ahorro de agua, modelos y seguridad MLOps. | Alta | Consulta en lenguaje natural ejecuta inferencia real GRU y renderiza tarjeta KPI dentro del chat. |
| **RF-13** | **Panel de Transparencia MLOps y Autoverificación UI** | `GET /api/modelos` y `POST /api/autoverificar` deben mostrar la comparación de modelos, las 12 corridas por semilla, el `registro.json` con hashes SHA-256, comandos de rollback y una verificación en vivo de latencia `p50`/`p95` y consistencia. | Media | Botón *Ejecutar Verificación* valida las 6 comprobaciones en vivo mostrando `p95 < 500 ms`. |

### Historias de Usuario Representativas

- **HU-01 (Ciudadano):** *Como vecino de El Tambo, quiero ver de forma simple si mañana habrá demanda alta o normal y qué significa en familias y consejos de ahorro, para organizar el uso de agua en mi hogar.*
- **HU-02 (Ciudadano — AquaBot):** *Como usuario común sin conocimientos técnicos, quiero preguntarle al chatbot en español natural cuánta agua se necesitará mañana si hace calor o llueve, para obtener una respuesta clara al instante.*
- **HU-03 (Operador):** *Como operador de reservorios, quiero simular escenarios climáticos y generar un plan de bombeo de 7 días descargable en CSV, para programar válvulas y niveles de reserva con anticipación.*
- **HU-04 (Administrador MLOps):** *Como responsable de producción, quiero desplegar el servicio en Docker con verificación SHA-256 y poder hacer rollback a `v0.9` cambiando variables de entorno, para garantizar seguridad y continuidad ante incidentes.*
- **HU-05 (Evaluador UPLA):** *Como docente evaluador, quiero ejecutar `autoverificar_contrato.py` y el conjunto oculto contra la API en puerto 8000, para comprobar de forma automática el cumplimiento del contrato, latencia `p95` y desempeño predictivo.*

---

## 3.3 Catálogo de Requisitos No Funcionales (RNF)

| ID | Categoría | Descripción del Requisito No Funcional | Métrica / Umbral Objetivo | Resultado Verificado |
| :---: | :--- | :--- | :--- | :--- |
| **RNF-01** | **Rendimiento (Latencia)** | El tiempo de respuesta percentil 95 de `POST /predecir` sobre 30 peticiones consecutivas debe ser inferior a medio segundo. | `p95 < 500 ms` | **`97 ms` (v1.0)** / **`114 ms` (v0.9)** ✔ |
| **RNF-02** | **Consistencia Numérica** | La predicción individual (`/predecir`) y la correspondiente posición en `/predecir_lote` deben coincidir dentro de una tolerancia estricta. | Diferencia máx. $\le 1.0\text{ m}^3$ | **`0.000 m³`** ✔ |
| **RNF-03** | **Desempeño Predictivo** | El modelo desplegado debe superar sustancialmente a las líneas base (Nivel 4 Destacado de la rúbrica). | $\text{RMSE} \le 0.85 \times \text{mejor línea base}$ | **`0.535 ×`** (v1.0) / **`0.513 ×`** (v0.9) en CSV público ✔ |
| **RNF-04** | **Seguridad de Artefacto** | Protección frente a modificación o corrupción del modelo serializado antes de su deserialización por Keras/TensorFlow. | 100 % verificación SHA-256 al arranque | **Bloqueo comprobado (Exit 1)** ✔ |
| **RNF-05** | **Seguridad de Contenedor** | Principio de mínimo privilegio dentro de Docker; prohibido ejecutar el servidor como `root`. | `USER` no privilegiado | **`appuser` verificado (`whoami`)** ✔ |
| **RNF-06** | **Disponibilidad y Resiliencia** | Reinicio automático ante fallos y sonda de salud integrada en Docker. | `restart: unless-stopped` + `HEALTHCHECK` | **Contenedor `Up (healthy)`** ✔ |
| **RNF-07** | **Portabilidad** | Ejecución reproducible en cualquier host Windows, Linux o macOS con Docker sin dependencias locales de Python/TensorFlow. | `docker compose up -d --build` | **Construcción y arranque exitosos** ✔ |
| **RNF-08** | **Usabilidad y Responsividad** | Interfaz comprensible para usuarios no técnicos en español, sin errores JS en consola y adaptable a móvil/escritorio. | 0 errores en consola; modo claro/oscuro | **Verificado en QA de navegador** ✔ |
| **RNF-09** | **Mantenibilidad y Claridad** | Código modularizado en responsabilidades separadas (`servicio.py`, `analitica.py`, `chatbot.py`, `static/*`) fácil de explicar en sustentación individual. | Separación clara de capas y documentación | **Cumplido** ✔ |

---

## 3.4 Requisitos de Datos, Ciencia de Datos y Modelado IA (Sin Fuga Temporal)

1. **Tratamiento Causal de Huecos y Cortes:**
   - En `demanda_sectorA_2021_2025.csv` (1,826 días) existen **25 huecos** (`NaN`) y **25 cortes de servicio** identificados mediante el criterio causal:
     $$\text{corte}(t) \iff \text{demanda}(t) < 0.70 \times \text{mediana}\big(\text{demanda}[t-7 : t-1]\big)$$
   - La imputación se realiza estrictamente con información pasada (mediana causal de los 7 días anteriores / propagación hacia adelante) porque el conjunto oculto de evaluación **no contiene cortes ni huecos**; entrenar sobre cortes sin depurar sesgaría las predicciones a la baja.
2. **Partición Temporal Estricta:**
   - **Entrenamiento:** pasado histórico (`2021-01-01` al `2024-12-31`).
   - **Validación:** periodo posterior (`fecha_corte = 2025-01-01` al `2025-12-31`).
   - Se descarta cualquier partición aleatoria porque en series temporales mezclaría días vecinos futuros en entrenamiento, inflando artificialmente el desempeño (*data leakage*).
3. **Normalización Exclusiva con Entrenamiento:**
   - Las medias y desviaciones estándar (`hist_mean = 5448.02`, `hist_std = 351.78`, `y_mean = 5452.35`, `y_std = 349.17`, `exog_mean`, `exog_std`) se calcularon únicamente con el bloque de entrenamiento y se persisten en `servicio/preprocesamiento.json`.
4. **Representación de Variables:**
   - Entrada secuencial $H \in \mathbb{R}^{28 \times 1}$: ventana normalizada de los 28 días previos.
   - Entrada exógena $E \in \mathbb{R}^{7}$: `[temp_c, lluvia_mm, feriado, sin(2π·dow/7), cos(2π·dow/7), sin(2π·doy/365.25), cos(2π·doy/365.25)]`.
5. **Comparación Multi-Semilla y Selección Honesta:**
   - Se compararon 2 líneas base (**Persistencia**, **Estacional 7d**), 1 modelo clásico (**Ridge**) y 2 arquitecturas neuronales (**MLP** y **GRU**) con 2 configuraciones de hiperparámetros cada una y **3 semillas** (`11, 22, 33`), reportando **media ± desviación estándar**.
   - Se seleccionó **`GRU_B`** (`units=64`, `lr=0.0005`, `batch=32`) por obtener el mejor RMSE promedio de validación temporal (`141.02 ± 2.11 m³`).

---

## 3.5 Requisitos de Seguridad, Integridad Criptográfica y MLOps

- **Riesgo de Seguridad Analizado:** Cargar archivos de modelos ML de origen no verificado o manipulados en disco/red expone al servicio a corrupción silenciosa de predicciones (*model poisoning / tampering*) o ejecución de artefactos comprometidos durante la deserialización.
- **Mitigación Implementada:**
  1. Verificación obligatoria de huella **SHA-256** antes de `tf.keras.models.load_model(..., compile=False)`.
  2. Uso del formato nativo `.keras` con `compile=False` (evitando `pickle` arbitrario y evitando recompilar funciones personalizadas innecesarias).
  3. Ejecución aislada en contenedor Docker bajo usuario sin privilegios (`appuser`).
  4. Validación exhaustiva de entradas HTTP mediante **Pydantic v2** (prevención de `NaN`, `Inf`, fechas inválidas, demandas $\le 0$, lluvias negativas o lotes excesivos >256 casos que puedan causar denegación de servicio por memoria).
  5. Registro trazable de versiones en `registro.json` (`v0.9` y `v1.0`) con capacidad de **rollback inmediato**.

---

## 3.6 Requisitos de Integración y Contrato API Oficial

| Método y Ruta | Entrada Esperada | Respuesta Exitosa (`200`) | Errores Esperados |
| :--- | :--- | :--- | :--- |
| `GET /salud` | Ninguna | `{"estado": "ok", "modelo": "v1.0"}` | — |
| `POST /predecir` | `{"fecha": "2026-02-01", "historial": [28 floats > 0], "temp_c": float, "lluvia_mm": float >= 0, "feriado": 0\|1}` | `{"demanda_m3": float, "modelo": "v1.0"}` | `422` si falta campo, `len(historial)!=28`, fecha inválida, `lluvia_mm<0` o `feriado not in {0,1}` |
| `POST /predecir_lote` | `{"casos": [1..256 objetos de /predecir]}` | `{"n": int, "resultados": [{"demanda_m3": float, "modelo": "v1.0"}, ...]}` | `422` si lista vacía (`0`) o `> 256` casos |
| `GET /openapi.json` | Ninguna | Esquema OpenAPI 3.1 JSON | — |
| `GET /` | Ninguna | Dashboard HTML (`index.html`) | — |
| `GET /api/resumen` | `?fecha_ref=AAAA-MM-DD` (opcional) | Pronóstico destacado, KPIs, patrones e interpretación | — |
| `GET /api/historico` | `?dias=14..1826` (defecto `90`) | Serie histórica con banderas `es_corte` y `es_hueco` | `422` si fuera de rango |
| `GET /api/modelos` | Ninguna | Comparación, 12 semillas, preprocesamiento y `registro.json` | — |
| `POST /api/simular` | Mismo esquema de `/predecir` | Predicción + latencia + interpretación ciudadana/operativa | `422` si entrada inválida |
| `POST /api/pronostico_semana` | `{"historial_inicial": [28], "dias": [1..14 escenarios]}` | Proyección diaria, totales, pico semanal y bombeo | `422` si entrada inválida |
| `POST /api/autoverificar` | Ninguna | Auditoría interna `p50`/`p95`, SHA-256 y consistencia lote | — |
| `POST /api/chat` | `{"mensaje": "texto en español"}` | `{"respuesta", "intencion", "sugerencias", "prediccion?", "fuente", "modelo_activo"}` | `422` si mensaje vacío |

---

## 3.7 Matriz de Trazabilidad

| Criterio Rúbrica UPLA / Solicitud Usuario | Requisitos Asociados | Archivos que lo Implementan | Evidencia de Verificación |
| :--- | :--- | :--- | :--- |
| **1. Datos y partición sin fuga (3 pts)** | Sec. 3.4, RF-08 | `notebook_IAII_agua.ipynb`, `servicio/preprocesamiento.json`, `servicio/analitica.py` | Corte temporal `2025-01-01`, 25 huecos + 25 cortes causales |
| **2. Comparación experimental (4 pts)** | Sec. 3.4, RF-13 | `artefactos/comparacion_modelos.csv`, `resumen_redes.csv`, `resultados_por_semilla.csv` | 5 modelos, 2 hiperparámetros, 3 semillas (`media ± desv.`) |
| **3. Servicio — Contrato (3 pts)** | RF-01..RF-04, RNF-01..RNF-02 | `servicio/servicio.py`, `autoverificar_contrato.py` | **15/15 comprobaciones**, `p95 = 97 ms`, dif `0.000 m³` |
| **4. Contenedor y operación (3 pts)** | RF-05..RF-06, RNF-04..RNF-07 | `Dockerfile`, `.dockerignore`, `docker-compose.yml`, `registro.json`, `servicio/registro.json` | `docker build/run`, `appuser`, SHA-256 bloquea alteración, rollback `v0.9` 15/15 |
| **5. Rendimiento predictivo (2 pts)** | RNF-03 | `servicio/modelo_v1.0.keras` (`GRU_B`) | Razón RMSE vs mejor línea base = `0.535` ($\le 0.85$) en CSV público |
| **6. Informe honesto y ERS (2 pts)** | Sec. 2.7, Sec. 3.5 | `ERS_IEEE830_INFORME_PRODUCCION_AQUAFORECAST.md`, `Informe_Final_*.pdf` | Límites, incertidumbre, datos sintéticos y análisis SHA-256 documentados |
| **Dashboard Usuario Común** | RF-07..RF-11, RNF-08 | `servicio/static/index.html`, `styles.css`, `dashboard.js`, `servicio/analitica.py` | QA visual y funcional completo en navegador (`0` errores) |
| **Chatbot AquaBot** | RF-12 | `servicio/chatbot.py`, `servicio/static/chatbot.js` | Inferencia GRU en vivo desde lenguaje natural verificada |

---

# 4. IMPLEMENTACIÓN PASO A PASO A PRODUCCIÓN (GUÍA OPERATIVA COMPLETA)

Esta guía permite reproducir el despliegue completo desde cero en cualquier equipo con **Docker** (Windows PowerShell, macOS o Linux).

## 4.1 Fase 1: Prerrequisitos del Entorno

1. Instalar **Docker Desktop** (Windows/macOS) o **Docker Engine + Docker Compose v2** (Linux).
2. Abrir una terminal en la raíz del proyecto (`proyecto_iaii_agua`) y verificar que el motor Docker esté activo:

```powershell
docker --version
docker compose version
docker info --format "{{.ServerVersion}}"
```

> **Resultado esperado:** versión del cliente y del servidor Docker sin errores de conexión al daemon.

## 4.2 Fase 2: Verificación de Artefactos, Versionado y Huellas SHA-256

Antes de construir la imagen, confirmar que existen ambos artefactos versionados (`v1.0` y `v0.9`), sus huellas `.sha256`, `preprocesamiento.json` y `registro.json`:

```powershell
Get-ChildItem servicio\*.keras, servicio\*.sha256, servicio\preprocesamiento.json, servicio\registro.json, registro.json
```

Si en algún momento se reentrenan modelos desde el notebook, regenerar el versionado y las huellas con:

```powershell
python preparar_versionado.py
python generar_sha256.py
```

## 4.3 Fase 3: Construcción de la Imagen Endurecida (`Dockerfile`)

El `Dockerfile` aplica las mejores prácticas de seguridad y caché de capas:
1. Imagen base con versión fija: `FROM python:3.13-slim`.
2. Copiado previo de `requirements.txt` y `pip install --no-cache-dir` para cachear TensorFlow y FastAPI.
3. Creación y activación del usuario sin privilegios `appuser`.
4. Definición de variables de entorno por defecto (`v1.0`), sonda `HEALTHCHECK` y `CMD` en forma *exec*.

Construir la imagen de producción:

```powershell
docker build -t iaii-agua:final .
```

> **Nota de rendimiento:** la primera construcción descarga e instala TensorFlow (~3–4 min según red); las reconstrucciones posteriores al editar código o interfaz tardan **menos de 2 segundos** gracias al caché de capas.

## 4.4 Fase 4: Despliegue en Producción con Docker Compose

### Opción recomendada (producción con reinicio automático y `HEALTHCHECK`):

```powershell
docker compose up -d --build
```

Comprobar estado saludable del contenedor:

```powershell
docker ps --filter name=aquaforecast_el_tambo
```

Debe mostrar `Up ... (healthy)` en `0.0.0.0:8000->8000/tcp`.

### Opción con `GEMINI_API_KEY` (opcional para redacción enriquecida en AquaBot):

```powershell
$env:GEMINI_API_KEY="TU_CLAVE_AQUI"
docker compose up -d
```

*(Si no se configura `GEMINI_API_KEY`, AquaBot funciona al 100 % en local con inferencia real GRU y cero dependencias externas).*

### Opción manual con `docker run`:

```powershell
docker run --rm -p 8000:8000 `
  -e MODEL_PATH=/app/servicio/modelo_v1.0.keras `
  -e MODEL_SHA_PATH=/app/servicio/modelo_v1.0.sha256 `
  -e MODEL_VERSION=v1.0 `
  iaii-agua:final
```

## 4.5 Fase 5: Verificación Automatizada del Contrato (15/15) y Latencia

Ejecutar el script oficial `autoverificar_contrato.py` contra el servicio en producción:

```powershell
# Ejecutando directamente dentro del contenedor en marcha (no requiere instalar pandas/numpy en el host):
docker exec aquaforecast_el_tambo python autoverificar_contrato.py --url http://127.0.0.1:8000 --datos demanda_sectorA_2021_2025.csv

# O desde el host si tienes Python con httpx, pandas y numpy:
python autoverificar_contrato.py --url http://127.0.0.1:8000 --datos demanda_sectorA_2021_2025.csv
```

Comprobar que la salida confirme:
- `Comprobaciones superadas: 15/15`
- `p95 < 500 ms` (valor medido: `97 ms`)
- `dif. máx. 0.000 m³`
- `RMSE / mejor línea base = 0.535`

## 4.6 Fase 6: Validación de Seguridad SHA-256 y Demostración de Rollback (`v1.0` ↔ `v0.9`)

### A. Demostrar bloqueo ante archivo manipulado o huella incorrecta:

```powershell
docker run --rm `
  -e MODEL_PATH=/app/servicio/modelo_v1.0.keras `
  -e MODEL_SHA_PATH=/app/servicio/modelo_v0.9.sha256 `
  -e MODEL_VERSION=v1.0 `
  iaii-agua:final
```

> **Resultado esperado:** el contenedor aborta el arranque con código de salida `1` y el error:  
> `RuntimeError: La huella SHA-256 del modelo NO coincide. Se cancela la carga por seguridad.`

### B. Demostrar Rollback inmediato a `v0.9` sin modificar código:

```powershell
docker compose down

docker run -d --name aquaforecast_v09 -p 8000:8000 `
  -e MODEL_PATH=/app/servicio/modelo_v0.9.keras `
  -e MODEL_SHA_PATH=/app/servicio/modelo_v0.9.sha256 `
  -e MODEL_VERSION=v0.9 `
  iaii-agua:final

# Verificar versión activa en /salud:
Invoke-RestMethod http://127.0.0.1:8000/salud

# Verificar contrato 15/15 en v0.9:
docker exec aquaforecast_v09 python autoverificar_contrato.py --url http://127.0.0.1:8000 --datos demanda_sectorA_2021_2025.csv

# Restaurar versión estable v1.0 en producción:
docker rm -f aquaforecast_v09
docker compose up -d
```

### C. Verificar usuario no root dentro del contenedor:

```powershell
docker exec aquaforecast_el_tambo whoami
# Salida esperada: appuser
```

## 4.7 Fase 7: Validación Funcional del Dashboard y AquaBot

1. Abrir **http://127.0.0.1:8000/** en el navegador:
   - Confirmar píldora superior `Activo · v1.0 · SHA-256 ✔`.
   - Revisar en **Panel Ciudadano** el pronóstico, semáforo, equivalencias y los 3 gráficos.
   - En **Simulador**, probar el preset *☀️ Calor seco (18°C, 0 mm)* y verificar la actualización en vivo del pronóstico y del JSON.
   - En **Plan 7 Días & Lote**, probar *Probar 90 casos (como verificador)* (`HTTP 200 OK`, `n = 90`) y descargar el CSV operativo.
   - En **Modelos & MLOps**, presionar *Ejecutar Verificación* y verificar las 6 pruebas en verde.
   - Abrir el botón flotante **💧 AquaBot IA** y escribir: *"¿Cuánta agua se necesitará mañana con 18 grados y sin lluvia?"* para ver la predicción real en vivo dentro del chat.
2. Abrir **http://127.0.0.1:8000/docs** para inspeccionar la documentación interactiva OpenAPI.

## 4.8 Fase 8: Escalamiento a Servidor Productivo en la Nube (VPS / Cloud)

Para publicar el contenedor hacia internet con dominio propio y cifrado HTTPS:
1. Subir el repositorio o publicar la imagen en un registro privado/público (`docker tag iaii-agua:final <usuario>/aquaforecast:v1.0` y `docker push`).
2. En el servidor Linux (Ubuntu + Docker), ejecutar `docker compose up -d` vinculando el puerto interno `127.0.0.1:8000:8000`.
3. Colocar un **proxy inverso con TLS automático** (Caddy o Nginx + Certbot/Let's Encrypt) redirigiendo `https://agua.tudominio.pe` → `http://127.0.0.1:8000`.
4. Configurar alertas de disponibilidad sobre `GET /salud`, rotación de logs de Docker (`max-size: 10m`, `max-file: 3`) y control de acceso / *rate limiting* en el proxy para entornos públicos masivos.

---

# 5. ANEXOS TÉCNICOS

## Anexo A: Evidencia de Resultados Experimentales (Validación Temporal 2025)

### Comparación Global de Modelos (`artefactos/comparacion_modelos.csv`)

| Modelo | RMSE Media ($\text{m}^3/\text{día}$) | RMSE Desv. Est. | MAE Media ($\text{m}^3/\text{día}$) | MAE Desv. Est. | Observación |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **GRU (`GRU_B`)** | **141.02** | **± 2.11** | **111.98** | **± 1.97** | **Modelo seleccionado (menor RMSE medio, 3 semillas)** |
| MLP (`MLP_B`) | 141.05 | ± 2.14 | 112.74 | ± 2.17 | Muy cercano a GRU_B (3 semillas) |
| Ridge | 142.42 | — | 112.73 | — | Modelo lineal clásico competitivo |
| Persistencia (ayer) | 240.61 | — | 190.38 | — | Línea base 1 (superada en ~41.4 %) |
| Estacional 7 días | 274.23 | — | 216.09 | — | Línea base 2 (superada en ~48.6 %) |

### Detalle de las 12 Corridas Multi-Semilla (`artefactos/resultados_por_semilla.csv`)

| Arquitectura | Config | Unidades | Learning Rate | Semilla | Épocas | RMSE ($\text{m}^3$) | MAE ($\text{m}^3$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| MLP | MLP_A | 64 | 0.001 | 11 | 33 | 144.79 | 116.03 |
| MLP | MLP_A | 64 | 0.001 | 22 | 34 | 141.16 | 113.41 |
| MLP | MLP_A | 64 | 0.001 | 33 | 23 | 138.40 | 109.88 |
| MLP | MLP_B | 128 | 0.0005 | 11 | 27 | 141.68 | 113.56 |
| MLP | MLP_B | 128 | 0.0005 | 22 | 29 | 138.67 | 110.28 |
| MLP | MLP_B | 128 | 0.0005 | 33 | 22 | 142.81 | 114.38 |
| GRU | GRU_A | 32 | 0.001 | 11 | 31 | 140.56 | 112.50 |
| GRU | GRU_A | 32 | 0.001 | 22 | 33 | 144.12 | 113.25 |
| GRU | GRU_A | 32 | 0.001 | 33 | 31 | 138.61 | 109.79 |
| **GRU (v0.9)** | **GRU_B** | **64** | **0.0005** | **11** | **62** | **138.64** | **110.01** |
| **GRU (v1.0)** | **GRU_B** | **64** | **0.0005** | **22** | **60** | **141.78** | **111.96** |
| GRU | GRU_B | 64 | 0.0005 | 33 | 68 | 142.64 | 113.96 |

## Anexo B: Registro de Versiones (`registro.json` y `servicio/registro.json`)

| Versión | Estado | Archivo | Semilla | Hiperparámetros | RMSE / MAE Val. | Huella SHA-256 Verificada |
| :---: | :---: | :--- | :---: | :--- | :---: | :--- |
| **`v1.0`** | **Activa** | `servicio/modelo_v1.0.keras` | 22 | `units=64, lr=0.0005, batch=32, epocas=60` | `141.78 / 111.96` | `d4da024459bdbb6feba47f50622e308b29f14c9381699b7bed55e7804873f21c` |
| **`v0.9`** | Respaldo | `servicio/modelo_v0.9.keras` | 11 | `units=64, lr=0.0005, batch=32, epocas=62` | `138.64 / 110.01` | `3f76aed48060eac7440846abc4d15bbb8df90bc85996fbece0e1d4b9375fc4f1` |

## Anexo C: Evidencia Real de Ejecución en Producción (Docker)

- **Servicio `v1.0` (`aquaforecast_el_tambo`, `Up (healthy)`, usuario `appuser`):**
  - `Comprobaciones superadas: 15/15`
  - `p95 = 97 ms` (`< 500 ms`)
  - Consistencia `/predecir_lote` vs `/predecir`: `dif. máx. 0.000 m³`
  - Métrica pública referencial: `RMSE = 126.24`, `MAE = 103.254`, `MAPE = 1.868 %`, `RMSE / mejor línea base = 0.535`.
- **Demostración de Rollback `v0.9`:**
  - `GET /salud` → `{"estado": "ok", "modelo": "v0.9"}`
  - `Comprobaciones superadas: 15/15`
  - `p95 = 114 ms`, `dif. máx. 0.000 m³`
  - Métrica pública referencial: `RMSE = 121.029`, `MAE = 99.063`, `MAPE = 1.798 %`, `RMSE / mejor línea base = 0.513`.
- **Prueba de Integridad SHA-256:**
  - Huella no coincidente → `Exit Code 1` (`RuntimeError: La huella SHA-256 del modelo NO coincide. Se cancela la carga por seguridad.`).
- **Prueba QA Navegador (`http://127.0.0.1:8000/`):**
  - 0 errores en consola JavaScript; carga completa de las 4 pestañas, simulador con preset *Calor seco* (`5,559.6 m³`), lote real de 90 casos (`HTTP 200 OK`, `159.8 ms`), 6/6 verificaciones en vivo en pestaña MLOps y respuesta conversacional en vivo de AquaBot con tarjeta KPI integrada.

## Anexo D: Lista de Verificación Previa a la Presentación Final

- [x] `autoverificar_contrato.py` marca **15/15** con `demanda_sectorA_2021_2025.csv` en `v1.0` y en `v0.9`.
- [x] `Dockerfile` cumple las 4 buenas prácticas de `revisar()` (`FROM` fijo, `COPY requirements.txt` antes del código, `USER appuser`, `CMD` exec).
- [x] La huella **SHA-256** se comprueba antes de cargar el modelo y bloquea cargas alteradas.
- [x] `registro.json` contiene 2 versiones (`v1.0` y `v0.9`) sincronizado en raíz y en `servicio/`.
- [x] Se probaron **3 semillas** por configuración con `media ± desviación` y partición temporal sin fuga.
- [x] El informe declara honestamente límites, incertidumbre, naturaleza sintética de los datos y análisis de riesgos de seguridad.
- [x] Dashboard para usuario común y chatbot **AquaBot** integrados, probados y operando en producción dentro de Docker.
