"""Regression tests for bugs reported in 1.23.1 telemetry."""

from __future__ import annotations

import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from bc250cc.infrastructure.distros.steamos.steamos_graphics_runtime import (
    build_steamos_graphics_command,
)
from bc250cc.infrastructure.gpu.gpu_repository import GPURepository
from bc250cc.shared.errors import ActionNeeded

from apps.desktop.pages.gpu_governor_view import GpuViewState
from apps.tui.screen import Screen


def _load_repair_module():
    spec = importlib.util.spec_from_file_location(
        "repair_steamos_kernel_index",
        Path(__file__).resolve().parents[2] / "tools" / "system" / "repair-steamos-kernel-index.py",
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Test1231ReportFixes(unittest.TestCase):
    def test_tui_shell_accepts_list_and_str(self):
        calls = []
        fake_console = SimpleNamespace(run=lambda argv: calls.append(argv) or 0)
        screen = Screen.__new__(Screen)
        screen.active_console = fake_console

        screen.shell(["pkexec", "/usr/libexec/bc250-core-unlock-helper", "--reboot"])
        screen.shell("echo ok")
        self.assertEqual(
            calls,
            [
                ["pkexec", "/usr/libexec/bc250-core-unlock-helper", "--reboot"],
                ["bash", "-c", "echo ok"],
            ],
        )
        with self.assertRaises(RuntimeError):
            screen.shell([])

    def test_steamos_graphics_install_checks_amdgpu_before_setup(self):
        cmd = build_steamos_graphics_command(
            "install",
            backend_guard="true",
            script=Path("/usr/libexec/bc250-control-center/steamos-amdgpu-backend/bc250-mesh-shader.sh"),
        )
        self.assertLess(cmd.index("patch-driver.sh status-json"), cmd.index("bc250-mesh-shader.sh setup"))

    def test_preflight_discards_corrupt_valve_kernel_checkout(self):
        mod = _load_repair_module()
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "valve-kernel"
            parked = Path(tmp) / "valve-kernel-dot-git"
            tree.mkdir()
            (tree / "Makefile").write_text("dummy", encoding="utf-8")
            parked.mkdir()
            mod.repair(tree, preflight=True)
            self.assertFalse(tree.exists())
            self.assertFalse(parked.exists())

    def test_preflight_preserves_valid_valve_kernel_checkout(self):
        mod = _load_repair_module()
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "valve-kernel"
            tree.mkdir()
            subprocess.run(["git", "-C", str(tree), "init", "-q"], check=True)
            subprocess.run(["git", "-C", str(tree), "config", "user.email", "a@b.c"], check=True)
            subprocess.run(["git", "-C", str(tree), "config", "user.name", "Test"], check=True)
            (tree / "README").write_text("ok", encoding="utf-8")
            subprocess.run(["git", "-C", str(tree), "add", "README"], check=True)
            subprocess.run(["git", "-C", str(tree), "commit", "-q", "-m", "init"], check=True)
            mod.repair(tree, preflight=True)
            self.assertTrue((tree / ".git" / "HEAD").is_file())

    def test_missing_cyan_config_raises_action_needed(self):
        repo = GPURepository.__new__(GPURepository)
        repo._cyan_runtime_config_path = lambda require_managed=False: "/tmp/nonexistent-bc250-cyan-config-1231.toml"
        repo._selected_gpu_governor = lambda: "cyan-skillfish-governor-smu"
        with self.assertRaises(ActionNeeded):
            repo.configurar_compatibilidad_gpu_cyan("smu", "busy-flag", True, False)
        with self.assertRaises(ActionNeeded):
            repo.alternar_puntos_gpu_altos(True)

    def test_toml_without_high_points_raises_action_needed(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "config.toml"
            cfg.write_text(
                '[gpu]\nset-method = "smu"\n'
                '[gpu-usage]\nmethod = "busy-flag"\n'
                '[[gpu.safe-points]]\nfrequency = 1000\nvoltage = 700\n',
                encoding="utf-8",
            )
            repo = GPURepository.__new__(GPURepository)
            repo._cyan_runtime_config_path = lambda require_managed=False: str(cfg)
            repo._selected_gpu_governor = lambda: "cyan-skillfish-governor-smu"
            with self.assertRaises(ActionNeeded):
                repo.alternar_puntos_gpu_altos(True)

    def test_gpu_view_state_tracks_availability(self):
        unavailable = GpuViewState.from_backend({
            "high_frequency_points": {"available": False, "enabled": False},
            "cyan_telemetry": {"method": "", "valid": False},
        })
        self.assertFalse(unavailable.high_points_available)
        self.assertFalse(unavailable.config_available)

        available = GpuViewState.from_backend({
            "high_frequency_points": {"available": True, "enabled": False},
            "cyan_telemetry": {"method": "busy-flag", "set_method": "smu", "valid": True},
        })
        self.assertTrue(available.high_points_available)
        self.assertTrue(available.config_available)
