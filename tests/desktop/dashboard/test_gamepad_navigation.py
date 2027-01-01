from types import SimpleNamespace

from PyQt6.QtCore import QEvent
from PyQt6.QtGui import QIntValidator
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from apps.desktop.core.gamepad import (
    ACTION_ACCEPT,
    ACTION_CONTEXT_X,
    ACTION_CONTEXT_Y,
    ACTION_DOWN,
    ACTION_RIGHT,
    EvdevGamepadBackend,
    GamepadNavigationController,
    LinuxJoystickBackend,
)


def _navigation_host(qtbot):
    host = QMainWindow()
    content = QWidget()
    layout = QVBoxLayout(content)
    combo = QComboBox()
    combo.addItems(("1850 MHz", "2000 MHz", "2400 MHz"))
    button = QPushButton("Apply")
    layout.addWidget(combo)
    layout.addWidget(button)
    host.setCentralWidget(content)
    host.resize(640, 360)
    qtbot.addWidget(host)
    host.show()
    navigation = GamepadNavigationController(host, start_worker=False)
    navigation.set_connected_for_testing(True)
    QApplication.processEvents()
    return host, combo, button, navigation


def test_gamepad_can_open_and_choose_a_combo_entry(qtbot):
    _host, combo, _button, navigation = _navigation_host(qtbot)
    combo.setFocus()

    navigation.dispatch_action(ACTION_ACCEPT)
    QApplication.processEvents()
    assert navigation._combo_popup_visible(combo)

    navigation.dispatch_action(ACTION_DOWN)
    navigation.dispatch_action(ACTION_DOWN)
    navigation.dispatch_action(ACTION_ACCEPT)
    QApplication.processEvents()

    assert combo.currentIndex() == 2
    assert not navigation._combo_popup_visible(combo)
    navigation.stop()


def test_explicit_horizontal_group_keeps_controller_inside_tab_row(qtbot):
    host = QMainWindow()
    content = QWidget()
    layout = QVBoxLayout(content)
    tabs = []
    for index, label in enumerate(("Components", "Compatibility", "Decky", "Drivers")):
        button = QPushButton(label)
        button.setProperty("gamepadHorizontalGroup", "preparation-tabs")
        button.setProperty("gamepadHorizontalIndex", index)
        layout.addWidget(button)
        tabs.append(button)
    combo = QComboBox()
    combo.addItems(("Detected", "All"))
    layout.addWidget(combo)
    host.setCentralWidget(content)
    host.resize(640, 420)
    qtbot.addWidget(host)
    host.show()
    navigation = GamepadNavigationController(host, start_worker=False)
    navigation.set_connected_for_testing(True)
    QApplication.processEvents()
    tabs[1].setFocus()
    QApplication.processEvents()

    navigation.dispatch_action(ACTION_RIGHT)
    QApplication.processEvents()
    assert QApplication.focusWidget() is tabs[2]
    navigation.dispatch_action(ACTION_RIGHT)
    QApplication.processEvents()
    assert QApplication.focusWidget() is tabs[3]
    navigation.dispatch_action(ACTION_RIGHT)
    QApplication.processEvents()
    assert QApplication.focusWidget() is tabs[0]
    navigation.stop()


def test_live_layout_requests_do_not_rebuild_gamepad_focus_cache(qtbot):
    host, _combo, button, navigation = _navigation_host(qtbot)
    navigation._focusable_widgets(host, host)
    revision = navigation._focus_cache_revision

    navigation.eventFilter(button, QEvent(QEvent.Type.LayoutRequest))

    assert navigation._focus_cache_revision == revision
    navigation.stop()


def test_enabled_changes_still_invalidate_gamepad_focus_cache(qtbot):
    host, _combo, button, navigation = _navigation_host(qtbot)
    navigation._focusable_widgets(host, host)
    revision = navigation._focus_cache_revision

    navigation.eventFilter(button, QEvent(QEvent.Type.EnabledChange))

    assert navigation._focus_cache_revision == revision + 1
    navigation.stop()


