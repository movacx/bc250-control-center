"""Configuración, soporte, archivos temporales, acceso remoto, firmware y ajustes adicionales."""

import base64
import os
import stat
from types import SimpleNamespace

import pytest
from bc250cc.domain.firmware.catalog import FAMILIES_BY_KEY

from apps.tui.runtime import Context
from apps.web.actions import Invalid
from apps.web.modules import (
    acceso_remoto,
    configuracion,
    firmware,
    soporte,
    temporales,
    tv,
)
from apps.web.modules import additional_settings as ajustes_adicionales
from tests.web.test_web_server import Client, web  # noqa: F401 - el servidor de las demás pruebas
from tools.qa.web.servicio_ejemplo import ConfiguracionEjemplo, ServicioEjemplo


def test_module_registry_fails_when_a_page_is_missing_or_a_key_is_duplicated(monkeypatch):
    from apps.web import modules

    monkeypatch.setattr(modules, "MODULOS", ("missing_page",))
    with pytest.raises(ModuleNotFoundError):
        modules._juntar("LECTURAS")
    monkeypatch.setattr(modules, "MODULOS", ("first", "second"))
    monkeypatch.setattr(modules, "import_module", lambda _name: SimpleNamespace(LECTURAS={"same": object()}))
    with pytest.raises(ValueError, match="Duplicate web LECTURAS"):
        modules._juntar("LECTURAS")


@pytest.fixture
def ctx():
    return Context(service=ServicioEjemplo(), settings=ConfiguracionEjemplo())


