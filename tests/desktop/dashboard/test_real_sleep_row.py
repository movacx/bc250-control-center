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