def test_focusable_widgets_are_filtered_and_sorted_by_screen_position(qtbot):
    host = QMainWindow()
    content = QWidget()
    host.setCentralWidget(content)
    lower = QPushButton("Lower", content)
    lower.setGeometry(20, 180, 100, 30)
    upper_right = QPushButton("Upper right", content)
    upper_right.setGeometry(180, 30, 100, 30)
    upper_left = QPushButton("Upper left", content)
    upper_left.setGeometry(20, 30, 100, 30)
    skipped = QPushButton("Skipped", content)
    skipped.setGeometry(20, 100, 100, 30)
    skipped.setProperty("gamepadSkip", True)
    disabled = QPushButton("Disabled", content)
    disabled.setGeometry(180, 100, 100, 30)
    disabled.setEnabled(False)
    host.resize(360, 260)
    qtbot.addWidget(host)
    host.show()
    navigation = GamepadNavigationController(host, start_worker=False)
    navigation.set_connected_for_testing(True)
    QApplication.processEvents()

    candidates = navigation._focusable_widgets(content, host)

    assert candidates == [upper_left, upper_right, lower]
    navigation.stop()


def test_focusable_widget_cache_avoids_rescanning_unchanged_tree(qtbot, monkeypatch):
    host, _combo, _button, navigation = _navigation_host(qtbot)
    expected = navigation._focusable_widgets(host, host)
    monkeypatch.setattr(
        navigation,
        "_normalize_focusables",
        lambda _root: (_ for _ in ()).throw(AssertionError("unexpected rescan")),
    )

    assert navigation._focusable_widgets(host, host) == expected
    navigation.stop()


def test_deferred_gamepad_navigation_accepts_unhashable_gpu_grid(qtbot, monkeypatch):
    from apps.desktop.pages.gpu_governor_view_classic import ResponsiveTileGrid

    host, _, _, navigation = _navigation_host(qtbot)
    grid = ResponsiveTileGrid([QPushButton("GPU")], host.centralWidget())
    grid.show()
    QApplication.processEvents()
    navigation._run_deferred_maintenance()
    monkeypatch.setattr(ResponsiveTileGrid, "__hash__", None)
    visited = []
    monkeypatch.setattr(navigation, "_normalize_focusables", visited.append)
    for widget in (grid._tiles[0], grid, grid):
        navigation._queue_maintenance(normalize=True, root=widget)
    navigation._run_deferred_maintenance()
    assert visited == [grid]
    navigation.stop()


def test_evdev_xbox_face_buttons_keep_x_and_y_semantics():
    ecodes = SimpleNamespace(
        EV_KEY=1,
        EV_ABS=3,
        BTN_SOUTH=304,
        BTN_EAST=305,
        BTN_NORTH=307,
        BTN_WEST=308,
        BTN_TL=310,
        BTN_TR=311,
        ABS_X=0,
        ABS_Y=1,
        ABS_RY=4,
        ABS_HAT0X=16,
        ABS_HAT0Y=17,
    )
    backend = EvdevGamepadBackend(SimpleNamespace(ecodes=ecodes))

    xbox_x = backend._map_event(SimpleNamespace(type=1, code=307, value=1))
    xbox_y = backend._map_event(SimpleNamespace(type=1, code=308, value=1))

    assert [item.action for item in xbox_x] == [ACTION_CONTEXT_X]
    assert [item.action for item in xbox_y] == [ACTION_CONTEXT_Y]


