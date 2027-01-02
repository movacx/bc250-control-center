from __future__ import annotations

import logging
import os
import shlex
import time
from collections.abc import MutableMapping
from pathlib import Path
from typing import TYPE_CHECKING

from bc250cc.application.system import accessory_rows
from PyQt6.QtCore import Qt, QThread, QThreadPool, QTimer, pyqtSignal
from PyQt6.QtGui import QIcon, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QMainWindow,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .components.async_tools import BackgroundExecutor, pending_background_tasks
from .components.density import MANAGED_PROPERTY, apply_layout_density
from .components.modal_scrim import ModalScrim
from .components.release_welcome_dialog import (
    ReleaseWelcomeDialog,
    mark_release_welcome_done,
    release_welcome_pending,
)
from .components.sidebar import Sidebar
from .components.widgets import InfoDialog
from .console import ConsoleBeacon, ConsoleHost, ConsolePanel
from .core.alerts import SmartAlertMonitor
from .core.diagnostic_history import record_terminal_failure
from .core.gamepad import GamepadNavigationController
from .core.preferences import UiPreferences
from .core.state import state_cache_for
from .core.temperature_unit import (
    load_temperature_unit,
    set_temperature_unit,
    temperature_unit,
    temperature_unit_notifier,
)
from .core.workflow_watch import WorkflowCompletionWatcher
from .i18n import (
    current_language,
    localize_top_levels,
    localize_widget_tree,
    normalize_language,
    set_language,
    tr,
    tr_format,
)
from .onboarding import (
    PERFORMANCE_VIEWS_FEATURE,
    UPSCALING_FEATURE,
    TourGuide,
    WelcomeOverlay,
    feature_stops,
    first_run_pending,
    introduced_features,
    mark_features_introduced,
    mark_first_run_done,
    tour_stops,
)
from .theme import (
    application_stylesheet,
    apply_tooltip_palette,
    configure_theme,
    mode_of,
)

if TYPE_CHECKING:
    from .pages.settings import SettingsDialog


logger = logging.getLogger(__name__)


def _ui_perf_enabled() -> bool:
    return str(os.environ.get("BC250_UI_PERF", "")).strip().lower() in {"1", "true", "yes", "on"}


def _is_steamos_gamemode_session() -> bool:
    markers = {
        str(os.environ.get("XDG_CURRENT_DESKTOP", "")).strip().lower(),
        str(os.environ.get("XDG_SESSION_DESKTOP", "")).strip().lower(),
        str(os.environ.get("DESKTOP_SESSION", "")).strip().lower(),
    }
    if any("gamescope" in value for value in markers if value):
        return True
    if str(os.environ.get("GAMESCOPE_WAYLAND_DISPLAY", "")).strip():
        return True
    if str(os.environ.get("SteamGamepadUI", "")).strip() == "1":
        return True
    if str(os.environ.get("SteamTenfoot", "")).strip() == "1":
        return True
    return False


#: How long the scale choice must hold still before the window is re-laid out.
SCALE_SETTLE_MS = 250


class _LazyPagesMapping(MutableMapping):
    """Instantiates non-dashboard pages on first access instead of at startup."""

    def __init__(self, initial: dict[str, QWidget], factories: dict[str, object], *, on_create=None) -> None:
        self._loaded: dict[str, QWidget] = dict(initial)
        self._factories = dict(factories)
        self._order = tuple(dict.fromkeys((*initial.keys(), *factories.keys())))
        self._on_create = on_create

    def loaded_values(self) -> tuple[QWidget, ...]:
        return tuple(self._loaded.values())

    def loaded_keys(self) -> tuple[str, ...]:
        return tuple(self._loaded.keys())

    def __getitem__(self, key: str) -> QWidget:
        if key in self._loaded:
            return self._loaded[key]
        factory = self._factories.get(key)
        if factory is None:
            raise KeyError(key)
        page = factory()
        self._loaded[key] = page
        if self._on_create is not None:
            self._on_create(key, page)
        return page

    def __setitem__(self, key: str, value: QWidget) -> None:
        self._loaded[key] = value
        if key not in self._order:
            self._order = (*self._order, key)

    def __delitem__(self, key: str) -> None:
        self._loaded.pop(key, None)
        self._factories.pop(key, None)

    def __iter__(self):
        return iter(self._order)

    def __len__(self) -> int:
        return len(self._order)

    def __contains__(self, key: object) -> bool:
        return key in self._loaded or key in self._factories


