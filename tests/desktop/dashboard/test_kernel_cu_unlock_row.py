"""The kernel's own CU unlock: one more kernel boot option, only where it exists.

linux-cachyos-bc250 unlocks all 40 compute units itself when amdgpu is given
``bc250_cc_write_mode=3``, which replaces umr and the live CU manager. The row
is offered only on a kernel that has that module parameter, and stays visible
when it was already staged or set by hand so that it can still be taken back.
"""

from apps.desktop.pages.additional_settings import AdditionalSettingsPage

OPTION = "amdgpu.bc250_cc_write_mode=3"


def _tools(*, supported, item=None):
    arguments = {
        "mitigations=off": {"managed": False, "configured": False, "active": False},
        "nosmt": {"managed": False, "configured": False, "active": False},
        OPTION: item or {"managed": False, "configured": False, "active": False, "external": False},
    }
    return {"system_setup": {"helper_available": True, "kernel_options": {
        "available": True, "arguments": arguments, "cu_unlock": {"supported": supported, "mode": ""},
    }}}


def _panel(qtbot):
    page = AdditionalSettingsPage()
    qtbot.addWidget(page)
    page.resize(1200, 900)
    page.show()
    page.panel._page = page  # the page owns the panel: keep it alive with it
    return page.panel


def _visible(panel):
    name, pill, button = panel.kernel_option_controls[OPTION]
    return not name.isHidden(), not button.isHidden(), not panel.kernel_cu_note.isHidden()


def test_a_kernel_without_the_parameter_is_not_offered_the_row(qtbot):
    panel = _panel(qtbot)
    panel._update_kernel_options_control(_tools(supported=False))
    assert _visible(panel) == (False, False, False)
    assert panel.kernel_cu_heat.isHidden()
    # The two options that always existed are untouched.
    assert not panel.kernel_option_controls["nosmt"][2].isHidden()


def test_the_bc250_kernel_is_offered_the_row_and_says_what_it_replaces(qtbot):
    panel = _panel(qtbot)
    panel._update_kernel_options_control(_tools(supported=True))
    assert _visible(panel) == (True, True, True)
    _name, pill, button = panel.kernel_option_controls[OPTION]
    assert button.text() == "Unlock all 40 CUs"
    # Unlocking gives nothing up, so it is not drawn as a warning.
    assert button.property("dangerAction") is False
    assert "umr" in panel.kernel_cu_note.text()
    assert "amdgpu.disable_cu" in panel.kernel_cu_note.text()
    # The cost of the extra units is said beside the button, not only on confirm.
    assert not panel.kernel_cu_heat.isHidden()
    assert "1500 MHz" in panel.kernel_cu_heat.text() and "96" in panel.kernel_cu_heat.text()


def test_a_staged_unlock_can_be_restored_and_waits_for_the_reboot(qtbot):
    panel = _panel(qtbot)
    panel._update_kernel_options_control(_tools(supported=True, item={
        "managed": True, "configured": True, "active": False, "external": False,
    }))
    _name, pill, button = panel.kernel_option_controls[OPTION]
    assert button.text() == "Restore CU lock"
    assert not pill.isHidden() and pill.text() == "Reboot required"


def test_a_row_staged_on_a_kernel_that_lost_the_parameter_stays_so_it_can_be_removed(qtbot):
    panel = _panel(qtbot)
    panel._update_kernel_options_control(_tools(supported=False, item={
        "managed": True, "configured": True, "active": False, "external": False,
    }))
    assert _visible(panel) == (True, True, True)
    assert panel.kernel_option_controls[OPTION][2].text() == "Restore CU lock"


def test_an_unlock_set_by_hand_is_reported_and_cannot_be_edited_here(qtbot):
    panel = _panel(qtbot)
    panel._update_kernel_options_control(_tools(supported=True, item={
        "managed": False, "configured": True, "active": True, "external": True,
    }))
    _name, pill, button = panel.kernel_option_controls[OPTION]
    assert pill.text() == "Set outside Control Center" and not pill.isHidden()
    assert not button.isEnabled()


def test_pressing_the_button_asks_for_exactly_that_option(qtbot):
    panel = _panel(qtbot)
    panel._update_kernel_options_control(_tools(supported=True))
    seen = []
    panel.dependency_action_requested.connect(seen.append)
    panel.kernel_option_controls[OPTION][2].click()
    assert seen and seen[0]["action"] == "kernel_options_set"
    assert seen[0]["kernel_options"] == [OPTION]
    assert seen[0]["kernel_option_changed"] == OPTION


def test_a_hidden_unlock_row_leaves_no_empty_band_under_smt(qtbot):
    """Ubuntu's kernel has no CU unlock; its hidden row still kept 46 px."""
    panel = _panel(qtbot)
    grid = panel.kernel_option_grid
    row = panel.kernel_option_rows[OPTION]
    panel._update_kernel_options_control(_tools(supported=False))
    assert grid.rowMinimumHeight(row) == 0
    panel._update_kernel_options_control(_tools(supported=True))
    assert grid.rowMinimumHeight(row) == panel._KERNEL_ROW_HEIGHT


def test_steamos_is_offered_mitigations_and_smt_but_not_the_cu_unlock(qtbot):
    """SteamOS's boot menu takes mitigations=off and nosmt; the CU unlock stays off it."""
    panel = _panel(qtbot)
    tools = _tools(supported=True)
    tools["system_setup"]["kernel_options"]["allowed"] = ["mitigations=off", "nosmt"]
    panel._update_kernel_options_control(tools)
    assert not panel.kernel_options_panel.isHidden()
    assert not panel.kernel_option_controls["mitigations=off"][2].isHidden()
    assert not panel.kernel_option_controls["nosmt"][2].isHidden()
    assert _visible(panel) == (False, False, False)


def test_smt_can_be_switched_now_where_the_kernel_allows_it(qtbot):
    panel = _panel(qtbot)
    tools = _tools(supported=False)
    tools["system_setup"]["kernel_options"]["smt"] = {"control": "on", "supported": True}
    panel._update_kernel_options_control(tools)
    assert not panel.smt_live_row.isHidden()
    grid = panel.kernel_option_grid
    row = panel.smt_live_grid_row
    assert grid.itemAtPosition(row, 0).widget() is panel.smt_live_label
    assert grid.itemAtPosition(row, 3).widget() is panel.smt_live_row
    assert panel.smt_live_button.text() == "Turn SMT off now" and panel.smt_live_pill.text() == "Enabled"
    requested = []
    panel.dependency_action_requested.connect(requested.append)
    panel.smt_live_button.click()
    assert requested[-1]["action"] == "smt_live" and requested[-1]["smt_mode"] == "off"
    tools["system_setup"]["kernel_options"]["smt"] = {"control": "off", "supported": True}
    panel._update_kernel_options_control(tools)
    assert panel.smt_live_button.text() == "Turn SMT on now" and panel.smt_live_pill.text() == "Disabled"
    panel.smt_live_button.click()
    assert requested[-1]["smt_mode"] == "on"
    tools["system_setup"]["kernel_options"]["smt"] = {"control": "forceoff", "supported": False}
    panel._update_kernel_options_control(tools)
    assert panel.smt_live_row.isHidden(), "nosmt=force cannot be switched back while running"
