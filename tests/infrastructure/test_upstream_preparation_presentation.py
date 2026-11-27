from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import pytest
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication, QSizePolicy

from frontends.desktop.components import (
    dashboard_widgets,
    preparation_pages,
    preparation_render,
)
from frontends.desktop.components.dashboard_widgets import PreparationSidebar

_APP: QApplication | None = None


def _sidebar() -> PreparationSidebar:
    global _APP
    _APP = QApplication.instance() or QApplication([])
    temporary = TemporaryDirectory()
    settings = QSettings(
        str(Path(temporary.name) / "compatibility.ini"),
        QSettings.Format.IniFormat,
    )
    sidebar = PreparationSidebar(settings=settings)
    sidebar._test_settings_directory = temporary
    return sidebar


def _state(family: str, fsr4: dict) -> SimpleNamespace:
    return SimpleNamespace(
        preparation_tools={
            "os_id": family,
            "os_label": family,
            "os_family": family,
            "masta_bc250_stack_supported": family in {"arch", "cachyos"},
            "prepare_components": {},
            "fsr4": fsr4,
        },
        dependencies_ready=False,
        governor_tool_ready=False,
        cpu_tools_ready=False,
        core_unlock_ready=False,
        umr_ready=False,
        cu_manager_ready=False,
        nct_ready=False,
    )


def test_cachyos_exposes_kernel_mesa_full_routes_and_fsr4():
    sidebar = _sidebar()
    sidebar.set_state(
        _state(
            "cachyos",
            {"installer_available": True, "installed": False, "state": "not-installed"},
        )
    )

    assert all(not card.isHidden() for card in sidebar.cachyos_cards)
    assert len(sidebar.cachyos_cards) == 1
    assert all(button.isEnabled() for button in (
        sidebar.cachyos_kernel_button,
        sidebar.cachyos_mesa_button,
        sidebar.cachyos_full_button,
    ))
    assert sidebar.gfx_card.isHidden()
    assert not sidebar.fsr4_card.isHidden()
    assert not sidebar.fsr4_install_button.isHidden()
    assert sidebar.fsr4_remove_button.isHidden()
    assert not sidebar.fsr4_upstream_button.isHidden()


@pytest.mark.parametrize("target", ("steamos", "bazzite", "fedora"))
def test_cachyos_compatibility_filter_shows_gfx1013_for_other_supported_hosts(
    target,
):
    sidebar = _sidebar()
    sidebar.set_state(_state("cachyos", {}))

    sidebar.compatibility_filter.setCurrentIndex(
        sidebar.compatibility_filter.findData(target)
    )

    assert not sidebar.gfx_card.isHidden()
    assert not sidebar.fsr4_card.isHidden()


def test_compatibility_filter_hides_duplicate_gfx1013_for_arch_family():
    sidebar = _sidebar()
    sidebar.set_state(_state("bazzite", {}))

    sidebar.compatibility_filter.setCurrentIndex(
        sidebar.compatibility_filter.findData("arch")
    )

    assert sidebar.gfx_card.isHidden()


def test_bazzite_offers_the_fsr4_client_and_blocks_arch_stack():
    sidebar = _sidebar()
    sidebar.set_state(_state("bazzite", {
                "provider": "opticlient",
                "installer_available": True,
                "installed": False,
                "current": False,
                "state": "not-installed",
                "steam_launch_option": 'WINEDLLOVERRIDES="dxgi=n,b" %command%',
            }))
    sidebar.compatibility_filter.setCurrentIndex(
        sidebar.compatibility_filter.findData("all")
    )

    assert all(not card.isHidden() for card in sidebar.cachyos_cards)
    assert all(not button.isEnabled() for button in (
        sidebar.cachyos_kernel_button,
        sidebar.cachyos_mesa_button,
        sidebar.cachyos_full_button,
    ))
    assert not sidebar.fsr4_card.isHidden()
    assert sidebar.fsr4_install_button.isEnabled()
    assert sidebar.fsr4_install_button.text() == "Install FSR4"
    assert sidebar.fsr4_card.status.text() == "Not installed"
    assert "pinned BC250 release" in sidebar.fsr4_card.detail.text()
    assert sidebar.fsr4_remove_button.isHidden()
    assert sidebar.fsr4_launch_button.isHidden()
    assert not sidebar.fsr4_upstream_button.isHidden()