class ControlCenterWindow(QMainWindow):
    """Definitive BC250 interface backed by the application controller."""

    #: A background read found a new HelixSR or OptiScaler Client release
    #: list; emitted from that thread, handled on this one.
    _release_lists_changed = pyqtSignal()

    # How long a close request will wait for work it did not start itself, and
    # how long the final drain blocks once the window has decided to go.  Both
    # are generous next to a normal refresh (tens of milliseconds) and short
    # enough that a wedged backend cannot hold the window open.
    BACKGROUND_WAIT_MS = 4000
    BACKGROUND_DRAIN_MS = 3000

    @property
    def cpu_page(self):
        return self.pages["cpu"]

    @property
    def gpu_page(self):
        return self.pages["gpu"]

    @property
    def extras_page(self):
        return self.pages["extras"]

    @property
    def cu_page(self):
        return self.pages["cu"]

    @property
    def fans_page(self):
        return self.pages["fans"]

    @property
    def processes_page(self):
        return self.pages["processes"]

    @property
    def performance_page(self):
        return self.pages["performance"]

    @property
    def blackbox_page(self):
        return self.pages["black_box"]

    @property
    def remote_page(self):
        return self.pages["remote"]

    @property
    def firmware_page(self):
        return self.pages["firmware"]

    def _on_lazy_page_created(self, _key: str, page: QWidget) -> None:
        if hasattr(self, "stack"):
            self.stack.addWidget(page)
        apply_layout_density(page)
        setter = getattr(page, "set_detailed_diagnostics", None)
        if callable(setter) and hasattr(self, "preferences"):
            setter(self.preferences.bool_value("settings/detailed_diagnostics", False))
        if current_language() != "en":
            localize_widget_tree(page)
            retranslate_dynamic_copy = getattr(page, "retranslate_dynamic_copy", None)
            if callable(retranslate_dynamic_copy):
                retranslate_dynamic_copy()

    def __init__(self, controller, *, settings_service=None, activity_service=None):
        super().__init__()
        self.controller = controller
        self.settings_service = settings_service
        self.activity_service = activity_service
        self.preferences = UiPreferences()
        self.settings = self.preferences.settings
        migration = self.preferences.initialize()
        # The terminal theme is laid over the palette from the first restyle on.
        from . import theme as _theme_module

        saved_terminal = str(self.settings.value("settings/console_theme", "app") or "app")
        _theme_module.TERMINAL_THEME = saved_terminal if saved_terminal in _theme_module.TERMINAL_THEMES else "app"
        self._background = BackgroundExecutor(self)
        self._state_cache = state_cache_for(
            controller,
            activity_service=activity_service,
            settings_service=settings_service,
        )
        self._gamemode_session = _is_steamos_gamemode_session()
        self._missing_backend_language = migration.missing_backend_language
        self._missing_backend_appearance = migration.missing_backend_appearance
        self._apply_language(str(self.settings.value("settings/language", "auto")), persist=False)
        # °C or °F, for display only; the pages redraw when it changes.
        load_temperature_unit(self.settings)
        temperature_unit_notifier().changed.connect(self._apply_temperature_unit)
        self._building_interface = True
        self._apply_appearance(
            str(self.settings.value("settings/appearance", "system")),
            str(self.settings.value("settings/accent", "blue")),
            str(self.settings.value("settings/density", "comfortable")),
            persist=False,
        )

        self.setWindowTitle("BC250 Control Center")
        app_icon = Path(__file__).resolve().parents[2] / "assets" / "icons" / "bc250-control-center.png"
        if app_icon.exists():
            self.setWindowIcon(QIcon(str(app_icon)))
        available = self.screen().availableGeometry()
        self.resize(min(1460, available.width()), min(880, available.height()))
        # 720×520 is the smallest useful shell. Below this point the pages still
        # remain intact through vertical scrolling, while the desktop window
        # manager retains a realistic resize target.
        self.setMinimumSize(720, 520)
        if self._gamemode_session:
            self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)

        root = QWidget()
        root.setObjectName("ApplicationRoot")
        layout = QHBoxLayout(root)
        self.root_layout = layout
        # Its margins already follow the density (see resizeEvent).
        layout.setProperty(MANAGED_PROPERTY, True)
        if self._gamemode_session:
            layout.setContentsMargins(8, 8, 8, 8)
            layout.setSpacing(10)
        else:
            layout.setContentsMargins(16, 16, 16, 16)
            layout.setSpacing(16)

        # The shell stacks the pages over the console, so the console spans the
        # full width the way a docked terminal does and the pages give up only
        # the height it actually occupies.
        shell = QWidget()
        shell.setObjectName("ApplicationShell")
        shell_layout = QVBoxLayout(shell)
        shell_layout.setContentsMargins(0, 0, 0, 0)
        shell_layout.setSpacing(0)
        shell_layout.addWidget(root, 1)
        self.setCentralWidget(shell)

        # Every page uses an 8 px top inset before its first visible card.
        # The sidebar and page cards share the same top alignment.
        self.sidebar_host = QWidget()
        self.sidebar_host.setObjectName("SidebarHost")
        self.sidebar_host.setMinimumWidth(0)
        self.sidebar_host.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        sidebar_layout = QVBoxLayout(self.sidebar_host)
        sidebar_layout.setProperty(MANAGED_PROPERTY, True)
        sidebar_layout.setContentsMargins(0, 0 if self._gamemode_session else 8, 0, 0)
        sidebar_layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.navigation_requested.connect(self.navigate)
        collapsed = self.preferences.bool_value("sidebar_collapsed", False)
        self._sidebar_user_collapsed = collapsed
        self._sidebar_auto_collapsed = False
        self._sidebar_change_is_automatic = False
        self.sidebar.set_collapsed(collapsed)
        self.sidebar.collapsed_changed.connect(self._save_sidebar_state)
        sidebar_layout.addWidget(self.sidebar)
        layout.addWidget(self.sidebar_host)

        # Import only Dashboard at startup; all other pages are imported & built
        # on first navigation so unused Qt trees/charts consume zero RAM.
        from .pages.dashboard import DashboardPage

        self.stack = QStackedWidget()
        self.stack.setMinimumSize(0, 0)
        self.stack.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.dashboard = DashboardPage(controller, preferences=self.preferences)
        self.stack.addWidget(self.dashboard)
        self.settings_dialog: SettingsDialog | None = None
        self.current_page_key = "dashboard"
        self._gamepad_navigation_history: list[str] = []
        self._gamepad_suppress_history = False

        def _make_cpu():
            from .pages.cpu_smu import CpuSmuPage
            page = CpuSmuPage(controller, activity_service=activity_service, settings_service=settings_service)
            page.prepare_dependencies_requested.connect(lambda: self._dashboard_action("prepare_dependencies"))
            return page

        def _make_gpu():
            from .pages.gpu_governor import GpuGovernorPage
            page = GpuGovernorPage(controller, settings_service=settings_service)
            if hasattr(self, "workflow_watch"):
                page.operation_busy_changed.connect(lambda busy: None if busy else self._tools_changed())
            return page

        def _make_memory():
            from .pages.additional_settings import AdditionalSettingsPage
            page = AdditionalSettingsPage(memory_only=True, state_feed=lambda active: self.dashboard.feed_state(active))
            self.dashboard.state_applied.connect(page.apply_state)
            page.apply_state(self.dashboard.state)
            page.dependency_action_requested.connect(self._dashboard_dependency_action)
            page.driver_support_requested.connect(self._dashboard_driver_support)
            return page

        def _make_extras():
            from .pages.additional_settings import AdditionalSettingsPage
            page = AdditionalSettingsPage(state_feed=lambda active: self.dashboard.feed_state(active))
            self.dashboard.state_applied.connect(page.apply_state)
            page.apply_state(self.dashboard.state)
            page.dependency_action_requested.connect(self._dashboard_dependency_action)
            page.driver_support_requested.connect(self._dashboard_driver_support)
            page.panel.tab_selected.connect(self._preparation_tab_opened)
            return page

        def _make_cu():
            from .pages.compute_units import ComputeUnitsPage
            return ComputeUnitsPage(controller, activity_service=activity_service)

        def _make_performance():
            from .pages.performance import PerformancePage
            return PerformancePage(controller)

        def _make_fans():
            from .pages.fans import FansPage
            page = FansPage(controller, activity_service=activity_service, settings_service=settings_service)
            page.settings_requested.connect(self._open_settings_dialog)
            return page

        def _make_processes():
            from .pages.processes import ProcessesPage
            return ProcessesPage(controller, activity_service=activity_service)

        def _make_blackbox():
            from .pages.blackbox import BlackBoxPage
            return BlackBoxPage(controller)

        def _make_remote():
            from .pages.remote_access import RemoteAccessPage
            page = RemoteAccessPage()
            page.hardware = controller
            return page

        def _make_firmware():
            from .pages.firmware import FirmwarePage
            return FirmwarePage(controller, console=self.console)

        self.pages = _LazyPagesMapping(
            {"dashboard": self.dashboard},
            {
                "cpu": _make_cpu,
                "gpu": _make_gpu,
                "memory": _make_memory,
                "extras": _make_extras,
                "cu": _make_cu,
                "performance": _make_performance,
                "fans": _make_fans,
                "processes": _make_processes,
                "black_box": _make_blackbox,
                "remote": _make_remote,
                "firmware": _make_firmware,
            },
            on_create=self._on_lazy_page_created,
        )
        self.dashboard.module_requested.connect(self.navigate)
        self.dashboard.action_requested.connect(self._dashboard_action)
        self.dashboard.dependency_action_requested.connect(
            self._dashboard_dependency_action
        )
        self.dashboard.driver_support_requested.connect(
            self._dashboard_driver_support
        )
        self.dashboard.update_requested.connect(self.open_update_dialog)
        layout.addWidget(self.stack, 1)

        self._build_console(shell_layout)
        # Installers and removals run in a terminal and return at once. Watch
        # for the end of each one so what they changed shows up then, not on
        # the next poll through two caches.
        self.workflow_watch = WorkflowCompletionWatcher(self)
        self.workflow_watch.finished.connect(self._workflow_finished)
        if "gpu" in self.pages.loaded_keys():
            self.gpu_page.operation_busy_changed.connect(
                lambda busy: None if busy else self._tools_changed()
            )
        # Back from OptiScaler Client, Steam or a file manager: what they
        # changed shows at once instead of on the next poll.
        app = QApplication.instance()
        if app is not None:
            app.applicationStateChanged.connect(self._application_state_changed)
        self.workflow_watch.install()
        if getattr(self, "console", None) is not None:
            self.console.workflow_log_finished.connect(self.workflow_watch.embedded_finished)
        # Dims the window behind every modal dialog, so a white dialog over
        # white cards reads as the question it is (see modal_scrim.py).
        self.modal_scrim = ModalScrim(self)
        self._density_timer = QTimer(self)
        self._density_timer.setSingleShot(True)
        self._density_timer.setInterval(140)
        self._density_timer.timeout.connect(self._sync_current_page_layout)
        self._navigation_timer = QTimer(self)
        self._navigation_timer.setSingleShot(True)
        self._navigation_timer.timeout.connect(self._finish_navigation)

        self.gamepad = GamepadNavigationController(self)
        self._follow_controller_into_the_console()
        self.alert_monitor = SmartAlertMonitor(
            controller,
            self.settings,
            activity_service=activity_service,
            parent=self,
        )
        self.alert_monitor.alert_triggered.connect(self._show_safety_alert)
        self._gamepad_navigation_enabled = self.preferences.bool_value("settings/gamepad_navigation", False)
        keypad_enabled = self.preferences.bool_value("settings/gamepad_onscreen_keypad", True)
        self.gamepad.set_onscreen_keypad_enabled(keypad_enabled)
        self.gamepad.set_onscreen_keypad_auto_show(keypad_enabled)
        self._set_detailed_diagnostics(self.preferences.bool_value("settings/detailed_diagnostics", False))
        self._set_gddr6_manual_override(
            self.preferences.bool_value("settings/gddr6_manual_override", False)
        )
        self._set_vrm_manual(self.preferences.bool_value("settings/vrm_manual", False))
        if current_language() != "en":
            self._retranslate_interface()
        self._restore_start_page()
        self._migrate_backend_preferences_async()
        self._set_gamepad_navigation_enabled(self._gamepad_navigation_enabled)
        self.welcome: WelcomeOverlay | None = None
        self.tour: TourGuide | None = None
        self._first_run_pending = first_run_pending(self.settings)
        self._release_welcome_pending = release_welcome_pending(self.settings)
        # Everything built after the first appearance pass (the sidebar, the
        # pages, the console) joins the chosen density here.
        apply_layout_density(self)
        self._building_interface = False
        self.setStyleSheet(application_stylesheet())

    def _build_console(self, shell_layout) -> None:
        """Attach the in-application terminal and offer it to the repositories.

        Every workflow keeps writing the same log and status files, so nothing
        that waits on a terminal result changes. When the console declines a
        workflow — because one is already running, or because the user turned
        it off — the repositories fall back to the desktop terminal emulators
        exactly as before.
        """
        self.console: ConsolePanel | None = None
        self.console_host: ConsoleHost | None = None
        try:
            panel = ConsolePanel(self)
        except Exception:
            logger.exception("The embedded console could not be created")
            return
        shell_layout.addWidget(panel)
        # Game Mode runs on a handheld panel where 280 px is a third of the
        # screen; the console still has to leave the page it covers usable.
        default_height = 200 if self._gamemode_session else 280
        panel.set_panel_height(self.preferences.int_value("console/height", default_height))
        # Off unless chosen: the output stays readable until the user closes it.
        panel.set_auto_hide(self.preferences.bool_value("settings/console_auto_hide", False))
        panel.external_terminal_requested.connect(self._open_workflow_in_terminal)
        panel.visibility_changed.connect(self._console_visibility_changed)
        self.console = panel

        # The way back to a console the user hid mid-workflow. It floats over
        # every page rather than living in one, so hiding the panel is no
        # longer a one-way door.
        self.console_beacon = ConsoleBeacon(self)
        self.console_beacon.clicked.connect(self._show_running_console)
        self._console_open = False
        panel.visibility_changed.connect(self._on_console_visibility)
        panel.workflow_finished.connect(lambda _code: self._sync_console_beacon())
        panel.workflow_started.connect(self._sync_console_beacon)
        panel.running_count_changed.connect(self.console_beacon.set_count)

        host = ConsoleHost(panel, self)
        host.set_enabled(self.preferences.bool_value("settings/embedded_terminal", True))
        host.install()
        self.console_host = host

        # F4 shows and hides the console the way it does Dolphin's terminal
        # panel. A window shortcut, so it works with the keyboard inside the
        # terminal grid too: the grid does not claim F4 as a shortcut
        # override, so Qt offers it to this shortcut before the key reaches
        # the shell.
        self.console_shortcut = QShortcut(QKeySequence(Qt.Key.Key_F4), self)
        self.console_shortcut.setContext(Qt.ShortcutContext.WindowShortcut)
        self.console_shortcut.activated.connect(self.toggle_console)

    def toggle_console(self) -> None:
        """F4: show or hide the embedded console."""
        console = getattr(self, "console", None)
        host = getattr(self, "console_host", None)
        if console is None or (host is not None and not host.enabled):
            return
        # The first-run panel and the tour own the screen while they are up.
        if self.is_presenting_overlay():
            return
        was_shown = console.shown
        console.toggle()
        if was_shown:
            # The grid keeps keyboard focus while it slides away; hand it back
            # to the page, the way Dolphin returns it to the file view.
            page = self.stack.currentWidget() if hasattr(self, "stack") else None
            if page is not None:
                page.setFocus(Qt.FocusReason.ShortcutFocusReason)
        self._sync_console_beacon()

    def _follow_controller_into_the_console(self) -> None:
        """Tell the console whether a controller is driving.

        The console is built before the navigation controller, because the
        pages it serves are built before both. So the connection is made here,
        after the controller exists, and primed with the current answer — a
        controller that was already plugged in when the window opened emits
        nothing to announce itself.
        """
        console = getattr(self, "console", None)
        if console is None:
            return
        self.gamepad.connection_changed.connect(
            lambda connected, _name: console.set_gamepad_present(connected)
        )
        console.set_gamepad_present(self.gamepad.connected)

    def _on_console_visibility(self, visible: bool) -> None:
        """Track the panel's intent, not its current animated height.

        ``is_open`` reads the widget's live height, and the slide is an
        animation: asking it the moment the signal fires still returns the
        height it is travelling away from, which had the beacon showing while
        the console was open and hiding the moment it closed.
        """
        self._console_open = bool(visible)
        self._sync_console_beacon()

    def _show_running_console(self) -> None:
        """Bring the hidden workflow back on screen."""
        if self.console is not None:
            self.console.slide_in()
        self._sync_console_beacon()

    def _sync_console_beacon(self) -> None:
        """Visible only while there is something to come back to."""
        beacon = getattr(self, "console_beacon", None)
        console = getattr(self, "console", None)
        if beacon is None:
            return
        if console is None:
            beacon.set_active(False)
            return
        beacon.set_active(bool(console.busy) and not self._console_open)
        beacon.set_count(console.running_count())

    def _console_visibility_changed(self, visible: bool) -> None:
        if not visible and self.console is not None:
            self.preferences.settings.setValue("console/height", self.console.panel_height())

    def set_embedded_terminal_enabled(self, enabled: bool) -> None:
        """Live switch between the docked console and a terminal window."""
        self.preferences.settings.setValue("settings/embedded_terminal", bool(enabled))
        if self.console_host is not None:
            self.console_host.set_enabled(bool(enabled))
        if not enabled and self.console is not None and not self.console.busy:
            self.console.slide_out()

    def set_console_auto_hide(self, enabled: bool) -> None:
        self.preferences.settings.setValue("settings/console_auto_hide", bool(enabled))
        if self.console is not None:
            self.console.set_auto_hide(bool(enabled))

    def _open_workflow_in_terminal(self, launch_path: str) -> None:
        """Re-open the running workflow's script in a real terminal window."""
        from bc250cc.infrastructure.terminal.terminal_plan import terminal_candidates
        from bc250cc.infrastructure.terminal.terminal_repository import (
            TerminalRepository,
        )

        if not launch_path:
            return
        candidates = terminal_candidates(
            f"exec bash {shlex.quote(launch_path)}",
            "BC250 Control Center",
            terminal_env=os.environ.get("TERMINAL", ""),
            home=Path.home(),
        )
        terminal, _pid, _errors = TerminalRepository._launch_terminal_candidates(candidates)
        if not terminal:
            self._show_safety_alert(
                tr("Open terminal"),
                tr_format(
                    "No graphical terminal was found. Run it manually with: bash {path}",
                    path=launch_path,
                ),
                "warning",
            )

    def showEvent(self, event) -> None:  # noqa: N802 - Qt API name
        """Synchronize the active page after the window manager places it.

        KDE and some other Linux window managers can apply a restored or
        maximized geometry immediately after ``show()``.  Child scroll-area
        viewports settle one layout pass later, so perform one immediate and
        one short delayed synchronization.  The layout already starts in its
        desktop form, therefore these passes do not introduce a visible jump;
        they only prevent a stale compact mode from surviving first paint.
        """

        super().showEvent(event)
        if self._gamemode_session:
            QTimer.singleShot(0, self._apply_gamemode_window_mode)
        QTimer.singleShot(0, self._sync_current_page_layout)
        QTimer.singleShot(80, self._sync_current_page_layout)
        # getattr, because a window can be shown before this constructor has
        # run — a bare subclass in a test, or a shutdown path that only needs
        # the shell — and a missing attribute here would be an exception
        # raised inside a Qt event handler.
        if getattr(self, "_first_run_pending", False):
            # After the layout passes above, not before: the welcome screen is
            # a portrait of the window behind it, and a window that has not
            # been laid out yet has nothing to photograph.
            self._first_run_pending = False
            QTimer.singleShot(140, self.open_welcome)
        elif getattr(self, "_release_welcome_pending", False):
            self._release_welcome_pending = False
            QTimer.singleShot(260, self.open_release_welcome)

    def _apply_gamemode_window_mode(self) -> None:
        if not self._gamemode_session:
            return
        screen = self.screen()
        if screen is None and self.windowHandle() is not None:
            screen = self.windowHandle().screen()
        if screen is not None:
            geometry = screen.availableGeometry()
            self.setGeometry(geometry)
        if not self.isFullScreen():
            self.showFullScreen()

    def _sync_current_page_layout(self) -> None:
        if not hasattr(self, "stack"):
            return
        page = self.stack.currentWidget()
        if page is None:
            return
        reflow = getattr(page, "_reflow", None)
        if callable(reflow):
            width = max(1, page.contentsRect().width())
            reflow(width)
        # A reflow may have set margins from code again; Compact re-tightens
        # them. In Comfortable this only undoes an earlier compact pass.
        apply_layout_density(page)
        page.updateGeometry()

    def _migrate_backend_preferences_async(self) -> None:
        if not (self._missing_backend_language or self._missing_backend_appearance):
            return

        def success(payload: object) -> None:
            local = payload if isinstance(payload, dict) else {}
            if self._missing_backend_language:
                language = normalize_language(local.get("idioma", "auto"))
                self.settings.setValue("settings/language", language)
                self._apply_language(language, persist=False)
                self._missing_backend_language = False
            if self._missing_backend_appearance:
                old_theme = str(local.get("tema", "system")).strip().lower()
                mode = old_theme if old_theme in {"light", "dark"} else "system"
                self.settings.setValue("settings/appearance", mode)
                self._apply_appearance(
                    mode,
                    str(self.settings.value("settings/accent", "blue")),
                    str(self.settings.value("settings/density", "comfortable")),
                    persist=False,
                )
                self._missing_backend_appearance = False

        self._background.start(
            "settings-migration",
            self._state_cache.config,
            success,
        )

    def _save_backend_preference(self, key: str, value: object) -> None:
        def operation() -> object:
            if self.settings_service is None:
                raise RuntimeError("Desktop requires a settings service to save preferences")
            self.settings_service.save_local_config({key: value})
            return True

        self._background.start(
            f"save-preference:{key}",
            operation,
            lambda _result: self._state_cache.invalidate("config"),
        )

    def _system_theme(self) -> str:
        app = QApplication.instance()
        if app is None:
            return "light"
        try:
            scheme = app.styleHints().colorScheme()
            if scheme == Qt.ColorScheme.Dark:
                return "dark"
            if scheme == Qt.ColorScheme.Light:
                return "light"
        except (AttributeError, RuntimeError):
            logger.debug("Qt did not expose the current platform color scheme", exc_info=True)
        try:
            return "dark" if app.palette().window().color().lightness() < 128 else "light"
        except Exception:
            return "light"

    # ------------------------------------------------------- first run

    def is_presenting_overlay(self) -> bool:
        """Whether something is covering the shell and must stay on top.

        Widgets that float themselves against a control — the update bubble —
        are children of this window too, and nothing in Qt stops them being
        drawn over a panel that is meant to be the only thing on screen. They
        ask this and wait.
        """
        welcome = getattr(self, "welcome", None)
        if welcome is not None and welcome.isVisible():
            return True
        tour = getattr(self, "tour", None)
        return tour is not None and tour.running


    def open_welcome(self) -> None:
        """Raise the first-run panel over the shell it is configuring."""
        if self.welcome is not None and self.welcome.isVisible():
            return
        shell = self.centralWidget()
        overlay = WelcomeOverlay(
            self,
            language=str(self.settings.value("settings/language", "auto")),
            mode=str(self.settings.value("settings/appearance", "system")),
            accent=str(self.settings.value("settings/accent", "blue")),
            density=str(self.settings.value("settings/density", "comfortable")),
            collapsed=self.sidebar.collapsed,
            gamepad_enabled=self._gamepad_navigation_enabled,
            system_mode=self._system_theme(),
            style=self.preferences.style(),
            scale=self.preferences.scale(),
            terminal_theme=str(self.settings.value("settings/console_theme", "app") or "app"),
            temperature_unit=temperature_unit(),
        )
        overlay.temperature_unit_chosen.connect(self._welcome_temperature_unit)
        overlay.terminal_theme_chosen.connect(self._welcome_terminal_theme)
        overlay.language_chosen.connect(self._welcome_language)
        # Live, behind the panel: the shell is restyled as the options are
        # picked, coalesced so a palette switch (style and accent together)
        # or a run of scale steps repaints once.
        overlay.appearance_chosen.connect(self._queue_appearance)
        overlay.style_chosen.connect(self._welcome_style)
        overlay.scale_chosen.connect(self._welcome_scale)
        overlay.gamepad_chosen.connect(self._welcome_gamepad)
        overlay.sidebar_chosen.connect(self._welcome_sidebar)
        overlay.prepare_requested.connect(self._welcome_prepare)
        overlay.dependencies_reached.connect(self._welcome_tools_probe)
        overlay.preparation_completed.connect(self._welcome_tools_probe)
        overlay.finished.connect(self._welcome_finished)
        overlay.setGeometry(self.rect())
        self._clear_floating_widgets()
        self.welcome = overlay
        # Keep keyboard focus away from hardware controls during setup.
        if shell is not None:
            shell.setEnabled(False)
        overlay.reveal()

    def _clear_floating_widgets(self) -> None:
        """Take down anything already floating over the shell.

        The update bubble places itself against a control and stays there. It
        asks before appearing while a panel is up, but one that was already on
        screen when the panel opened has to be told.
        """
        for page in getattr(self, "pages", {}).values():
            dismiss = getattr(page, "dismiss_floating_callout", None)
            if callable(dismiss):
                dismiss()

    def _welcome_language(self, language: str) -> None:
        self._apply_language(language)
        if self.welcome is not None:
            self.welcome.retranslate()

    def _welcome_temperature_unit(self, unit: str) -> None:
        set_temperature_unit(unit, self.settings)

    def _apply_style(self, style: str) -> None:
        """Store the style and repaint with it, keeping theme and accent."""
        self.settings.setValue("settings/style", self.preferences.normalize_style(style))
        self._apply_saved_appearance()

    def _apply_saved_appearance(self) -> None:
        self._apply_appearance(
            str(self.settings.value("settings/appearance", "system")),
            str(self.settings.value("settings/accent", "blue")),
            str(self.settings.value("settings/density", "comfortable")),
            persist=False,
        )

    def _welcome_style(self, style: str) -> None:
        self.settings.setValue("settings/style", self.preferences.normalize_style(style))
        self._queue_saved_appearance()

    def _welcome_scale(self, scale: int) -> None:
        self.settings.setValue("settings/scale", self._normalized_scale(scale))
        self._queue_saved_appearance()
        # A new size re-lays out every widget (about 1.5 s here, all of it
        # inside Qt), so wait for the wheel or the arrow keys to settle.
        self._appearance_timer.start(SCALE_SETTLE_MS)

    def _welcome_terminal_theme(self, key: str) -> None:
        self.settings.setValue("settings/console_theme", key)
        self._set_console_theme(key)

    def _set_console_theme(self, key: str) -> None:
        """A new terminal theme: the console colours, then a restyle to show them."""
        from . import theme as theme_module

        theme_module.set_terminal_theme(key)
        self._applied_appearance = None
        self._queue_saved_appearance()

    def _queue_saved_appearance(self) -> None:
        pending = getattr(self, "_pending_appearance", None)
        if pending is None:
            pending = (
                str(self.settings.value("settings/appearance", "system")),
                str(self.settings.value("settings/accent", "blue")),
                str(self.settings.value("settings/density", "comfortable")),
            )
        self._queue_appearance(*pending)

    def _welcome_gamepad(self, enabled: bool) -> None:
        self.settings.setValue("settings/gamepad_navigation", "true" if enabled else "false")
        self._set_gamepad_navigation_enabled(enabled)

    def _welcome_sidebar(self, collapsed: bool) -> None:
        self.sidebar.set_collapsed(bool(collapsed))

    def _welcome_prepare(self) -> None:
        """Install the chosen components in the panel's own terminal.

        The work goes through the same call the dashboard uses; only the
        console it lands in changes. Pointing a host at the panel's terminal
        is the whole trick — there is no second way to start privileged work,
        and so no second place where the rules could drift.
        """
        overlay = self.welcome
        if overlay is None or overlay.preparing:
            return
        components = set(overlay.selected_components())
        if not components:
            return
        host = ConsoleHost(
            overlay.console, self,
            panel_for_launch=lambda: overlay.console if self.welcome is overlay else self.console,
        )
        host.install()

        def restore() -> None:
            host.uninstall()
            if self.console_host is not None:
                self.console_host.install()

        def prepare() -> None:
            self.controller.instalar_dependencias_bc250(
                governor_preference=str(
                    self.settings.value("settings/gpu_governor", "auto")
                ),
                include_pwm="fan_pwm" in components,
                components=components,
            )

        def finished(_result) -> None:
            restore()
            if overlay is self.welcome and overlay.preparation_launch_pending:
                # The call returned without a terminal ever opening. Say so
                # where the output would have been, rather than leaving a
                # button that looks like it did nothing.
                overlay.preparation_failed(tr("No workflow was started."))

        def failed(message: str) -> None:
            # A governor already running is the common one: the backend
            # refuses rather than stopping it behind the user's back, and
            # that decision belongs on the dashboard where it is explained.
            restore()
            if overlay is self.welcome:
                overlay.preparation_failed(str(message))

        overlay.preparation_starting()
        self._background.start(
            "first-run-dependencies", prepare, on_success=finished, on_error=failed
        )

    def _welcome_tools_probe(self) -> None:
        """Ask what is already installed, so the panel stops offering it."""
        overlay = self.welcome
        if overlay is None:
            return

        def read():
            return self.controller.estado_herramientas_bc250()

        def apply(result) -> None:
            if overlay is not self.welcome:
                return
            state = dict(result or {}) if isinstance(result, dict) else {}
            installed = {
                key for key, value in state.items()
                if isinstance(value, dict) and value.get("installed")
            }
            installed.update(
                key for key, value in (state.get("prepare_components") or {}).items()
                if isinstance(value, dict) and value.get("installed")
            )
            overlay.mark_installed_components(installed)

        self._background.start("first-run-tools", read, on_success=apply)

    def _welcome_finished(self, wants_tour: bool) -> None:
        overlay, self.welcome = self.welcome, None
        shell = self.centralWidget()
        if shell is not None:
            shell.setEnabled(True)
        if overlay is not None:
            if overlay.console.busy and self.console is not None:
                # A package manager halfway through outlives the panel that
                # started it: the docked console adopts the session and the
                # floating button appears for it like any other workflow.
                transcript = overlay.console.view.screen.full_text()
                self.console.adopt_session(
                    overlay.console.release_session(),
                    title=tr("Prepare BC250 system"),
                    transcript=transcript,
                )
            overlay.hide()
            overlay.deleteLater()
            self._apply_saved_appearance()
        mark_first_run_done(self.settings)
        if wants_tour:
            self.start_tour()
        else:
            self.dashboard.announce_pending_attention()
            if getattr(self, "_release_welcome_pending", False):
                self._release_welcome_pending = False
                QTimer.singleShot(200, self.open_release_welcome)

    def open_release_welcome(self) -> None:
        """Show the one-time release announcement dialog."""

        def _update_decky() -> None:
            for nav in ("_navigate_to_page", "show_page", "_show_page"):
                fn = getattr(self, nav, None)
                if callable(fn):
                    try:
                        fn("gpu")
                    except Exception:
                        pass
                    break
            gpu_page = getattr(self, "gpu", None)
            handler = getattr(gpu_page, "_handle_quick_access_action", None) or getattr(
                getattr(gpu_page, "state", None), "run_quick_access_action", None
            )
            if callable(handler):
                handler("quick_access_plugin")

        def _suggest_idea() -> None:
            from .components.feedback_dialog import open_feedback

            open_feedback(self, idea=True, opened_from="welcome_2_0")

        dialog = ReleaseWelcomeDialog(
            self,
            on_update_decky=_update_decky,
            on_suggest_idea=_suggest_idea,
        )
        dialog.exec()
        mark_release_welcome_done(self.settings)

    # ------------------------------------------------------------ the tour

    def start_tour(self) -> None:
        """Walk the modules, pointing at the controls rather than describing them."""
        stops = tour_stops()
        # The whole route includes every feature's stops: none of them needs
        # introducing again afterwards.
        mark_features_introduced(self.settings, {stop.feature for stop in stops})
        self._run_tour(stops)

    def _run_tour(self, stops) -> None:
        if self.tour is not None and self.tour.running:
            return
        if self.tour is not None:
            self.tour.deleteLater()
        self._clear_floating_widgets()
        guide = TourGuide(self, stops, parent=self)
        guide.finished.connect(self._tour_finished)
        self.tour = guide
        guide.start()

    def _introduce_feature(self, feature: str, page_key: str) -> None:
        """The stops of a feature newer than this user's tour, shown once.

        Somebody who took the tour before the Performance page grew its
        per-part views and its sensor list would otherwise never learn they
        are there: nothing on the page says a tile opens a menu when pointed
        at.
        """
        if self.current_page_key != page_key or not self.isVisible():
            return
        if (self.tour is not None and self.tour.running) or self.is_presenting_overlay():
            return
        if QApplication.activeModalWidget() is not None:
            return
        if feature in introduced_features(self.settings):
            return
        stops = feature_stops(feature)
        if not stops:
            return
        mark_features_introduced(self.settings, {feature})
        self._run_tour(stops)

    def _preparation_tab_opened(self, key: str) -> None:
        """Upscaling on Additional settings, introduced once to tours before it."""
        if key != "upscaling":
            return
        self._refresh_upscaler_releases()
        try:
            self._watch_upscaler_records()
        except Exception:  # noqa: BLE001 - a watch is a convenience, never a failure
            logger.debug("Could not watch the upscalers' records", exc_info=True)
        if getattr(self, "_first_run_pending", False):
            return

        def introduce() -> None:
            panel = self.extras_page.panel
            # Still on that tab: a quick look at it and away is not a visit.
            if panel.stack.currentIndex() == panel.tab_index("upscaling"):
                self._introduce_feature(UPSCALING_FEATURE, "extras")

        QTimer.singleShot(700, introduce)

    def _refresh_upscaler_releases(self) -> None:
        """HelixSR's and OptiScaler Client's release lists, read in the
        background (at most twice a day) under the same switch as this
        application's own update check; a new list shows at once."""
        from bc250cc.infrastructure.gpu.stack.upscaler_releases import (
            refresh_in_background,
        )

        from .core.external_links import update_checks_enabled

        if not update_checks_enabled():
            return
        if not getattr(self, "_release_lists_wired", False):
            self._release_lists_changed.connect(self._tools_changed)
            self._release_lists_wired = True
        refresh_in_background(lambda _names: self._release_lists_changed.emit())

    def _watch_upscaler_records(self) -> None:
        """What OptiScaler Client and HelixSR record when a game changes, watched.

        The client is a program of its own: a game it patched or restored
        used to show here only on the next poll, after both state caches ran
        out. Its game list and each game's record folder, and HelixSR's
        records, are watched instead; a change reads the tools again within
        half a second. Only records: HelixSR's library scan, which reading
        the state may rewrite, is left out so a read never triggers another.
        """
        from bc250cc.infrastructure import helixsr
        from bc250cc.infrastructure.gpu.stack.bc250_opticlient import opticlient_records
        from PyQt6.QtCore import QFileSystemWatcher

        watcher = getattr(self, "_upscaler_watcher", None)
        if watcher is None:
            watcher = QFileSystemWatcher(self)
            timer = QTimer(self)
            timer.setSingleShot(True)
            timer.setInterval(400)
            timer.timeout.connect(self._upscaler_records_changed)
            watcher.fileChanged.connect(lambda _path: timer.start())
            watcher.directoryChanged.connect(lambda _path: timer.start())
            self._upscaler_watcher = watcher
        games = opticlient_records() / "BC250" / "games"
        try:
            folders = [entry for entry in games.iterdir() if entry.is_dir()] if games.is_dir() else []
        except OSError:
            folders = []
        paths = [
            opticlient_records() / "games.json", games, *folders,
            helixsr._records_path(), helixsr._scaler_records_path(), helixsr._optiscaler_path() / "games.json",
        ]
        wanted = {str(path) for path in paths if path.exists()}
        # A file replaced in one go drops out of the watch: added back here.
        missing = wanted - set(watcher.files()) - set(watcher.directories())
        if missing:
            watcher.addPaths(sorted(missing))

    def _upscaler_records_changed(self) -> None:
        self._watch_upscaler_records()
        if self.stack.currentWidget() is getattr(self, "extras_page", None):
            self._tools_changed()

    def _tour_requested_from_settings(self) -> None:
        """Close the dialog first: the tour points at the window behind it."""
        dialog = getattr(self, "settings_dialog", None)
        if dialog is not None:
            dialog.close()
        QTimer.singleShot(0, self.start_tour)

    def _update_requested_from_settings(self, target_tag: str | None = None) -> None:
        """Close the modal Settings first: the updater is a window of its own."""
        dialog = getattr(self, "settings_dialog", None)
        if dialog is not None:
            dialog.close()
        QTimer.singleShot(0, lambda tag=target_tag: self.open_update_dialog(tag))

    def _tour_finished(self) -> None:
        # The pages are live again the moment the spotlight is gone; nothing
        # was disabled for the tour, because the tour only ever navigated.
        self._sync_current_page_layout()
        # The notices held back while the tour pointed at the pages.
        self.dashboard.announce_pending_attention()
        if getattr(self, "_release_welcome_pending", False):
            self._release_welcome_pending = False
            QTimer.singleShot(200, self.open_release_welcome)

    def _apply_language(self, language: str, *, persist: bool = True) -> None:
        requested = normalize_language(language)
        resolved = set_language(requested)
        if persist:
            self.settings.setValue("settings/language", requested)
            self._save_backend_preference("idioma", resolved)
        if hasattr(self, "sidebar"):
            self._retranslate_interface()

    def _apply_temperature_unit(self, _unit: str) -> None:
        """°C ↔ °F: redraw what is on screen, nothing else changes.

        Copy that goes through the translation layer converts itself on the
        same pass a language change uses; pages that draw temperatures of
        their own (charts, the fan curve, live readings) redraw from the
        values they already hold, in Celsius.
        """
        if not hasattr(self, "sidebar"):
            return
        self._retranslate_interface()
        for page in getattr(self, "pages", {}).values():
            refresh = getattr(page, "refresh_temperature_unit", None)
            if callable(refresh):
                refresh()
        settings_dialog = getattr(self, "settings_dialog", None)
        if settings_dialog is not None:
            localize_widget_tree(settings_dialog)

    def _apply_gpu_interface(self, style: str) -> None:
        """Settings › Appearance › Interface style: swap the GPU screen in place."""
        from .pages.gpu_governor_integration import switch_gpu_interface

        switch_gpu_interface(self.gpu_page, style)

    def _queue_appearance(self, mode: str, accent: str, density: str) -> None:
        """Let the chosen option paint first; of quick clicks, apply the last.

        Restyling the window takes over a second (2 500 widgets, one large
        style sheet), and doing it inside the click kept the option looking
        unselected until it finished, once per click.
        """
        self._pending_appearance = (mode, accent, density)
        timer = getattr(self, "_appearance_timer", None)
        if timer is None:
            timer = self._appearance_timer = QTimer(self)
            timer.setSingleShot(True)
            timer.setInterval(60)
            timer.timeout.connect(self._apply_pending_appearance)
        timer.start()

    def _apply_pending_appearance(self) -> None:
        pending = getattr(self, "_pending_appearance", None)
        self._pending_appearance = None
        if pending is not None:
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                self._apply_appearance(*pending)
            finally:
                QApplication.restoreOverrideCursor()

    def _persist_appearance(self, requested_mode: str, accent: str, density: str, resolved_mode: str) -> None:
        self.settings.setValue("settings/appearance", requested_mode)
        self.settings.setValue("settings/accent", accent)
        self.settings.setValue("settings/density", density)
        # The backend only knows light and dark; night blue is a dark theme.
        self._save_backend_preference("tema", mode_of(resolved_mode))

    def _apply_appearance(self, mode: str, accent: str, density: str, *, persist: bool = True) -> None:
        requested_mode = self.preferences.normalize_theme(mode)
        accent = self.preferences.normalize_accent(accent)
        density = self.preferences.normalize_density(density)
        resolved_mode = self._system_theme() if requested_mode == "system" else requested_mode
        scale = self.preferences.scale()
        style = self.preferences.style()
        # "System" that resolves to the theme already shown, or the same
        # choice picked again, changes nothing on screen: skip the restyle.
        signature = (resolved_mode, accent, density, scale, style)
        if signature == getattr(self, "_applied_appearance", None):
            if persist:
                self._persist_appearance(requested_mode, accent, density, resolved_mode)
            return
        self._applied_appearance = signature
        configure_theme(resolved_mode, accent, density, scale, style)
        apply_tooltip_palette()
        if not getattr(self, "_building_interface", False):
            self.setStyleSheet(application_stylesheet())
        if hasattr(self, "root_layout"):
            margin = 12 if density == "compact" else 16
            self.root_layout.setContentsMargins(margin, margin, margin, margin)
            self.root_layout.setSpacing(12 if density == "compact" else 16)
        if hasattr(self, "sidebar_host"):
            sidebar_layout = self.sidebar_host.layout()
            if sidebar_layout is not None:
                sidebar_layout.setContentsMargins(0, 6 if density == "compact" else 8, 0, 0)
        if persist:
            self._persist_appearance(requested_mode, accent, density, resolved_mode)
        if hasattr(self, "sidebar"):
            self.sidebar.apply_appearance()
        if hasattr(self, "pages"):
            for page in self.pages.loaded_values():
                apply = getattr(page, "apply_appearance", None)
                if callable(apply):
                    apply()
        # Every layout of the window, visible or not: a page reached later
        # must already be in the density the user chose.
        apply_layout_density(self, density == "compact")
        settings_dialog = getattr(self, "settings_dialog", None)
        if settings_dialog is not None:
            settings_dialog.refresh_appearance()
        self._refresh_theme_aware_widgets()
        gamepad = getattr(self, "gamepad", None)
        if gamepad is not None:
            gamepad.refresh_appearance()
        overlay = getattr(self, "welcome", None)
        if overlay is not None:
            # The panel inherits the window's sheet; only its painted
            # previews and the scrollbar keep colours of their own.
            overlay.refresh_appearance()

    @staticmethod
    def _normalized_scale(scale: int) -> int:
        return max(70, min(150, round(int(scale) / 10) * 10))

    def _apply_scale(self, scale: int) -> None:
        self.settings.setValue("settings/scale", self._normalized_scale(scale))
        self._apply_saved_appearance()

    def _set_detailed_diagnostics(self, enabled: bool) -> None:
        enabled = bool(enabled)
        self.settings.setValue("settings/detailed_diagnostics", "true" if enabled else "false")
        for page in self.pages.loaded_values() if hasattr(self, "pages") else ():
            setter = getattr(page, "set_detailed_diagnostics", None)
            if callable(setter):
                setter(enabled)

    def _show_safety_alert(self, title: str, message: str, level: str) -> None:
        tone = "red" if level == "critical" else "orange"
        InfoDialog(
            title,
            message,
            icon_name="warning_orange",
            parent=self,
            eyebrow="SAFETY ALERT",
            notice="This warning was recorded in local history. No hardware command was executed.",
            tone=tone,
        ).open()

    def _refresh_theme_aware_widgets(self) -> None:
        """Refresh widgets whose palette is stored in an inline stylesheet.

        The global QSS cannot override an inline background reliably.  Calling a
        small opt-in hook keeps badges, status pills, charts and value chips in
        sync after a live light/dark or accent switch without recreating pages.
        """
        root = self.centralWidget()
        if root is None:
            return
        for widget in (root, *root.findChildren(QWidget)):
            refresh = getattr(widget, "_refresh_palette", None)
            if callable(refresh):
                refresh()
        console = getattr(self, "console", None)
        if console is not None:
            # The terminal paints its own grid, so it reads the palette
            # directly instead of through the stylesheet.
            console.apply_theme()

    def _retranslate_interface(self) -> None:
        if hasattr(self, "sidebar"):
            self.sidebar.retranslate()
        localize_top_levels()
        # Most pages are made of literal labels and are covered by the shared
        # widget-tree pass.  A small number also render live formatted values
        # (for example fan duty presets and curve summaries); let those pages
        # rebuild their display-only copy after the language has changed.
        for page in self.pages.loaded_values() if hasattr(self, "pages") else ():
            # The top-level walk already includes every page in the stack.
            # Only detached pages need another tree pass.
            window = getattr(page, "window", None)
            if not callable(window) or window() is not self:
                localize_widget_tree(page)
            retranslate_dynamic_copy = getattr(page, "retranslate_dynamic_copy", None)
            if callable(retranslate_dynamic_copy):
                retranslate_dynamic_copy()
        gamepad = getattr(self, "gamepad", None)
        if gamepad is not None:
            gamepad.retranslate()
        console = getattr(self, "console", None)
        if console is not None:
            console.retranslate()

    def _restore_start_page(self) -> None:
        from bc250cc.application.firmware.secure_boot import recovery_path

        if recovery_path().exists():
            self.navigate("firmware")
            return
        start = str(self.settings.value("settings/start_page", "dashboard"))
        if self.preferences.bool_value("settings/reopen_last_module", True):
            start = str(self.settings.value("settings/last_module", start))
        if start in self.pages:
            self.navigate(start)
        else:
            self.navigate("dashboard")
            if start == "settings":
                QTimer.singleShot(0, lambda: self._open_settings_dialog("home"))

    def _save_sidebar_state(self, collapsed: bool) -> None:
        if getattr(self, "_sidebar_change_is_automatic", False):
            return
        self._sidebar_user_collapsed = bool(collapsed)
        self.settings.setValue("sidebar_collapsed", "true" if collapsed else "false")

    def _set_sidebar_collapsed_automatically(self, collapsed: bool) -> None:
        if self.sidebar.collapsed == bool(collapsed):
            return
        self._sidebar_change_is_automatic = True
        try:
            self.sidebar.set_collapsed(bool(collapsed))
        finally:
            self._sidebar_change_is_automatic = False

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt API name
        super().resizeEvent(event)
        density_timer = getattr(self, "_density_timer", None)
        if density_timer is not None:
            # Pages reflow during the resize; tighten what they set once the
            # drag settles rather than on every intermediate size.
            density_timer.start()
        beacon = getattr(self, "console_beacon", None)
        if beacon is not None:
            beacon.reposition()
        welcome = getattr(self, "welcome", None)
        if welcome is not None:
            welcome.setGeometry(self.rect())
        tour = getattr(self, "tour", None)
        if tour is not None:
            tour.reposition()
        if not hasattr(self, "sidebar") or not hasattr(self, "root_layout"):
            return
        width = event.size().width()
        # Hysteresis avoids a visible open/close loop while the user drags near
        # the breakpoint. A manually collapsed sidebar always stays collapsed.
        if width < 900 and not self.sidebar.collapsed:
            self._sidebar_auto_collapsed = True
            self._set_sidebar_collapsed_automatically(True)
        elif width > 980 and self._sidebar_auto_collapsed:
            self._sidebar_auto_collapsed = False
            self._set_sidebar_collapsed_automatically(self._sidebar_user_collapsed)

        compact_shell = width < 820
        margin = 8 if compact_shell else 12 if self.preferences.normalize_density(
            str(self.settings.value("settings/density", "comfortable"))
        ) == "compact" else 16
        spacing = 8 if compact_shell else 12 if margin == 12 else 16
        self.root_layout.setContentsMargins(margin, margin, margin, margin)
        self.root_layout.setSpacing(spacing)

    @staticmethod
    def _set_page_updates(page: QWidget | None, active: bool) -> None:
        if page is None:
            return
        setter = getattr(page, "set_updates_active", None)
        if callable(setter):
            setter(bool(active))

    def _remember_current_module(self) -> None:
        """Persist the open module for the next launch, off the click path."""
        self.settings.setValue("settings/last_module", self.current_page_key)

    def _finish_navigation(self) -> None:
        """Only the final page in a burst of navigation needs a layout pass."""
        self._sync_current_page_layout()
        self._remember_current_module()

    def navigate(self, key: str) -> None:
        started = time.perf_counter()
        if key in self.pages:
            page = self.pages[key]
            if key in self.sidebar.buttons:
                self.sidebar.buttons[key].setChecked(True)
            if key == self.current_page_key and self.stack.currentWidget() is page:
                if self._navigation_timer.isActive():
                    return
                self._set_page_updates(page, True)
                self._density_timer.start(0)
                return
            previous = self.stack.currentWidget()
            previous_key = self.current_page_key
            if (
                not self._gamepad_suppress_history
                and previous_key in self.pages
                and previous_key != key
            ):
                if not self._gamepad_navigation_history or self._gamepad_navigation_history[-1] != previous_key:
                    self._gamepad_navigation_history.append(previous_key)
                    del self._gamepad_navigation_history[:-24]
            self._set_page_updates(previous, False)
            self.stack.setCurrentWidget(page)
            self.current_page_key = key
            self._set_page_updates(page, True)
            if key == "performance" and not getattr(self, "_first_run_pending", False):
                QTimer.singleShot(
                    900, lambda: self._introduce_feature(PERFORMANCE_VIEWS_FEATURE, "performance")
                )
            if key == "extras":
                panel = self.extras_page.panel
                if panel.stack.currentIndex() == panel.tab_index("upscaling"):
                    self._preparation_tab_opened("upscaling")
            # Hidden QStackedWidget pages may retain the geometry from their
            # construction pass.  Reflow only after the selected page owns the
            # real stack area, preserving desktop layouts on wide windows.
            self._density_timer.stop()
            self._navigation_timer.start(0)
            gamepad = getattr(self, "gamepad", None)
            if gamepad is not None:
                gamepad.defer_focus_current_scope()
            if _ui_perf_enabled():
                QTimer.singleShot(
                    0,
                    lambda section=key, began=started: logger.info(
                        "UI PERF navigation %s painted in %.1f ms",
                        section,
                        (time.perf_counter() - began) * 1000.0,
                    ),
                )
            return

        if key in {"history", "settings"}:
            section = "reports" if key == "history" else "home"
            self._open_settings_dialog(section)
            return

        if key in self.sidebar.buttons:
            self.sidebar.buttons[key].setChecked(True)
        InfoDialog(
            "Module not available",
            "This module is not available in this installation.",
            icon_name="info_blue",
            parent=self,
            eyebrow="MODULE",
            button_text="Back to Dashboard",
            notice="No hardware command was executed.",
            tone="blue",
        ).exec()
        self.sidebar.buttons[self.current_page_key].setChecked(True)
        self.stack.setCurrentWidget(self.pages[self.current_page_key])

    def _kernel_option_from_settings(self, option: str) -> None:
        """Use the boot snapshot read by Settings, even if dashboard telemetry is stalled."""
        readiness = self.dashboard.readiness
        page = getattr(self.settings_dialog, "page", None)
        setup = getattr(page, "gddr6_system_setup", None)
        if setup is not None:
            readiness._update_kernel_options_control({"system_setup": setup})
        readiness._request_kernel_option(option)

    def _open_settings_dialog(self, section: str = "home", then=None) -> None:
        previous_key = self.current_page_key if self.current_page_key in self.sidebar.buttons else "dashboard"
        previous_page = self.pages.get(previous_key)
        self._set_page_updates(previous_page, False)
        if "settings" in self.sidebar.buttons:
            self.sidebar.buttons["settings"].setChecked(True)
        if self.settings_dialog is None:
            # Settings is a large, rarely used module.  Import it on demand so
            # normal startup and page navigation do not parse/build its widget
            # graph before the user opens the dialog.
            from .pages.settings import SettingsDialog

            build_started = time.perf_counter()
            dialog = SettingsDialog(
                self.controller,
                settings_service=self.settings_service,
                activity_service=self.activity_service,
                app_settings=self.settings,
                parent=self,
            )
            if _ui_perf_enabled():
                logger.info(
                    "UI PERF settings dialog shell built in %.1f ms",
                    (time.perf_counter() - build_started) * 1000.0,
                )
            dialog.language_changed.connect(self._apply_language)
            dialog.appearance_changed.connect(self._queue_appearance)
            dialog.scale_changed.connect(self._apply_scale)
            dialog.gpu_interface_changed.connect(self._apply_gpu_interface)
            dialog.driver_support_requested.connect(self._dashboard_driver_support)
            dialog.smart_alerts_changed.connect(self.alert_monitor.set_enabled)
            dialog.diagnostics_changed.connect(self._set_detailed_diagnostics)
            dialog.sidebar_collapsed_changed.connect(self.sidebar.set_collapsed)
            dialog.gamepad_navigation_changed.connect(self._set_gamepad_navigation_enabled)
            dialog.report_glow_changed.connect(self.dashboard.footer.set_report_glow)
            dialog.dashboard_board_header_changed.connect(self.dashboard.board_header.setVisible)
            dialog.gamepad_keypad_changed.connect(self.gamepad.set_onscreen_keypad_enabled)
            dialog.gamepad_keypad_auto_show_changed.connect(self.gamepad.set_onscreen_keypad_auto_show)
            dialog.embedded_terminal_changed.connect(self.set_embedded_terminal_enabled)
            dialog.console_auto_hide_changed.connect(self.set_console_auto_hide)
            dialog.console_theme_changed.connect(self._set_console_theme)
            dialog.gddr6_manual_changed.connect(self._set_gddr6_manual_override)
            dialog.vrm_manual_changed.connect(self._set_vrm_manual)
            dialog.telemetry_interval_changed.connect(self.dashboard.set_telemetry_interval)
            dialog.tour_requested.connect(self._tour_requested_from_settings)
            dialog.update_requested.connect(self._update_requested_from_settings)
            dialog.version_install_requested.connect(self._update_requested_from_settings)
            dialog.kernel_option_requested.connect(self._kernel_option_from_settings)
            self.settings_dialog = dialog
        dialog = self.settings_dialog
        dialog.select_section(section)
        if then is not None:
            # Once the dialog is on screen, so whatever ``then`` opens sits on it.
            QTimer.singleShot(0, lambda: then(dialog))
        dialog.exec()
        if previous_key in self.sidebar.buttons:
            self.sidebar.buttons[previous_key].setChecked(True)
        if previous_page is not None:
            self.stack.setCurrentWidget(previous_page)
            self._set_page_updates(previous_page, True)

    def gamepad_bottom_inset(self) -> int:
        """Height the controller legend must stay clear of at the bottom.

        The legend floats over the window at a fixed offset from its bottom
        edge. The console docks there too, so with a workflow running the
        legend sat on top of the answer row and covered the Send button — the
        one control a person needs at exactly that moment.
        """
        console = getattr(self, "console", None)
        if console is None or not console.is_open:
            return 0
        try:
            return max(0, console.height())
        except RuntimeError:
            return 0

    def gamepad_focus_scope(self) -> QWidget:
        """Return the active page as the preferred first-focus area."""
        welcome = getattr(self, "welcome", None)
        if welcome is not None and welcome.isVisible():
            return welcome
        console = getattr(self, "console", None)
        if console is not None and console.is_open:
            # A workflow on screen is the thing being waited on; entering the
            # page behind it would leave its prompt unreachable.
            scope = console.gamepad_focus_scope()
            if isinstance(scope, QWidget):
                return scope
        page = self.stack.currentWidget()
        provider = getattr(page, "gamepad_focus_scope", None)
        if callable(provider):
            scope = provider()
            if isinstance(scope, QWidget):
                return scope
        return page or self

    def gamepad_back(self) -> None:
        """Steam-style B behavior: visit history, then fall back to Dashboard."""
        welcome = getattr(self, "welcome", None)
        if welcome is not None and welcome.isVisible():
            if welcome.steps.currentIndex():
                welcome.back_button.click()
            else:
                welcome.skip_button.click()
            return
        console = getattr(self, "console", None)
        if console is not None and console.is_open and not console.busy:
            # In Game Mode there is no pointer, and the console's header
            # buttons are deliberately unfocusable so that typing reaches the
            # workflow instead of them. Without this, a workflow that failed —
            # which is exactly the one that stays on screen — could not be
            # dismissed with a controller at all. A workflow still running is
            # left alone: the panel is where it reports.
            console.slide_out()
            return
        page = self.stack.currentWidget()
        handler = getattr(page, "gamepad_back", None)
        if callable(handler) and bool(handler()):
            return
        target = self._gamepad_navigation_history.pop() if self._gamepad_navigation_history else "dashboard"
        if target == self.current_page_key:
            target = "dashboard"
        self._gamepad_suppress_history = True
        try:
            self.navigate(target if target in self.pages else "dashboard")
        finally:
            self._gamepad_suppress_history = False

    def gamepad_cycle_section(self, delta: int) -> None:
        """Walk the sidebar's modules with LB/RB, wrapping at either end.

        Only modules: Settings is a dialog with its own button (Menu), and a
        bumper that opened it on the way from Firmware back round to the
        Dashboard stopped the walk behind a modal. A module the sidebar is
        not showing is not a stop either.
        """
        welcome = getattr(self, "welcome", None)
        if welcome is not None and welcome.isVisible():
            index = max(0, min(welcome.steps.currentIndex() + delta, len(welcome.step_rows) - 1))
            welcome.step_rows[index].click()
            return
        order = [
            key for key, button in self.sidebar.buttons.items()
            if key in self.pages and not button.isHidden()
        ]
        if not order:
            return
        current = self.current_page_key if self.current_page_key in order else order[0]
        target = order[(order.index(current) + (1 if delta > 0 else -1)) % len(order)]
        self.navigate(target)

    def gamepad_toggle_sidebar(self) -> None:
        """Toggle the sidebar from the controller View/Select button."""
        welcome = getattr(self, "welcome", None)
        if welcome is not None and welcome.isVisible():
            return
        if not hasattr(self, "sidebar"):
            return
        self._sidebar_auto_collapsed = False
        self.sidebar.set_collapsed(not self.sidebar.collapsed)

    def gamepad_open_settings(self) -> None:
        """Open Settings from the controller Menu/Start button."""
        welcome = getattr(self, "welcome", None)
        if welcome is not None and welcome.isVisible():
            return
        self._open_settings_dialog("home")

    def gamepad_go_dashboard(self) -> None:
        """Jump directly to the Dashboard from the controller guide/home button."""
        welcome = getattr(self, "welcome", None)
        if welcome is not None and welcome.isVisible():
            return
        if self.current_page_key != "dashboard":
            self.navigate("dashboard")
        else:
            gamepad = getattr(self, "gamepad", None)
            if gamepad is not None:
                gamepad.defer_focus_current_scope()

    def open_update_dialog(self, target_tag: str | None = None) -> None:
        """What is new in the latest (or chosen) release, and the install for it."""
        from .components.update_dialog import UpdateDialog

        dialog = getattr(self, "update_dialog", None)
        resumable = getattr(dialog, "resumable", None)
        if dialog is not None and ((callable(resumable) and resumable()) or (not target_tag and dialog.isVisible())):
            dialog.show()
            dialog.raise_()
            dialog.activateWindow()
            return
        if dialog is not None and target_tag and dialog.isVisible():
            dialog.close()
        tools = dict(getattr(self.dashboard.state, "preparation_tools", {}) or {})
        dialog = UpdateDialog(
            self,
            source=getattr(self.dashboard, "_install_source", None),
            os_family=str(tools.get("os_family") or ""),
            target_tag=target_tag,
        )
        dialog.restart_requested.connect(self._restart_application)
        self.update_dialog = dialog
        dialog.show()
        dismiss = getattr(self.dashboard, "dismiss_floating_callout", None)
        if callable(dismiss):
            dismiss()

    def _restart_application(self) -> None:
        """Start the updated copy the way this one was started, then leave.

        The launcher runs ``python3 -m apps.desktop.main`` from the
        installation folder, which is where the package manager has just put
        the new files. The new process waits a moment so this window has
        closed before the next one opens.
        """
        import sys

        from PyQt6.QtCore import QProcess

        arguments = list(getattr(sys, "orig_argv", [])[1:]) or list(sys.argv)
        started = QProcess.startDetached(
            "/bin/sh",
            ["-c", 'sleep 1; exec "$@"', "bc250-control-center-restart", sys.executable, *arguments],
            os.getcwd(),
        )
        if isinstance(started, tuple):
            started = started[0]
        if started:
            self.close()

    def _set_gddr6_manual_override(self, enabled: bool) -> None:
        """Settings › Telemetry: sample GDDR6 without the SMU channel check."""
        from .core.gddr6_monitor import gddr6_monitor_for

        gddr6_monitor_for(self.controller).set_manual_override(bool(enabled))

    def _set_vrm_manual(self, enabled: bool) -> None:
        """Settings › Telemetry: Power delivery rails shown even undetected."""
        dashboard = getattr(self, "pages", {}).get("dashboard")
        setter = getattr(dashboard, "set_vrm_manual", None)
        if callable(setter):
            setter(bool(enabled))

    def _set_gamepad_navigation_enabled(self, enabled: bool) -> None:
        self._gamepad_navigation_enabled = bool(enabled)
        console = getattr(self, "console", None)
        if console is not None:
            console.set_gamepad_navigation_enabled(self._gamepad_navigation_enabled)
        if self._gamepad_navigation_enabled:
            self.gamepad.start()
        else:
            self.gamepad.stop()

    def _tools_changed(self) -> None:
        """The tools on disk changed: drop both caches and read them again."""
        invalidate = getattr(self.controller, "invalidar_estado_herramientas", None)
        if callable(invalidate):
            try:
                invalidate()
            except Exception:
                logger.debug("Could not reset the tool inventory cache", exc_info=True)
        self._state_cache.invalidate("tools")
        self.dashboard.refresh_now()

    def _application_state_changed(self, state) -> None:
        if state != Qt.ApplicationState.ApplicationActive:
            return
        # Only the pages that show the tools inventory.
        if self.stack.currentWidget() in (self.dashboard, getattr(self, "extras_page", None)):
            self._tools_changed()

    def _workflow_finished(self, result: object, code: int) -> None:
        """A terminal workflow ended: whatever it installed or removed is real now."""
        record_terminal_failure(result, code)
        invalidate = getattr(self.controller, "invalidar_estado_herramientas", None)
        if callable(invalidate):
            try:
                invalidate()
            except Exception:
                logger.debug("Could not reset the tool inventory cache", exc_info=True)
        self._state_cache.invalidate()
        self.dashboard.refresh_now()
        page = self.stack.currentWidget()
        refresh = getattr(page, "refresh", None)
        if page is not self.dashboard and callable(refresh):
            refresh()

    #: Links an accessory card opens, and its program's name in dialogs.
    _ACCESSORY_LINKS = {
        "thermalright": ("https://github.com/Lexonight1/thermalright-trcc-linux", "TRCC Linux"),
        "corsair": ("https://github.com/jurkovic-nikola/OpenLinkHub", "OpenLinkHub"),
        "hdmi_ac3": ("https://github.com/keyboardspecialist/bc250-steamos/tree/main/hdmi-ac3", "Dolby Digital 5.1"),
        "hdmi_cec": ("https://gitlab.steamos.cloud/holo/linux-cec", "cecd"),
        "vram_sensor": ("https://github.com/Hexxeh/bc250-memory-dkms", "bc250-memory"),
        "vrm_sensor": ("https://github.com/Hexxeh/bc250-vrm-dkms", "bc250-vrm"),
        "apu_telemetry": ("https://github.com/onlinermm/BC250-Telemetry", "BC250-Telemetry"),
        "real_sleep": ("https://github.com/movacx/bc250-native-sleep", "bc250-native-sleep"),
    }
    REAL_SLEEP_INSTALL = accessory_rows.REAL_SLEEP_INSTALL
    REAL_SLEEP_POWER_OFF = accessory_rows.REAL_SLEEP_POWER_OFF
    REAL_SLEEP_REMOVE = accessory_rows.REAL_SLEEP_REMOVE

    def _dashboard_accessory(self, accessory: str, operation: str) -> None:
        """A case accessory card: install, remove, configure or read about it."""
        from .components.page_widgets import ConfirmDialog
        from .core.external_links import open_external_url

        if accessory not in self._ACCESSORY_LINKS:
            return
        upstream, program = self._ACCESSORY_LINKS[accessory]
        try:
            if accessory == "apu_telemetry" and operation in {"install", "remove"}:
                # Its own workflow, with the same confirmation as Settings › Telemetry.
                from .pages.settings import confirm_apu_telemetry

                action = "install" if operation == "install" else "uninstall"
                if confirm_apu_telemetry(action, self):
                    self.controller.gestionar_apu_telemetry(action)
                return
            if accessory == "real_sleep" and operation.startswith("superkeka-"):
                if operation == "superkeka-upstream":
                    open_external_url("https://github.com/superkeka/bc250-sleep")
                    return
                if operation in {"superkeka-install", "superkeka-remove"}:
                    installing = operation == "superkeka-install"
                    title = "Install or update superkeka/bc250-sleep?" if installing else "Remove superkeka/bc250-sleep?"
                    body = accessory_rows.SUPERKEKA_INSTALL if installing else accessory_rows.SUPERKEKA_REMOVE
                    dialog = ConfirmDialog(tr(title), tr(body), confirm_text=tr("Continue"), tone="red", parent=self)
                    if dialog.exec() != dialog.DialogCode.Accepted:
                        return
                self.controller.manage_accessory(accessory, operation)
            elif operation == "upstream":
                open_external_url(upstream)
            elif operation == "configure" and accessory == "hdmi_cec":
                self._open_tv_control()
            elif operation == "configure" and accessory == "corsair":
                from bc250cc.infrastructure.accessories.openlinkhub import PANEL_URL

                open_external_url(PANEL_URL)
            elif operation == "configure":
                from PyQt6.QtCore import QProcess

                argv = self.controller.accessory_configure_argv(accessory)
                if not QProcess.startDetached(argv[0], argv[1:]):
                    raise RuntimeError(tr_format("{program} could not be started.", program=program))
            elif accessory == "real_sleep" and operation in {
                "mode-s3", "mode-hibernate", "poweroff-default", "poweroff-wake",
            }:
                self.controller.manage_accessory(accessory, operation)
            elif accessory == "real_sleep" and operation == "install":
                title = tr_format("Install or update {program}?", program=program)
                dialog = ConfirmDialog(
                    title, "\n\n".join((tr(self.REAL_SLEEP_INSTALL), tr(self.REAL_SLEEP_POWER_OFF))),
                    confirm_text=tr("Continue"), tone="red", parent=self,
                )
                if dialog.exec() == dialog.DialogCode.Accepted:
                    self.controller.manage_accessory(accessory, "install")
            elif operation == "install":
                self.controller.manage_accessory(accessory, "install")
            elif operation == "remove":
                # Removing takes the program away; the owner's own themes and
                # profiles stay, which the dialog says. Audio and TV settings
                # have no profiles: what Control Center added goes, nothing else.
                body = accessory_rows.removal_text(accessory)
                dialog = ConfirmDialog(
                    tr_format("Remove {program}?", program=program),
                    body,
                    confirm_text="Remove",
                    tone="orange",
                    parent=self,
                )
                if dialog.exec() == dialog.DialogCode.Accepted:
                    self.controller.manage_accessory(accessory, "remove")
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as error:
            self._accessory_error(error)

    def _accessory_error(self, error: Exception) -> None:
        InfoDialog(
            "Support unavailable",
            str(error),
            icon_name="warning_orange",
            parent=self,
            eyebrow="Hardware",
            notice="No changes were made.",
            tone="orange",
        ).open()

    def _open_tv_control(self) -> None:
        """TV control: the remote, and behind its gear the settings and the two automations."""
        from .pages.tv_control import TvControlDialog

        def run(operation) -> None:
            # A slot: an exception here would end the application.
            try:
                operation()
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as error:
                self._accessory_error(error)

        dialog = TvControlDialog(self.controller, parent=self)
        dialog.automation_requested.connect(
            lambda action: run(lambda: self.controller.manage_accessory("hdmi_cec", action))
        )
        dialog.exec()

    def closeEvent(self, event) -> None:  # noqa: N802 - Qt API name
        gamepad = getattr(self, "gamepad", None)
        if gamepad is not None:
            gamepad.stop()

        console = getattr(self, "console", None)
        if console is not None and console.busy and not getattr(self, "_close_pending", False):
            # A privileged workflow is mid-flight. Closing the window would
            # kill it between two system changes, which is the worst moment.
            if not self._confirm_closing_a_running_workflow():
                event.ignore()
                return

        # A USB drive being erased or written must not be abandoned halfway:
        # it would be neither what it was nor a working update kit.
        loaded = self.pages.loaded_keys() if hasattr(self, "pages") else ()
        firmware_page = self.pages["firmware"] if "firmware" in loaded else None
        if firmware_page is not None:
            blocker = firmware_page.close_blocker()
            if blocker:
                from .pages.firmware import confirm_close_while_writing

                confirm_close_while_writing(self, blocker)
                event.ignore()
                return
            firmware_page.stop_for_close()

        # Committed to closing: a recorder that keeps sampling would keep a
        # backend read in flight and make the wait below run to its deadline.
        performance_page = self.pages["performance"] if "performance" in loaded else None
        if performance_page is not None:
            performance_page.stop_recording()

        outstanding = self._outstanding_background_work()
        if outstanding and not self._waited_long_enough_to_close():
            event.ignore()
            if not getattr(self, "_close_pending", False):
                self._close_pending = True
                logger.info("Waiting for %s before closing", outstanding)
                QTimer.singleShot(50, self._close_when_idle)
            return

        self._close_pending = False
        host = getattr(self, "console_host", None)
        if host is not None:
            host.uninstall()
        watch = getattr(self, "workflow_watch", None)
        if watch is not None:
            watch.uninstall()
        if console is not None:
            console.shutdown()
        # Last chance to let a pool worker leave ``operation()`` while Python is
        # still alive.  Past this point the interpreter starts finalizing, and a
        # worker that calls back into it aborts the whole process.
        deadline = time.monotonic() + self.BACKGROUND_DRAIN_MS / 1000
        self.shutdown_timed_out = not QThreadPool.globalInstance().waitForDone(self.BACKGROUND_DRAIN_MS)
        for thread in self._running_qthreads():
            remaining = max(0, int((deadline - time.monotonic()) * 1000))
            if not thread.wait(remaining):
                self.shutdown_timed_out = True
                logger.warning("Background task still running at the shutdown deadline")
        super().closeEvent(event)

    def _running_qthreads(self) -> list[QThread]:
        seen: dict[int, QThread] = {}
        app = QApplication.instance()
        roots = (self, app) if app is not None else (self,)
        for root in roots:
            for thread in root.findChildren(QThread):
                if thread.isRunning():
                    seen[id(thread)] = thread
        return list(seen.values())

    def _confirm_closing_a_running_workflow(self) -> bool:
        from .components.page_widgets import ConfirmDialog

        dialog = ConfirmDialog(
            tr("Terminal"),
            tr("A workflow is still running in the terminal. Closing now stops it."),
            eyebrow="", confirm_text="Close", tone="orange", parent=self, cancel_default=True,
        )
        return dialog.exec() == ConfirmDialog.DialogCode.Accepted

    def _outstanding_background_work(self) -> str:
        """Describe what is still running, or return an empty string.

        Two different mechanisms do work off the GUI thread and only one of
        them is reachable from the widget tree.  The gamepad monitor is a
        ``QThread`` child, so ``findChildren`` finds it; every page refresh is a
        ``QRunnable`` on the global pool, whose worker threads are owned by Qt
        and parented to nothing.  Looking only at ``QThread`` children — which
        is what this did — meant the window never waited for a single backend
        read, and closing during one aborted the process on the way out.
        """
        threads = self._running_qthreads()
        reads = pending_background_tasks()
        parts = []
        if threads:
            parts.append(f"{len(threads)} monitor thread(s)")
        if reads:
            parts.append(f"{reads} backend read(s)")
        return " and ".join(parts)

    def _waited_long_enough_to_close(self) -> bool:
        """A wait with no deadline is a window that will not close.

        A backend read can block on hardware that never answers.  After this
        long the close proceeds and the bounded drain below absorbs whatever is
        left.
        """
        started = getattr(self, "_close_requested_at", None)
        if started is None:
            self._close_requested_at = time.monotonic()
            return False
        return (time.monotonic() - started) * 1000.0 >= self.BACKGROUND_WAIT_MS

    def _close_when_idle(self) -> None:
        if self._outstanding_background_work() and not self._waited_long_enough_to_close():
            QTimer.singleShot(50, self._close_when_idle)
            return
        self.close()

    def _dashboard_action(self, action: str) -> None:
        if action.startswith("sensor_guide"):
            tab = action.partition(":")[2] or "i2c"
            self._open_settings_dialog(
                "telemetry_guide", then=lambda dialog: dialog.page.open_sensor_guide(tab),
            )
            return
        if action == "telemetry_settings":
            self._open_settings_dialog("telemetry")
            return
        if action == "telemetry_install":
            # The install lives in Settings › Telemetry, with its confirmation;
            # open it there and start it, so there is one install path.
            self._open_settings_dialog("telemetry", then=lambda dialog: dialog.page.install_apu_telemetry())
            return
        if action in {"cpu_configuration", "cpu_overview"}:
            self.navigate("cpu")
            self.cpu_page._select_workspace(action.removeprefix("cpu_"))
            return
        if action in {"fans_manual", "fans_curve"}:
            self.navigate("fans")
            self.fans_page._set_control_mode(action.removeprefix("fans_"))
            self.fans_page.scroll.verticalScrollBar().setValue(0)
            return
        if action == "repositories":
            # The list lives in Settings › About, not in a window of its own.
            self._open_settings_dialog("repositories")
            return
        if action == "apply_profile":
            self.navigate("cpu")
            return
        if action == "prepare_pwm":
            # Dashboard quick actions execute their workflow in place.  The
            # Fans page owns the validated confirmation and asynchronous
            # terminal launcher, but it does not need to become visible.
            self.fans_page.prepare_pwm_driver(dialog_parent=self)
            return
        if action == "support":
            self._open_settings_dialog("support")
            return
        if action == "repair_vrm_sensor":
            # A wedged bc250_vrm: the terminal workflow restarts the driver.
            self.gpu_page.repair_vrm_sensor(dialog_parent=self)
            return
        if action == "open_logs":
            self._open_settings_dialog("reports")
            return
        if action != "prepare_dependencies":
            return
        # Keep the Dashboard selected while reusing the governor page's
        # conflict-aware dependency preparation dialog and terminal workflow.
        # The shared Dashboard refresh already warmed this cache; forwarding
        # it prevents a never-opened GPU page from missing conflict detection.
        try:
            cached_tools = dict(self._state_cache.tools() or {})
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            cached_tools = {}
        if cached_tools:
            self.gpu_page.current_state = {
                **dict(getattr(self.gpu_page, "current_state", {}) or {}),
                "tools": cached_tools,
            }
        self.gpu_page.prepare_dependencies(dialog_parent=self)

    def _dashboard_dependency_action(self, request: object) -> None:
        """Run the compact sidebar selection through the governor safety flow."""
        payload = dict(request) if isinstance(request, dict) else {}
        action = str(payload.get("action") or "")
        if action == "memory_parameter":
            from bc250cc.application.preparation.memory_parameters import (
                PARAMETERS,
                validate_parameter,
            )

            from .components.page_widgets import ConfirmDialog

            key, value = payload.get("parameter"), payload.get("value")
            validate_parameter(key, value)
            title = tr("Restore profile values") if key == "restore" else f"{key} → {value}"
            detail = tr(PARAMETERS[key][1]) if key != "restore" else tr("Restore profile values")
            if payload.get("reboot"):
                detail += "\n" + tr("Reboot required")
            dialog = ConfirmDialog(title, detail, confirm_text=tr("Apply"), tone="orange", parent=self,
                                   cancel_default=True)
            if dialog.exec() == ConfirmDialog.DialogCode.Accepted:
                self.gpu_page._run_backend_action(
                    lambda: self.controller.ajustar_parametro_memoria(key, value),
                    lambda _result: None, tr("Memory parameters"), error_parent=self,
                )
            return
        parts = action.split(":", 2)
        if len(parts) == 3 and parts[0] == "advanced_tool" and parts[2] in {"guide", "upstream"}:
            from bc250cc.application.preparation.advanced_tools import (
                AI_GUIDES,
                AI_PROJECTS,
                LABELS,
                TITLES,
            )

            _, key, operation = parts
            if key not in AI_PROJECTS:
                return
            title = TITLES[key][0]
            if operation == "guide":
                guide = "\n\n".join(f"{index}. {tr(step)}" for index, step in enumerate(AI_GUIDES[key], 1))
                InfoDialog(title, guide, parent=self, eyebrow=LABELS[operation]).exec()
            else:
                from .core.external_links import open_external_url

                url = AI_PROJECTS[key]
                opened, _reason = open_external_url(url)
                if not opened:
                    InfoDialog(title, url, parent=self, copy_text=url, copy_button_text="Copy link").exec()
            return
        try:
            cached_tools = dict(self._state_cache.tools() or {})
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            cached_tools = {}
        if cached_tools:
            self.gpu_page.current_state = {
                **dict(getattr(self.gpu_page, "current_state", {}) or {}),
                "tools": cached_tools,
            }
        options = {
            "action": str(payload.get("action") or "prepare"),
            "preference": str(payload.get("governor") or "auto"),
            "selected_components": set(payload.get("selected_components") or ()),
            "dialog_parent": self,
        }
        if options["action"] in {"memory_swap", "memory_ttm"}:
            options.update(
                memory_policy=str(payload.get("memory_policy") or "current"),
                memory_ttm_gib=int(payload.get("memory_ttm_gib") or 0),
                memory_takeover_zram=bool(payload.get("memory_takeover_zram")),
                memory_target_mount=str(payload.get("memory_target_mount") or ""),
            )
        elif options["action"] == "vram_apply":
            options.update(vram_uma_size_mb=int(payload.get("vram_uma_size_mb") or 0))
        elif options["action"] == "smt_live":
            options.update(smt_mode=str(payload.get("smt_mode") or ""))
        elif options["action"] == "kernel_options_set":
            options.update(
                kernel_options=tuple(str(item) for item in payload.get("kernel_options") or ()),
                kernel_option_changed=str(payload.get("kernel_option_changed") or ""),
            )
        elif options["action"] == "helixsr_settings":
            settings = payload.get("helixsr_settings")
            options.update(helixsr_settings=dict(settings) if isinstance(settings, dict) else {})
        self.gpu_page.execute_dependency_action(
            **options,
        )

    def _dashboard_driver_support(self, component: str) -> None:
        """Launch a reviewed distribution-native support route from Dashboard."""
        if ":" in component:
            self._dashboard_accessory(*component.split(":", 1))
            return
        if component not in {"connectivity", "printing"}:
            return
        try:
            self.controller.install_driver_support(component)
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as error:
            InfoDialog(
                "Support unavailable",
                str(error),
                icon_name="warning_orange",
                parent=self,
                eyebrow="Hardware",
                notice="No changes were made.",
                tone="orange",
            ).open()
