from __future__ import annotations

import logging
import time
from typing import NamedTuple

from bc250cc.infrastructure.distros.common.install_source import detect_install_source
from bc250cc.infrastructure.gpu.governors.smu_contention import (
    Contention,
    read_smu_contention,
)
from bc250cc.infrastructure.reports.release_check import (
    RELEASES_PAGE_URL,
    check_for_update,
)
from PyQt6 import sip
from PyQt6.QtCore import QPoint, QRect, Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QGridLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..components.async_tools import AsyncRefresh, BackgroundExecutor
from ..components.buttons import WrappingButton as QPushButton
from ..components.core_monitor import CoreReading
from ..components.dashboard_instruments import (
    BoardHeader,
    CoreMonitor,
    InstrumentBand,
    InstrumentPanel,
)
from ..components.dashboard_widgets import (
    DashboardFooter,
    DashboardMemorySummary,
    DashboardScrollArea,
    PreparationSidebar,
    UpdateCallout,
)
from ..components.responsive import (
    clear_grid,
    configure_responsive_scroll_area,
)
from ..components.style_state import offscreen_in_shown_window
from ..components.toast import Toast, show_toast
from ..components.widgets import InfoDialog
from ..core.attention import attention_items
from ..core.dashboard_presenter import FAN_OWNER_LABELS, present_bios
from ..core.error_diagnostics import (
    TELEMETRY_GUIDE_BAZZITE_NOTE,
    TELEMETRY_GUIDE_BODY,
    TELEMETRY_GUIDE_CODE,
    TELEMETRY_GUIDE_PATCH_OFF,
    TELEMETRY_GUIDE_PATCH_ON,
    TELEMETRY_GUIDE_TITLE,
)
from ..core.external_links import open_external_url, update_checks_enabled
from ..core.gddr6_monitor import gddr6_monitor_for
from ..core.preferences import (
    DASHBOARD_BOARD_HEADER_KEY,
    UiPreferences,
    report_glow_enabled,
)
from ..core.state import DashboardState, state_cache_for
from ..core.temperature_unit import format_temperature
from ..i18n import tr, tr_format

logger = logging.getLogger(__name__)

SMU_NOTICE_INTERVAL = 20
SMU_NOTICE_LAUNCHES_KEY = "telemetry/smu_notice_launches"
SMU_TIMEOUT_TITLE = "SMU communication problem"
SMU_TIMEOUT_DETAIL = (
    "Cyan is reporting SMU timeouts while the GDDR6 temperature driver is loaded. "
    "GPU and VRAM readings may be unavailable. If the SMU remains unresponsive, shut down the board completely."
)


def _dict(value) -> dict:
    try:
        return dict(value or {})
    except Exception:
        return {}