@pytest.mark.parametrize("family", ("ubuntu", "fedora", "cachyos", "opensuse", "steamos"))
def test_every_distribution_gets_the_same_fsr4_client_without_a_kernel_gate(family):
    """OptiScaler Client patches games with a DLL: no kernel, Mesa or root."""
    sidebar = _sidebar()
    sidebar.set_state(_state(family, {
                "provider": "opticlient",
                "installer_available": True,
                "installed": False,
                "current": False,
                "state": "not-installed",
                "steam_launch_option": 'WINEDLLOVERRIDES="dxgi=n,b" %command%',
            }))

    assert sidebar.fsr4_card.scope.text() == "All distributions · per game · no root"
    assert sidebar.fsr4_install_button.isEnabled()
    assert not sidebar.fsr4_install_button.isHidden()
    assert sidebar.fsr4_launch_panel.isHidden()


def test_a_ready_client_is_opened_from_the_card_with_its_launch_option():
    sidebar = _sidebar()
    sidebar.set_state(_state("cachyos", {
        "installer_available": True, "installed": True, "current": True,
        "state": "ready", "steam_launch_option": 'WINEDLLOVERRIDES="dxgi=n,b" %command%',
    }))

    assert sidebar.fsr4_card.status.text() == "Ready"
    assert not sidebar.fsr4_launch_button.isHidden()
    assert sidebar.fsr4_launch_button.isEnabled()
    assert not sidebar.fsr4_remove_button.isHidden()
    assert sidebar.fsr4_install_button.text() == "Reinstall"
    assert not sidebar.fsr4_launch_panel.isHidden()
    assert sidebar._fsr4_launch_option == 'WINEDLLOVERRIDES="dxgi=n,b" %command%'


def test_the_old_v3_runtime_gets_its_own_removal():
    sidebar = _sidebar()
    sidebar.set_state(_state("cachyos", {**{
                "provider": "opticlient",
                "installer_available": True,
                "installed": False,
                "current": False,
                "state": "not-installed",
                "steam_launch_option": 'WINEDLLOVERRIDES="dxgi=n,b" %command%',
            }, "legacy_v3_installed": True}))

    assert not sidebar.fsr4_legacy_button.isHidden()


def test_ready_fsr4_runtime_is_offered_while_the_backend_remains_available():
    sidebar = _sidebar()
    option = 'WINEDLLOVERRIDES="dxgi=n,b" %command%'
    sidebar.set_state(
        _state(
            "ubuntu",
            {
                "installer_available": True,
                "installed": True,
                "current": True,
                "state": "ready",
                "steam_launch_option": option,
                "games": [{"appid": "10", "name": "Puzzle", "state": "needs-launch-option",
                           "steam": True, "adapter": "dxgi.dll"}],
            },
        )
    )

    assert not sidebar.fsr4_card.isHidden()
    assert not sidebar.fsr4_launch_panel.isHidden()
    # On the Upscaling tab the copy control is an icon button, named for screen readers.
    assert sidebar.fsr4_copy_button.accessibleName() == "Copy Steam launch option"
    assert sidebar._fsr4_launch_option == option


def _steamos_fsr4_ready_state(option: str):
    state = _state("steamos", {})
    state.preparation_tools["gfx1013_compute"] = {
        "reason_key": "steamos-dedicated-backend",
        "steamos_kernel_ready": True,
        "steamos_external_radv_state": "ready",
        "steamos_external_radv_current": True,
        "steamos_external_fsr4_state": "ready",
        "steamos_external_fsr4_current": True,
        "steamos_external_fsr4_launch_option": option,
    }
    return state


def test_the_superseded_steamos_fsr4_step_stays_off_the_graphics_card():
    """1.20.3 moved per-game FSR4 to the OptiScaler client (FSR INT8)."""
    sidebar = _sidebar()
    sidebar.set_state(_steamos_fsr4_ready_state('"$HOME/x/bc250-fsr4-run" %command%'))
    assert not sidebar.gfx_card.isHidden()
    assert sidebar.steamos_fsr4_launch_row.isHidden()
    assert not sidebar.gfx_tertiary_button.isEnabled()