def test_evdev_poll_failure_disconnects_and_releases_held_axis(monkeypatch):
    class BrokenDevice:
        fd = 9

        def read(self):
            raise RuntimeError("malformed device event")

        def close(self):
            self.closed = True

    backend = EvdevGamepadBackend(SimpleNamespace(ecodes=SimpleNamespace()))
    device = BrokenDevice()
    backend._device = device
    backend._axis_actions = {"left_x": ACTION_RIGHT}
    monkeypatch.setattr(
        "apps.desktop.core.gamepad.select.select",
        lambda *_args: ([device.fd], [], []),
    )

    events = backend.poll(0)

    assert [(item.action, item.pressed) for item in events] == [(ACTION_RIGHT, False)]
    assert backend._device is None
    assert device.closed is True


def test_joystick_eof_disconnects_and_releases_held_axis(monkeypatch):
    backend = LinuxJoystickBackend()
    backend._fd = 11
    backend._axis_actions = {"left_x": ACTION_RIGHT}
    closed = []
    monkeypatch.setattr(
        "apps.desktop.core.gamepad.select.select",
        lambda *_args: ([11], [], []),
    )
    monkeypatch.setattr("apps.desktop.core.gamepad.os.read", lambda *_args: b"")
    monkeypatch.setattr("apps.desktop.core.gamepad.os.close", closed.append)

    events = backend.poll(0)

    assert [(item.action, item.pressed) for item in events] == [(ACTION_RIGHT, False)]
    assert backend._fd is None
    assert closed == [11]


def test_xbox_x_opens_numeric_keypad_for_focused_input(qtbot):
    host = QMainWindow()
    numeric = QLineEdit("3550")
    numeric.setValidator(QIntValidator(3000, 4200, numeric))
    host.setCentralWidget(numeric)
    host.resize(640, 360)
    qtbot.addWidget(host)
    host.show()
    navigation = GamepadNavigationController(host, start_worker=False)
    navigation.set_connected_for_testing(True, name="Xbox Wireless Controller")
    numeric.setFocus()
    QApplication.processEvents()

    navigation.dispatch_action(ACTION_CONTEXT_X)
    QApplication.processEvents()

    keypad = navigation._keypads.get(id(host))
    assert keypad is not None
    assert keypad.isVisible()
    assert keypad._target is numeric
    navigation.stop()


def test_unified_keypad_setting_opens_automatically_on_gamepad_focus(qtbot):
    host = QMainWindow()
    content = QWidget()
    layout = QVBoxLayout(content)
    button = QPushButton("Before")
    numeric = QLineEdit("3550")
    numeric.setValidator(QIntValidator(3000, 4200, numeric))
    layout.addWidget(button)
    layout.addWidget(numeric)
    host.setCentralWidget(content)
    host.resize(640, 360)
    qtbot.addWidget(host)
    host.show()
    navigation = GamepadNavigationController(host, start_worker=False)
    navigation.set_onscreen_keypad_enabled(True)
    navigation.set_onscreen_keypad_auto_show(True)
    navigation.set_connected_for_testing(True, name="Xbox Wireless Controller")
    button.setFocus()
    QApplication.processEvents()

    numeric.setFocus()
    QApplication.processEvents()

    keypad = navigation._keypads.get(id(host))
    assert keypad is not None
    assert keypad.isVisible()
    assert keypad._target is numeric
    navigation.stop()


def test_a_game_in_front_does_not_drive_this_window(qtbot, monkeypatch):
    """The controller is read from /dev/input and reaches a window in the back.

    With Hogwarts Legacy in front, every stick push walked this window's
    widgets and A pressed whatever button had the focus here.
    """
    _host, _combo, button, navigation = _navigation_host(qtbot)
    pressed = []
    button.clicked.connect(lambda: pressed.append(True))
    button.setFocus()
    QApplication.processEvents()
    monkeypatch.setattr(GamepadNavigationController, "_application_active", staticmethod(lambda: False))
    walked = []
    monkeypatch.setattr(navigation, "_focusable_widgets", lambda *args: walked.append(args) or [])

    navigation.dispatch_action(ACTION_ACCEPT)
    navigation.dispatch_action(ACTION_DOWN)
    QApplication.processEvents()

    assert pressed == [] and walked == []
    navigation.stop()


