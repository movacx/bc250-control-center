"""Every generated workflow must be syntactically valid shell.

A presentation edit once left Python source text ("+ script_presentation..."
) inside a generated script. It compiled fine as Python and only failed when
bash tried to run it, which is the worst place to find out.
"""

from __future__ import annotations

import subprocess

import pytest
from bc250cc.infrastructure.distros.bazzite.bazzite_async_compute import (
    build_bazzite_async_compute_command,
)
from bc250cc.infrastructure.distros.bazzite.bazzite_eac import (
    build_bazzite_eac_command,
)
from bc250cc.infrastructure.distros.cachyos.cachyos_bc250_kernel import (
    build_cachyos_bc250_kernel_command,
)
from bc250cc.infrastructure.gpu.stack.fedora_gfx1013 import build_fedora_gfx1013_command


def _assert_valid_shell(script: str, label: str) -> None:
    assert script.strip(), f"{label} produced an empty script"
    result = subprocess.run(
        ["bash", "-n", "-c", script], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, f"{label} is not valid shell: {result.stderr.strip()}"
    # Python source that leaked into the template would appear verbatim here.
    for leak in ("script_presentation.", "+ script_presentation", "f'BC-250"):
        assert leak not in script, f"{label} contains Python source: {leak!r}"


@pytest.mark.parametrize("action", ("kernel", "mesa", "full", "proton-native", "remove-proton-ge", "extra-fixes", "extra-paccache", "remove-extra-fixes", "remove-extra-paccache", "extra-ch7218", "remove-extra-ch7218"))
def test_cachyos_workflows_are_valid_shell(action: str) -> None:
    _assert_valid_shell(build_cachyos_bc250_kernel_command(action), f"cachyos/{action}")


@pytest.mark.parametrize("action", ("install", "uninstall"))
def test_bazzite_async_compute_workflow_is_valid_shell(action: str) -> None:
    _assert_valid_shell(
        build_bazzite_async_compute_command(action), f"bazzite-async/{action}"
    )


@pytest.mark.parametrize("action", ("install", "status", "uninstall"))
def test_fedora_gfx1013_workflows_are_valid_shell(action: str, tmp_path) -> None:
    _assert_valid_shell(
        build_fedora_gfx1013_command(action, tmp_path / "bc250-gfx1013-fix"),
        f"fedora-gfx1013/{action}",
    )


@pytest.mark.parametrize("action", ("enable", "revert", "status"))
def test_bazzite_eac_workflows_are_valid_shell(action: str) -> None:
    script = build_bazzite_eac_command(action)
    _assert_valid_shell(script, f"bazzite-eac/{action}")
    if action in ("enable", "revert"):
        assert "96-bazzite-anticheat.just" in script
        assert "rpm-ostree kargs" in script


@pytest.mark.parametrize(("action", "args", "expected"), [
    ("enable", "quiet", "--append-if-missing=intel_iommu=on"),
    ("revert", "quiet", "--delete-if-present=intel_iommu=on"),
    ("revert", "quiet vfio_pci.ids=1002:13fe", ""),
    ("revert", "rd.driver.pre=vfio-pci", ""),
])
def test_bazzite_legacy_eac_uses_staged_arguments_without_touching_vfio(action, args, expected, tmp_path):
    recipe = tmp_path / "legacy.just"
    recipe.write_text("check-anticheat:\n", encoding="utf-8")
    script = build_bazzite_eac_command(action).replace(
        "/usr/share/ublue-os/just/96-bazzite-anticheat.just", str(recipe)
    )
    mocks = """
ujust() { return 99; }
rpm-ostree() { printf '%s\n' "$bc250_test_args"; }
sudo() { printf 'STAGED %s\n' "$*"; }
"""
    result = subprocess.run(
        ["bash", "-c", "bc250_test_args=$1\n" + mocks + script, "test", args],
        capture_output=True, text=True, check=True,
    )
    staged = next(line for line in result.stdout.splitlines() if line.startswith("STAGED "))
    assert "lockdown=integrity" in staged
    assert ("intel_iommu=on" in staged) == bool(expected)
    assert expected in staged