@pytest.fixture(autouse=True)
def carpeta_de_estado(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    return tmp_path


# -- configuración ------------------------------------------------------------------------------------

@pytest.mark.parametrize("p", [
    {"key": "no_existe", "value": True},
    {"key": "scale", "value": 1000},
    {"key": "scale", "value": True},
    {"key": "theme", "value": "../../etc/passwd"},
    {"key": "embedded_terminal", "value": 1},
    {"key": "density", "value": {"a": 1}},
    {"key": "density"},
])
def test_preferencia_fuera_de_lista(ctx, p):
    antes = configuracion.preferencias(ctx.settings.read_local_config())
    with pytest.raises(Invalid):
        configuracion.guardar_preferencia(ctx, p)
    assert configuracion.preferencias(ctx.settings.read_local_config()) == antes


def test_preferencia_se_guarda_y_se_reinicia(ctx):
    configuracion.guardar_preferencia(ctx, {"key": "density", "value": "compact"})
    assert configuracion.preferencias(ctx.settings.read_local_config())["density"] == "compact"
    configuracion.reiniciar_preferencias(ctx, {})
    assert configuracion.preferencias(ctx.settings.read_local_config())["density"] == "comfortable"


def test_configuracion_dañada_vuelve_al_valor_inicial():
    valores = configuracion.preferencias({"web_prefs": {"scale": "grande", "theme": 7, "style": None}})
    assert valores["scale"] == 100 and valores["theme"] == "dark" and valores["style"] == "formal"


@pytest.mark.parametrize("valor", [1, "3", "", None, "10; reboot"])
def test_intervalo_del_daemon(ctx, valor):
    with pytest.raises(Invalid):
        configuracion.intervalo_daemon(ctx, {"value": valor})


# -- temporales ---------------------------------------------------------------------------------------

def test_lo_temporal_solo_lo_lee_su_dueño(carpeta_de_estado):
    temporales.guardar("logo", b"uno")
    temporales.guardar("logo", b"dos")
    assert temporales.leer("logo") == b"dos"
    ruta = carpeta_de_estado / "bc250-control-center" / "web" / "logo.jpg"
    assert stat.S_IMODE(ruta.stat().st_mode) == 0o600


def test_lo_temporal_no_sigue_enlaces(carpeta_de_estado):
    ajeno = carpeta_de_estado / "ajeno"
    ajeno.write_text("secreto")
    temporales.guardar("logo", b"uno")
    ruta = carpeta_de_estado / "bc250-control-center" / "web" / "logo.jpg"
    ruta.unlink()
    os.symlink(ajeno, ruta)
    with pytest.raises(OSError):
        temporales.leer("logo")
    temporales.guardar("logo", b"dos")
    assert ajeno.read_text() == "secreto"


# -- soporte ------------------------------------------------------------------------------------------

@pytest.mark.parametrize("cambio", [
    {"path": "/etc/shadow"},
    {"kind": "otro"},
    {"values": "texto"},
    {"values": {"desconocido": "x"}},
    {"values": {"summary": 1}},
    {"seen": ["inventado"]},
    {"attach": "sí"},
])
def test_reporte_mal_formado_no_se_guarda(ctx, cambio):
    p = {"kind": "problem", "values": {}, "seen": [], "other_tools": [], "attach": False, **cambio}
    with pytest.raises(Invalid):
        soporte.guardar_borrador(ctx, p)
    with pytest.raises(OSError):
        temporales.leer("report")


def test_reporte_enorme_se_rechaza(ctx):
    for clave, largo in soporte.LARGOS.items():
        with pytest.raises(Invalid):
            soporte._borrador({"kind": "problem", "values": {clave: "x" * (largo + 1)}, "attach": False})


def test_enviar_sin_borrador_no_envia(ctx, monkeypatch):
    def prohibido(*_args):
        raise AssertionError("no se envía")
    monkeypatch.setattr(soporte.formulario, "submit", prohibido)
    with pytest.raises(Invalid):
        soporte.enviar_reporte(ctx, {}, None)


# -- firmware -----------------------------------------------------------------------------------------

def test_catalogo_y_familia_por_defecto(ctx):
    datos = firmware.leer(ctx, None)
    assert datos.get("error") is None
    claves = [familia["key"] for familia in datos["families"]]
    assert datos["default_family"] in claves
    assert {familia["origin"] for familia in datos["families"]} == {"modded", "stock"}


@pytest.mark.parametrize("p", [
    {"logo": "no es base64"}, {"logo": 5}, {"logo": "A" * 10_000_000},
    {"logo": base64.b64encode(b"\x89PNG....").decode()}, {"logo": "", "name": "x"},
])
def test_logo_invalido(ctx, p):
    with pytest.raises(Invalid):
        firmware.guardar_logo(ctx, p)


@pytest.mark.parametrize("unidad", ["/dev/sda", "", "a" * 63, "Z" * 64, None])
def test_solo_se_prepara_una_unidad_identificada(ctx, unidad):
    clave, familia = next(iter(FAMILIES_BY_KEY.items()))
    with pytest.raises(Invalid):
        firmware.preparar(ctx, {"family": clave, "image": familia.image().key, "drive": unidad, "logo": False}, None)


# -- ajustes adicionales --------------------------------------------------------------------------------

def test_boot_tab_groups_boot_and_live_smt(ctx, monkeypatch):
    monkeypatch.setattr(ctx.service, "estado_herramientas_bc250", lambda: {
        "os_family": "fedora",
        "system_setup": {"helper_available": True, "kernel_options": {
            "available": True, "allowed": ["nosmt"], "smt": {"supported": True, "control": "on"},
        }},
    })
    tabs = ajustes_adicionales.leer(ctx, None)["tabs"]
    assert list(tabs)[:3] == ["compatibility", "boot", "upscaling"]
    boot_rows = [row for panel in tabs["boot"]["panels"] for row in panel["rows"]]
    compatibility_rows = [row for panel in tabs["compatibility"]["panels"] for row in panel["rows"]]
    assert any(row["title"] == "SMT right now" for row in boot_rows)
    assert not any(row["title"] == "SMT right now" for row in compatibility_rows)
    boot_row = next(row for row in boot_rows if "nosmt" in row["detail"])
    parameters = {"row": boot_row["id"], "operation": boot_row["actions"][0]["id"]}
    assert ajustes_adicionales.resolver(ctx, {"tab": "boot", **parameters})["kind"] == "confirm"
    with pytest.raises(Invalid):
        ajustes_adicionales.resolver(ctx, {"tab": "compatibility", **parameters})


def test_ai_guides_and_upstream_link_are_visible_before_install(ctx, monkeypatch):
    monkeypatch.setattr(ctx.service, "estado_herramientas_bc250", lambda: {
        "os_family": "fedora", "ai_runtimes": {"llama": {"supported": True}},
    })
    panels = ajustes_adicionales.leer(ctx, None)["tabs"]["compatibility"]["panels"]
    panel = panels[-1]
    row = next(row for row in panel["rows"] if row["title"] == "llama.cpp · Vulkan")
    install, guide = row["actions"]
    assert install["label"] == "Install"
    assert guide["label"] == "How to use"
    assert row["links"][0]["url"] == "https://github.com/ggml-org/llama.cpp"
    result = ajustes_adicionales.resolver(ctx, {
        "tab": "compatibility", "row": row["id"], "operation": guide["id"],
    })
    assert result["kind"] == "text"
    assert "Download starter model (491 MB)" in result["detail"]


def test_uma_and_directmesh_follow_the_same_capabilities_in_web(ctx, monkeypatch):
    option = "amdgpu.bc250_dynamic_uma=1"
    tools = {
        "os_family": "fedora",
        "directmesh": {"supported": True, "installed": True, "host_scope": "Fedora / Nobara",
                       "launch_option": "directmesh-run %command%"},
    }
    monkeypatch.setattr(ctx.service, "estado_herramientas_bc250", lambda: tools)

    def graphics(tabs):
        return next(panel["rows"] for panel in tabs["compatibility"]["panels"] if panel["title"] == "Kernel and graphics")

    rows = graphics(ajustes_adicionales.leer(ctx, None)["tabs"])
    uma = next(row for row in rows if row["title"] == "Dynamic UMA (512 MiB)")
    mesh = next(row for row in rows if row["title"].startswith("DirectMesh"))
    assert uma["scope"] == "DKMS"
    assert "Install UMA module" in [action["label"] for action in uma["actions"]]
    assert mesh["scope"] == "Fedora / Nobara"
    assert mesh["launch_option"] == "directmesh-run %command%"
    tools["system_setup"] = {"helper_available": True, "kernel_options": {
        "available": True, "allowed": [option], "parameters": {option: {"supported": True}},
        "arguments": {option: {"managed": False, "active": False, "configured": False}},
    }}
    tabs = ajustes_adicionales.leer(ctx, None)["tabs"]
    assert not any(row["title"] == "Dynamic UMA (512 MiB)" for row in graphics(tabs))
    assert any("Dynamic UMA" in row["title"] for panel in tabs["boot"]["panels"] for row in panel["rows"])


def test_bazzite_memory_web_restores_the_default_and_rejects_invalid_policies(ctx, monkeypatch):
    from apps.web.modules import additional_settings_presentation

    monkeypatch.setattr(ajustes_adicionales, "os_family", lambda _ctx: ("bazzite", "Bazzite"))
    monkeypatch.setattr(additional_settings_presentation, "os_family", lambda _ctx: ("bazzite", "Bazzite"))
    monkeypatch.setattr(ctx.service, "estado_herramientas_bc250", lambda: {"os_family": "bazzite"})
    data = ajustes_adicionales.leer(ctx, None)
    assert data["keep_policy"] == "preserve"
    assert [option["value"] for option in data["swap_policies"]] == [
        "current", "zram-swap-16", "zswap-16", "zswap-32",
    ]
    rows = data["tabs"]["memory"]["panels"][1]["rows"]
    row = rows[0]
    request = {"tab": "memory", "row": row["id"], "operation": row["actions"][0]["id"]}
    restore = ajustes_adicionales.resolver(ctx, {**request, "answers": ["current"]})
    assert restore["kind"] == "confirm"
    with pytest.raises(Invalid):
        ajustes_adicionales.resolver(ctx, {**request, "answers": ["swap-16"]})


def test_preguntar_nunca_ejecuta():
    ejecutadas = []

    class Servicio:
        def manage_accessory(self, *_args):
            ejecutadas.append("manage")

        def estado_algo(self):
            return "leído"

    seguro = ajustes_adicionales.SoloLectura(Servicio())
    assert seguro.estado_algo() == "leído"
    with pytest.raises(ajustes_adicionales.Pendiente):
        seguro.manage_accessory("vrm_sensor", "install")
    assert ejecutadas == []


@pytest.mark.parametrize("p", [
    {"tab": "otra", "row": "a" * 24, "operation": "a" * 24},
    {"tab": "memory", "row": "corta", "operation": "a" * 24},
    {"tab": "memory", "row": "a" * 24, "operation": "a" * 24, "command": "reboot"},
    {"tab": "memory", "row": "a" * 24, "operation": "a" * 24, "answers": ["x"] * 9},
    {"tab": "memory", "row": "a" * 24, "operation": "a" * 24, "answers": "x"},
])
def test_operacion_mal_formada(ctx, p):
    with pytest.raises(Invalid):
        ajustes_adicionales.actuar(ctx, p, None)


# -- acceso remoto --------------------------------------------------------------------------------------

@pytest.mark.parametrize("p", [
    {"field": "port", "value": 80}, {"field": "port", "value": True}, {"field": "port", "value": "8399"},
    {"field": "lan", "value": "si"}, {"field": "pin", "value": "1234"}, {"field": "lan", "value": True, "tls": False},
])
def test_acceso_remoto_mal_formado(ctx, p):
    with pytest.raises(Invalid):
        acceso_remoto.configurar(ctx, p, None)


def test_el_certificado_es_el_publico(monkeypatch, tmp_path):
    ruta = tmp_path / "authority.crt"
    ruta.write_text("-----BEGIN CERTIFICATE-----\n")
    monkeypatch.setattr(acceso_remoto, "servicio", lambda _ctx: SimpleNamespace(trust_certificate=lambda: ruta))
    datos = acceso_remoto.certificado(SimpleNamespace(ctx=None), {})
    assert datos == {"text": ruta.read_text(), "filename": "BC250-local-authority.crt"}


def test_quien_solo_mira_no_lee_la_clave(web):  # noqa: F811
    from bc250cc.infrastructure import web_devices

    cliente = Client(web)
    assert cliente.login()[0].status == 200
    ficha = cliente.cookie.split("=", 1)[1].split(";")[0]
    web_devices.set_control(web_devices.identity(ficha), False)
    for ruta in ("/api/page?name=remote", "/api/query?name=remote.qr&address=x"):
        respuesta, datos = cliente.call("GET", ruta)
        assert respuesta.status == 403
        assert "pin" not in datos


# -- mando de la TV ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("p", [{"button": "reboot"}, {}, {"button": "mute", "extra": 1}, {"button": ["mute"]}])
def test_el_mando_solo_tiene_sus_botones(ctx, p):
    with pytest.raises(Invalid):
        tv.pulsar(ctx, p)


def test_el_mando_cuenta_lo_que_paso():
    servicio = SimpleNamespace(tv_control_action=lambda _boton: {"ok": True, "code": "sent"})
    assert tv.pulsar(SimpleNamespace(service=servicio), {"button": "mute"})["sent"] is True


def test_las_automatizaciones_son_dos(ctx):
    with pytest.raises(Invalid):
        tv.automatizar(ctx, {"key": "otra", "enable": True}, None)
    nivel, _trabajo = tv.automatizar(ctx, {"key": "wake", "enable": True}, None)
    assert nivel == 1


# -- bienvenida -------------------------------------------------------------------------------------------

def test_la_bienvenida_trae_todo_lo_que_enseña(ctx):
    datos = configuracion.bienvenida(SimpleNamespace(ctx=ctx), {})
    assert datos["temas"]["tipo"] == "temas" and datos["terminal"]["tipo"] == "terminales"
    assert [datos[clave]["control"]["clave"] for clave in ("estilo", "acento", "densidad", "escala")] == [
        "style", "accent", "density", "scale",
    ]
    assert datos["idiomas"][0]["valor"] == "auto"
    assert len(datos["idiomas"]) == 31
    assert len(datos["paradas"]) >= 8


def test_sleep_web_rechecks_provider_and_keeps_status_read_only(ctx, monkeypatch):
    info = {"state": "not-installed", "superkeka_available": True}
    monkeypatch.setattr(ctx.service, "estado_herramientas_bc250", lambda: {
        "os_family": "bazzite", "accessories": {"real_sleep": info},
    })
    ctx.state("system")["os"] = ("bazzite", "Bazzite")
    calls = []
    monkeypatch.setattr(ctx.service, "manage_accessory", lambda *args: calls.append(args))

    def sleep_row():
        panels = ajustes_adicionales.leer(ctx, None)["tabs"]["compatibility"]["panels"]
        system = next(panel for panel in panels if panel["title"] == "System")
        return next(row for row in system["rows"] if row["title"].startswith("Sleep ·"))

    def request(row, label):
        action = next(a for a in row["actions"] if a["label"] == label)
        return {"tab": "compatibility", "row": row["id"], "operation": action["id"]}

    row = sleep_row()
    install = request(row, "Install superkeka/bc250-sleep")
    dialog = ajustes_adicionales.resolver(ctx, install)
    assert dialog["danger"] and "CPU DC BTC" in dialog["detail"]
    assert not calls
    ajustes_adicionales.resolver(ctx, install, ejecutar=True)
    assert calls == [("real_sleep", "superkeka-install")]
    info.clear()
    info.update(state="installed", provider="superkeka", mode="s3", s3_ready=True, hibernate_ready=False)
    row = sleep_row()
    assert row["links"][0]["url"] == "https://github.com/superkeka/bc250-sleep"
    assert "Use hibernation" not in [a["label"] for a in row["actions"]]
    status = ajustes_adicionales.resolver(ctx, request(row, "Check sleep status"))
    assert status["kind"] == "text" and "S3: Ready" in status["detail"] and "S4: Unavailable" in status["detail"]
    assert len(calls) == 1
    remove = request(row, "Remove")
    assert "CPU DC BTC" in ajustes_adicionales.resolver(ctx, remove)["detail"]
    info.clear()
    info.update(state="installed", mode="s3", superkeka_switch=True)
    with pytest.raises(Invalid):
        ajustes_adicionales.resolver(ctx, remove, ejecutar=True)
    assert len(calls) == 1
    row = sleep_row()
    assert row["links"][0]["url"] == "https://github.com/movacx/bc250-native-sleep"
    assert "Install superkeka/bc250-sleep" not in [a["label"] for a in row["actions"]]
    info.clear()
    info.update(state="not-installed", installable=False, reason="Lethe conflict")
    row = sleep_row()
    assert row["blocked"] == "Lethe conflict" and not row["actions"]