def test_paint_and_style_events_cost_the_filter_nothing(qtbot, monkeypatch):
    """A theme switch raises tens of thousands of these; none may walk parents."""
    host, _combo, button, navigation = _navigation_host(qtbot)
    walked = []
    monkeypatch.setattr(
        GamepadNavigationController, "_is_overlay_widget", staticmethod(lambda widget: walked.append(widget) or False)
    )
    for kind in (QEvent.Type.Paint, QEvent.Type.StyleChange, QEvent.Type.Polish, QEvent.Type.PaletteChange):
        navigation.eventFilter(button, QEvent(kind))
    assert walked == []
    navigation.eventFilter(button, QEvent(QEvent.Type.EnabledChange))
    assert walked == [button]
    navigation.stop()


def test_menu_opens_settings_and_view_folds_the_sidebar():
    """Menu (☰) is where a game keeps its options; View (⧉) folds the rail."""
    from apps.desktop.core.gamepad import (
        ACTION_OPEN_SETTINGS,
        ACTION_TOGGLE_SIDEBAR,
    )

    ecodes = SimpleNamespace(
        EV_KEY=1, EV_ABS=3, BTN_SOUTH=304, BTN_EAST=305, BTN_NORTH=307, BTN_WEST=308,
        BTN_TL=310, BTN_TR=311, BTN_SELECT=314, BTN_START=315,
        ABS_X=0, ABS_Y=1, ABS_RY=4, ABS_HAT0X=16, ABS_HAT0Y=17,
    )
    backend = EvdevGamepadBackend(SimpleNamespace(ecodes=ecodes))
    assert [i.action for i in backend._map_event(SimpleNamespace(type=1, code=315, value=1))] == [ACTION_OPEN_SETTINGS]
    assert [i.action for i in backend._map_event(SimpleNamespace(type=1, code=314, value=1))] == [ACTION_TOGGLE_SIDEBAR]
    joystick = LinuxJoystickBackend()
    assert [i.action for i in joystick._map_event(1, 7, 1)] == [ACTION_OPEN_SETTINGS]
    assert [i.action for i in joystick._map_event(1, 6, 1)] == [ACTION_TOGGLE_SIDEBAR]


def test_menu_pressed_inside_settings_closes_them(qtbot):
    from PyQt6.QtWidgets import QDialog

    from apps.desktop.core.gamepad import ACTION_OPEN_SETTINGS

    host, _combo, _button, navigation = _navigation_host(qtbot)
    opened = []
    host.gamepad_open_settings = lambda: opened.append(True)
    navigation.dispatch_action(ACTION_OPEN_SETTINGS)
    assert opened == [True]

    class FakeSettings(QDialog):
        gamepad_closes_with_menu = True

    dialog = FakeSettings(host)
    dialog.setModal(True)
    dialog.show()
    qtbot.waitUntil(lambda: QApplication.activeModalWidget() is dialog)
    navigation.dispatch_action(ACTION_OPEN_SETTINGS)
    qtbot.waitUntil(lambda: not dialog.isVisible())
    assert opened == [True]
    navigation.stop()


def test_steam_hidden_controllers_are_not_read():
    """Steam hides the physical pad from what it launches and feeds a virtual one."""
    from apps.desktop.core.gamepad import steam_allows_device

    steam = {"SDL_GAMECONTROLLER_IGNORE_DEVICES": "0x045e/0x0b12,0x28DE/0x1205"}
    assert not steam_allows_device(0x045E, 0x0B12, steam)
    assert steam_allows_device(0x28DE, 0x11FF, steam)
    assert steam_allows_device(0x045E, 0x0B12, {})
    only = {"SDL_GAMECONTROLLER_IGNORE_DEVICES_EXCEPT": "0x28de/0x11ff", **steam}
    assert steam_allows_device(0x28DE, 0x11FF, only)
    assert not steam_allows_device(0x054C, 0x0CE6, only)
    assert steam_allows_device(1, 2, {"SDL_GAMECONTROLLER_IGNORE_DEVICES": "junk,/,0xZZ/1"})


