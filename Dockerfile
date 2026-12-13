FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TF_CPP_MIN_LOG_LEVEL=2

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN useradd -m appuser

COPY . .

USER appuser

ENV MODEL_PATH=/app/servicio/modelo_v1.0.keras
ENV PREPROCESS_PATH=/app/servicio/preprocesamiento.json
ENV MODEL_SHA_PATH=/app/servicio/modelo_v1.0.sha256
ENV MODEL_VERSION=v1.0

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=25s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/salud', timeout=3)"]

CMD ["python", "-m", "uvicorn", "servicio.servicio:app", "--host", "0.0.0.0", "--port", "8000"]
