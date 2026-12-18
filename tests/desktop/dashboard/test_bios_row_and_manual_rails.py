"""Three dashboard answers the user asked for by name.

* Cooling names the installed BIOS under Swap: P2/P3/P5, and for P3.00 which
  image, as far as the running system can tell.
* Power delivery can be forced on from Settings while the I2C mod is being
  wired, showing what BC250-Telemetry reports even when it says invalid.
* With manual GDDR6 monitoring on, a P2.00 board said "BC250-Telemetry
  stopped updating" under a grey button. The real reason is the firmware.
"""

from __future__ import annotations

import time
from dataclasses import replace

import pytest

from apps.desktop.core.gddr6_monitor import KERNEL_SOURCE, Gddr6Chip, Gddr6Reading
from apps.desktop.core.state import DashboardState
from apps.desktop.pages.dashboard import DashboardPage

READY_STATUS = {
    "hardware_detected": True,
    "repository_ready": True,
    "reader_ready": True,
    "helper_ready": True,
    "payload_present": True,
}


@pytest.fixture
def page(qtbot):
    page = DashboardPage(object())
    qtbot.addWidget(page)
    return page


def _bios(page, version, variant="", evidence="how it was told"):
    page.apply_state(replace(DashboardState(), bios_version=version, bios_variant=variant, bios_evidence=evidence))
    row = page.fan_card.details["bios"]
    return row.value.text(), row.detail.text() if row.detail.isVisibleTo(page) else "", row.toolTip()


def test_the_bios_sits_in_its_own_group_right_under_swap(page):
    details = page.fan_card.details
    assert details.group_of("bios") == "BIOS"
    assert details.group_of("swap") == "M.2 drive"


@pytest.mark.parametrize("version, variant, shown", [
    ("P2.00", "ASRock", ("P2.00", "ASRock stock")),
    ("P5.00", "ASRock", ("P5.00", "ASRock stock")),
    ("P3.00", "Chipset Menu", ("P3.00", "Chipset Menu")),
    ("P3.00", "MeiMeiDXE v3", ("P3.00", "MeiMeiDXE v3")),
    # DMI's P3.00 is shared by three images nothing here separates: say so.
    ("P3.00", "", ("P3.00", "Stock or modded")),
])
def test_the_row_names_the_image_and_keeps_the_evidence_a_hover_away(page, version, variant, shown):
    value, detail, tooltip = _bios(page, version, variant)
    assert (value, detail) == shown
    assert tooltip == "how it was told"


def test_no_version_reads_not_detected(page):
    value, detail, _tooltip = _bios(page, "", evidence="")
    assert value == "Not detected" and detail == ""


PROBE_INVALID = {
    "daemon": "running",
    "age_s": 0.4,
    "rails": {
        "cpu": {"valid": False, "vin": 0.0, "vout": 0.0, "iout": 0.0, "pout": 0.0, "temp": 0.0},
        "gpu": {"valid": False, "vin": 0.0, "vout": 0.0, "iout": 0.0, "pout": 0.0, "temp": 0.0},
    },
    "total_power_w": 0.0,
    "total_power_valid": False,
}


def test_power_delivery_stays_folded_until_manual_mode_is_on(page):
    page.apply_state(replace(DashboardState(), vrm_probe=PROBE_INVALID))
    strip = page.vrm_strip
    assert strip.readings_visible is False
    # The note became the "How to enable" button, where the note was.
    assert strip.note.isHidden() is True
    assert page.vrm_help_button.isHidden() is False

    page.set_vrm_manual(True)

    assert strip.readings_visible is True
    # Nothing filtered: the daemon's zeros are shown as zeros and marked.
    assert (strip["input"].value.text(), strip["input"].unit.text()) == ("0.00", "V")
    assert strip["cpu_voltage"].property("tone") == "warning"
    assert "no valid answer from the PMIC" in strip.note.text()

    page.set_vrm_manual(False)
    assert strip.readings_visible is False
    assert strip["cpu_voltage"].property("tone") == ""


@pytest.mark.parametrize("probe, note", [
    ({"daemon": "missing"}, "not publishing"),
    ({"daemon": "stale", "age_s": 42.0, "rails": {}}, "42 s old"),
])
def test_manual_mode_says_why_there_is_nothing_to_read(page, probe, note):
    page.set_vrm_manual(True)
    page.apply_state(replace(DashboardState(), vrm_probe=probe))
    assert note in page.vrm_strip.note.text()
    assert page.vrm_strip["input"].value.text() == "Not detected"


