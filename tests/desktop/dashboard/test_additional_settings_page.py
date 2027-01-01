"""Additional settings carries the Dashboard's preparation tabs minus Components."""

from apps.desktop.pages.additional_settings import AdditionalSettingsPage


def test_boot_parameters_follow_compatibility_in_additional_settings(qtbot):
    fed = []
    page = AdditionalSettingsPage(state_feed=fed.append)
    qtbot.addWidget(page)
    panel = page.panel

    # Components, Memory & Swap and Decky live outside Additional settings.
    visible = [panel.tab_buttons[i] for i in (1, 6, 5, 4)]
    assert all(panel.tab_buttons[i].isHidden() for i in (0, 2, 3))
    assert all(panel.tabs_grid.indexOf(b) >= 0 for b in visible)
    assert all(panel.tabs_grid.indexOf(panel.tab_buttons[i]) < 0 for i in (0, 3))
    # Boot parameters sit right after Compatibility, in that order on screen.
    places = [panel.tabs_grid.getItemPosition(panel.tabs_grid.indexOf(b))[:2] for b in visible]
    assert places == sorted(places) and len(set(places)) == 4
    assert panel.stack.currentIndex() == 1
    assert panel.tab_buttons[1].isChecked()
    assert not panel.prepare_footer.isVisibleTo(panel)

    page.set_updates_active(True)
    page.set_updates_active(False)
    assert fed == [True, False]


def test_the_page_forwards_dependency_and_driver_requests(qtbot):
    page = AdditionalSettingsPage()
    qtbot.addWidget(page)
    seen = []
    page.dependency_action_requested.connect(seen.append)
    page.driver_support_requested.connect(seen.append)
    page.panel.dependency_action_requested.emit({"action": "memory_swap"})
    page.panel.driver_support_requested.emit("printing")
    assert seen == [{"action": "memory_swap"}, "printing"]


def _compatibility(qtbot):
    page = AdditionalSettingsPage()
    qtbot.addWidget(page)
    page.resize(1200, 900)
    page.show()
    panel = page.panel
    panel._page = page  # the panel is a child of the page: keep both alive
    return panel


def test_compatibility_cards_are_folded_under_their_rows(qtbot):
    panel = _compatibility(qtbot)
    browser = panel.compatibility_browser
    for card in (panel.cyan_card, panel.oberon_card, panel.gfx_card):
        assert card in browser.cards()
        # The row is the list entry; the card's own body stays folded away.
        assert not card.detail.isVisible()


def test_directmesh_sits_in_the_list_right_after_the_gfx1013_row(qtbot):
    panel = _compatibility(qtbot)
    cards = panel.compatibility_browser.cards()
    assert cards.index(panel.directmesh_card) == cards.index(panel.gfx_card) + 1


def test_each_group_is_one_list_without_a_banner(qtbot):
    panel = _compatibility(qtbot)
    assert not hasattr(panel, "compatibility_attention")
    cards = panel.compatibility_browser.cards()
    assert len(cards) == len(set(map(id, cards)))
    for _title, group in panel.compatibility_groups:
        assert all(card in cards for card in group)


def test_ai_is_the_last_compatibility_group_and_uses_standard_rows(qtbot):
    from types import SimpleNamespace

    panel = _compatibility(qtbot)
    browser = panel.compatibility_browser
    quarkstar, buttons = panel.advanced_tool_cards["q36"]
    pytorch, _ = panel.advanced_tool_cards["pytorch"]
    category, cards = panel.compatibility_groups[-1]
    assert category == "AI - Experimental integration"
    assert cards[0] is quarkstar and pytorch in cards
    heading, _, group = browser._captions[-1]
    assert heading.isHidden() and group.isHidden()

    panel.set_state(SimpleNamespace(preparation_tools={
        "os_family": "fedora",
        "quarkstar": {"supported": True, "installed": True},
    }))
    row = browser._rows[id(quarkstar)]
    assert heading.isVisible() and group.isVisible() and row.isVisible()
    assert browser._rows[id(pytorch)].isHidden()
    assert row.action.text() == buttons["launch"].text()
    assert row.more.isVisible()
    seen = []
    panel.dependency_action_requested.connect(seen.append)
    row.action.click()
    assert seen[-1]["action"] == "advanced_tool:q36:launch"

    llama, llama_buttons = panel.advanced_tool_cards["llama"]
    llama_row = browser._rows[id(llama)]
    tools = {"os_family": "fedora", "ai_runtimes": {"llama": {"supported": True}}}
    panel.set_state(SimpleNamespace(preparation_tools=tools))
    assert llama_row.action.text() == llama_buttons["install"].text()
    assert llama_row.more.isVisible()
    llama_row._fill_menu()
    assert [action.text() for action in llama_row.menu.actions()] == ["How to use", "Open upstream project"]

    tools["ai_runtimes"]["llama"]["installed"] = True
    panel.set_state(SimpleNamespace(preparation_tools=tools))
    assert llama_row.action.text() == llama_buttons["model"].text()
    tools["ai_runtimes"]["llama"]["starter_ready"] = True
    panel.set_state(SimpleNamespace(preparation_tools=tools))
    assert llama_row.action.text() == llama_buttons["launch"].text()



