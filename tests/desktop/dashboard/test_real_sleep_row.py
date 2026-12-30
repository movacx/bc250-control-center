"""The experimental sleep row: only where its author supports it, and never without saying what it changes."""

from __future__ import annotations

from apps.desktop.components.dashboard_widgets import PreparationSidebar


def _row(qtbot, **info):
    sidebar = PreparationSidebar(standalone=True)
    qtbot.addWidget(sidebar)
    sidebar._render_accessories({"real_sleep": {"s3_supported": True, "mode": "", "reason": "", **info}})
    return sidebar, sidebar.accessory_buttons["real_sleep"]


def test_it_is_hidden_where_it_is_not_supported(qtbot):
    sidebar, _buttons = _row(qtbot, state="unsupported")
    assert sidebar.real_sleep_card.isHidden()


def test_a_reason_turns_the_install_off_and_is_shown(qtbot):
    from bc250cc.infrastructure.accessories.real_sleep import REASON_CONFLICT

    sidebar, buttons = _row(qtbot, state="not-installed", reason=REASON_CONFLICT)
    assert not buttons["install"].isEnabled()
    assert sidebar._accessory_notes["real_sleep"].text() == REASON_CONFLICT


def test_installed_it_offers_the_other_mode_reinstall_and_remove(qtbot):
    _sidebar, buttons = _row(qtbot, state="installed", mode="s3")
    assert buttons["configure"].request_payload["op"] == "mode-hibernate"
    assert not buttons["remove"].isHidden() and not buttons["install"].isHidden()
    assert buttons["install"].text() == "Reinstall"
    # Without BIOS P3.00 there is no S3 to go back to.
    _sidebar, buttons = _row(qtbot, state="installed", mode="hibernate", s3_supported=False)
    assert buttons["configure"].isHidden()


def test_the_power_off_button_offers_the_other_way(qtbot):
    _sidebar, buttons = _row(qtbot, state="installed", mode="s3", power_off="wake")
    assert buttons["poweroff"].request_payload["op"] == "poweroff-default"
    _sidebar, buttons = _row(qtbot, state="installed", mode="s3", power_off="default")
    assert buttons["poweroff"].request_payload["op"] == "poweroff-wake"
    _sidebar, buttons = _row(qtbot, state="not-installed")
    assert buttons["poweroff"].isHidden()


def test_hibernation_is_not_offered_where_it_would_lose_the_session(qtbot):
    sidebar, buttons = _row(qtbot, state="installed", mode="s3", hibernate_ready=False)
    assert buttons["configure"].isHidden()
    assert sidebar._accessory_notes["real_sleep"].text().startswith("Only S3")


def test_superkeka_actions_follow_active_provider(qtbot):
    sidebar, buttons = _row(qtbot, state="not-installed", superkeka_available=True)
    assert not buttons["alternative"].isHidden()
    assert buttons["alternative"].request_payload["op"] == "superkeka-install"
    sidebar._render_accessories({"real_sleep": {"state": "installed", "provider": "superkeka",
                                              "mode": "s3", "hibernate_ready": True}})
    assert buttons["alternative"].isHidden()
    assert buttons["configure"].request_payload["op"] == "superkeka-mode-hibernate"
    assert buttons["remove"].request_payload["op"] == "superkeka-remove"
    assert buttons["upstream"].request_payload["op"] == "superkeka-upstream"
    sidebar._render_accessories({"real_sleep": {"state": "not-installed"}})
    assert buttons["alternative"].isHidden()
    assert buttons["install"].request_payload["op"] == "install"


def test_incomplete_superkeka_can_be_reinstalled_unless_blocked(qtbot):
    from bc250cc.infrastructure.accessories import real_sleep

    reason = "The bc250-sleep installation is incomplete."
    sidebar, buttons = _row(qtbot, state="broken", provider="superkeka", reason=reason, installable=True)
    assert sidebar._accessory_notes["real_sleep"].text() == reason
    assert buttons["install"].text() == "Reinstall"
    assert buttons["install"].isEnabled() and not buttons["install"].isHidden()
    assert buttons["install"].request_payload["op"] == "superkeka-install"
    assert not buttons["remove"].isHidden()
    sidebar._render_accessories({"real_sleep": {
        "state": "broken", "provider": "superkeka", "reason": real_sleep.REASON_LETHE, "installable": False,
    }})
    assert buttons["install"].isHidden() and not buttons["install"].isEnabled()
    assert sidebar._accessory_notes["real_sleep"].text() == real_sleep.REASON_LETHE


