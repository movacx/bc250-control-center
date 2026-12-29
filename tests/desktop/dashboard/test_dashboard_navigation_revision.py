from types import SimpleNamespace

import pytest
from PyQt6.QtWidgets import QHBoxLayout, QStackedWidget, QWidget

from apps.desktop.app import ControlCenterWindow
from apps.desktop.components.sidebar import Sidebar
from apps.desktop.core.state import DashboardState
from apps.desktop.i18n import (
    SUPPORTED_LANGUAGES,
    localize_widget_tree,
    set_language,
    tr,
)
from apps.desktop.pages import dashboard as dashboard_module
from apps.desktop.pages.cpu_smu import CpuSmuPage
from apps.desktop.pages.dashboard import DashboardPage
from apps.desktop.pages.fans import FansPage
from apps.desktop.theme import application_stylesheet


def test_dashboard_buttons_emit_navigation_not_hardware_operations(qtbot):
    page = DashboardPage(object())
    qtbot.addWidget(page)
    actions = []
    modules = []
    page.action_requested.connect(actions.append)
    page.module_requested.connect(modules.append)
    for card in (page.cpu_card, page.fan_card):
        for button in card.action_buttons:
            button.click()
    page.footer.repositories_button.click()
    page.gpu_card.action_buttons[1].click()
    # The CPU module is one workspace now, so it offers one way in.
    assert actions == ["cpu_configuration", "fans_manual", "fans_curve", "repositories"]
    assert modules == ["cu"]
    # No panel wears a state badge: the readings underneath carry it, and the
    # board's own state is in the header.
    assert page.cpu_card.status.isHidden()
    assert page.readiness.status.isHidden()
    assert page.gpu_card.details["governor"].label.text() != ""
    # Live readings belong to the sensor boards; the evidence panel keeps the
    # configuration the user asked for.
    # Every live reading is in the panel that owns the hardware.
    assert page.gpu_card.isAncestorOf(page.gpu_card.details)
    assert page.gpu_card.isAncestorOf(page.gpu_card.headline)


def test_gpu_configuration_shows_the_live_gpu_voltage_sensor(qtbot):
    page = DashboardPage(object())
    qtbot.addWidget(page)
    page.apply_state(DashboardState(cpu_voltage_mv=1206, gpu_voltage_mv=799))
    page.resize(1180, 900)
    page.show()
    qtbot.wait(50)
    voltage = page.gpu_card.details["voltage"]
    assert voltage.label.text() == tr("GPU voltage")
    assert voltage.value.text() == "0.799"
    assert voltage.unit.text() == "V"


def test_dashboard_labels_corrupt_eight_core_telemetry_as_invalid(qtbot):
    page = DashboardPage(object())
    qtbot.addWidget(page)
    page.apply_state(
        DashboardState(
            gpu_state_available=True,
            governor_running=True,
            governor_frequency_mhz=1000,
            gpu_telemetry_invalid=True,
            gpu_metrics_layout_mismatch=True,
        )
    )

    assert page.gpu_card.details["temperature"].value.text() == tr("Invalid")
    assert page.gpu_card.details["voltage"].value.text() == tr("Invalid")
    assert page.gpu_card.details["mclk"].value.text() == tr("Invalid")
    assert page.gpu_card.status.text() == "running"
    assert page.gpu_card.details["voltage"].toolTip() == tr(
        "Advanced GPU diagnostics"
    )


def test_eight_core_layout_mismatch_exposes_the_boot_repair(qtbot):
    page = DashboardPage(object())
    qtbot.addWidget(page)
    page.apply_state(
        DashboardState(
            gpu_state_available=True,
            governor_running=True,
            gpu_metrics_layout_mismatch=True,
            gpu_telemetry_repair_available=True,
            gpu_telemetry_repair_pending=False,
        )
    )

    assert not page.telemetry_repair_button.isHidden()
    assert page.telemetry_repair_button.isEnabled()
    assert page.telemetry_repair_button.text() == tr("Repair BC250 telemetry")


def test_eight_core_telemetry_repair_pending_reboot_disables_the_button(qtbot):
    page = DashboardPage(object())
    qtbot.addWidget(page)
    page.apply_state(
        DashboardState(
            gpu_state_available=True,
            governor_running=True,
            gpu_metrics_layout_mismatch=False,
            gpu_telemetry_repair_pending=True,
        )
    )

    assert not page.telemetry_repair_button.isHidden()
    assert not page.telemetry_repair_button.isEnabled()
    assert page.telemetry_repair_button.text() == tr(
        "Restart to finish telemetry repair"
    )


def test_eight_core_telemetry_button_click_requests_repair_without_a_dialog(qtbot):
    # A bare object() cannot take attributes, so the double needs a __dict__.
    class _Controller:
        pass

    page = DashboardPage(_Controller())
    qtbot.addWidget(page)
    page.apply_state(DashboardState(gpu_metrics_layout_mismatch=True))
    calls = []
    page.controller.reparar_telemetria_8core = lambda: calls.append(True)

    page.telemetry_repair_button.click()

    assert calls == [True]


