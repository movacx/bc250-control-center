"""Catálogo BIOS, preparación USB y operaciones Linux de Ciphay.

La identidad opaca liga la confirmación a la unidad completa (no a una ruta
que mande el navegador). UsbPreparation comprueba otra vez esa identidad
inmediatamente antes de borrar. SIGINT solo cancela antes de tocar el USB.
El respaldo de Linux se guarda en un destino elegido de la lista del servidor.
El navegador nunca envía una ruta ni el contenido de una imagen para grabar.
"""
from __future__ import annotations

import base64
import hashlib
import json
import signal
import struct
import threading
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from bc250cc.application.firmware import (
    PreparationCancelled,
    firmware_snapshot,
    firmware_store,
    linux_session,
    logo_codec_error,
    prepare_web_plan,
    usb_service_available,
)
from bc250cc.application.firmware.guide import (
    BIOS_PHOTOS,
    MANUAL_STEPS,
    RECOVERY_NOTES,
    WEB_RECOVERY_NOTICE,
)
from bc250cc.domain.firmware.boot_logo import MAX_LOGO_BYTES, check_logo_jpeg
from bc250cc.domain.firmware.catalog import (
    DEFAULT_FAMILY,
    FAMILIES_BY_KEY,
    FIRMWARE_FAMILIES,
    archives_of,
    sources_for,
)
from bc250cc.domain.firmware.usb import format_size
from bc250cc.domain.firmware.usb_kit import plan_kit
from bc250cc.shared.operation_contract import OperationCancelled

from apps.tui.i18n import current_language, tr, tr_format
from apps.web.actions import Invalid, choice, flag
from apps.web.modules import temporales

AVISO_CMOS = (
    "After flashing, the board can show no picture until the CMOS is cleared: "
    "unplug it and take the coin battery out for a minute."
)
AVISO_CODEC = "Adding a logo needs liblzma 5.4 or newer, from the xz package, and this system does not have it."
PASOS = {
    "download": "Download and verify the firmware", "logo": "Add your boot logo", "check": "Check the USB drive",
    "erase": "Erase the USB drive", "format": "Format it FAT32", "copy": "Copy the update kit", "verify": "Read back and verify every file",
}
PESOS = {"download": 45, "logo": 4, "check": 2, "erase": 5, "format": 5, "copy": 25, "verify": 18}
DESTRUCTIVOS = {"erase", "format", "copy", "verify"}


def servicio(ctx, nombre, fabrica):
    metodo = getattr(type(ctx.service), nombre, None)
    return metodo(ctx.service) if metodo else fabrica()


def snapshot(ctx):
    return servicio(ctx, "firmware_web", firmware_snapshot)


def almacen(ctx):
    return servicio(ctx, "almacen_firmware_web", firmware_store)


def identidad(unidad):
    return hashlib.sha256(json.dumps(unidad.identity, ensure_ascii=True).encode()).hexdigest()


def faltan(store, familia, imagen):
    pendientes = {}
    for fuente in sources_for(familia, imagen):
        if not store.is_cached(fuente):
            archivo = archives_of(fuente)
            pendientes[archivo.sha256] = archivo.size
    return sum(pendientes.values())


def catalogo(store):
    familias = []
    for familia in FIRMWARE_FAMILIES:
        imagenes = []
        for imagen in familia.images:
            cantidad = faltan(store, familia, imagen)
            disponible = store.can_unpack(imagen.rom)
            detalle = tr_format("{size} to download.", size=f"{cantidad / 1000 ** 2:.1f} MB") if cantidad else tr("Already downloaded")
            if not disponible:
                detalle = tr("Needs 7-Zip or bsdtar to unpack.")
            imagenes.append({"key": imagen.key, "label": imagen.label, "detail": detalle,
                "missing": cantidad, "size": f"{cantidad / 1000 ** 2:.1f} MB" if cantidad else "",
                "available": disponible, "sha256": imagen.rom.sha256, "file": imagen.rom.name})
        familias.append({"key": familia.key, "title": familia.title, "version": familia.version,
            "origin": familia.origin, "summary": tr(familia.summary), "caution": tr(familia.caution),
            "recommended": familia.recommended, "default_image": familia.image().key,
            "variant_title": tr(familia.variant_title), "images": imagenes, "cores": familia.cpu_cores,
            "vram_menu": familia.vram_menu, "boot_logos": familia.boot_logos,
            "logo_replaceable": familia.logo_replaceable, "highlights": [tr(h) for h in familia.highlights],
            "download": tr_format("{size} to download.", size=f"{faltan(store, familia, familia.image()) / 1000 ** 2:.1f} MB")
            if faltan(store, familia, familia.image()) else tr("Already downloaded"),
            "project": familia.project, "project_url": familia.project_url})
    return familias


