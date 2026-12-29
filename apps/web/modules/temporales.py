"""Lo que es demasiado grande para viajar por la consola de la sesión.

La consola recibe cada petición en una línea de terminal, que admite 4 KiB. Un logo o un reporte
se guarda primero aquí, en la carpeta de estado de la persona (solo ella la lee), y la acción lo abre.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
import time
from pathlib import Path

NOMBRES = {"logo": "logo.jpg", "report": "reporte.json"}


def _ruta(nombre: str, scope: str = "") -> Path:
    base = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state")
    carpeta = base / "bc250-control-center" / "web"
    carpeta.mkdir(parents=True, exist_ok=True, mode=0o700)
    if scope:
        if nombre != "report" or not re.fullmatch(r"[a-f0-9]{64}", scope):
            raise ValueError("Invalid report draft")
        return carpeta / f"reporte-{scope}.json"
    return carpeta / NOMBRES[nombre]


def guardar(nombre: str, contenido: bytes, *, scope: str = "") -> None:
    ruta = _ruta(nombre, scope)
    descriptor, temporal = tempfile.mkstemp(dir=ruta.parent, prefix=".draft-")
    nueva = Path(temporal)
    try:
        with os.fdopen(descriptor, "wb") as archivo:
            archivo.write(contenido)
        nueva.replace(ruta)
    finally:
        nueva.unlink(missing_ok=True)


def leer(nombre: str, *, scope: str = "") -> bytes:
    ruta = _ruta(nombre, scope)
    if ruta.is_symlink():
        raise OSError("link")
    return ruta.read_bytes()


def borrar(nombre: str, *, scope: str = "") -> None:
    _ruta(nombre, scope).unlink(missing_ok=True)


def guardar_json(nombre: str, datos: dict, *, scope: str = "") -> None:
    if scope:
        cutoff = time.time() - 86400
        for borrador in _ruta(nombre, scope).parent.glob("reporte-*.json"):
            try:
                if borrador.lstat().st_mtime < cutoff:
                    borrador.unlink(missing_ok=True)
            except FileNotFoundError:
                pass
    guardar(nombre, json.dumps(datos, ensure_ascii=False).encode(), scope=scope)


def leer_json(nombre: str, *, scope: str = "") -> dict:
    return json.loads(leer(nombre, scope=scope).decode())