def test_the_dashboard_copy_keeps_full_cards(qtbot):
    from apps.desktop.components.dashboard_widgets import PreparationSidebar

    panel = PreparationSidebar()
    qtbot.addWidget(panel)
    assert panel.cyan_card._body is None


def test_buttons_of_a_collapsed_row_keep_their_width_and_accent_in_sync(qtbot):
    """A collapsed body hides its buttons from isVisibleTo(card); the styling
    must still follow the state, or they open stale (no stretch, no accent)."""
    panel = _compatibility(qtbot)
    card = panel.gfx_card
    assert not card.is_expanded()
    card.update_action(card.gfx_primary_button if hasattr(card, "gfx_primary_button") else panel.gfx_primary_button, text="Build and install", enabled=True)
    primary = panel.gfx_primary_button
    link = panel.gfx_secondary_button
    card.update_action(link, text="Open upstream project", visible=True)
    assert card.actions.stretch(card.actions.indexOf(primary)) == 1
    assert card.actions.stretch(card.actions.indexOf(link)) == 0
    # Swapping the link back into an action restores its width and alignment.
    card.update_action(link, text="Install Mesa", visible=True)
    assert card.actions.stretch(card.actions.indexOf(link)) == 1
    assert int(card.actions.itemAt(card.actions.indexOf(link)).alignment().value) == 0


def test_boot_options_show_on_additional_settings_and_not_on_the_dashboard(qtbot):
    from apps.desktop.components.dashboard_widgets import PreparationSidebar

    dashboard = PreparationSidebar()
    qtbot.addWidget(dashboard)
    dashboard.show()
    assert dashboard._boot_holder.isHidden()

    page = AdditionalSettingsPage()
    qtbot.addWidget(page)
    page.resize(1200, 900)
    page.show()
    panel = page.panel
    assert panel._boot_holder.parentWidget() is panel.stack.widget(panel.tab_index("boot"))
    assert not panel.stack.widget(panel.tab_index("compatibility")).isAncestorOf(panel.kernel_options_panel)
    assert panel._boot_holder.isAncestorOf(panel.kernel_options_panel)
    # Nothing to show until the helper reports a manageable boot setup.
    assert panel._boot_holder.isHidden()
    panel.kernel_options_panel.setVisible(True)
    panel._refresh_compatibility_summary()
    assert not panel._boot_holder.isHidden()


def test_kernel_options_hide_the_plain_enabled_disabled_pill(qtbot):
    page = AdditionalSettingsPage()
    qtbot.addWidget(page)
    page.show()
    panel = page.panel
    tools = {"system_setup": {"helper_available": True, "kernel_options": {"available": True, "arguments": {
        "mitigations=off": {"managed": True, "configured": True, "active": True},
        "nosmt": {"managed": False, "configured": False, "active": False},
    }}}}
    panel._update_kernel_options_control(tools)
    _, mitigations_pill, mitigations_button = panel.kernel_option_controls["mitigations=off"]
    _, smt_pill, smt_button = panel.kernel_option_controls["nosmt"]
    assert mitigations_pill.isHidden() and smt_pill.isHidden()
    assert mitigations_button.text() == "Restore mitigations"
    assert smt_button.text() == "Disable SMT"
    # A pending reboot is not something the button can say, so it stays.
    tools["system_setup"]["kernel_options"]["arguments"]["nosmt"] = {
        "managed": True, "configured": True, "active": False,
    }
    panel._update_kernel_options_control(tools)
    assert not smt_pill.isHidden()
    assert smt_pill.text() == "Reboot required"