def test_the_bumpers_walk_the_modules_and_never_open_settings():
    """R1 past Firmware wraps to the Dashboard instead of opening a modal."""
    from apps.desktop.app import ControlCenterWindow

    keys = ("dashboard", "cpu", "gpu", "firmware", "settings")
    hidden = {"gpu"}
    buttons = {key: SimpleNamespace(isHidden=lambda key=key: key in hidden) for key in keys}
    visited = []
    window = SimpleNamespace(
        sidebar=SimpleNamespace(buttons=buttons),
        pages={key: object() for key in keys if key != "settings"},
        current_page_key="firmware",
        navigate=visited.append,
    )
    ControlCenterWindow.gamepad_cycle_section(window, 1)
    window.current_page_key = "dashboard"
    ControlCenterWindow.gamepad_cycle_section(window, -1)
    window.current_page_key = "cpu"
    ControlCenterWindow.gamepad_cycle_section(window, 1)
    assert visited == ["dashboard", "firmware", "firmware"]


def _js_node(root, name, key, abs_bits):
    caps = root / name / "device" / "capabilities"
    caps.mkdir(parents=True)
    (caps / "key").write_text(key + "\n")
    (caps / "abs").write_text(abs_bits + "\n")


def test_a_virtual_absolute_mouse_js_node_is_not_a_controller(tmp_path):
    """OpenLinkHub's five-button virtual mouse got a js node from joydev."""
    from apps.desktop.core.gamepad import _joystick_is_gamepad

    # BTN_LEFT..BTN_EXTRA (0x110-0x114), ABS_X + ABS_Y.
    _js_node(tmp_path, "js0", "1f0000 0 0 0 0", "3")
    # An Xbox-style pad: BTN_SOUTH, EAST, NORTH, WEST, TL, TR, SELECT, START,
    # MODE, THUMBL, THUMBR; sticks, triggers and the hat.
    _js_node(tmp_path, "js1", "7cdb000000000000 0 0 0 0", "3003f")
    assert not _joystick_is_gamepad("/dev/input/js0", tmp_path)
    assert _joystick_is_gamepad("/dev/input/js1", tmp_path)
    # Unreadable capabilities keep the old behaviour.
    assert _joystick_is_gamepad("/dev/input/js9", tmp_path)


def test_returning_to_page_restores_valid_focus_and_skips_disabled_controls(qtbot):
    from PyQt6.QtWidgets import QStackedWidget

    host, _, _, navigation = _navigation_host(qtbot)
    stack = QStackedWidget()
    host.setCentralWidget(stack)
    host.gamepad_focus_scope = stack.currentWidget
    first = QWidget()
    layout = QVBoxLayout(first)
    start = QPushButton("First")
    last = QPushButton("Last")
    layout.addWidget(start)
    layout.addWidget(last)
    other = QPushButton("Other")
    stack.addWidget(first)
    stack.addWidget(other)
    QApplication.processEvents()
    last.setFocus()
    stack.setCurrentWidget(other)
    other.setFocus()
    stack.setCurrentWidget(first)
    start.clearFocus()
    last.clearFocus()
    navigation.focus_current_scope()
    assert QApplication.focusWidget() is last
    stack.setCurrentWidget(other)
    last.setEnabled(False)
    stack.setCurrentWidget(first)
    navigation.focus_current_scope()
    assert QApplication.focusWidget() is start
    navigation.stop()


def test_direction_at_horizontal_edge_does_not_jump_down_a_row(qtbot):
    host, _, button, navigation = _navigation_host(qtbot)
    button.setFocus()
    navigation.dispatch_action(ACTION_RIGHT)
    assert QApplication.focusWidget() is button
    navigation.stop()
