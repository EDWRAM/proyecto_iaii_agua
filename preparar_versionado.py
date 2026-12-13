from pathlib import Path
import json
import shutil
import hashlib
import pandas as pd

ROOT = Path(__file__).resolve().parent
SERV = ROOT / "servicio"
ART = ROOT / "artefactos"

PRE_PATH = SERV / "preprocesamiento.json"
RES_PATH = ART / "resultados_por_semilla.csv"

if not PRE_PATH.exists():
    raise FileNotFoundError(f"No existe {PRE_PATH}")

if not RES_PATH.exists():
    raise FileNotFoundError(f"No existe {RES_PATH}")

with open(PRE_PATH, "r", encoding="utf-8") as f:
    pre = json.load(f)

arquitectura = str(pre["arquitectura"])
config = str(pre["config"])
seed_actual = int(pre["semilla_modelo_representativo"])

df = pd.read_csv(RES_PATH)

mismos = df[
    (df["arquitectura"].astype(str) == arquitectura)
    & (df["config"].astype(str) == config)
].copy()

if len(mismos) < 2:
    raise RuntimeError(
        "No hay al menos dos modelos candidatos de la misma configuración."
    )

fila_actual = mismos[mismos["semilla"].astype(int) == seed_actual]
if fila_actual.empty:
    raise RuntimeError(
        f"No se encontró la semilla representativa {seed_actual} para {config}"
    )

fila_actual = fila_actual.iloc[0]

anteriores = mismos[mismos["semilla"].astype(int) != seed_actual].copy()

# Elegimos como v0.9 otra corrida real de la MISMA configuración.
# Para evitar aparentar que fue seleccionada por ser la mejor, elegimos
# la primera por número de semilla.
fila_anterior = anteriores.sort_values("semilla").iloc[0]

def sha256_archivo(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloque in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloque)
    return h.hexdigest()

def resolver_ruta(valor):
    p = Path(str(valor))
    if p.is_absolute():
        return p
    return ROOT / p

origen_v1 = resolver_ruta(fila_actual["ruta_modelo"])
origen_v09 = resolver_ruta(fila_anterior["ruta_modelo"])

if not origen_v1.exists():
    raise FileNotFoundError(f"No existe el modelo v1.0: {origen_v1}")

if not origen_v09.exists():
    raise FileNotFoundError(f"No existe el modelo v0.9: {origen_v09}")

SERV.mkdir(exist_ok=True)

v1 = SERV / "modelo_v1.0.keras"
v09 = SERV / "modelo_v0.9.keras"

shutil.copy2(origen_v1, v1)
shutil.copy2(origen_v09, v09)

sha_v1 = sha256_archivo(v1)
sha_v09 = sha256_archivo(v09)

(SERV / "modelo_v1.0.sha256").write_text(sha_v1 + "\n", encoding="utf-8")
(SERV / "modelo_v0.9.sha256").write_text(sha_v09 + "\n", encoding="utf-8")

# Mantener v1.0 como versión activa por defecto.
shutil.copy2(v1, SERV / "modelo_final.keras")
(SERV / "modelo_final.sha256").write_text(sha_v1 + "\n", encoding="utf-8")

registro = {
    "version_activa": "v1.0",
    "modelos": [
        {
            "version": "v0.9",
            "estado": "anterior",
            "arquitectura": arquitectura,
            "configuracion": config,
            "semilla": int(fila_anterior["semilla"]),
            "parametros": {
                "units": int(fila_anterior["units"]),
                "learning_rate": float(fila_anterior["learning_rate"]),
                "batch": int(fila_anterior["batch"]),
                "epocas_ejecutadas": int(fila_anterior["epocas_ejecutadas"])
            },
            "metricas_validacion": {
                "RMSE": float(fila_anterior["RMSE"]),
                "MAE": float(fila_anterior["MAE"])
            },
            "archivo": "servicio/modelo_v0.9.keras",
            "sha256": sha_v09
        },
        {
            "version": "v1.0",
            "estado": "activa",
            "arquitectura": arquitectura,
            "configuracion": config,
            "semilla": int(fila_actual["semilla"]),
            "parametros": {
                "units": int(fila_actual["units"]),
                "learning_rate": float(fila_actual["learning_rate"]),
                "batch": int(fila_actual["batch"]),
                "epocas_ejecutadas": int(fila_actual["epocas_ejecutadas"])
            },
            "metricas_validacion": {
                "RMSE": float(fila_actual["RMSE"]),
                "MAE": float(fila_actual["MAE"])
            },
            "archivo": "servicio/modelo_v1.0.keras",
            "sha256": sha_v1
        }
    ]
}

with open(ROOT / "registro.json", "w", encoding="utf-8") as f:
    json.dump(registro, f, indent=2, ensure_ascii=False)

print("✅ Versionado preparado")
print("Arquitectura:", arquitectura)
print("Configuración:", config)
print()
print("v0.9 -> semilla", int(fila_anterior["semilla"]),
      "| RMSE", round(float(fila_anterior["RMSE"]), 3),
      "| MAE", round(float(fila_anterior["MAE"]), 3))
print("v1.0 -> semilla", int(fila_actual["semilla"]),
      "| RMSE", round(float(fila_actual["RMSE"]), 3),
      "| MAE", round(float(fila_actual["MAE"]), 3))
print()
print("Archivos creados:")
print("- registro.json")
print("- servicio/modelo_v0.9.keras")
print("- servicio/modelo_v0.9.sha256")
print("- servicio/modelo_v1.0.keras")
print("- servicio/modelo_v1.0.sha256")
print("- servicio/modelo_final.keras   (v1.0 activa)")
print("- servicio/modelo_final.sha256")