def test_steamos_ready_fsr4_is_offered_on_the_graphics_card(monkeypatch):
    # The backend is kept for a later return; with the flag on, the card
    # must still offer it exactly as before.
    for module in (dashboard_widgets, preparation_pages, preparation_render):
        if hasattr(module, "GFX1013_FSR4_UI_ENABLED"):
            monkeypatch.setattr(module, "GFX1013_FSR4_UI_ENABLED", True)
    sidebar = _sidebar()
    option = (
        '"$HOME/.local/share/bc250-mesh-shader/fsr4/bc250-fsr4-run" %command%'
    )
    state = _state("steamos", {})
    state.preparation_tools["gfx1013_compute"] = {
        "reason_key": "steamos-dedicated-backend",
        "steamos_kernel_ready": True,
        "steamos_external_radv_state": "ready",
        "steamos_external_radv_current": True,
        "steamos_external_fsr4_state": "ready",
        "steamos_external_fsr4_current": True,
        "steamos_external_fsr4_launch_option": option,
    }

    sidebar.set_state(state)

    assert not sidebar.gfx_card.isHidden()
    # FSR4 is installed and current here, so its launch option is shown
    # instead of being hidden behind a developer flag.
    assert not sidebar.steamos_fsr4_launch_row.isHidden()
    assert not sidebar.gfx_tertiary_button.isHidden()
    assert sidebar.steamos_fsr4_copy_button.width() == 30
    assert sidebar.steamos_fsr4_copy_button.height() == 30
    sidebar.steamos_fsr4_copy_button.click()
    assert QApplication.clipboard().text() == option
    assert "$HOME" in QApplication.clipboard().text()


def test_steamos_fsr4_copy_stays_hidden_until_the_profile_is_current():
    sidebar = _sidebar()
    state = _state("steamos", {})
    state.preparation_tools["gfx1013_compute"] = {
        "reason_key": "steamos-dedicated-backend",
        "steamos_kernel_ready": True,
        "steamos_external_radv_state": "ready",
        "steamos_external_radv_current": True,
        "steamos_external_fsr4_state": "invalid",
        "steamos_external_fsr4_current": False,
        "steamos_external_fsr4_launch_option": "",
    }

    sidebar.set_state(state)

    assert sidebar.steamos_fsr4_launch_row.isHidden()


def test_bazzite_async_compute_card_explains_old_kernel_gate():
    sidebar = _sidebar()
    state = _state(
        "bazzite",
        {"source_build_supported": True, "installer_available": True},
    )
    state.preparation_tools["gfx1013_compute"] = {
        "reason_key": "bazzite-release-kernel-unsupported",
        "direct_installer_allowed": False,
        "kernel": "6.19.14-ogc5.1.fc44.x86_64",
    }
    sidebar.set_state(state)

    assert sidebar.gfx_card.scope.text() == "Bazzite 44 · Compatible kernel required"
    assert sidebar.gfx_card.status.text() == "Blocked"
    assert "7.2.0-ogc4.1" in sidebar.gfx_card.detail.text()
    assert sidebar.gfx_primary_button.text() == "Install / update"
    assert not sidebar.gfx_primary_button.isEnabled()
    assert sidebar.gfx_secondary_button.text() == "Open upstream project"


@pytest.mark.parametrize("version_id", ("43", "44"))
def test_fedora_gfx1013_card_stays_visible(version_id):
    sidebar = _sidebar()
    state = _state("fedora", {})
    state.preparation_tools["version_id"] = version_id
    state.preparation_tools["gfx1013_compute"] = {
        "reason_key": "fedora-upstream-managed",
        "version_id": version_id,
    }

    sidebar.set_state(state)

    assert not sidebar.gfx_card.isHidden()
    assert not sidebar.fsr4_card.isHidden()