def test_the_dashboard_timer_keeps_reading_for_a_page_it_feeds():
    """Additional settings is fed by the Dashboard's five-second read: its
    ticks must not stop because the Dashboard itself is hidden."""
    from types import SimpleNamespace

    from apps.desktop.pages.dashboard import DashboardPage

    requests = []
    page = SimpleNamespace(_updates_active=False, _feeding=True,
                           _refresher=SimpleNamespace(request=lambda: requests.append(1)))
    DashboardPage.refresh(page)
    assert requests == [1]
    page._feeding = False
    DashboardPage.refresh(page)
    assert requests == [1], "nothing shown, nothing read"


def test_slow_package_checks_do_not_block_navigation_and_pause_rendering_when_hidden(qtbot, monkeypatch):
    from threading import Event, get_ident

    from PyQt6.QtCore import QTimer

    from apps.desktop.pages import additional_settings as module

    started, release = Event(), Event()
    threads, rendered, heartbeat = [], [], []
    ui_thread = get_ident()

    def slow_read():
        threads.append(get_ident())
        started.set()
        if not release.wait(5):
            raise TimeoutError("Test did not release the package probe")
        return {"state": "clear"}, {"state": "not-applicable"}

    monkeypatch.setattr(module, "_read_package_state", slow_read)
    page = module.AdditionalSettingsPage()
    qtbot.addWidget(page)
    monkeypatch.setattr(page.panel, "refresh_pacman_lock", lambda state: rendered.append(state))
    monkeypatch.setattr(page.panel, "refresh_kernel_headers", lambda state: rendered.append(state))
    monkeypatch.setattr(page, "_notify_pacman_lock", lambda: None)
    try:
        page.show()
        qtbot.waitUntil(started.is_set)
        page.panel.select_tab(2)
        QTimer.singleShot(0, lambda: heartbeat.append(True))
        qtbot.waitUntil(lambda: bool(heartbeat))
        assert page.panel.stack.currentIndex() == 2
        assert threads == [threads[0]] and threads[0] != ui_thread
        assert rendered == []
        page.hide()
        release.set()
        qtbot.waitUntil(lambda: not page._package_refresher.running)
        assert rendered == []
        page.show()
        assert not page._package_refresher.running  # Memory does not need package probes.
        page.panel.select_tab(page.panel.tab_index("compatibility"))
        qtbot.waitUntil(lambda: len(rendered) == 2)
        assert len(threads) == 1  # Reopening uses the fresh cached answer.
    finally:
        release.set()
        qtbot.waitUntil(lambda: not page._package_refresher.running)


def test_boot_tab_reads_helper_before_the_full_inventory(qtbot, monkeypatch):
    from apps.desktop.pages import additional_settings as module

    setup = {
        "helper_available": True,
        "kernel_options": {"available": True, "smt": {"supported": True, "control": "on"}},
    }
    monkeypatch.setattr(module, "read_system_setup", lambda: setup)
    monkeypatch.setattr(module, "is_bazzite_host", lambda _tools: False)
    page = module.AdditionalSettingsPage()
    qtbot.addWidget(page)
    panel = page.panel
    panel.select_tab(panel.tab_index("boot"))
    page.show()
    assert panel._boot_empty.text() == "Checking…"
    qtbot.waitUntil(lambda: panel.smt_live_row.isVisible())
    assert panel._boot_empty.isHidden()
    assert "system_setup" not in panel._tools


def test_compatibility_refresh_accepts_unhashable_cards(qtbot, monkeypatch):
    panel = _compatibility(qtbot)
    browser = panel.compatibility_browser
    card = panel.cyan_card
    monkeypatch.setattr(type(card), "__hash__", None)
    browser.refresh()
    assert browser._rows[id(card)].isVisible()
