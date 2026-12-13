import hashlib
from pathlib import Path

modelo = Path("servicio/modelo_final.keras")
salida = Path("servicio/modelo_final.sha256")

if not modelo.exists():
    raise FileNotFoundError(f"No existe {modelo}")

h = hashlib.sha256()

with open(modelo, "rb") as f:
    for bloque in iter(lambda: f.read(1024 * 1024), b""):
        h.update(bloque)

huella = h.hexdigest()
salida.write_text(huella + "\n", encoding="utf-8")

print("SHA-256:", huella)
print("Guardado en:", salida)
