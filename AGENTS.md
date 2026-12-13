# Reglas del Proyecto `proyecto_iaii_agua`

## Sincronización automática con GitHub

- **Repositorio oficial:** `https://github.com/EDWRAM/proyecto_iaii_agua.git` (remoto `origin`, rama `main`, usuario Git `EDWRAM`).
- **Regla permanente:** Siempre que se realicen actualizaciones en este proyecto (creación, edición o eliminación de archivos, o cuando el usuario indique que hizo cambios), se deben subir los cambios **directamente a GitHub** sin necesidad de pedir confirmación adicional:
  1. Revisar `git status` para verificar que no se incluyan secretos (`.env`, claves/tokens) ni archivos ignorados (`.venv/`, `__pycache__/`).
  2. Ejecutar `git add -A` y `git commit -m "<mensaje descriptivo en español>"`.
  3. Ejecutar `git push origin main`.
- **Seguridad:** No usar `git push --force`. Si el remoto tiene commits más recientes, intentar `git pull --rebase origin main` y avisar al usuario solo si hay conflictos que requieran decisión.
- Informar brevemente el hash del commit subido al finalizar cada actualización.