def backup_destinations() -> dict[str, Path]:
    """Only fixed host folders, never a path supplied by the browser."""
    private = linux_session.bios.recovery_path().parent
    home = Path.home()
    destinations = {"private": private}
    if home.is_dir() and home != private:
        destinations["home"] = home
    return destinations


def leer(ctx, live):
    try:
        estado = snapshot(ctx)
        unidades = []
        for unidad in estado.drives:
            unidades.append({"id": identidad(unidad), "name": unidad.display_name, "path": unidad.path,
                "size_text": format_size(unidad.size), "labels": list(unidad.volume_labels),
                "eligible": unidad.eligible, "blocker": tr(unidad.blocker()), "warning": tr(unidad.warning())})
        store = almacen(ctx)
        linux = linux_session.status(estado.board, store)
        linux["destinations"] = [{"id": key, "path": str(folder)} for key, folder in backup_destinations().items()]
        for field in ("fix_step", "fix_notice", "signer_hint", "error", "detail"):
            if linux.get(field):
                linux[field] = tr(linux[field])
        linux["check_notice"] = tr(linux_session.CHECK_NOTICE)
        linux["sign_notice"] = tr(linux_session.SIGN_NOTICE)
        linux["guide"] = [{"title": tr(title), "body": tr(body)} for title, body in MANUAL_STEPS]
        linux["recovery"] = [{"title": tr(title), "body": tr(body)}
                             for title, body in (WEB_RECOVERY_NOTICE, *RECOVERY_NOTES[1:])]
        linux["photos"] = [{"file": name, "caption": tr(caption)} for name, caption in BIOS_PHOTOS]
        mastag_recovery = linux.get("revision") == linux_session.bios.MASTAG
        spanish = current_language().startswith("es")
        ciphay_summary = (
            "Ciphay añade fTPM 2.0 y Secure Boot. Esta BIOS no incluye el desbloqueo de CU ni los parches SMU de MeiMeiDXE v3."
            if spanish else tr("Ciphay adds fTPM 2.0 and Secure Boot. This BIOS has no CU unlock or MeiMeiDXE v3 SMU patches.")
        )
        cores = "Núcleos extra de CPU · desactivados de fábrica" if spanish else tr("Extra CPU cores · off by default")
        if mastag_recovery:
            linux["photos"] = []
            linux["guide"] = linux["recovery"] = [{
                "title": linux["title"],
                "body": tr("Do not power off or restart. Restore the original backup first."),
            }]
        linux["security"] = [{**row, "value": tr(row["value"])} for row in linux["security"]]
        families = catalogo(store)
        families.sort(key=lambda family: family["key"] != "meimeidxe-v3")
        families.insert(1, {
            "key": "ciphay-linux", "title": linux.get("title", linux_session.bios.TITLE),
            "version": "P3.00", "origin": "modded",
            "summary": linux["guide"][0]["body"] if mastag_recovery else ciphay_summary,
            "highlights": [] if mastag_recovery else [
                cores, tr("Secure Boot key management"), tr("Keeps the VRAM split"), tr("Optional GPU fix for IOMMU"),
            ],
            "project": "MastaG" if mastag_recovery else "Ciphay", "project_url": linux["project"], "images": [],
            "download": "" if mastag_recovery else tr("Already downloaded") if linux["cached"] else "16.8 MB",
        })
        return {"linux": linux, "board": {**asdict(estado.board), "is_bc250": estado.board.is_bc250},
            "installed": asdict(estado.installed), "drives": unidades, "families": families,
            "default_family": DEFAULT_FAMILY.key, "steps": [{"key": clave, "title": tr(titulo)} for clave, titulo in PASOS.items()],
            "udisks": servicio(ctx, "udisks_firmware_web", usb_service_available), "cmos_warning": tr(AVISO_CMOS),
            "logo_codec": tr(AVISO_CODEC) if logo_codec_error() else ""}
    except Exception:
        return {"error": tr("Unavailable")}


def seleccion(p):
    clave = choice(p, "family", tuple(FAMILIES_BY_KEY))
    familia = FAMILIES_BY_KEY[clave]
    imagen = choice(p, "image", tuple(i.key for i in familia.images))
    return familia, familia.image(imagen)


def guardar_logo(ctx, p):
    """El logo que eligió la persona, ya convertido a JPEG por su navegador; vacío lo quita."""
    valor = p.get("logo")
    if set(p) != {"logo"} or not isinstance(valor, str) or len(valor) > MAX_LOGO_BYTES * 4 // 3 + 8:
        raise Invalid("logo")
    if not valor:
        temporales.borrar("logo")
        return
    try:
        datos = base64.b64decode(valor, validate=True)
        check_logo_jpeg(datos)
    except (ValueError, IndexError, struct.error) as error:
        raise Invalid(tr("The file is not a picture this system can read.")) from error
    temporales.guardar("logo", datos)