def test_a_real_pmbus_reading_wins_over_the_manual_view(page):
    page.set_vrm_manual(True)
    page.apply_state(replace(
        DashboardState(), vrm_source="pmbus", vrm_input_voltage_v=12.2,
        vrm_cpu_temperature_c=45.0, vrm_probe=PROBE_INVALID,
    ))
    strip = page.vrm_strip
    assert strip["input"].value.text() == "12.20"
    assert "Manual mode" not in strip.note.text()


def test_power_band_keeps_its_rows_through_a_missing_sample(page):
    healthy = replace(DashboardState(), vrm_source="pmbus", vrm_driver_present=True, vrm_input_voltage_v=11.78)
    page.apply_state(healthy)
    missing = DashboardState()
    page.apply_state(missing)
    assert page.vrm_strip.readings_visible
    assert page.vrm_strip["input"].value.text() == "11.78"
    assert page.vrm_strip.note.text() == "Waiting for sample"

    page._last_vrm_sample = (time.monotonic() - 20, healthy)
    page.apply_state(missing)
    assert page.vrm_strip.readings_visible
    assert page.vrm_strip["input"].value.text() == "Unavailable"

    page.apply_state(healthy)
    assert page.vrm_strip.readings_visible
    assert page.vrm_strip["input"].value.text() == "11.78"


def test_kernel_memory_band_keeps_its_grid_when_a_sample_is_missing(page):
    healthy = Gddr6Reading(
        kernel_driver=True, source=KERNEL_SOURCE, external_state="active",
        chips=(Gddr6Chip(index=0, code=None, temperature_c=58.0),), average_c=58.0, hotspot_c=58.0,
    )
    waiting = Gddr6Reading(kernel_driver=True)
    page._apply_memory_reading(healthy)
    page._apply_memory_reading(waiting)
    assert not page.memory_summary.cell_host.isHidden()
    assert page.memory_summary.detail.text() == "Waiting for sample"

    page._last_memory_sample = (time.monotonic() - 20, healthy)
    page._apply_memory_reading(waiting)
    assert not page.memory_summary.cell_host.isHidden()
    assert page.memory_summary.value.text() == "Waiting for sample"

    page._apply_memory_reading(Gddr6Reading())
    assert page.memory_summary.cell_host.isHidden()


def test_installed_board_sensors_are_checked_without_being_prepared_again(page):
    sidebar = page.readiness
    card = sidebar.component_cards["board_sensors"]
    assert not card.checkbox.isChecked()
    assert card.checkbox.isEnabled()

    prepared = {"prepare_components": {"board_sensors": {"available": True, "installed": True}}}
    page.apply_state(replace(DashboardState(), preparation_tools=prepared))
    assert card.checkbox.isChecked()
    assert not card.checkbox.isEnabled()
    assert "board_sensors" not in sidebar.selected_components
    page.apply_state(DashboardState())
    assert card.checkbox.isChecked()

    missing = {"prepare_components": {"board_sensors": {"available": True, "installed": False}}}
    page.apply_state(replace(DashboardState(), preparation_tools=missing))
    assert not card.checkbox.isChecked()
    assert card.checkbox.isEnabled()


def test_manual_gddr6_on_a_p2_board_names_the_firmware_not_the_collector(qtbot):
    page = DashboardPage(object())
    qtbot.addWidget(page)
    monitor = page.memory_monitor
    monitor._state.status = dict(
        READY_STATUS, firmware_supported=False, bios_version="P2.00",
        external={"state": "stale", "status": "stale", "chips": []},
    )
    monitor.set_manual_override(True)
    monitor._rebuild()

    summary = page.memory_summary
    assert not summary.live_button.isEnabled()
    assert "P2.00" in summary.blocker.text()
    assert "P3.00" in summary.blocker.text()
    assert "stopped updating" not in summary.blocker.text()

    # Without the override the channel check still speaks first.
    monitor.set_manual_override(False)
    monitor._rebuild()
    assert "SMU" in summary.blocker.text()


def test_a_marked_reading_is_actually_painted_in_its_tone(qtbot):
    """The tone lives on the frame and the colour on the number: repolishing
    only the frame left warm, hot and invalid readings in the plain colour."""
    from PyQt6.QtWidgets import QVBoxLayout, QWidget

    from apps.desktop import theme
    from apps.desktop.components.dashboard_instruments import Reading

    host = QWidget()
    host.setStyleSheet(theme.application_stylesheet())
    reading = Reading("CPU rail voltage")
    QVBoxLayout(host).addWidget(reading)
    qtbot.addWidget(host)
    host.show()
    reading.set_value("0.00 V")

    def colour():
        return reading.value.palette().color(reading.value.foregroundRole()).name().upper()

    plain = colour()
    reading.set_tone("warning")
    assert colour() == theme.COLORS["orange"].upper()
    reading.set_tone("danger")
    assert colour() == theme.COLORS["red"].upper()
    reading.set_tone("")
    assert colour() == plain
