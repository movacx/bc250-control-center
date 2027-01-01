"""Pruebas sin red ni Qt; también las descubre pytest cuando esté disponible."""
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from apps.tui.runtime import Context
from apps.web.actions import Invalid, all_actions
from apps.web.data import Live
from apps.web.modules import dashboard as panel
from tools.qa.web.servicio_ejemplo import ConfiguracionEjemplo, ServicioEjemplo


class PruebasPanel(unittest.TestCase):
    def setUp(self):
        self.ctx = Context(service=ServicioEjemplo(), settings=ConfiguracionEjemplo())
        self.ctx.metrics = self.ctx.service.metricas_tiempo_real()

    def test_lecturas_completas_sin_qt(self):
        datos = Live(self.ctx).reading("dashboard")
        self.assertEqual([card["key"] for card in datos["cards"]], ["cpu", "gpu", "fans"])
        self.assertEqual(len(datos["cores"]), 8)
        self.assertEqual(len(datos["components"]), 8)
        self.assertIn("board_sensors", {item["key"] for item in datos["components"]})
        self.assertEqual(len(datos["rails"]), 8)
        self.assertTrue(datos["repositories"])
        self.assertEqual(len(datos["links"]), 4)
        self.assertEqual(datos["quick_access"]["label"], "Install / repair BC250 Quick Access")
        self.assertEqual(self.ctx.service.llamadas, [])

    def test_se_importa_sin_qt(self):
        codigo = "import sys, apps.web.modules; sys.exit(any(n.startswith('PyQt6') for n in sys.modules))"
        self.assertEqual(subprocess.run([sys.executable, "-c", codigo], timeout=60, env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[2] / "sdk")}).returncode, 0)

    def test_graphics_security_group_shows_the_current_boot(self):
        from bc250cc.application.firmware.secure_boot import BootStatus

        with patch("bc250cc.application.firmware.secure_boot.boot_status",
                   return_value=BootStatus("2", True, "identity", "amdgpu", True)):
            cards = Live(self.ctx).reading("dashboard")["cards"]
        groups = cards[1]["groups"]
        security = next(group for group in groups if group["title"] == "Security")
        self.assertEqual(security["column"], 0)
        self.assertEqual([row["value"] for row in security["rows"]], ["TPM 2.0", "Enabled", "Enabled"])
        self.assertEqual(security["rows"][-1]["detail"], "identity")

    def test_dashboard_reports_ciphay_variant_separately_from_version(self):
        with patch.object(self.ctx.service, "rendimiento", return_value={
            "bios_version": "P3.00", "bios_variant": "fTPM 2.0 & Secure Boot",
        }):
            cards = Live(self.ctx).reading("dashboard")["cards"]
        group = next(group for group in cards[2]["groups"] if group["title"] == "BIOS")
        self.assertEqual(group["rows"][0]["value"], "P3.00")
        self.assertEqual(group["rows"][0]["detail"], "Ciphay · fTPM 2.0")

    def test_firmware_keeps_linux_separate_from_usb_and_opens_pending_recovery(self):
        from apps.web.modules import configuracion, firmware

        with patch("bc250cc.application.firmware.secure_boot.recovery_path") as recovery:
            recovery.return_value.exists.return_value = True
            self.assertEqual(configuracion.lectura_preferencias(self.ctx, None)["valores"]["start_page"], "firmware")
        data = firmware.leer(self.ctx, None)
        self.assertEqual([item["key"] for item in data["families"][:3]],
                         ["meimeidxe-v3", "ciphay-linux", "p3-chipset-menu"])
        self.assertEqual(len(data["linux"]["photos"]), 4)
        self.assertEqual(len(data["linux"]["guide"]), 9)
        with self.assertRaises(Invalid):
            firmware.seleccion({"family": "ciphay-linux", "image": "test"})

    def test_firmware_backup_destination_is_selected_on_the_host(self):
        from apps.web.modules import firmware

        folder = Path("/tmp/mock-host")
        with patch.object(firmware, "backup_destinations", return_value={"home": folder}), \
                patch.object(firmware.linux_session, "check") as check:
            for destination in ("/tmp/other", "../", "private"):
                with self.assertRaises(Invalid):
                    firmware.linux_action(self.ctx, {"operation": "check", "destination": destination}, None)
            level, work = firmware.linux_action(self.ctx, {"operation": "check", "destination": "home"}, None)
            self.assertEqual(level, 1)
            check.assert_not_called()
            work()
            self.assertEqual(check.call_args.args[1], folder)

    def test_rechaza_componentes_sin_ejecutar(self):
        for seleccion in ([], ["runtime", "evil"], ["runtime", "runtime"], ["umr"],
                          ["runtime", "cu_manager"], "runtime", [True], ["runtime", {}]):
            with self.subTest(seleccion=seleccion), self.assertRaises(Invalid):
                panel.preparar(self.ctx, {"components": seleccion, "governor": "auto"}, None)
        self.assertFalse(self.ctx.service.llamadas)

    def test_preparar_componentes_exactos_y_confirmacion(self):
        for seleccion in (["runtime"], ["runtime", "fan_pwm", "board_sensors"],
                          ["runtime", "umr", "cu_manager"], list(panel.CLAVES)):
            with self.subTest(seleccion=seleccion):
                nivel, trabajo = panel.preparar(self.ctx, {"components": seleccion, "governor": "auto"}, None)
                self.assertEqual(nivel, 1)
                trabajo()
                self.assertEqual(self.ctx.service.llamadas[-1], ("instalar_dependencias_bc250", (), {
                    "components": seleccion, "governor_preference": "auto", "include_pwm": "fan_pwm" in seleccion}))

    def test_revalida_capacidad_antes_del_trabajo(self):
        _, trabajo = panel.preparar(self.ctx, {"components": ["runtime"], "governor": "auto"}, None)
        self.ctx.service.estado_herramientas_bc250 = lambda: {"prepare_components": {"runtime": {"available": False}}}
        with self.assertRaises(Invalid):
            trabajo()
        self.assertFalse(self.ctx.service.llamadas)

    def test_decky_reparacion_o_instalacion(self):
        for compatible, esperado in ((True, False), (False, True)):
            self.ctx.service.estado_herramientas_bc250 = lambda: {"quick_access": {"supported": True,
                "decky_detected": True, "decky_frontend_compatible": compatible, "decky_plugin_root_safe": True}}
            nivel, trabajo = panel.decky(self.ctx, {}, None)
            self.assertEqual(nivel, 2)
            trabajo()
            self.assertEqual(self.ctx.service.llamadas[-1], ("preparar_quick_access_steamos", (), {"install_decky": esperado}))

    def test_decky_bloquea_ruta_no_segura(self):
        self.ctx.service.estado_herramientas_bc250 = lambda: {"quick_access": {"supported": True, "decky_plugin_root_safe": False}}
        _, trabajo = panel.decky(self.ctx, {}, None)
        with self.assertRaises(Invalid):
            trabajo()
        self.assertFalse(self.ctx.service.llamadas)

    def test_preparar_memoria_pasa_por_consola(self):
        consola = []
        nivel, trabajo = all_actions()["gddr6.prepare"](self.ctx, {}, consola.append)
        self.assertEqual(nivel, 1)
        self.assertFalse(consola)
        trabajo()
        self.assertEqual(consola, ["comando_preparar_gddr6_memory_temp: ejemplo"])

    def test_acciones_sin_parametros_rechazan_texto(self):
        for accion in (panel.preparar_memoria, panel.reparar_vrm, panel.reparar_telemetria, panel.decky):
            with self.subTest(accion=accion.__name__), self.assertRaises(Invalid):
                accion(self.ctx, {"command": "untrusted"}, None)
        self.assertFalse(self.ctx.service.llamadas)

    def test_actualizacion_sin_red(self):
        from bc250cc.domain.updates import UpdateStatus
        with patch("bc250cc.application.system.updates.check_for_update", return_value=UpdateStatus("1.0", "2.0", reachable=True)):
            self.assertTrue(panel.actualizacion(None, {})["available"])

    def test_conflicto_requiere_consentimiento_explicito(self):
        self.ctx.service.estado_herramientas_bc250 = lambda: {"incompatible_gpu_governors": [{"identifier": "oberon-governor"}]}
        parametros = {"components": ["runtime", "governor"], "governor": "auto"}
        _, trabajo = panel.preparar(self.ctx, parametros, None)
        with self.assertRaises(Invalid):
            trabajo()
        self.assertFalse(self.ctx.service.llamadas)
        nivel, trabajo = panel.preparar(self.ctx, {**parametros, "disable_conflicts": True}, None)
        self.assertEqual(nivel, 2)
        trabajo()
        self.assertTrue(self.ctx.service.llamadas[-1][2]["desactivar_conflictos"])
        self.assertTrue(self.ctx.service.llamadas[-1][2]["confirmar_conflictos"])

    def test_reparaciones_despachan_servicios_sin_texto_libre(self):
        for construir, nombre in ((panel.reparar_vrm, "reiniciar_sensor_vrm"),
                                  (panel.reparar_telemetria, "reparar_telemetria_8core")):
            nivel, trabajo = construir(self.ctx, {}, None)
            self.assertEqual(nivel, 1)
            trabajo()
            self.assertEqual(self.ctx.service.llamadas[-1], (nombre, (), {}))

    def test_monitor_memoria_solo_con_guardas_y_sesion_acotada(self):
        self.ctx.service.estado_gddr6_memory_temp = lambda: {"hardware_detected": True, "repository_ready": True,
            "reader_ready": True, "helper_ready": True, "firmware_supported": True, "payload_present": True}
        consola = []
        nivel, trabajo = all_actions()["gddr6.monitor"](self.ctx, {}, consola.append)
        self.assertEqual(nivel, 2)
        trabajo()
        self.assertEqual(self.ctx.service.llamadas[-1], ("comando_monitorizar_vram", (600,), {}))
        self.assertEqual(len(consola), 1)
        self.ctx.service.estado_gddr6_memory_temp = lambda: {"external": {"state": "active"}}
        with self.assertRaises(Invalid):
            trabajo()
        self.assertEqual(len(consola), 1)

    def test_guardas_memoria_copiadas_sin_cambios_del_escritorio(self):
        import ast
        from pathlib import Path
        original = ast.parse(Path("apps/desktop/core/gddr6_monitor.py").read_text())
        modelo = ast.parse(Path("apps/web/modules/dashboard_memory_model.py").read_text())
        for nombre in ("Gddr6Reading", "Gddr6Chip", "firmware_blocker"):
            primero = next(item for item in original.body if getattr(item, "name", None) == nombre)
            segundo = next(item for item in modelo.body if getattr(item, "name", None) == nombre)
            self.assertEqual(ast.dump(primero), ast.dump(segundo))