def test_bazzite_async_compute_card_exposes_reviewed_release_action():
    sidebar = _sidebar()
    state = _state(
        "bazzite",
        {"source_build_supported": True, "installer_available": True},
    )
    state.preparation_tools["gfx1013_compute"] = {
        "reason_key": "bazzite-release-managed",
        "direct_installer_allowed": True,
        "bazzite_async_installed": False,
    }
    sidebar.set_state(state)

    assert sidebar.gfx_card.scope.text() == "Bazzite 44/45 · Reviewed v0.3.1 release"
    assert sidebar.gfx_card.status.text() == "Bazzite release available"
    assert sidebar.gfx_primary_button.isEnabled()
    assert sidebar.gfx_primary_button.request_payload["action"] == "gfx1013_bazzite_install"


def test_manjaro_is_offered_the_client_update_when_an_older_copy_exists():
    sidebar = _sidebar()
    sidebar.set_state(
        _state(
            "manjaro",
            {
                "installer_available": True,
                "installed": False,
                "current": False,
                "state": "update-available",
            },
        )
    )

    assert all(
        not button.isEnabled()
        for button in (
            sidebar.cachyos_kernel_button,
            sidebar.cachyos_mesa_button,
            sidebar.cachyos_full_button,
        )
    )
    assert not sidebar.fsr4_card.isHidden()
    assert sidebar.fsr4_install_button.isEnabled()
    assert sidebar.fsr4_install_button.text() == "Update FSR4 client"
    assert sidebar.fsr4_card.status.text() == "Update available"


def test_installed_stack_changes_badges_and_buttons_to_repair_actions():
    sidebar = _sidebar()
    state = _state(
        "cachyos",
        {"precompiled_supported": True, "installed": True, "source_build_required": False},
    )
    state.preparation_tools["masta_bc250_stack"] = {
        "supported": True,
        "kernel_installed": True,
        "kernel_active": True,
        "mesa_installed": True,
    }
    state.preparation_tools["gfx1013_compute"] = {
        "reason_key": "arch-family-manual-untested",
        "masta_async_compute_ready": True,
    }
    sidebar.set_state(state)

    assert sidebar.cachyos_stack_card.status.text() == "Full stack installed"
    assert sidebar.cachyos_kernel_status.text() == "Active"
    assert sidebar.cachyos_mesa_status.text() == "Patched installed"
    assert "repair kernel" in sidebar.cachyos_kernel_button.text()
    assert "repair Mesa" in sidebar.cachyos_mesa_button.text()
    assert sidebar.gfx_card.status.text() == "Installed via MastaG"
    assert "No separate DryhoppedIPA installation" in sidebar.gfx_card.detail.text()
    assert sidebar.gfx_primary_button.text() == "View original GFX1013 project"
    # Removing is offered behind the card's More.
    assert sidebar.fsr4_remove_button in sidebar.fsr4_section._menu_buttons
    assert not sidebar.fsr4_remove_button.isHidden()


def test_distribution_filter_defaults_to_detected_and_persists_last_choice():
    temporary = TemporaryDirectory()
    settings = QSettings(
        str(Path(temporary.name) / "compatibility.ini"),
        QSettings.Format.IniFormat,
    )
    first = PreparationSidebar(settings=settings)
    assert first.compatibility_filter.currentData() == "detected"
    assert not hasattr(first, "compatibility_detected_badge")
    assert first.compatibility_filter.sizePolicy().horizontalPolicy() == (
        QSizePolicy.Policy.Expanding
    )
    first.compatibility_filter.setCurrentIndex(
        first.compatibility_filter.findData("steamos")
    )

    second = PreparationSidebar(settings=settings)
    assert second.compatibility_filter.currentData() == "steamos"
    temporary.cleanup()


def test_cross_distribution_preview_never_enables_foreign_installers():
    sidebar = _sidebar()
    sidebar.set_state(
        _state(
            "bazzite",
            {"precompiled_supported": False, "installed": False, "source_build_required": True},
        )
    )
    sidebar.compatibility_filter.setCurrentIndex(
        sidebar.compatibility_filter.findData("steamos")
    )

    assert not sidebar.gfx_card.isHidden()
    assert sidebar.gfx_card.status.text() == "Preview only"
    assert not sidebar.gfx_primary_button.isEnabled()
    assert not sidebar.gfx_secondary_button.isEnabled()
    assert not sidebar.gfx_tertiary_button.isEnabled()
    assert sidebar.gfx_quaternary_button.isEnabled()
    assert sidebar.gfx_quaternary_button.text() == "Open upstream project"
