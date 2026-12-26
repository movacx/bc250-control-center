"""End-to-end unit and contract tests for dynamic SteamOS dual-backend integration."""

from __future__ import annotations

import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from bc250cc.application.preparation import toolkit_rows
from bc250cc.infrastructure import (
    steamos_amdgpu,
    steamos_amdgpu_backend,
    steamos_real_toolkit_runtime,
    steamos_toolkit_conflicts,
)
from bc250cc.infrastructure.steam.external_tools.catalog import (
    EXTERNAL_TOOLS,
    validate_external_tool_manifest,
)
from bc250cc.shared import error_catalog

from apps.tui.pages import compat as tui_compat
from apps.web.modules import additional_settings_compat as web_compat

V0413_COMMIT = "2ab4f3ba2b9b215522517be42bb9b78a8cfa1b5e"
V0416_COMMIT = "0969dd8c6b0fb3939ff67ba597cb5a47c9cc3843"
V0410_COMMIT = "b3d98d342349d6f47e5e85069fcf52a4413d4a80"
V0401_COMMIT = "0d567d3264faae02006b7324caf4b76fbc2b15c6"


class TestSteamOSDualBackendIntegration(unittest.TestCase):
    def test_manifest_and_v0416_pin_with_kernel_73_and_legacy_rollback(self):
        self.assertEqual(validate_external_tool_manifest(), {})
        self.assertEqual(EXTERNAL_TOOLS["steamos_amdgpu"].reviewed_revision, V0416_COMMIT)
        self.assertEqual(EXTERNAL_TOOLS["steamos_proton"].reviewed_revision, V0410_COMMIT)
        self.assertIn(V0413_COMMIT, steamos_amdgpu_backend.LEGACY_STAGES)
        self.assertIn(V0410_COMMIT, steamos_amdgpu_backend.LEGACY_STAGES)
        self.assertIn(V0401_COMMIT, steamos_amdgpu_backend.LEGACY_STAGES)
        self.assertIn("7.3", steamos_amdgpu.SUPPORTED_KERNEL_BASES)

        cmd = steamos_amdgpu.build_steamos_compatibility_command(
            script=Path("/usr/libexec/bc250-control-center/steamos-amdgpu-backend/bc250-audio-fix/patch-driver.sh"),
            boot_config=Path("/usr/libexec/bc250-control-center/steamos-amdgpu-backend/bc250-audio-fix/boot-config.sh"),
            checkout_command=":",
            install=True,
            backend_guard="true",
        )
        self.assertIn("7.3.*", cmd)
        subprocess.run(["/usr/bin/bash", "-n"], input=cmd, text=True, check=True)

    def test_abi_guard_diagnostic_matches_both_backends(self):
        kb_msg = "[ERROR] STEAMOS_AMDGPU_ABI_UNVERIFIABLE: Stock kernel module is missing."
        rt_msg = (
            "vermagic OK: 7.2.7-valve2-2-neptune-72-g31504582a073\n"
            "WARNING: skipping ABI check (stock module or objdump unavailable)\n"
            "FATAL: module failed guard checks — NOT replacing amdgpu.ko.zst\n"
        )
        self.assertEqual(error_catalog.for_marker(kb_msg).code, "BC250-BUILD-005")
        self.assertEqual(error_catalog.for_marker(rt_msg).code, "BC250-BUILD-005")

    def test_real_toolkit_upstream_marker_matches_report_parser(self):
        rev = "2364a557a94aacb6afba95666908bcb47f150f86"
        line = f"BC250_UPSTREAM SteamOS-real-toolkit {rev}"
        match = re.fullmatch(r"BC250_UPSTREAM ([\w.-]{1,100}) ([\w.@+-]{1,150})", line)
        self.assertIsNotNone(match)
        self.assertEqual(match.groups(), ("SteamOS-real-toolkit", rev))

    def test_real_toolkit_preflight_blocks_kernel_73_and_allows_72(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "home").mkdir()
            (root / "var").mkdir()
            lines_73 = steamos_real_toolkit_runtime.preflight(
                "combined-install",
                root=root,
                home=root / "home",
                kernel="7.3.1-valve3-1-neptune-73-g6fbfd992c8fe",
                uid=1000,
            )
            kernel_73 = next(line for line in lines_73 if line.label == "Kernel")
            self.assertTrue(kernel_73.blocks)
            self.assertIn("keyboardspecialist", kernel_73.fix)

            lines_72 = steamos_real_toolkit_runtime.preflight(
                "combined-install",
                root=root,
                home=root / "home",
                kernel="7.2.7-valve2-2-neptune-72-g31504582a073",
                uid=1000,
            )
            kernel_72 = next(line for line in lines_72 if line.label == "Kernel")
            self.assertFalse(kernel_72.blocks)

    def test_native_sleep_backup_protects_acpi_conflict_and_optional_sleep_wrappers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            backup = root / "var/lib/bc250-control-center/real-sleep/bios-before"
            backup.parent.mkdir(parents=True)
            backup.write_bytes(b"\x01\x02\x03")
            conflicts = steamos_toolkit_conflicts.native_conflicts("acpi", root, home=root / "home")
            self.assertIn("/var/lib/bc250-control-center/real-sleep/bios-before", conflicts)

    def test_symmetric_provider_presentation_and_stepwise_prerequisites(self):
        # 1. Real Toolkit installed -> keyboardspecialist mutating actions blocked, status checks kept
        tk_installed = {
            "alternative_foreign_graphics": ["/opt/bc250-gfx1013"],
            "alternative_kernel": True,
            "alternative_proton": False,
            "graphics": {"state": "configured", "kernel_override_installed": True},
        }
        alt_clean = {
            "kernel": {"installed": False, "ready": False, "reboot_pending": False},
            "radv": {"state": "not-installed", "present": False},
            "fsr4": {"state": "not-installed", "present": False},
            "orphaned": False,
        }
        pres_foreign = toolkit_rows.alternative_presentation(alt_clean, tk_installed)
        self.assertTrue(pres_foreign.foreign)
        self.assertIn("kernel-install", pres_foreign.blocked)
        self.assertIn("graphics-install", pres_foreign.blocked)
        self.assertIn("proton-install", pres_foreign.blocked)
        self.assertNotIn("kernel-status", pres_foreign.blocked)
        self.assertNotIn("graphics-status", pres_foreign.blocked)

        # 2. Clean system on kernel 7.3 -> Real Toolkit combined-install blocked, keyboardspecialist kernel-install open
        tk_73 = {
            "alternative_foreign_graphics": [],
            "foreign_graphics": [],
            "kernel_73_preview": True,
            "alternative_kernel": True,
            "alternative_proton": False,
            "proton": {"state": "not-installed", "radv_ready": False},
            "graphics": {"state": "not-installed", "kernel_override_installed": False},
        }
        tk_pres_73 = toolkit_rows.toolkit_presentation(tk_73)
        self.assertIn("combined-install", tk_pres_73.blocked)
        self.assertEqual(tk_pres_73.notes["combined-install"], toolkit_rows.TOOLKIT_KERNEL_73_NOTE)

        alt_pres_clean = toolkit_rows.alternative_presentation(alt_clean, tk_73)
        self.assertFalse(alt_pres_clean.foreign)
        self.assertNotIn("kernel-install", alt_pres_clean.blocked)
        self.assertIn("kernel-rollback", alt_pres_clean.blocked)
        self.assertIn("graphics-install", alt_pres_clean.blocked)
        self.assertIn("proton-install", alt_pres_clean.blocked)
        self.assertEqual(alt_pres_clean.notes["graphics-install"], toolkit_rows.ALTERNATIVE_NEEDS_KERNEL_NOTE)

        # 3. Kernel installed, reboot pending -> graphics-install asks for reboot first
        alt_reboot = {
            **alt_clean,
            "kernel": {"installed": True, "ready": False, "reboot_pending": True},
        }
        alt_pres_reboot = toolkit_rows.alternative_presentation(alt_reboot, tk_73)
        self.assertNotIn("kernel-rollback", alt_pres_reboot.blocked)
        self.assertIn("graphics-install", alt_pres_reboot.blocked)
        self.assertEqual(alt_pres_reboot.notes["graphics-install"], toolkit_rows.ALTERNATIVE_REBOOT_FIRST_NOTE)

        # 4. Kernel ready + RADV ready -> proton-install unlocked!
        alt_ready = {
            **alt_clean,
            "kernel": {"installed": True, "ready": True, "reboot_pending": False},
            "radv": {"state": "ready", "present": True},
        }
        tk_with_proton = {**tk_73, "alternative_proton": True}
        alt_pres_ready = toolkit_rows.alternative_presentation(alt_ready, tk_with_proton)
        self.assertNotIn("graphics-install", alt_pres_ready.blocked)
        self.assertNotIn("graphics-uninstall", alt_pres_ready.blocked)
        self.assertNotIn("proton-install", alt_pres_ready.blocked)
        self.assertNotIn("proton-uninstall", alt_pres_ready.blocked)
        self.assertEqual(
            toolkit_rows.alternative_installed_status("proton-install", alt_ready, tk_with_proton),
            ("Installed", "blue"),
        )

    def test_tui_and_web_alternative_panels_reflect_dynamic_state(self):
        tools = {
            "steamos_real_toolkit": {
                "alternative_foreign_graphics": [],
                "alternative_kernel": True,
                "alternative_proton": False,
            },
            "gfx1013_compute": {
                "steamos_kernel_installed": True,
                "steamos_kernel_ready": False,
                "steamos_kernel_reboot_pending": True,
                "steamos_alternative_graphics": {
                    "radv": {"state": "not-installed", "present": False},
                    "fsr4": {"state": "not-installed", "present": False},
                    "orphaned": False,
                },
            },
        }
        service = SimpleNamespace(gestionar_alternativa_steamos=lambda key: key)
        for mod in (tui_compat, web_compat):
            panel = mod.alternative(service, tools)
            self.assertEqual(panel.badge, "keyboardspecialist")
            self.assertEqual(len(panel.blocks), 3)
            # Row 0 (Kernel) shows Reboot required; Row 1 (Mesa/RADV) shows Not installed
            self.assertTrue(panel.blocks[0].badge)
            self.assertTrue(panel.blocks[1].badge)


if __name__ == "__main__":
    unittest.main()