def test_returning_to_dashboard_waits_for_live_smu_readings(qtbot, monkeypatch):
    clock = SimpleNamespace(now=100.0)
    monkeypatch.setattr(dashboard_module, "time", SimpleNamespace(monotonic=lambda: clock.now))
    toasts = []
    monkeypatch.setattr(dashboard_module, "show_toast", lambda *args, **kwargs: toasts.append(args))
    stack = QStackedWidget()
    qtbot.addWidget(stack)
    page = DashboardPage(SimpleNamespace(metricas_tiempo_real=lambda: {}))
    stack.addWidget(page)
    other = QWidget()
    stack.addWidget(other)
    stack.show()
    mismatch = DashboardState(
        gpu_metrics_layout_mismatch=True,
        gpu_telemetry_invalid=True,
        gpu_metrics_recommendation="disable_smu_reporting_patch",
    )
    readings = {"gpu": {"frequency_mhz": 1100, "temperature_c": 57, "voltage_mv": 810}}
    page.apply_state(mismatch)
    page._apply_live_sample((clock.now, readings))
    assert page.telemetry_repair_button.isHidden()

    stack.setCurrentWidget(other)
    clock.now += 20
    page.apply_state(mismatch)
    stack.setCurrentWidget(page)
    page._apply_live_sample((clock.now, {}))
    assert page.telemetry_repair_button.isHidden()
    assert not toasts
    clock.now += 1
    page._apply_live_sample((clock.now, readings))
    assert page.telemetry_repair_button.isHidden()

    # A modal settings window can pause the sampler without hiding the page.
    monkeypatch.setattr(page, "_check_for_update", lambda: None)
    monkeypatch.setattr(page._refresher, "activate", lambda **_kwargs: None)
    monkeypatch.setattr(page._live_refresher, "activate", lambda **_kwargs: None)
    page.set_updates_active(False)
    clock.now += 20
    page.set_updates_active(True)
    page.apply_state(mismatch)
    assert page.telemetry_repair_button.isHidden()
    page._apply_live_sample((clock.now, readings))

    # A short loss of telemetry does not raise an alarm, but a persistent
    # loss does, even when a hung sampler never sends another result.
    clock.now += 1
    page._apply_live_sample((clock.now, {}))
    assert page.telemetry_repair_button.isHidden()
    clock.now += page.SENSOR_DISPLAY_GRACE_SECONDS
    page._smu_check_timer.timeout.emit()
    assert not page.telemetry_repair_button.isHidden()
    assert len(toasts) == 1


def test_the_graphics_panel_lists_its_clock_domains(qtbot):
    page = DashboardPage(object())
    qtbot.addWidget(page)
    page.apply_state(
        DashboardState(
            gpu_power_w=41.2,
            gpu_memory_frequency_mhz=450,
            gpu_gtt_used_bytes=249_376_768,
            gpu_gtt_total_bytes=5_587_288_064,
            nvme_temperature_c=43.85,
            nvme_hotspot_temperature_c=68.85,
        )
    )
    page.resize(1180, 900)
    page.show()
    qtbot.wait(50)

    details = page.gpu_card.details
    assert details["mclk"].value.text() == "450"
    assert details["mclk"].unit.text() == "MHz"
    # This payload carries neither of the other two clock domains.
    assert details["socclk"].value.text() == tr("Not detected")
    assert details["fclk"].value.text() == tr("Not detected")
    assert details["gtt"].value.text() == "238"
    assert details["gtt"].unit.text() == "MB"
    assert details["gtt"].detail.text() == "/ 5.2 GB"
    assert "dpm" not in details.readings
    assert details["power"].value.text() == "41"
    assert page.gpu_card.headline.y() < details.y()
    # The drive is reported by the cooling card, not by the graphics row.
    assert page.fan_card.details["nvme"].value.text() == "43.9"


def test_shortcuts_select_the_requested_tab_even_after_visiting_the_other(qtbot):
    cpu, fans = CpuSmuPage(object()), FansPage(object())
    qtbot.addWidget(cpu)
    qtbot.addWidget(fans)
    fans._render()
    visited = []
    window = SimpleNamespace(cpu_page=cpu, fans_page=fans, navigate=visited.append)
    for action in ("cpu_overview", "cpu_configuration", "fans_curve", "fans_manual"):
        ControlCenterWindow._dashboard_action(window, action)
        if action.startswith("fans_"):
            assert fans.editor.mode.currentData() == ("fixed" if action == "fans_manual" else "curve")
    assert visited == ["cpu", "cpu", "fans", "fans"]
    assert cpu.workspace_tab_buttons["configuration"].isChecked()
    assert fans.editor.mode.currentData() == "fixed"


@pytest.mark.parametrize("language", sorted(SUPPORTED_LANGUAGES))
def test_new_shortcuts_translate_when_language_changes(qtbot, language):
    page = DashboardPage(object())
    qtbot.addWidget(page)
    try:
        set_language(language)
        localize_widget_tree(page, language)
        for button, key in zip(page.cpu_card.action_buttons, ("Configure CPU",), strict=True):
            assert button.text() == tr(key)
            if language != "en":
                assert button.text() != key
    finally:
        set_language("en")


@pytest.mark.parametrize("width,height", ((1024, 720), (1920, 1080)))
def test_icons_fit_existing_sidebar_without_reserving_dashboard_space(qtbot, width, height):
    shell = QWidget()
    qtbot.addWidget(shell)
    shell.setStyleSheet(application_stylesheet("dark", scale=100))
    layout = QHBoxLayout(shell)
    sidebar, page = Sidebar(), DashboardPage(object())
    sidebar.set_collapsed(True)
    layout.addWidget(sidebar)
    layout.addWidget(page, 1)
    shell.resize(width, height)
    shell.show()
    qtbot.wait(100)
    assert shell.width() == width and shell.height() == height
    assert page.scroll.viewportMargins().right() == 0
    assert page.readiness.system_bar.isAncestorOf(page.footer)
    assert page.footer.isVisible()
    assert page.footer.geometry().right() < page.readiness.system_bar.width()
    assert page.footer.x() > page.readiness.system_label.geometry().right()
    assert page.content.width() == page.scroll.viewport().width()
