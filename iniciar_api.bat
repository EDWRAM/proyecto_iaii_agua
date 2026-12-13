@echo off
cd /d %~dp0
python generar_sha256.py
uvicorn servicio.servicio:app --host 127.0.0.1 --port 8000
pause
