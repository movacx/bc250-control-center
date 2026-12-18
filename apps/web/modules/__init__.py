"""Lo que cada página de la web lee y puede hacer, un archivo por página.

Un módulo define las tablas que necesite:

- ``LECTURAS``: nombre -> ``(segundos, leer)``; ``leer(ctx, live)`` devuelve un diccionario. Se pide en ``/api/page``.
- ``CONSULTAS``: nombre -> ``consultar(web, parametros)``; una lectura con parámetros. Se pide en ``/api/query``.
- ``ACCIONES``: nombre -> ``construir(ctx, parametros, shell)``, que valida y devuelve ``(nivel, trabajo)`` como en
  ``actions.py``. Corre en la consola, con confirmación si el nivel no es 0.
- ``AJUSTES``: nombre -> ``guardar(ctx, parametros)``; una preferencia, sin consola ni privilegios.

Ninguno arma un comando con lo que llega del navegador: se valida y se llama al servicio de siempre.
"""

from __future__ import annotations

from importlib import import_module

MODULOS = ("dashboard", "performance", "gpu", "compute_units", "fans", "processes", "blackbox", "additional_settings",
           "acceso_remoto", "firmware", "configuracion", "soporte", "tv")


def _juntar(tabla: str) -> dict:
    juntas: dict = {}
    for nombre in MODULOS:
        modulo = import_module(f"{__name__}.{nombre}")
        entradas = getattr(modulo, tabla, {})
        duplicadas = juntas.keys() & entradas.keys()
        if duplicadas:
            raise ValueError(f"Duplicate web {tabla} registrations: {sorted(duplicadas)}")
        juntas.update(entradas)
    return juntas


LECTURAS, CONSULTAS = _juntar("LECTURAS"), _juntar("CONSULTAS")
ACCIONES, AJUSTES = _juntar("ACCIONES"), _juntar("AJUSTES")
