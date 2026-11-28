"""The GPU workspace reads like the CPU one: no title rows and no badges.

The cards carried an icon, a title that repeated the page's and a subtitle
that repeated the panel headings; the telemetry tiles each wore a coloured
badge. None of it told the user anything the labels did not, and all of it
competed with the readings. What the headers did carry that mattered, the
range state and the ring shown while hardware work runs, now sits in the
heading of the Cyan kernel compatibility panel.
"""

import pytest

from frontends.desktop.components.busy_spinner import BusyBadge
from frontends.desktop.components.page_widgets import MetricTile
from frontends.desktop.components.widgets import IconBadge
from frontends.desktop.pages.gpu_governor_view import GpuGovernorView


def test_no_card_has_a_title_row_icon_or_badge(qtbot):
    view = GpuGovernorView()
    qtbot.addWidget(view)
    assert view._configuration._headerless and view._telemetry._headerless
    assert view.findChildren(IconBadge) == []
    # The live readings left this screen: the dashboard and Performance
    # already show them.
    assert view.findChildren(MetricTile) == []


def test_the_range_state_and_the_busy_ring_sit_in_the_cyan_compatibility_heading(qtbot):
    view = GpuGovernorView()
    qtbot.addWidget(view)
    view.resize(1500, 900)
    view.show()
    qtbot.waitExposed(view)
    pill, ring = view._safe_pill, view._busy_badge
    assert isinstance(ring, BusyBadge)
    assert view._compat_panel.isAncestorOf(pill) and view._compat_panel.isAncestorOf(ring)
    assert not view.profiles_panel.isAncestorOf(pill)
    assert pill.isVisible() and not ring.isVisible()

    view.set_operation_busy(True, "GPU operation in progress")
    assert ring.isVisible() and not pill.isVisible()
    assert ring.label.text() == "GPU operation in progress"

    view.set_operation_busy(False, "")
    assert pill.isVisible() and not ring.isVisible()


def test_on_oberon_the_status_moves_up_beside_the_profiles(qtbot):
    """Oberon has no Cyan compatibility panel; the range state must stay visible."""
    view = GpuGovernorView()
    qtbot.addWidget(view)
    view.resize(1500, 900)
    view.show()
    qtbot.waitExposed(view)
    view.set_oberon_mode(True)
    assert view.profiles_panel.isAncestorOf(view._safe_pill)
    assert view.profiles_panel.isAncestorOf(view._busy_badge)
    assert view._safe_pill.isVisible()
    view.set_oberon_mode(False)
    assert view._compat_panel.isAncestorOf(view._safe_pill)
    assert view._compat_panel.isAncestorOf(view._busy_badge)


def test_a_kernel_ceiling_warning_wraps_on_its_own_line_and_leaves_the_subtitle_wide(qtbot):
    """SteamOS bug (2026-11-13): the module's 2230 MHz warning sat on the
    header row, took its whole width and wrapped the subtitle one word per
    line. It now has a wrapped line of its own and is said once."""
    from dataclasses import replace

    from frontends.desktop.pages.gpu_governor_view import GpuViewState

    view = GpuGovernorView()
    qtbot.addWidget(view)
    view.resize(1500, 900)
    view.show()
    qtbot.waitExposed(view)
    view.apply_state(replace(
        GpuViewState(), frequency_ceiling_mhz=2230,
        frequency_ceiling_reason="The SteamOS BC-250 kernel module reports the GPU clock only up to "
        "2230 MHz; above it the GPU telemetry goes blank.",
    ))
    qtbot.wait(50)
    notice, subtitle = view._ceiling_notice, view._range_subtitle
    assert notice.isVisible() and notice.wordWrap() and "2230" in notice.text()
    assert view._locked_label.text() == ""
    assert "SteamOS" not in subtitle.text()
    assert subtitle.width() > view._range_panel.width() // 2


def test_the_profile_cards_show_the_voltage_range_from_config_toml(qtbot):
    """The mV line under each profile read a packaged table, so a curve raised
    in the voltage laboratory never showed there. It now reads the governor's
    own curve at both ends of the profile, +2000 MHz points included."""
    from frontends.desktop.pages.gpu_governor_view import GpuProfile, GpuViewState

    curve = [
        (500, 715), (1000, 800), (1175, 850), (1500, 905), (1600, 915),
        (1700, 925), (1850, 935), (2000, 965), (2400, 1155),
    ]
    state = GpuViewState.from_backend({
        "service_active": "active",
        "safe_points_with_voltage": [{"frequency": f, "voltage": v} for f, v in curve],
        "high_frequency_points": {"enabled": True},
    })
    view = GpuGovernorView()
    qtbot.addWidget(view)
    view.apply_state(state)
    shown = {card.profile.key: card._voltage_label.text() for card in view._profile_cards}
    assert shown == {
        "balanced": "715 – 905 mV",
        "gaming": "800 – 935 mV",
        "benchmark": "800 – 965 mV",
    }
    assert GpuProfile("x", "X", 1000, 2400).voltage_range(dict(curve)) == "800 – 1155 mV"
    # A point the curve does not reach falls back to the packaged value.
    assert GpuProfile("x", "X", 1000, 2400).voltage_range({1000: 800}) == "800 – 1150 mV"
    assert GpuProfile("o", "O", 1000, 2000, fixed_voltage=950).voltage_range(dict(curve)) == "950 mV"


@pytest.mark.parametrize('ceiling', [2**32 - 1, 2**63, -1, 0, True])
def test_corrupt_hardware_ceiling_never_overflows_qt_or_expands_the_profile_range(qtbot, ceiling):
    from frontends.desktop.pages.gpu_governor_view import (
        SAFE_CEILING,
        GpuProfile,
        ProfileCardEditable,
    )
    card = ProfileCardEditable(GpuProfile('test', 'Test', 1000, 1850))
    qtbot.addWidget(card)
    card.set_maximum_mhz(ceiling)
    assert card._minimum_spin.maximum() == card._maximum_spin.maximum() == SAFE_CEILING
