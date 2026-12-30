"""The window's side of the first run.

The panel and the tour are only useful if the window actually raises one,
applies what it is told, and stops floating widgets from being drawn over it.
These check the seams rather than the panel, which has its own file.
"""

import pytest
from PyQt6.QtWidgets import QMainWindow, QWidget

from apps.desktop.app import ControlCenterWindow
from apps.desktop.i18n import tr
from apps.desktop.onboarding import TourGuide, WelcomeOverlay, tour_stops


def test_the_window_offers_the_two_entry_points():
    """Settings promises a way back to the tour; it has to exist."""
    for name in ("open_welcome", "start_tour", "is_presenting_overlay"):
        assert callable(getattr(ControlCenterWindow, name, None)), name


def test_release_notice_waits_for_the_first_run_tour(monkeypatch):
    from types import SimpleNamespace

    from apps.desktop import app

    calls = []
    scheduled = []
    monkeypatch.setattr(app.QTimer, "singleShot", lambda delay, fn: scheduled.append(fn))
    owner = SimpleNamespace(
        _release_welcome_pending=True,
        _sync_current_page_layout=lambda: calls.append("layout"),
        dashboard=SimpleNamespace(announce_pending_attention=lambda: calls.append("attention")),
        open_release_welcome=lambda: calls.append("release"),
    )
    ControlCenterWindow._tour_finished(owner)
    assert calls == ["layout", "attention"]
    assert not owner._release_welcome_pending
    assert len(scheduled) == 1
    scheduled.pop()()
    ControlCenterWindow._tour_finished(owner)
    assert calls.count("release") == 1
    assert not scheduled


def test_the_update_bubble_waits_while_a_panel_covers_the_shell(qtbot):
    """It is a sibling of the panel, so nothing but this stops it landing on top."""
    from apps.desktop.pages.dashboard import DashboardPage

    source = DashboardPage._place_callout.__code__.co_consts
    assert any(
        isinstance(constant, str) and "is_presenting_overlay" in constant
        for constant in source
    ), "the bubble no longer asks whether something is covering the shell"


@pytest.fixture
def window(qtbot):
    host = QMainWindow()
    host.resize(1200, 800)
    central = QWidget(host)
    host.setCentralWidget(central)
    qtbot.addWidget(host)
    yield host


def test_a_panel_reports_its_answers_in_the_shape_the_window_applies_them(qtbot, window):
    """Three values in one signal, because the window applies them together."""
    panel = WelcomeOverlay(window, mode="dark", accent="cyan", density="compact")
    qtbot.addWidget(panel)
    seen = []
    panel.appearance_chosen.connect(lambda *args: seen.append(args))

    panel._choose_accent("green")

    assert seen == [("dark", "green", "compact")]


def test_the_shipped_tour_visits_pages_the_window_actually_has(qtbot, window):
    """A stop naming a page that does not exist would navigate nowhere."""
    known = {"dashboard", "cpu", "gpu", "cu", "extras", "performance", "fans", "processes", "firmware"}
    for stop in tour_stops():
        assert stop.page in known, stop.page


def test_every_shipped_stop_says_something(qtbot, window):
    for stop in tour_stops():
        assert stop.title.strip()
        assert len(stop.body.split()) >= 8, stop.title


def test_the_route_runs_in_the_order_the_modules_are_used(qtbot, window):
    """Dashboard first and whole, then each module, with settings last.

    The order is a product decision rather than an accident of the file, so it
    is pinned: the readings and every preparation tab (memory in three parts), the
    links row (GitHub, Discord, report form, Ko-fi) in one stop,
    the CPU profiles, pencil, Decky export, cores and hidden cores, the GPU
    service, profiles, export, range and voltage laboratory (opened), the
    compute-unit editor's first button and its grid, Additional settings with
    Upscaling (the tab, FSR4, HelixSR, the games, helixsr.ini) after
    Compatibility, performance with its
    per-part views and sensor list, the three kinds of fan control, the firmware images, the boot logo, drive and flash,
    and settings.
    """
    assert [stop.page for stop in tour_stops()] == [
        "dashboard", "dashboard", "dashboard", "dashboard",
        "cpu", "cpu", "cpu", "cpu", "cpu",
        "gpu", "gpu", "gpu", "gpu", "gpu", "gpu",
        "cu", "cu",
        "extras",
        "extras", "extras", "extras", "extras", "extras",
        "extras", "extras", "extras", "extras", "extras",
        "performance", "performance", "performance",
        "fans", "fans", "fans",
        "firmware", "firmware", "firmware", "firmware",
        "dashboard",
    ]


def test_the_stops_that_live_on_a_tab_open_it_first(qtbot, window):
    """Eight preparation stops, five Upscaling stops, five CPU stops, the
    laboratory, the views menu and the sensor list, two fan modes."""
    arranged = [stop for stop in tour_stops() if stop.arrange is not None]
    assert len(arranged) == 23


def test_the_stops_that_open_something_close_it_again(qtbot, window):
    """The laboratory drawer, the pinned views menu and the sensor list."""
    opened = [stop for stop in tour_stops() if stop.leave is not None]
    assert [stop.page for stop in opened] == ["gpu", "performance", "performance"]