def logo(p, familia):
    if not flag(p, "logo"):
        return None
    if not familia.logo_replaceable:
        raise Invalid(tr("This firmware cannot take a custom logo. The USB gets it as published."))
    if logo_codec_error():
        raise Invalid(tr(AVISO_CODEC))
    try:
        datos = temporales.leer("logo")
        check_logo_jpeg(datos)
    except (OSError, ValueError, IndexError, struct.error) as error:
        raise Invalid("logo") from error
    return datos


def descargar(ctx, p, shell):
    if set(p) != {"family", "image"}:
        raise Invalid("params")
    familia, imagen = seleccion(p)
    def ejecutar():
        store = almacen(ctx)
        for fuente in sources_for(familia, imagen):
            store.ensure(fuente, progress=lambda recibido, total: print(f"{recibido}/{total}", flush=True))
        return tr("Already downloaded")
    return 1, ejecutar


def preparar(ctx, p, shell):
    if set(p) != {"family", "image", "drive", "logo"}:
        raise Invalid("params")
    familia, imagen = seleccion(p)
    dibujo = logo(p, familia)
    identificador = p.get("drive")
    if not isinstance(identificador, str) or len(identificador) != 64 or any(c not in "0123456789abcdef" for c in identificador):
        raise Invalid("drive")
    def ejecutar():
        estado = snapshot(ctx)
        unidad = next((u for u in estado.drives if identidad(u) == identificador), None)
        if unidad is None or not unidad.eligible:
            raise Invalid(tr(unidad.blocker() if unidad else "Choose a USB drive"))
        plan = plan_kit(familia, imagen, prepared=f"{datetime.now():%Y-%m-%d %H:%M}, BC250 Control Center", logo=dibujo)
        cancelado = threading.Event()
        paso_actual = [""]
        pasos = [p for p in PASOS if p != "logo" or dibujo is not None]
        total = sum(PESOS[p] for p in pasos)
        def interrumpir(signum, frame):
            if paso_actual[0] not in DESTRUCTIVOS:
                cancelado.set()
            else:
                print(tr("A USB drive is being written. Closing now would leave it unusable. "
                         "Wait until it is ready; it takes about a minute."), flush=True)
        def progreso(paso, fraccion, detalle):
            paso_actual[0] = paso
            anteriores = pasos[:pasos.index(paso)]
            porcentaje = (sum(PESOS[p] for p in anteriores) + PESOS[paso] * fraccion) / total * 100
            print(f"{porcentaje:.1f}% · {tr(PASOS[paso])} · {detalle}", flush=True)
        previo = signal.signal(signal.SIGINT, interrumpir)
        try:
            metodo = getattr(type(ctx.service), "preparar_firmware_web", None)
            if metodo:
                informe = metodo(ctx.service, plan, unidad, progreso, cancelado.is_set)
            else:
                informe = prepare_web_plan(plan, unidad, almacen(ctx), estado.board.version,
                                           progress=progreso, cancelled=cancelado.is_set)
        except PreparationCancelled as error:
            raise OperationCancelled() from error
        finally:
            signal.signal(signal.SIGINT, previo)
        return f"{tr('Done')}: {informe.files} · {format_size(informe.bytes_written)}\n{tr(AVISO_CMOS)}"
    return 2, ejecutar


def linux_action(ctx, p, shell):
    action = choice(p, "operation", ("tools", "check", "install", "restore", "iommu-install", "iommu-remove",
                                    "install-sbctl", "verify", "enroll-and-sign", "log"))
    if action in linux_session.WRITE_ACTIONS:
        if (set(p) != {"operation", "reference", "confirmation"}
                or p["confirmation"] != linux_session.WRITE_ACTIONS[action]
                or not isinstance(p["reference"], str) or len(p["reference"]) != 64):
            raise Invalid("confirmation")
        return 2, lambda: linux_session.write(action, p["reference"], p["confirmation"])
    if action == "check":
        if set(p) - {"operation", "destination"}:
            raise Invalid("params")
        destinations = backup_destinations()
        destination = choice({"id": p.get("destination", "private")}, "id", tuple(destinations))
        return 1, lambda: linux_session.check(almacen(ctx), destinations[destination])
    if set(p) != {"operation"}:
        raise Invalid("params")
    if action == "log":
        return 0, lambda: "\n".join(linux_session.bios.recovery_log())
    return 2, lambda: linux_session.configure(action, almacen(ctx))


LECTURAS = {"firmware": (3, leer)}
ACCIONES = {"firmware.prepare": preparar, "firmware.download": descargar, "firmware.linux": linux_action}
AJUSTES = {"firmware.logo": guardar_logo}
