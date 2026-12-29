from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QStackedWidget, QWidget

from apps.desktop.components.toast import toast_host
from apps.desktop.core.preferences import UiPreferences
from apps.desktop.pages import dashboard


def test_smu_warning_requires_a_timeout_and_twenty_launches(qtbot, monkeypatch, tmp_path):
    status = "conflict"
    monkeypatch.setattr(dashboard, "read_smu_contention", lambda: status)
    preferences = UiPreferences(QSettings(str(tmp_path / "ui.ini"), QSettings.Format.IniFormat))
    key = dashboard.SMU_NOTICE_LAUNCHES_KEY
    preferences.settings.setValue(key, 18)

    previous_launch = dashboard.DashboardPage(object(), preferences=preferences)
    qtbot.addWidget(previous_launch)
    assert preferences.int_value(key, 0) == 19
    assert not previous_launch._smu_notice_due

    stack = QStackedWidget()
    page = dashboard.DashboardPage(object(), preferences=preferences)
    other = QWidget()
    stack.addWidget(page)
    stack.addWidget(other)
    qtbot.addWidget(stack)
    host = toast_host(stack)
    stack.show()
    qtbot.waitUntil(lambda: page._smu_contention == "conflict")
    assert not host.toasts()
    assert preferences.int_value(key, 0) == 20

    status = "timeout"
    page._smu_contention_refresh.request_fresh()
    qtbot.waitUntil(lambda: len(host.toasts()) == 1)
    assert "timeouts" in host.toasts()[0].message.text()
    assert preferences.int_value(key, -1) == 0

    stack.setCurrentWidget(other)
    assert not page._smu_contention_timer.isActive()
    stack.setCurrentWidget(page)
    assert not page._smu_contention_timer.isActive()
    assert not host.toasts()