def test_the_performance_views_are_introduced_on_their_own(qtbot, window):
    """People who took the tour before these existed are shown just them."""
    from apps.desktop.onboarding import PERFORMANCE_VIEWS_FEATURE, feature_stops

    stops = feature_stops(PERFORMANCE_VIEWS_FEATURE)
    assert [stop.page for stop in stops] == ["performance", "performance"]
    assert all(stop.arrange is not None and stop.leave is not None for stop in stops)


def test_upscaling_is_introduced_on_its_own_after_compatibility(qtbot, window):
    """Tours taken before the Upscaling tab had stops are shown just those."""
    from apps.desktop.onboarding import UPSCALING_FEATURE, feature_stops

    stops = feature_stops(UPSCALING_FEATURE)
    assert [stop.page for stop in stops] == ["extras"] * 5
    assert all(stop.arrange is not None for stop in stops)
    titles = [stop.title for stop in tour_stops()]
    first = titles.index(stops[0].title)
    assert titles[first - 1] == tr("Compatibility: make it run better")
    assert titles[first:first + 5] == [stop.title for stop in stops]


def test_each_upscaling_stop_points_at_a_part_of_the_tab(qtbot):
    """The anchors resolve on the real Additional settings page, and the
    arrange step opens the Upscaling tab they live on."""
    from types import SimpleNamespace

    from apps.desktop.onboarding import UPSCALING_FEATURE, feature_stops
    from apps.desktop.pages.additional_settings import AdditionalSettingsPage

    page = AdditionalSettingsPage()
    qtbot.addWidget(page)
    owner = SimpleNamespace(extras_page=page)
    panel = page.panel
    panel.select_tab(panel.tab_index("compatibility"))
    stops = feature_stops(UPSCALING_FEATURE)
    stops[0].arrange(owner)
    assert panel.stack.currentIndex() == panel.tab_index("upscaling")
    expected = [None, panel.fsr4_section, panel.helixsr_section,
                panel.upscaling_games, panel.helixsr_settings]
    for stop, widget in zip(stops, expected):
        anchor = stop.anchor(owner)
        if widget is None:
            assert panel.tab_buttons[panel.tab_index("upscaling")] in anchor
        else:
            assert anchor is widget


def test_opening_the_upscaling_tab_introduces_it(qtbot):
    """Only Upscaling, only once the tab is still open, never before the welcome."""
    from types import SimpleNamespace

    from apps.desktop.onboarding import UPSCALING_FEATURE
    from apps.desktop.pages.additional_settings import AdditionalSettingsPage

    page = AdditionalSettingsPage()
    qtbot.addWidget(page)
    panel = page.panel
    seen = []
    checks = []
    owner = SimpleNamespace(
        extras_page=page,
        _first_run_pending=False,
        _introduce_feature=lambda feature, key: seen.append((feature, key)),
        # Opening the tab also reads the upscalers' release lists, in the background.
        _refresh_upscaler_releases=lambda: checks.append("upscaling"),
    )

    def opened(key):
        ControlCenterWindow._preparation_tab_opened(owner, key)

    panel.tab_selected.connect(opened)
    panel.select_tab(panel.tab_index("memory"))
    panel.select_tab(panel.tab_index("upscaling"))
    qtbot.waitUntil(lambda: seen == [(UPSCALING_FEATURE, "extras")], timeout=2000)
    assert checks == ["upscaling"]

    # Left again before the introduction was due: nothing is shown.
    seen.clear()
    panel.select_tab(panel.tab_index("upscaling"))
    panel.select_tab(panel.tab_index("drivers"))
    qtbot.wait(900)
    assert seen == []

    owner._first_run_pending = True
    panel.select_tab(panel.tab_index("upscaling"))
    qtbot.wait(900)
    assert seen == []


def test_a_feature_is_introduced_once(tmp_path):
    from PyQt6.QtCore import QSettings

    from apps.desktop.onboarding import (
        introduced_features,
        mark_features_introduced,
    )

    settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    assert introduced_features(settings) == set()
    mark_features_introduced(settings, {"performance-views", ""})
    mark_features_introduced(settings, {"other"})
    assert introduced_features(settings) == {"performance-views", "other"}


def test_a_guide_built_over_a_bare_window_does_not_raise(qtbot, window):
    """Every anchor is missing here, so it must skip its way to the end."""
    guide = TourGuide(window, tour_stops())
    seen = []
    guide.finished.connect(lambda: seen.append(True))

    guide.start()
    qtbot.waitUntil(lambda: seen == [True], timeout=6000)

    assert guide.running is False


def test_a_bubble_already_on_screen_is_taken_down_for_the_panel(qtbot):
    """Asking before appearing is not enough for one that is already there."""
    from apps.desktop.pages.dashboard import DashboardPage

    assert callable(getattr(DashboardPage, "dismiss_floating_callout", None))
    source = ControlCenterWindow._clear_floating_widgets.__code__.co_consts
    assert any(
        isinstance(constant, str) and constant == "dismiss_floating_callout"
        for constant in source
    ), "the window no longer takes floating bubbles down"


def test_both_overlays_clear_the_screen_before_they_open():
    import inspect

    for name in ("open_welcome", "_run_tour"):
        body = inspect.getsource(getattr(ControlCenterWindow, name))
        assert "_clear_floating_widgets" in body, name
    # The whole tour and the one-off introductions both go through _run_tour.
    for name in ("start_tour", "_introduce_feature"):
        assert "_run_tour" in inspect.getsource(getattr(ControlCenterWindow, name)), name