def _number(value, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(default)


class _UpdateLookup(NamedTuple):
    """What one background pass found: a version, and what to do about it."""

    status: object
    source: object


def _look_for_update() -> _UpdateLookup:
    """Both questions in one worker, off the interface thread.

    Asking the package manager who owns this file means running a subprocess,
    which has no business on the thread that paints. It is only asked once an
    update actually exists, so the ordinary case — nothing new — costs a cached
    string comparison and no processes at all.
    """
    status = check_for_update()
    source = detect_install_source() if status.update_available else None
    return _UpdateLookup(status=status, source=source)

CONTACT_URL = "https://discord.com/invite/8eZfFWhczz"
SUPPORT_URL = "https://ko-fi.com/movacx"
#: The BC-250 community's Telegram group.
TELEGRAM_URL = "https://t.me/+LJAp9e4cpPs3Mzky"
REPORT_URL = (
    "https://docs.google.com/forms/d/e/"
    "1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform"
)


#: The three answers to "why is Power delivery empty?", one per situation.
VRM_HELP_SERVICE = (
    "These readings come from the board's voltage regulator (PMIC) over I2C, which "
    "needs the physical I2C modification: two wires between I2C_HEADER1 and TPMS1. "
    "With the modification in place, open Settings › Telemetry and install the "
    "BC250-Telemetry service under Power delivery (I2C mod). The readings appear here "
    "a few seconds after it starts."
)
VRM_HELP_KERNEL = (
    "Your kernel has its own driver for the voltage regulator (bc250_vrm), but the "
    "regulator does not answer it. Version 1.1.0 and later read it through the fan chip "
    "without wires; older versions need the I2C modification. Update the kernel, or see "
    "the bc250-vrm tab. The BC250-Telemetry service cannot open the bus on this kernel."
)
VRM_HELP_NO_ANSWER = (
    "The BC250-Telemetry service is running, but the voltage regulator does not answer "
    "over I2C. Check the two wires of the I2C modification between I2C_HEADER1 and "
    "TPMS1, then look at Settings › Telemetry › Automatic detection."
)


def kernel_sensor_drivers() -> dict:
    """Hexxeh's two kernel drivers' state on this board, read without privileges."""
    try:
        from bc250cc.infrastructure.accessories import vram_sensor, vrm_sensor
        from bc250cc.platform.packages.strategies.detector import detect_os_info

        family = detect_os_info().family
        return {"vrm_sensor": vrm_sensor.inventory(family), "vram_sensor": vram_sensor.inventory(family)}
    except Exception:  # noqa: BLE001 - the window still opens on the I2C guide
        logger.debug("Could not read the kernel sensor drivers", exc_info=True)
        return {}


class DashboardPage(QWidget):
    """GPU-first system overview with one real preparation surface."""

    #: Relative widths of the processor, graphics and cooling panels.
    MODULE_WEIGHTS = (10, 13, 10)
    SENSOR_DISPLAY_GRACE_SECONDS = 10.0
    LIVE_SAMPLE_MAX_AGE = 3.0

    module_requested = pyqtSignal(str)
    action_requested = pyqtSignal(str)
    dependency_action_requested = pyqtSignal(object)
    driver_support_requested = pyqtSignal(str)
    #: Every state the page applies, for the Additional settings copy of the
    #: preparation tabs, which reads the same tools snapshot.
    state_applied = pyqtSignal(object)
    #: "See what's new" in the update bubble: the window opens the updater.
    update_requested = pyqtSignal()

    def __init__(self, controller, parent: QWidget | None = None, *, preferences: UiPreferences | None = None):
        super().__init__(parent)
        self.controller = controller
        self.state = DashboardState(loaded=False)
        # Settings › Telemetry: show the Power delivery rails whatever the
        # automatic detection decided, for a mod being wired or tested.
        self._vrm_manual = False
        self._vrm_seen = False
        self._last_vrm_sample: tuple[float, DashboardState] | None = None
        self._last_memory_sample = None
        self._updates_active = False
        self._state_cache = state_cache_for(controller)
        self._body_mode = ""
        self._module_columns = 0
        self._live_sample = None
        self._live_sample_at = 0.0
        self._smu_last_recovered_at: float | None = None
        self._smu_resume_until = 0.0
        self._smu_check_timer = QTimer(self)
        self._smu_check_timer.setSingleShot(True)
        self._smu_check_timer.timeout.connect(self._recheck_smu_repair)
        self._smu_contention: Contention | None = None
        self._smu_notice: Toast | None = None
        self._smu_notice_preferences = preferences
        self._smu_notice_due = False
        if preferences is not None:
            launches = min(
                SMU_NOTICE_INTERVAL,
                preferences.int_value(SMU_NOTICE_LAUNCHES_KEY, 0, maximum=SMU_NOTICE_INTERVAL) + 1,
            )
            preferences.settings.setValue(SMU_NOTICE_LAUNCHES_KEY, launches)
            self._smu_notice_due = launches >= SMU_NOTICE_INTERVAL

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self.scroll = DashboardScrollArea()
        self.content = QWidget()
        configure_responsive_scroll_area(self.scroll, self.content)
        self.content.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred,
        )
        self.layout = QVBoxLayout(self.content)
        # Match the shared page inset used by CPU/SMU and the other workspaces,
        # so every dashboard frame starts on the same visual grid after the
        # application sidebar.
        self.layout.setContentsMargins(18, 8, 18, 24)
        self.layout.setSpacing(12)
        self.scroll.setWidget(self.content)
        outer.addWidget(self.scroll, 1)

        self.body_host = QWidget()
        self.body_grid = QGridLayout(self.body_host)
        self.body_grid.setContentsMargins(0, 0, 0, 0)
        self.body_grid.setHorizontalSpacing(12)
        self.body_grid.setVerticalSpacing(12)
        self.layout.addWidget(self.body_host)

        self.main_host = QWidget()
        self.main_host.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Maximum,
        )
        self.main_layout = QVBoxLayout(self.main_host)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(12)

        # ── one header, three instruments, and the optional bands ────────
        self.board_header = BoardHeader()
        self.board_header.setVisible((preferences or UiPreferences()).bool_value(DASHBOARD_BOARD_HEADER_KEY, False))
        self.main_layout.addWidget(self.board_header)

        self.gpu_card = InstrumentPanel("gpu", "Graphics", columns=2)
        self.gpu_card.headline.add("clock", "Frequency", "MHz")
        self.gpu_card.headline.seal()
        # Grouped by what a reading is: heat, power, clocks on the left;
        # memory and state on the right. System memory sits with VRAM and
        # GTT because on this board they are carved out of the same RAM.
        for key, label, group, column in (
            ("temperature", "Temperature", "Thermal", 0),
            ("mos", "VRM MOS", "Thermal", 0),
            ("rail", "VRM GPU", "Thermal", 0),
            ("power", "GPU power", "Power", 0),
            ("voltage", "GPU voltage", "Power", 0),
            ("mclk", "MCLK", "Clocks", 0),
            ("socclk", "SOCCLK", "Clocks", 0),
            ("fclk", "FCLK", "Clocks", 0),
            ("tpm", "TPM", "Security", 0),
            ("secure_boot", "Secure Boot", "Security", 0),
            ("iommu", "IOMMU", "Security", 0),
            ("vram", "VRAM", "Memory", 1),
            ("gtt", "GTT", "Memory", 1),
            ("ram", "System memory", "Memory", 1),
            ("load", "GPU load", "Status", 1),
            ("cu", "Compute Units", "Status", 1),
            ("governor", "Governor", "Status", 1),
            ("range", "Requested range", "Status", 1),
            ("pcie", "PCIe link", "Status", 1),
            ("vbios", "VBIOS", "Status", 1),
        ):
            self.gpu_card.details.add(key, label, group=group, column=column)
        self.telemetry_repair_button = QPushButton(tr("Repair BC250 telemetry"))
        self.telemetry_repair_button.setProperty("dashboardTelemetryAction", True)
        self.telemetry_repair_button.clicked.connect(self._request_telemetry_repair)
        self.telemetry_repair_button.hide()
        self.gpu_card.extras.addWidget(self.telemetry_repair_button)
        self.gpu_card.add_action("Configure Governor")
        self.gpu_card.add_action("Configure CUs", module="cu")

        self.cpu_card = InstrumentPanel("cpu", "Processor")
        self.cpu_card.headline.add("clock", "Frequency", "GHz")
        self.cpu_card.headline.seal()
        for key, label, group in (
            ("temperature", "Core temperature", "Thermal"),
            ("rail", "VRM CPU", "Thermal"),
            ("load", "CPU usage", "Activity"),
            ("voltage", "Core voltage", "Activity"),
            ("oc", "Registered OC", "Activity"),
        ):
            self.cpu_card.details.add(key, label, group=group)
        self.cores_summary = CoreMonitor()
        self.cpu_card.extras.addWidget(self.cores_summary)
        # One button: the CPU module merged its monitoring and configuration
        # into a single workspace, so "overview" is no longer a place to go.
        self.cpu_card.add_action("Configure CPU")

        self.fan_card = InstrumentPanel("fans", "Cooling")
        self.fan_card.headline.add("rpm", "Fan speed", "RPM")
        self.fan_card.headline.seal()
        # The fan and the air it moves over the board, then the drive: its
        # temperatures, how full it is, and the swap that lives on it. Last,
        # the BIOS image: stock or modded decides what the board offers.
        for key, label, group in (
            ("duty", "PWM duty", "Fan"),
            ("mode", "PWM mode", "Fan"),
            ("board", "Board temperature", "Fan"),
            ("nvme", "Temperature", "M.2 drive"),
            ("hotspot", "Hotspot", "M.2 drive"),
            ("storage", "Used", "M.2 drive"),
            ("swap", "Swap", "M.2 drive"),
            ("bios", "Version", "BIOS"),
        ):
            self.fan_card.details.add(key, label, group=group)
        self.fan_card.add_action("Fan Control")
        self.fan_card.add_action("Automatic curve", action="fans_curve")

        self.instruments = (self.cpu_card, self.gpu_card, self.fan_card)
        self.modules_host = QWidget()
        self.modules_grid = QGridLayout(self.modules_host)
        self.modules_grid.setContentsMargins(0, 0, 0, 0)
        self.modules_grid.setHorizontalSpacing(12)
        self.modules_grid.setVerticalSpacing(12)
        self.main_layout.addWidget(self.modules_host)
        for panel in self.instruments:
            panel.activated.connect(self._open_module)
            panel.action_requested.connect(self.action_requested)

        # Subsystems that not every board has. Each one is a band under the
        # instruments rather than a column of "Not detected" inside them.
        self.memory_summary = DashboardMemorySummary(live_action=True)
        # Same surface as the panels and the power band: one screen, one
        # material. The widget keeps its own behaviour.
        self.memory_summary.setProperty("instrumentPanel", True)
        self.memory_monitor = gddr6_monitor_for(controller)
        self.memory_summary.live_toggled.connect(self.memory_monitor.set_live)
        self.memory_summary.prepare_requested.connect(self._prepare_memory_readings)
        self.memory_monitor.changed.connect(self._apply_memory_reading)
        self.main_layout.addWidget(self.memory_summary)

        # Everything the PMIC reports, not only the two temperatures. A stock
        # board has no I2C link to it, so the whole band stays away.
        # Columns read as pairs: input and total, then each rail's voltage,
        # current and temperature for CPU over GPU. Every label is unique;
        # "VRM CPU" used to name both a voltage and a temperature.
        self.vrm_strip = InstrumentBand("Power delivery")
        for key, label in (
            ("input", "12V in"),
            ("total", "VRM power"),
            ("cpu_voltage", "CPU rail voltage"),
            ("gpu_voltage", "GPU rail voltage"),
            ("cpu_current", "CPU current"),
            ("gpu_current", "GPU current"),
            ("cpu_temperature", "CPU rail temperature"),
            ("gpu_temperature", "GPU rail temperature"),
        ):
            self.vrm_strip.add(key, label)
        # A stock board only ever said "Requires the I2C modification", with
        # nothing about where the readings are then switched on.
        self.vrm_help_button = QPushButton(tr("How to enable"))
        self.vrm_help_button.setProperty("dashboardCardAction", True)
        self.vrm_help_button.clicked.connect(self._show_vrm_help)
        self.vrm_help_button.hide()
        # Where the "Requires the I2C modification" note was, at the right of
        # the title like the GDDR6 card's "Monitor live": the dialog says that
        # and what to do about it.
        self.vrm_strip.head.addWidget(self.vrm_help_button, 0, Qt.AlignmentFlag.AlignVCenter)
        # The driver is there but wedged (one stale word for every register):
        # the fix is a driver restart, which nobody should have to type.
        self.vrm_repair_button = QPushButton(tr("Repair sensor"))
        self.vrm_repair_button.setProperty("dashboardCardAction", True)
        self.vrm_repair_button.clicked.connect(lambda: self.action_requested.emit("repair_vrm_sensor"))
        self.vrm_repair_button.hide()
        self.vrm_strip.head.addWidget(self.vrm_repair_button, 0, Qt.AlignmentFlag.AlignVCenter)
        self.main_layout.addWidget(self.vrm_strip)

        self.readiness = PreparationSidebar()
        self.readiness.prepare_requested.connect(self.dependency_action_requested)
        self.readiness.dependency_action_requested.connect(
            self.dependency_action_requested
        )
        self.readiness.driver_support_requested.connect(self.driver_support_requested)

        self.footer = DashboardFooter(self)
        self.footer.repositories_clicked.connect(
            lambda: self.action_requested.emit("repositories")
        )
        self.footer.contact_clicked.connect(self._open_contact)
        self.footer.telegram_clicked.connect(self._open_telegram)
        self.footer.report_clicked.connect(self._open_report)
        self.footer.support_clicked.connect(self._open_support)
        self.footer.update_clicked.connect(self._badge_clicked)
        self.readiness.set_header_actions(self.footer)
        self.footer.set_report_glow(report_glow_enabled())
        self.contact_button = self.footer.contact_button
        self.telegram_button = self.footer.telegram_button
        self.report_button = self.footer.report_button
        self.support_button = self.footer.support_button
        self.update_button = self.footer.update_button
        # The only place this application reaches the network itself, so it is
        # kept off the UI thread and never reports a failure. See
        # bc250cc.infrastructure.reports.release_check for the rules it follows.
        self._release_executor = BackgroundExecutor(self)
        # The bubble opens on its own every time this screen is reached while
        # an update is available, and again whenever the badge is clicked -
        # it is meant to nag gently rather than be seen once and forgotten.
        self.update_callout = UpdateCallout(self)
        self.update_callout.action_clicked.connect(self._follow_update_advice)
        self.update_callout.dismissed.connect(self._callout_dismissed)
        self._install_source = None
        # Whether there is an update to announce at all. The bubble is taken
        # off screen for all sorts of reasons — another page, a scroll, a
        # panel covering the shell — and every one of them needs to know
        # whether bringing it back is still the right thing to do.
        self._update_pending = False
        # Notices already shown this session (see _announce_attention).
        self._announced: set[str] = set()
        # Parented to this page, so a pending retry dies with it rather than
        # firing into a destroyed widget once this page is gone.
        self._callout_retries = 0
        self._callout_retry_timer = QTimer(self)
        self._callout_retry_timer.setSingleShot(True)
        self._callout_retry_timer.timeout.connect(self._place_callout)
        # Scrolling is not the only thing that moves the badge: a refresh can
        # relayout the page under it, and the window can be resized. Neither
        # emits a scroll, so the bubble asks where the badge is rather than
        # waiting to be told.
        self._callout_anchored_at = QRect()
        self._callout_follow_timer = QTimer(self)
        self._callout_follow_timer.setInterval(250)
        self._callout_follow_timer.timeout.connect(self._follow_callout)
        self.layout.addStretch(1)
        self.scroll.viewport_width_changed.connect(self._reflow)
        # The badge scrolls with the page but the bubble is a child of the
        # window, so without this it stays where it was first drawn and ends
        # up pointing at whatever has scrolled into that spot.
        scrollbar = self.scroll.verticalScrollBar()
        if scrollbar is not None:
            scrollbar.valueChanged.connect(self._follow_callout)

        self._reflow(1400)
        self.apply_state(self.state)

        prefs = preferences or UiPreferences()
        interval_ms = int(prefs.settings.value("settings/telemetry_interval_ms", 1000) or 1000)
        if interval_ms not in (500, 1000, 2000):
            interval_ms = 1000

        self.timer = QTimer(self)
        self.timer.setInterval(interval_ms)
        self.timer.timeout.connect(self.refresh)
        self._refresher = AsyncRefresh(
            self,
            "dashboard-refresh",
            lambda: DashboardState.from_controller(
                self.controller, self._state_cache
            ),
            self.apply_state,
            self._refresh_failed,
        )
        self.live_timer = QTimer(self)
        self.live_timer.setInterval(interval_ms)
        self._live_refresher = AsyncRefresh(
            self,
            "dashboard-live-sensors",
            lambda: (time.monotonic(), self._state_cache.realtime_metrics()),
            self._apply_live_sample,
            self._live_failed,
        )
        self.live_timer.timeout.connect(self._live_refresher.request)
        # Read independently of the telemetry worker, which can itself be
        # waiting on a sensor when the SMU is unresponsive.
        self._smu_contention_refresh = AsyncRefresh(
            self, "dashboard-smu-contention", read_smu_contention, self._apply_smu_contention,
        )
        self._smu_contention_timer = QTimer(self)
        self._smu_contention_timer.setInterval(10000)
        self._smu_contention_timer.timeout.connect(self._smu_contention_refresh.request)

    def _open_module(self, key: str) -> None:
        action = {"cpu": "cpu_configuration", "fans": "fans_manual"}.get(key)
        if action:
            self.action_requested.emit(action)
        else:
            self.module_requested.emit(key)

    def set_updates_active(self, active: bool) -> None:
        was_active = self._updates_active
        self._updates_active = bool(active)
        if self._updates_active:
            if not was_active:
                self._defer_smu_repair_for_live_sample()
            self._check_for_update()
            if not self.timer.isActive():
                self.timer.start()
            self._refresher.activate(fresh_for=2.5)
            if callable(getattr(self.controller, "metricas_tiempo_real", None)):
                self.live_timer.start()
                self._live_refresher.activate(fresh_for=0.75)
        else:
            self._refresher.set_active(False)
            self.timer.stop()
            self._live_refresher.set_active(False)
            self.live_timer.stop()

    def feed_state(self, active: bool) -> None:
        """Keep reading the tools snapshot for another page while hidden.

        Only the five-second state read runs; the one-second live sample stays
        off, since nothing outside the Dashboard shows it.
        """
        self._feeding = bool(active)
        if active:
            if not self.timer.isActive():
                self.timer.start()
            self._refresher.activate(fresh_for=2.5)
        elif not self._updates_active:
            self._refresher.set_active(False)
            self.timer.stop()

    def retranslate_dynamic_copy(self) -> None:
        self.readiness.retranslate_dynamic_copy()
        self._apply_boot_security_rows(self.gpu_card.details)
        if getattr(self.state, "loaded", False):
            self._apply_bios_row(self.fan_card.details["bios"], self.state)

    def _apply_smu_contention(self, status: Contention | None) -> None:
        if status is None:
            return
        if status != self._smu_contention:
            self._dismiss_smu_notice()
            self._smu_contention = status
        if status == "timeout" and self._smu_notice_due:
            self._announce_attention(self.state)

    def _dismiss_smu_notice(self) -> None:
        notice, self._smu_notice = self._smu_notice, None
        if notice is not None and not sip.isdeleted(notice):
            notice.dismiss(immediate=True)

    def set_telemetry_interval(self, interval_ms: int) -> None:
        ms = int(interval_ms)
        if ms not in (500, 1000, 2000):
            ms = 1000
        self.timer.setInterval(ms)
        self.live_timer.setInterval(ms)

    def refresh_temperature_unit(self) -> None:
        """°C ↔ °F: draw the last state again rather than wait for a sample."""
        if getattr(self.state, "loaded", False):
            self._unrendered_state = self.state
            if not offscreen_in_shown_window(self):
                self._render_state()
        self._apply_memory_reading(self.memory_monitor.reading)

    def _apply_live_sample(self, sample) -> None:
        sampled_at, metrics = sample
        if time.monotonic() - sampled_at > self.LIVE_SAMPLE_MAX_AGE:
            metrics = {}
        self._live_sample_at = sampled_at
        self._live_sample = metrics
        self.state = self.state.with_live_metrics(metrics)
        self._remember_smu_recovery(self.state)
        self._apply_gpu_card(self.state)
        self._apply_cpu_card(self.state)
        # The board and drive temperatures moved to the cooling card, and this
        # is the path that carries them: without it they would only change on
        # a full refresh while every other sensor ticked.
        self._apply_fan_card(self.state)
        self._mark_still_reading(self.state)
        if self._smu_repair_needed(self.state):
            self._announce_attention(self.state)

    def _live_failed(self, message: str) -> None:
        self._apply_live_sample((time.monotonic(), {}))
        self._refresh_failed(message)

    def refresh(self) -> None:
        # The timer also runs while another page is fed from here (see
        # feed_state); its ticks must read for that page too, or it shows
        # the snapshot it opened with until it is left and opened again.
        if self._updates_active or getattr(self, "_feeding", False):
            self._refresher.request()

    def refresh_now(self) -> None:
        """Something this page shows has just changed: read it again now."""
        if self.isVisible():
            self._defer_smu_repair_for_live_sample()
        self._refresher.request_fresh()

    def _refresh_failed(self, message: str) -> None:
        self.setToolTip(message)

    def _check_for_update(self) -> None:
        """Ask once per session, in the background, and stay quiet on failure.

        The published version is cached for hours by the layer below, so this
        reaches the network at most once even across several launches. A host
        with no internet, a proxy in the way or the preference switched off
        simply never shows the badge; nothing is logged at the user.
        """
        if not update_checks_enabled():
            return
        # Asked on every arrival at this screen, as intended. It is cheap:
        # the layer below keeps the published version for
        # ``release_check.CACHE_SECONDS``, so most arrivals are a local string
        # comparison and the network is touched at most once per window.
        # ``BackgroundExecutor.start`` refuses a duplicate key, so a fast
        # double navigation cannot stack two reads either.
        self._release_executor.start(
            "release-check",
            _look_for_update,
            self._apply_update_status,
            lambda _message: None,
        )

    def _apply_update_status(self, result: object) -> None:
        status = getattr(result, "status", None)
        source = getattr(result, "source", None)
        published = str(getattr(status, "published", "") or "")
        available = bool(getattr(status, "update_available", False))
        self._install_source = source
        self._update_pending = available
        self.footer.announce_update(published if available else "")
        if not available:
            self.update_callout.hide()
            return
        self._describe_update(published, source)
        self._show_callout()

    def _describe_update(self, published: str, source: object) -> None:
        """Say what to do, which depends entirely on how this copy was installed."""
        del source
        detail = tr_format("Version {version} is available", version=published)
        # The updater reads the release notes and installs the package that
        # matches this installation, whichever channel it came from.
        action = tr("See what's new")
        self.update_callout.set_message(version=published, detail=detail, action=action)

    def _show_callout(self) -> None:
        # Deferred: on the first arrival this page may not be inside a shown
        # window yet, and a bubble cannot be placed against a widget that has
        # no position.
        self._callout_retries = 0
        self._callout_retry_timer.start(0)

    def _place_callout(self) -> None:
        window = self.footer.update_button.window()
        if window is not None and getattr(window, "is_presenting_overlay", bool)():
            # The first-run panel, or the guided tour. Both are meant to be the
            # only thing on screen, and this bubble is a sibling that would
            # otherwise be drawn over them. Wait without spending the retries:
            # the user may well take a minute over those, and the bubble is
            # still wanted afterwards.
            self.update_callout.hide()
            self._callout_retry_timer.start(400)
            return
        updater = getattr(window, "update_dialog", None) if window is not None else None
        if updater is not None and updater.isVisible():
            # The updater is open, so the bubble would only repeat it — drawn
            # on top of the window that is installing the very update it
            # announces. It comes back if the updater is closed unfinished.
            self.update_callout.hide()
            self._callout_retry_timer.start(400)
            return
        if window is None or not window.isVisible():
            # A cached release check can resolve before the main window is
            # actually shown - the common case on a cold start straight into
            # the dashboard, where the answer is often already in cache. Keep
            # trying briefly instead of dropping the bubble silently; give up
            # quietly after a few seconds rather than retry forever.
            self._callout_retries += 1
            if self._callout_retries <= 40:
                self._callout_retry_timer.start(75)
            return
        if not self._update_pending or not self.isVisible():
            # This bubble belongs to this page. Reparenting it to the window is
            # what lets it hang outside the scroll area, and it is also what
            # stops it noticing that the user has gone to another module — so
            # the page says so itself.
            self.update_callout.hide()
            self._callout_follow_timer.stop()
            return
        # From here the bubble is wanted, whether or not it can be drawn this
        # instant. Watching starts now rather than after a successful
        # placement: the badge may be below the fold, or the page may not have
        # been laid out yet, and both of those resolve themselves a moment
        # later with nothing to announce them.
        self._callout_follow_timer.start()
        if not self._badge_is_on_screen():
            # Scrolled past. A bubble whose tail points off the top of the
            # viewport is worse than no bubble: it labels whatever happens to
            # be under it now.
            self.update_callout.hide()
            return
        self.update_callout.point_at(self.footer.update_button)
        self._callout_anchored_at = self._badge_rect()

    def _badge_rect(self) -> QRect:
        """Where the badge sits in the window right now."""
        badge = self.footer.update_button
        return QRect(badge.mapTo(self, QPoint(0, 0)), badge.size())

    def _badge_is_on_screen(self) -> bool:
        """Whether the update badge is actually inside the scrolled viewport."""
        badge = self.footer.update_button
        if badge.isHidden() or badge.width() <= 0:
            return False
        viewport = self.scroll.viewport()
        if viewport is None:
            return True
        top_left = badge.mapTo(viewport, QPoint(0, 0))
        return viewport.rect().intersects(QRect(top_left, badge.size()))

    def _follow_callout(self) -> None:
        """Re-decide where the bubble goes, or whether it goes at all.

        Cheap enough to run on every scroll step: it does nothing at all
        unless there is an update to announce.
        """
        if not self._update_pending:
            self._callout_follow_timer.stop()
            return
        if (
            not self.update_callout.isHidden()
            and self._badge_rect() == self._callout_anchored_at
        ):
            # Nothing moved. Re-placing anyway would fight the user for the
            # scroll position of a bubble they are reading.
            return
        self._place_callout()

    def dismiss_floating_callout(self) -> None:
        """Step aside while a full-window panel owns the screen.

        The bubble is a child of the window, not of this page, so a panel that
        opens after it has been placed does not cover it. It is taken off and
        asked to place itself again, which it will only manage once the window
        says nothing is covering the shell any more.
        """
        if self.update_callout.isHidden():
            return
        self.update_callout.hide()
        self._callout_retries = 0
        self._callout_retry_timer.start(400)

    def showEvent(self, event) -> None:  # noqa: N802 - Qt API name
        super().showEvent(event)
        if self._smu_notice_due:
            self._smu_contention_refresh.set_active(True)
            self._smu_contention_refresh.request_fresh()
            self._smu_contention_timer.start()
        self._defer_smu_repair_for_live_sample()
        self._render_state()
        self._sync_smu_repair(self.state)
        if self._update_pending:
            self._show_callout()

    def hideEvent(self, event) -> None:  # noqa: N802 - Qt API name
        """Leaving the dashboard takes it away.

        It announces an update from this page's own badge; on the fans page it
        would be a bubble with a tail pointing at nothing.
        """
        super().hideEvent(event)
        self._smu_contention_timer.stop()
        self._smu_contention_refresh.set_active(False)
        self._smu_contention = None
        self._dismiss_smu_notice()
        self._smu_check_timer.stop()
        self.update_callout.hide()
        self._callout_retry_timer.stop()
        self._callout_follow_timer.stop()

    def _callout_dismissed(self) -> None:
        """Closing the bubble leaves the badge pulsing; nothing is lost."""
        return

    def _follow_update_advice(self) -> None:
        if self.receivers(self.update_requested) > 0:
            self.update_callout.hide()
            self.update_requested.emit()
            return
        self._open_releases()

    def _badge_clicked(self) -> None:
        """Re-open the bubble. Nothing else.

        The badge is a notification, not a command. Pressing it explains what
        is available and how to get it; the bubble's own button is the only
        thing that acts. An earlier version fell through to opening a browser
        when the bubble could not be placed, which made one click mean two
        different things depending on window state.
        """
        self._place_callout()

    def _open_releases(self) -> None:
        opened, message = open_external_url(RELEASES_PAGE_URL)
        if opened:
            return
        InfoDialog(
            tr("Official repositories"),
            message,
            icon_name="warning_orange",
            parent=self,
        ).exec()

    def _open_contact(self) -> None:
        opened, message = open_external_url(CONTACT_URL)
        if opened:
            return
        InfoDialog(
            "Contact link could not be opened",
            message,
            icon_name="warning_orange",
            parent=self,
            eyebrow="CONTACT",
            notice=tr_format("Copy this address manually: {url}", url=CONTACT_URL),
            tone="orange",
        ).exec()

    def _open_telegram(self) -> None:
        opened, message = open_external_url(TELEGRAM_URL)
        if opened:
            return
        InfoDialog(
            "Contact link could not be opened",
            message,
            icon_name="warning_orange",
            parent=self,
            eyebrow="CONTACT",
            notice=tr_format("Copy this address manually: {url}", url=TELEGRAM_URL),
            tone="orange",
        ).exec()

    def _open_report(self) -> None:
        # The form is a page of Settings (Support), not a window of its own.
        self.action_requested.emit("support")

    def _open_support(self) -> None:
        opened, message = open_external_url(SUPPORT_URL)
        if opened:
            return
        InfoDialog(
            "Support page could not be opened",
            message,
            icon_name="warning_orange",
            parent=self,
            eyebrow="SUPPORT",
            notice=tr_format("Copy this address manually: {url}", url=SUPPORT_URL),
            tone="orange",
        ).exec()

    @staticmethod
    def _smu_metrics_recovered(state: DashboardState) -> bool:
        """The stock layout is broken, but the main GPU readings have valid sources."""
        return (
            state.gpu_metrics_recommendation == "disable_smu_reporting_patch"
            and 100 <= state.governor_frequency_mhz <= 3000
            and 0 < state.gpu_temperature_c <= 130
            and 400 <= state.gpu_voltage_mv <= 1400
        )

    def _remember_smu_recovery(self, state: DashboardState) -> None:
        if self._smu_metrics_recovered(state):
            self._smu_last_recovered_at = time.monotonic()
        elif state.gpu_metrics_recommendation != "disable_smu_reporting_patch" or state.gpu_telemetry_repair_pending:
            self._smu_last_recovered_at = None

    def _defer_smu_repair_for_live_sample(self) -> None:
        """Give a paused sampler time to refresh before raising a new warning."""
        now = time.monotonic()
        if (
            callable(getattr(self.controller, "metricas_tiempo_real", None))
            and self.telemetry_repair_button.isHidden()
            and (not self._live_sample or now - self._live_sample_at > self.LIVE_SAMPLE_MAX_AGE)
        ):
            self._smu_resume_until = now + self.LIVE_SAMPLE_MAX_AGE

    def _smu_recovery_wait(self, state: DashboardState) -> float:
        if state.gpu_metrics_recommendation != "disable_smu_reporting_patch":
            return 0.0
        deadline = self._smu_resume_until
        if self._smu_last_recovered_at is not None:
            deadline = max(deadline, self._smu_last_recovered_at + self.SENSOR_DISPLAY_GRACE_SECONDS)
        return max(0.0, deadline - time.monotonic())

    def _smu_repair_needed(self, state: DashboardState) -> bool:
        return state.gpu_telemetry_repair_pending or (
            state.gpu_metrics_layout_mismatch
            and not self._smu_metrics_recovered(state)
            and self._smu_recovery_wait(state) == 0
        )

    def _recheck_smu_repair(self) -> None:
        if self.isVisible():
            self._sync_smu_repair(self.state)
            self._announce_attention(self.state)

    def _request_telemetry_repair(self) -> None:
        state = getattr(self, "state", None)
        if state is not None and not state.gpu_telemetry_repair_available:
            # Nothing to apply from here on this kernel: the fix is in the BIOS.
            self._show_telemetry_layout_guide()
            return
        try:
            self.controller.reparar_telemetria_8core()
        except Exception:
            logger.exception("Eight-core GPU telemetry repair could not be started")

    def _show_telemetry_layout_guide(self) -> None:
        # Plain steps for the kernel that is running. The recommended route is
        # MeiMeiDXE v3 with its SMU patch on; a kernel that reads only the
        # stock table (Bazzite's) needs the patch off instead. When the layout
        # could not be told, the recommended steps carry the Bazzite exception.
        recommendation = getattr(getattr(self, "state", None), "gpu_metrics_recommendation", "")
        if recommendation == "disable_smu_reporting_patch":
            steps = tr(TELEMETRY_GUIDE_PATCH_OFF)
        else:
            steps = tr_format(TELEMETRY_GUIDE_PATCH_ON, page=tr("Firmware (BIOS)"))
            if recommendation != "enable_smu_reporting_patch":
                steps += "\n\n" + tr(TELEMETRY_GUIDE_BAZZITE_NOTE)
        # Everything goes in the body: the notice box is sized for one line
        # and clipped longer text.
        InfoDialog(
            TELEMETRY_GUIDE_TITLE,
            f"{tr(TELEMETRY_GUIDE_BODY)}\n\n{steps}",
            icon_name="warning_orange",
            parent=self,
            eyebrow=TELEMETRY_GUIDE_CODE,
            tone="orange",
        ).exec()

    def apply_state(self, state: DashboardState) -> None:
        if self._live_sample and time.monotonic() - self._live_sample_at <= self.LIVE_SAMPLE_MAX_AGE:
            state = state.with_live_metrics(self._live_sample)
        self.state = state
        self._remember_smu_recovery(state)
        # While Additional settings is open the Dashboard keeps reading the
        # state for it (feed_state) but is not on screen: its cards and its
        # own copy of the preparation panel are drawn when it is shown again.
        self._unrendered_state = state
        if not offscreen_in_shown_window(self):
            self._render_state()
        self.state_applied.emit(state)
        self._announce_attention(state)

    def _render_state(self) -> None:
        state = getattr(self, "_unrendered_state", None)
        self._unrendered_state = None
        if state is None:
            return
        self._apply_gpu_card(state)
        self._apply_cpu_card(state)
        self._apply_fan_card(state)
        self.readiness.set_state(state)
        self._mark_still_reading(state)

    def _mark_still_reading(self, state: DashboardState) -> None:
        """Before the first read returns, an empty field says so instead of "Not detected".

        The first read takes a moment; showing "Not detected" meanwhile made a
        working fan, governor and VRM look missing for the first seconds.
        """
        if state.loaded:
            return
        absent, reading = tr("Not detected"), tr("Checking…")
        for label in self.findChildren(QLabel):
            if label.text() == absent:
                label.setText(reading)

    def _announce_attention(self, state: DashboardState) -> None:
        """Say once per session what the installed tools need, as a toast.

        Only while the dashboard is on screen, so a notice is never spent
        on a page the owner is not looking at.
        """
        if not self.isVisible():
            return
        # Halfway through an install a driver or helper reads as damaged;
        # the inventory is read again when the workflow ends.
        window = self.window()
        watch = getattr(window, "workflow_watch", None)
        console = getattr(window, "console", None)
        if getattr(watch, "pending", 0) or getattr(console, "busy", False):
            return
        # Not over the welcome screen or the tour: the first steps come first,
        # and the window asks again when they end (announce_pending_attention).
        presenting = getattr(window, "is_presenting_overlay", None)
        if getattr(window, "_first_run_pending", False) or (
            callable(presenting) and presenting()
        ):
            return
        for item in attention_items(getattr(state, "preparation_tools", {}) or {}):
            if item.key in self._announced:
                continue
            self._announced.add(item.key)
            show_toast(self, item.title, item.message, tone=item.tone)

        # Announce an unresolved layout mismatch once. The card keeps the
        # repair control available after the toast closes.
        if (
            self._smu_repair_needed(state)
            and "gpu_telemetry_layout_mismatch" not in self._announced
        ):
            self._announced.add("gpu_telemetry_layout_mismatch")
            title = (
                tr("Restart to finish telemetry repair")
                if state.gpu_telemetry_repair_pending
                else tr("How to fix BC250 telemetry")
            )
            pending = state.gpu_telemetry_repair_pending
            message = "" if pending else tr("Click to view details about BC250 8-core SMU telemetry.")
            show_toast(
                self,
                title,
                message,
                tone="orange",
                duration_ms=9000,
                on_click=None if pending else self._request_telemetry_repair,
            )
        if self._smu_notice_due and self._smu_contention == "timeout" and self._smu_notice is None:
            self._smu_notice = show_toast(
                self,
                SMU_TIMEOUT_TITLE,
                SMU_TIMEOUT_DETAIL,
                tone="orange",
                on_click=lambda: self.action_requested.emit("telemetry_settings"),
            )
            if self._smu_notice is not None:
                self._smu_notice_due = False
                self._smu_notice_preferences.settings.setValue(SMU_NOTICE_LAUNCHES_KEY, 0)

    def announce_pending_attention(self) -> None:
        """Say what was held back while the welcome screen or tour was up."""
        state = getattr(self, "state", None)
        if state is not None:
            self._announce_attention(state)

    def _apply_board_header(self, state: DashboardState) -> None:
        """What the machine is, and whether anything needs looking at."""
        cores_known = 0 < state.cpu_physical_cores <= state.cpu_logical_cores
        self.board_header.set_specification(
            (
                state.gpu_summary,
                tr_format(
                    "{cores} cores / {threads} threads",
                    cores=state.cpu_physical_cores,
                    threads=state.cpu_logical_cores,
                )
                if cores_known
                else "",
                f"{state.active_cus} / {state.total_cus} " + tr("Compute Units")
                if state.cu_state_available
                else "",
                # Capacity, not usage: the header says what the board has,
                # and the summary drops the "used /" half when nothing is.
                self._capacity(state.vram_summary) + " " + tr("VRAM")
                if state.vram_total_bytes
                else "",
            )
        )
        # One line for the whole board: the hottest thing decides it, because
        # that is the only reading that turns into damage if ignored.
        hottest = max(
            state.cpu_temperature_c,
            state.gpu_temperature_c,
            state.vrm_temperature_c,
        )
        if hottest > 0:
            self.board_header.set_hotspot(
                self._format_temperature(hottest, decimals=0),
                "red" if hottest >= 90 else "orange" if hottest >= 80 else "gray",
            )
        else:
            self.board_header.set_hotspot("Not detected", "gray")
        if state.vrm_alerts:
            self.board_header.set_status("Attention", "orange")
        elif hottest <= 0:
            self.board_header.set_status("Not detected", "gray")
        elif hottest >= 90:
            self.board_header.set_status("Attention", "red")
        else:
            self.board_header.set_status("Running", "green")

    def _apply_gpu_card(self, state: DashboardState) -> None:
        if state.gpu_state_available:
            status = "running" if state.governor_running else "stopped"
            tone = "green" if state.governor_running else "orange"
        else:
            status, tone = "Not detected", "gray"
        self.gpu_card.set_status(status, tone)

        smu_patch_recovered = self._smu_metrics_recovered(state)
        invalid_telemetry = state.gpu_telemetry_invalid and not smu_patch_recovered
        temperature = (
            tr("Invalid")
            if invalid_telemetry and state.gpu_temperature_c <= 0
            else self._format_temperature(state.gpu_temperature_c, decimals=0)
        )
        utilization = (
            self._format_percent(state.gpu_utilization_percent)
            if state.gpu_state_available or state.performance_available
            else "Not detected"
        )
        self.gpu_card.headline.set_value(
            "clock",
            str(state.governor_frequency_mhz)
            if state.governor_frequency_mhz > 0
            else "--",
        )

        details = self.gpu_card.details
        details["temperature"].set_value(temperature)
        details["load"].set_value(utilization)
        details["voltage"].set_value(
            tr("Invalid")
            if invalid_telemetry and state.gpu_voltage_mv <= 0
            else self._format_voltage(state.gpu_voltage_mv)
        )
        details["temperature"].set_tone(self._heat(state.gpu_temperature_c))
        details["power"].set_value(self._format_power(state.gpu_power_w))
        # Two fixed rows: the board's own MOSFET sensor, which every BC-250
        # has, and the PMBus graphics rail, which needs the I2C wires.
        details["mos"].set_value(self._format_temperature(state.vrm_mos_temperature_c))
        details["mos"].set_tone(self._heat(state.vrm_mos_temperature_c, warm=80))
        details["rail"].set_value(
            self._format_temperature(state.vrm_gpu_temperature_c)
            if state.vrm_source == "pmbus"
            else "Not detected"
        )
        details["rail"].set_tone("warning" if state.vrm_alerts else "")
        details["mclk"].set_value(
            tr("Invalid")
            if invalid_telemetry and state.gpu_memory_frequency_mhz <= 0
            else self._format_mhz(state.gpu_memory_frequency_mhz)
        )
        details["socclk"].set_value(self._format_mhz(state.gpu_soc_frequency_mhz))
        details["fclk"].set_value(self._format_mhz(state.gpu_fabric_frequency_mhz))
        details["vram"].set_value(*self._split_pair(state.vram_summary))
        details["gtt"].set_value(*self._split_pair(state.gtt_summary))
        details["governor"].set_value(self._governor_name(state) or status)
        details["range"].set_value(
            self._format_range(state.governor_min_mhz, state.governor_max_mhz),
            tr_format("Accepted {maximum} MHz", maximum=state.governor_max_mhz)
            if state.governor_max_mhz > 0
            else "",
        )
        details["pcie"].set_value(state.gpu_pcie_link or "Not detected")
        details["vbios"].set_value(state.gpu_vbios_version or "Not detected")
        cu_detail = state.cu_mode if state.cu_state_available else ""
        unbalanced = (
            state.cu_state_available
            and 0 < state.effective_cus < state.active_cus
        )
        if unbalanced:
            # 20 + 18 CUs perform like 18 + 18: the headline number alone
            # would promise performance the board does not deliver.
            cu_detail = tr_format(
                "{mode} · {effective} effective", mode=tr(state.cu_mode),
                effective=state.effective_cus,
            )
        details["cu"].set_value(
            f"{state.active_cus} / {state.total_cus}"
            if state.cu_state_available
            else "Not detected",
            cu_detail,
        )
        details["cu"].set_tone("warning" if unbalanced else "")

        self._sync_smu_repair(state)
        diagnostic_hint = tr("Advanced GPU diagnostics") if invalid_telemetry else ""
        details["voltage"].setToolTip(diagnostic_hint)
        details["mclk"].setToolTip(diagnostic_hint)
        self._update_vrm_strip(state)
        self._apply_board_header(state)
        self._apply_memory_summary()

    def _sync_smu_repair(self, state: DashboardState) -> None:
        repair_pending = state.gpu_telemetry_repair_pending
        wait = self._smu_recovery_wait(state)
        if (
            self.isVisible()
            and state.gpu_metrics_layout_mismatch
            and not self._smu_metrics_recovered(state)
            and not repair_pending
            and wait
        ):
            self._smu_check_timer.start(max(1, round(wait * 1000)))
        else:
            self._smu_check_timer.stop()
        # Without a boot argument to apply (every current BC-250 kernel), the
        # same button explains the BIOS setting instead of sitting disabled.
        guide_only = (
            state.gpu_metrics_layout_mismatch
            and not state.gpu_telemetry_repair_available
            and not repair_pending
        )
        self.telemetry_repair_button.setVisible(self._smu_repair_needed(state))
        self.telemetry_repair_button.setEnabled(
            guide_only
            or (
                state.gpu_metrics_layout_mismatch
                and state.gpu_telemetry_repair_available
                and not repair_pending
            )
        )
        self.telemetry_repair_button.setText(
            tr("Restart to finish telemetry repair")
            if repair_pending
            else tr("How to fix BC250 telemetry")
            if guide_only
            else tr("Repair BC250 telemetry")
        )

    def _apply_memory_summary(self) -> None:
        """Mirror the shared monitor; a page refresh never samples by itself.

        A dashboard refresh runs every few seconds and a real read costs a
        Polkit check, so sampling from here would prompt for a password on a
        loop. Only the live button asks for readings.
        """
        self.memory_monitor.refresh_status()
        self._apply_memory_reading(self.memory_monitor.reading)

    def _prepare_memory_readings(self) -> None:
        """Fetch the reviewed checkout the readings need, in the terminal."""
        self.memory_monitor.prepare()

    def _apply_memory_reading(self, reading) -> None:
        summary = self.memory_summary
        summary.set_live(bool(getattr(reading, "live", False)))
        now = time.monotonic()
        last = self._last_memory_sample
        reader_available = reading.live or reading.kernel_driver or reading.external_owns_smu
        if not reader_available and last and not reading.chips and reading.hardware_detected:
            reader_available = last[1].kernel_driver and now - last[0] <= self.SENSOR_DISPLAY_GRACE_SECONDS
        if reading.chips:
            if last is None or last[1] is not reading:
                self._last_memory_sample = (now, reading)
        elif not reader_available:
            self._last_memory_sample = None
        waiting = not reading.chips and reader_available and last is not None
        retained = waiting and now - last[0] <= self.SENSOR_DISPLAY_GRACE_SECONDS
        sample = last[1] if retained else reading
        chips = [(chip.index, chip.code, chip.temperature_c) for chip in sample.chips]
        summary.set_chips(chips, keep_layout=waiting)
        # The checkout is the one blocker the user can clear from here, so it
        # is the one that swaps the button rather than greying it out. The
        # others — no board, no helpers, wrong firmware — are stated instead:
        # nothing on this row would fix them.
        summary.set_ready(reading.repository_ready or reading.live or reading.kernel_driver)
        summary.live_button.setEnabled(reading.can_monitor or reading.live)
        # BC250-Telemetry's collector owns the SMU mailbox while it runs. Its
        # readings arrive on their own, so there is nothing for either button
        # to start, and offering one would invite a second sampler.
        # The manual override (Settings) lets a session start while that
        # collector is idle, so the button has to stay on the row then.
        overridden = reading.manual_override and reading.external_state in {"waiting", "stale"}
        external = reading.external_owns_smu or (waiting and last[1].external_owns_smu)
        kernel_sample = bool(reading.kernel_driver or (waiting and last[1].kernel_driver))
        summary.set_external((kernel_sample or (external and not overridden)) and not reading.live)
        if chips:
            summary.set_value(self._format_temperature(_number(sample.average_c)))
            hotspot = tr_format(
                "Hotspot {value}",
                value=self._format_temperature(_number(sample.hotspot_c)),
            )
            if retained:
                hotspot = tr("Waiting for sample")
            summary.set_detail(hotspot)
        else:
            # Read only during a live session: between sessions it is off, not
            # "waiting" for something that will never come on its own.
            summary.set_value("Waiting for sample" if reading.live or waiting else "Off")
            summary.set_detail("Unavailable" if waiting else "")
        # Why the button is off, when it is, or why the last session ended.
        # Saying nothing is what made this look broken: a disabled control
        # and an empty line beside it.
        notice = reading.notice()
        summary.detail.setToolTip(notice if waiting else "")
        summary.set_blocker("" if waiting or (kernel_sample and chips) else notice)

    def _apply_cpu_card(self, state: DashboardState) -> None:
        self.cpu_card.set_status(
            state.cpu_profile,
            "green" if state.performance_available else "gray",
        )
        self.cpu_card.headline.set_value(
            "clock",
            f"{state.cpu_frequency_mhz / 1000:.2f}"
            if state.cpu_frequency_mhz > 0
            else "--",
        )

        details = self.cpu_card.details
        details["temperature"].set_value(
            self._format_temperature(state.cpu_temperature_c)
        )
        details["temperature"].set_tone(self._heat(state.cpu_temperature_c))
        details["load"].set_value(
            self._format_percent(state.cpu_utilization_percent)
        )
        details["voltage"].set_value(self._format_voltage(state.cpu_voltage_mv))
        details["oc"].set_value(
            tr_format("{frequency} MHz", frequency=state.cpu_oc_frequency_mhz)
            if state.cpu_oc_active and state.cpu_oc_frequency_mhz > 0
            # No overclock saved is an answer, not a missing sensor.
            else "None",
            tr_format("Scale {scale}", scale=state.cpu_oc_scale)
            if state.cpu_oc_active and state.cpu_oc_scale is not None
            else "",
        )
        rail_value, rail_detail = self._cpu_rail(state)
        details["rail"].set_value(rail_value, rail_detail)
        cores_known = 0 < state.cpu_physical_cores <= state.cpu_logical_cores
        self.cores_summary.set_shape(
            tr_format(
                "{cores} cores / {threads} threads",
                cores=state.cpu_physical_cores,
                threads=state.cpu_logical_cores,
            )
            if cores_known
            else tr("Not detected")
        )
        # Every BC-250 has eight physical core positions. A stock firmware
        # exposes six to Linux; the monitor keeps all eight so the two it left
        # switched off stay on screen saying what they are.
        clocks = list(state.cpu_per_core_frequency_mhz)
        loads = list(state.cpu_per_core_percent)
        self.cores_summary.set_readings([
            CoreReading(
                index=index,
                frequency_mhz=_number(clocks[index]) if index < len(clocks) else 0.0,
                usage_percent=_number(loads[index]) if index < len(loads) else 0.0,
                online=True,
            )
            for index in range(max(len(clocks), len(loads)))
        ])

    def _apply_fan_card(self, state: DashboardState) -> None:
        self.fan_card.set_status(
            "PWM ready"
            if state.pwm_ready
            else "read only"
            if state.fan_state_available
            else "Not detected",
            "green"
            if state.pwm_ready
            else "orange"
            if state.fan_state_available
            else "gray",
        )
        self.fan_card.headline.set_value(
            "rpm", str(state.pump_fan_rpm) if state.fan_rpm_known else "--"
        )

        details = self.fan_card.details
        details["duty"].set_value(
            self._format_percent(state.pump_fan_duty_percent)
            if state.fan_duty_known
            else "Not detected"
        )
        details["board"].set_value(
            self._format_temperature(state.board_temperature_c)
        )
        details["board"].set_tone(self._heat(state.board_temperature_c, warm=70))
        # Who sets the duty says more than the raw pwm_enable value: the
        # system service, the board firmware, the desktop daemon or a hand-set
        # value. Before the owner is known, the channel mode still shows.
        details["mode"].set_value(
            FAN_OWNER_LABELS.get(state.fan_owner) or state.fan_mode or "Not detected"
        )
        # Neither the board nor the drive is a processor or a graphics
        # reading. They are the thermal environment this fan manages, and the
        # board sensor is one of the four inputs of its automatic curve.
        details["nvme"].set_value(
            self._format_temperature(state.nvme_temperature_c)
        )
        details["nvme"].set_tone(self._heat(state.nvme_temperature_c, warm=70))
        details["hotspot"].set_value(
            self._format_temperature(state.nvme_hotspot_temperature_c)
        )
        details["hotspot"].set_tone(
            self._heat(state.nvme_hotspot_temperature_c, warm=75, hot=82)
        )
        self._apply_bios_row(details["bios"], state)
        self._apply_boot_security_rows(self.gpu_card.details)
        for panel, key, summary, percent in (
            (self.gpu_card, "ram", state.memory_summary, state.memory_percent),
            (self.fan_card, "swap", state.swap_summary, 0.0),
            (self.fan_card, "storage", state.disk_summary, state.disk_percent),
        ):
            used, total = self._split_pair(summary)
            panel.details[key].set_value(used, total)
            panel.details[key].set_tone("warning" if percent >= 90 else "")
        self._apply_extra_disks(state)

    #: How the disks after the system one are named when they have no name
    #: of their own; a volume label is shown as the user wrote it.
    DISK_KIND_LABELS = {"system": "System", "home": "Home"}

    def _apply_extra_disks(self, state: DashboardState) -> None:
        """One "Storage" row per disk beyond the M.2 drive, external ones included.

        Rows follow the mount table: a drive plugged in gets its row on the
        next sample and loses it once it is unmounted.
        """
        details = self.fan_card.details
        # Folded until opened: each plugged-in drive would otherwise make the
        # cooling card taller on its own.
        details.set_collapsible("Storage", collapsed=True)
        wanted = {f"disk:{mountpoint}": item for mountpoint, *item in state.extra_disks}
        for key in [key for key in details.readings if key.startswith("disk:") and key not in wanted]:
            details.remove(key)
        for key, (label, kind, summary, percent) in wanted.items():
            reading = details.readings.get(key)
            if reading is None:
                reading = details.add(key, "", group="Storage", before="BIOS")
            # Set every time, untranslated unless it is a generic name: a USB
            # stick called "Backup" keeps its name in every language.
            name = self.DISK_KIND_LABELS.get(kind)
            reading.label.setText(tr(name) if name else label)
            reading.setToolTip(key.removeprefix("disk:"))
            used, total = self._split_pair(summary)
            reading.set_value(used, total)
            reading.set_tone("warning" if percent >= 90 else "")

    def _apply_bios_row(self, reading, state) -> None:
        """"P3.00" over "Chipset Menu"; the evidence one hover away."""
        version, variant = present_bios(state.bios_version, state.bios_variant)
        reading.set_value(version, variant)
        reading.setToolTip(tr(state.bios_evidence) if state.bios_evidence else "")

    def _apply_boot_security_rows(self, details) -> None:
        """TPM, Secure Boot and IOMMU status for the current boot (cached once)."""
        if not hasattr(self, "_boot_security_cache"):
            from bc250cc.application.firmware.secure_boot import boot_status
            self._boot_security_cache = boot_status()
        for key, _, value, detail in self._boot_security_cache.security_rows():
            details[key].set_value(value, detail)

    @classmethod
    def _capacity(cls, summary: str) -> str:
        """The total half of "153 MB / 256 MB", or the whole of "256 MB"."""
        total = cls._split_pair(summary)[1].removeprefix("/ ").strip()
        return total or str(summary).strip()

    #: The service identifiers are what systemd calls these, not what a
    #: person calls them: "cyan-skillfish-governor-smu" did not fit its cell
    #: and told the reader nothing the board name does not.
    GOVERNOR_NAMES = {
        "cyan-skillfish-governor-smu": "Cyan Skillfish",
        "oberon-governor": "Oberon Governor",
    }

    @classmethod
    def _governor_name(cls, state) -> str:
        backend = str(state.governor_backend or "")
        return cls.GOVERNOR_NAMES.get(backend, backend)

    @staticmethod
    def _heat(value_c: float, *, warm: float = 80, hot: float = 90) -> str:
        """A reading the user should look at twice is not the same colour.

        The thresholds are per sensor: 80 °C is unremarkable on this APU and
        alarming on an NVMe drive, so each caller names its own.
        """
        if value_c <= 0:
            return ""
        if value_c >= hot:
            return "danger"
        return "warning" if value_c >= warm else ""

    @staticmethod
    def _format_mhz(value_mhz: int) -> str:
        return f"{value_mhz} MHz" if value_mhz > 0 else "Not detected"

    @staticmethod
    def _format_voltage(value_mv: int) -> str:
        return f"{value_mv / 1000:.3f} V" if value_mv > 0 else "Not detected"

    @staticmethod
    def _split_pair(summary: str) -> tuple[str, str]:
        """"238 MB / 5.2 GB" reads better as a number with its capacity under."""
        used, separator, total = str(summary).partition(" / ")
        if not separator:
            return summary, ""
        return used, f"/ {total}"

    def _cpu_rail(self, state) -> tuple[str, str]:
        """What the processor's own VRM reports, when anything does."""
        if state.vrm_source != "pmbus":
            return "Not detected", ""
        # Temperature only. The rail's power comes and goes (an idle CPU rail
        # reads 0 W), and the line under the value appearing and vanishing made
        # the whole card jump. The power band below already shows it.
        return self._format_temperature(state.vrm_cpu_temperature_c), ""

    def _show_vrm_help(self) -> None:
        """Where the power delivery readings come from on this board: the I2C
        modification with its photo guide, and Hexxeh's two kernel drivers."""
        # The guide lives in Settings › Telemetry now, next to the rows that
        # install what it describes. No wires at all is the shortest way,
        # where this system can build it, so that tab opens first.
        drivers = kernel_sensor_drivers()
        tab = "vrm" if str((drivers.get("vrm_sensor") or {}).get("state")) == "not-installed" else "i2c"
        self.action_requested.emit(f"sensor_guide:{tab}")

    def _update_vrm_strip(self, state) -> None:
        """Keep the rail rows visible during short interruptions in sampling."""
        strip = self.vrm_strip
        available = state.vrm_source == "pmbus"
        now = time.monotonic()
        if available:
            self._last_vrm_sample = (now, state)
        detected = available or bool(getattr(state, "vrm_driver_present", False))
        self._vrm_seen |= detected
        last = self._last_vrm_sample
        retained = not available and last is not None and (
            now - last[0] <= self.SENSOR_DISPLAY_GRACE_SECONDS
        )
        stuck = not (available or retained) and self._vrm_stuck(state.vrm_probe)
        self.vrm_repair_button.setVisible(stuck)
        if not available and self._vrm_manual and not retained and not self._vrm_seen:
            self.vrm_help_button.setVisible(not stuck)
            self._show_vrm_probe(state.vrm_probe)
            return
        self.vrm_help_button.setVisible(not (self._vrm_seen or stuck))
        strip.set_readings_visible(self._vrm_seen)
        if not (available or retained):
            strip.set_note(tr("The power sensor is stuck. Repair sensor restarts it.") if stuck else "")
            for key in strip.readings:
                strip[key].set_value(
                    tr("Unavailable") if self._vrm_seen else tr("Not detected"),
                    self._rail_reading(None, "W") if key in ("cpu_temperature", "gpu_temperature") and self._vrm_seen else "",
                )
                strip[key].set_tone("")
            return
        if retained:
            state = last[1]
        # Manual mode may have marked cells; a real reading starts clean.
        for key in strip.readings:
            strip[key].set_tone("")
        strip["input"].set_value(self._format_volts(state.vrm_input_voltage_v))
        strip["cpu_voltage"].set_value(self._format_volts(state.vrm_cpu_voltage_v))
        strip["gpu_voltage"].set_value(self._format_volts(state.vrm_gpu_voltage_v))
        # The regulator answered: an idle rail reading 0 A or 0 W is a reading,
        # not a missing sensor. Showing it as 0.0 keeps every cell the same
        # size; dropping it made the line under the temperature come and go
        # and the whole band jump with it.
        strip["total"].set_value(self._rail_reading(state.vrm_total_power_w, "W"))
        strip["cpu_current"].set_value(self._rail_reading(state.vrm_cpu_current_a, "A"))
        strip["gpu_current"].set_value(self._rail_reading(state.vrm_gpu_current_a, "A"))
        strip["cpu_temperature"].set_value(
            self._format_temperature(state.vrm_cpu_temperature_c),
            self._rail_reading(state.vrm_cpu_power_w, "W"),
        )
        strip["gpu_temperature"].set_value(
            self._format_temperature(state.vrm_gpu_temperature_c),
            self._rail_reading(state.vrm_gpu_power_w, "W"),
        )
        # The PMIC raises these itself, before anything is damaged.
        for key in ("cpu_temperature", "gpu_temperature"):
            strip[key].set_tone("warning" if state.vrm_alerts else "")
        # A note only when the PMIC has something to say.
        strip.set_note(tr("Waiting for sample") if retained else tr("Attention") if state.vrm_alerts else "")

    @staticmethod
    def _vrm_stuck(probe) -> bool:
        """bc250_vrm is loaded but wedged: every read times out, or it answers
        with values no BC-250 rail can produce (797 °C everywhere)."""
        rails = probe.get("rails") if isinstance(probe, dict) else None
        return isinstance(rails, dict) and any(
            isinstance(rail, dict) and (rail.get("implausible") or rail.get("unresponsive"))
            for rail in rails.values()
        )

    def set_vrm_manual(self, enabled: bool) -> None:
        """Settings › Telemetry: the rails on screen even when undetected."""
        enabled = bool(enabled)
        if enabled == self._vrm_manual:
            return
        self._vrm_manual = enabled
        self._update_vrm_strip(self.state)

    def _show_vrm_probe(self, probe: dict) -> None:
        """Whatever BC250-Telemetry reports, with its own verdict beside it.

        Manual mode exists for the moment automatic detection disagrees with
        the person holding the soldering iron. So nothing is filtered: a zero
        reads 0.00 V, a rail the daemon calls invalid is marked instead of
        hidden, and the note says why the band would otherwise be folded.
        """
        strip = self.vrm_strip
        strip.set_readings_visible(True)
        probe = probe if isinstance(probe, dict) else {}
        daemon = str(probe.get("daemon") or "missing")
        rails = probe.get("rails") if isinstance(probe.get("rails"), dict) else {}
        cpu = rails.get("cpu") if isinstance(rails.get("cpu"), dict) else {}
        gpu = rails.get("gpu") if isinstance(rails.get("gpu"), dict) else {}

        def raw(value, unit: str, decimals: int) -> str:
            return f"{float(value):.{decimals}f} {unit}" if isinstance(value, (int, float)) else "Not detected"

        inputs = [rail.get("vin") for rail in (cpu, gpu) if isinstance(rail.get("vin"), (int, float))]
        strip["input"].set_value(raw(max(inputs) if inputs else None, "V", 2))
        strip["total"].set_value(raw(probe.get("total_power_w"), "W", 1))
        for name, rail in (("cpu", cpu), ("gpu", gpu)):
            strip[f"{name}_voltage"].set_value(raw(rail.get("vout"), "V", 3))
            strip[f"{name}_current"].set_value(raw(rail.get("iout"), "A", 1))
            strip[f"{name}_temperature"].set_value(
                raw(rail.get("temp"), "°C", 1),
                raw(rail.get("pout"), "W", 1) if isinstance(rail.get("pout"), (int, float)) else "",
            )
            tone = "" if rail.get("valid") else "warning"
            for key in (f"{name}_voltage", f"{name}_current", f"{name}_temperature"):
                strip[key].set_tone(tone)
        for key in ("input", "total"):
            strip[key].set_tone("" if probe.get("total_power_valid") else "warning")
        strip.set_note(self._vrm_probe_note(daemon, probe, (cpu, gpu)))

    @staticmethod
    def _vrm_probe_note(daemon: str, probe: dict, rails) -> str:
        if daemon == "missing":
            return tr(
                "Manual mode · BC250-Telemetry is not publishing, so there is nothing to read. "
                "Install its service in Settings › Telemetry."
            )
        if daemon == "unreadable":
            return tr("Manual mode · BC250-Telemetry's snapshot could not be read")
        if daemon == "stale":
            return tr_format(
                "Manual mode · BC250-Telemetry's last snapshot is {age} s old",
                age=f"{float(probe.get('age_s') or 0):.0f}",
            )
        if any(rail.get("implausible") for rail in rails):
            # A wedged SMBus hands back one stale word for every register.
            return tr(
                "Manual mode · the regulator returns values the board cannot produce (such as 797 °C), "
                "so they are shown here as received and used nowhere else"
            )
        if not any(rail.get("valid") or rail.get("partial") for rail in rails):
            return tr("Manual mode · no valid answer from the PMIC; values as BC250-Telemetry reports them")
        return tr("Manual mode")

    @staticmethod
    def _rail_reading(value: float | None, unit: str) -> str:
        """A rail the regulator reported: never negative, 0.0 when idle."""
        return "Not detected" if value is None else f"{max(0.0, float(value)):.1f} {unit}"

    @staticmethod
    def _format_amps(value_a: float) -> str:
        return f"{value_a:.1f} A" if value_a > 0 else "Not detected"

    @staticmethod
    def _format_volts(value_v: float | None) -> str:
        return f"{value_v:.2f} V" if value_v is not None and value_v > 0 else "Not detected"

    @staticmethod
    def _format_watts(value_w: float) -> str:
        return f"{value_w:.1f} W" if value_w > 0 else "Not detected"

    @staticmethod
    def _format_temperature(value_c: float | None, *, decimals: int = 1) -> str:
        return format_temperature(value_c, decimals) if value_c is not None and value_c > 0 else "Not detected"

    @staticmethod
    def _format_power(value_w: float) -> str:
        return f"{value_w:.0f} W" if value_w > 0 else "Not detected"

    @staticmethod
    def _format_percent(value: int) -> str:
        return f"{value} %" if value >= 0 else "Not detected"

    @staticmethod
    def _format_range(minimum_mhz: int, maximum_mhz: int) -> str:
        if minimum_mhz <= 0 or maximum_mhz <= 0:
            return "Not detected"
        return f"{minimum_mhz} – {maximum_mhz} MHz"

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt API name
        super().resizeEvent(event)
        self._reflow(self.scroll.viewport().width())

    def _reflow(self, width: int) -> None:
        body_mode = "vertical"
        # One column per card that exists. Compute Units moved into the GPU
        # card, so a hard-coded three left an empty third and squeezed the
        # processor's core grid into a four-row column.
        # Three peers side by side when there is room; stacked when there is
        # not. Never two columns with one panel orphaned on its own row.
        module_columns = (
            len(self.instruments)
            if width >= 1180
            else 1
        )

        if body_mode != self._body_mode or self.body_grid.count() == 0:
            self._body_mode = body_mode
            clear_grid(self.body_grid)
            self.readiness.setMinimumWidth(0)
            self.readiness.setMaximumWidth(16_777_215)
            self.readiness.setMinimumHeight(0)
            self.readiness.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Preferred,
            )
            self.body_grid.addWidget(self.main_host, 0, 0)
            self.body_grid.addWidget(self.readiness, 1, 0)
            self.body_grid.setColumnStretch(0, 1)

        if module_columns != self._module_columns or self.modules_grid.count() == 0:
            self._module_columns = module_columns
            clear_grid(self.modules_grid)
            for index, card in enumerate(self.instruments):
                # The three now hold within about fifteen pixels of each
                # other, because each reports a fixed set of readings whether
                # or not the board answers them. At that distance sharing the
                # row height costs nothing and the feet line up exactly.
                self.modules_grid.addWidget(
                    card, index // module_columns, index % module_columns
                )
            # Width follows content: graphics reports fourteen readings in two
            # inner columns, cooling nine in one. Three equal thirds squeezed
            # the middle panel until its columns collapsed on a windowed
            # screen, which is exactly where it has least room to spare.
            for column, weight in enumerate(self.MODULE_WEIGHTS):
                self.modules_grid.setColumnStretch(
                    column, weight if column < module_columns else 0
                )
            for row in range((len(self.instruments) + module_columns - 1) // module_columns):
                self.modules_grid.setRowStretch(row, 1)

    @staticmethod
    def _format_ghz(value_mhz: int) -> str:
        return f"{value_mhz / 1000:.2f} GHz" if value_mhz > 0 else "Not detected"