def test_workflow_refresh_updates_the_open_compatibility_row(qtbot, monkeypatch, tmp_path):
    from types import SimpleNamespace

    from bc250cc.infrastructure.accessories import real_sleep
    from PyQt6.QtCore import QObject, pyqtSignal

    from apps.desktop.app import ControlCenterWindow
    from apps.desktop.components.async_tools import AsyncRefresh
    from apps.desktop.pages import additional_settings

    monkeypatch.setattr(additional_settings, "_read_package_state", lambda: ({}, {}))
    page = additional_settings.AdditionalSettingsPage()
    qtbot.addWidget(page)
    page.show()
    panel = page.panel
    card = panel.real_sleep_card
    row = panel.compatibility_browser._rows[id(card)]
    buttons = panel.accessory_buttons["real_sleep"]
    actions = []
    page.driver_support_requested.connect(actions.append)

    def write(path):
        target = tmp_path / path.lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.touch()
        return target

    write("/sys/class/dmi/id/board_name").write_text("AMD BC-250")
    write("/sys/class/dmi/id/bios_version").write_text("P3.00")

    class Dashboard(QObject):
        state_applied = pyqtSignal(object)

        def read(self):
            sleep = real_sleep.sleep_inventory("bazzite", root=tmp_path)
            return SimpleNamespace(preparation_tools={"os_family": "bazzite", "accessories": {"real_sleep": sleep}})

    dashboard = Dashboard(page)
    dashboard.state_applied.connect(page.apply_state)
    refresh = AsyncRefresh(dashboard, "sleep-test", dashboard.read, dashboard.state_applied.emit)
    refresh.set_active(True)
    dashboard.refresh_now = refresh.request_fresh
    window = SimpleNamespace(controller=SimpleNamespace(), dashboard=dashboard,
                             _state_cache=SimpleNamespace(invalidate=lambda: None),
                             stack=SimpleNamespace(currentWidget=lambda: page))
    native = [write(path) for path in (real_sleep.BINARY, real_sleep.BOOT_UNIT, real_sleep.DROPIN)]
    dashboard.refresh_now()
    qtbot.waitUntil(lambda: "bc250-native-sleep" in row.title.text() and not buttons["remove"].isHidden())
    for path in native:
        path.unlink()
    ControlCenterWindow._workflow_finished(window, None, 0)
    qtbot.waitUntil(lambda: not buttons["alternative"].isHidden())
    write(real_sleep.LEGACY_BIN)
    pending = write(real_sleep.SUPERKEKA_PENDING)
    ControlCenterWindow._workflow_finished(window, None, 1)
    qtbot.waitUntil(lambda: "superkeka" in row.title.text() and buttons["install"].text() == "Reinstall")
    assert buttons["install"].isEnabled()
    assert row.action.isEnabled() and row.action.text() == "Reinstall"
    row.action.click()
    assert actions == ["real_sleep:superkeka-install"]
    write(real_sleep.LEGACY_BOOT_UNIT)
    write(real_sleep.SUPERKEKA_UPDATE)
    write(real_sleep.SUPERKEKA_DROPIN)
    pending.unlink()
    ControlCenterWindow._workflow_finished(window, None, 0)
    qtbot.waitUntil(lambda: not buttons["sleep_status"].isHidden())
    assert buttons["remove"].request_payload["op"] == "superkeka-remove"
    assert buttons["poweroff"].request_payload["op"] == "superkeka-poweroff-wake"
    for unit in (real_sleep.LEGACY_BOOT_UNIT, real_sleep.SUPERKEKA_UPDATE, real_sleep.SUPERKEKA_DROPIN):
        (tmp_path / unit.lstrip("/")).unlink()
    ControlCenterWindow._workflow_finished(window, None, 0)
    qtbot.waitUntil(lambda: not buttons["alternative"].isHidden())
    assert buttons["install"].request_payload["op"] == "install"
    for path in native:
        path.touch()
    ControlCenterWindow._workflow_finished(window, None, 0)
    qtbot.waitUntil(lambda: not buttons["remove"].isHidden())
    assert "bc250-native-sleep" in row.title.text()
    assert buttons["remove"].request_payload["op"] == "remove"
    assert buttons["upstream"].request_payload["op"] == "upstream"
    assert buttons["sleep_status"].isHidden()
    assert not refresh.running
