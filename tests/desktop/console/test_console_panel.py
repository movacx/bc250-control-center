"""The panel's job: appear when needed, say what happened, get out of the way.

The rules encoded here are deliberate. A workflow that succeeded withdraws on
its own; a workflow that failed does not, because its output is the only thing
that explains the failure. And a panel already busy must decline rather than
queue, so the caller can still open a terminal window for the second workflow.
"""

from __future__ import annotations

import pytest

from apps.desktop.console.console_panel import (
    AUTO_HIDE_DELAY_MS,
    MINIMUM_HEIGHT,
    ConsolePanel,
)


@pytest.fixture
def panel(qtbot):
    """The panel inside a window, because its ceiling is half of one.

    A bare panel is its own window, so "half the window" would be half of the
    panel — the height clamp needs a real container to measure against, and
    that is how the application builds it.
    """
    from PyQt6.QtWidgets import QVBoxLayout, QWidget

    host = QWidget()
    host.resize(1100, 900)
    layout = QVBoxLayout(host)
    layout.setContentsMargins(0, 0, 0, 0)
    page = QWidget(host)
    page.setMinimumHeight(0)
    layout.addWidget(page, 1)
    widget = ConsolePanel(host)
    layout.addWidget(widget)
    qtbot.addWidget(host)
    host.show()
    yield widget
    widget.shutdown()


def run_and_wait(qtbot, panel, script, *, title="Prueba", timeout=15000):
    with qtbot.waitSignal(panel.workflow_finished, timeout=timeout) as blocker:
        assert panel.run(["/bin/sh", "-c", script], title=title)
    return blocker.args[0]


# ------------------------------------------------------------------ appearing


def test_the_panel_starts_out_of_the_way(panel):
    assert panel.isVisible() is False
    assert panel.busy is False
    assert panel.maximumHeight() == 0


def test_running_a_workflow_reveals_the_panel_and_names_it(qtbot, panel):
    panel.set_auto_hide(False)
    assert panel.run(["/bin/sleep", "5"], title="Install Cyan")
    assert panel.isVisible()
    assert panel.title_label.text() == "Install Cyan"
    assert panel.busy
    panel.shutdown()


def test_the_panel_slides_rather_than_appearing_at_full_height(qtbot, panel):
    panel.set_auto_hide(False)
    panel.run(["/bin/sleep", "5"])
    assert panel.maximumHeight() < panel.panel_height()
    qtbot.waitUntil(lambda: panel.maximumHeight() == panel.panel_height(), timeout=3000)
    panel.shutdown()


def test_a_workflow_without_a_title_still_has_a_name(qtbot, panel):
    panel.set_auto_hide(False)
    panel.run(["/bin/sleep", "5"])
    assert panel.title_label.text().strip()
    panel.shutdown()


# -------------------------------------------------------------------- output


def test_the_output_of_the_workflow_reaches_the_screen(qtbot, panel):
    panel.set_auto_hide(False)
    run_and_wait(qtbot, panel, "echo governor-ready")
    assert "governor-ready" in panel.view.screen.full_text()


def test_a_progress_redraw_does_not_pile_up_lines(qtbot, panel):
    panel.set_auto_hide(False)
    run_and_wait(qtbot, panel, "printf 'sync  10%%\\rsync 100%%\\n'")
    text = panel.view.screen.full_text()
    assert "sync 100%" in text
    assert "sync  10%" not in text


def test_each_workflow_starts_from_a_clean_screen(qtbot, panel):
    panel.set_auto_hide(False)
    run_and_wait(qtbot, panel, "echo primero")
    run_and_wait(qtbot, panel, "echo segundo")
    text = panel.view.screen.full_text()
    assert "segundo" in text
    assert "primero" not in text


# ------------------------------------------------------------------ finishing


def test_a_successful_workflow_reports_completion(qtbot, panel):
    panel.set_auto_hide(False)
    assert run_and_wait(qtbot, panel, "exit 0") == 0
    # The tab shows the outcome as its tone, not as a word.
    assert panel.state_label.property("tone") == "ok"


def test_a_successful_workflow_withdraws_on_its_own(qtbot, panel):
    panel.set_auto_hide(True)
    run_and_wait(qtbot, panel, "exit 0")
    qtbot.waitUntil(lambda: panel.maximumHeight() == 0, timeout=AUTO_HIDE_DELAY_MS + 4000)


def test_a_failed_workflow_stays_open_with_its_exit_code(qtbot, panel):
    panel.set_auto_hide(True)
    assert run_and_wait(qtbot, panel, "echo se rompio; exit 23") == 23
    assert panel.state_label.property("tone") == "failed"
    # Give the auto-hide the time it would have had on success.
    qtbot.wait(AUTO_HIDE_DELAY_MS + 400)
    assert panel.isVisible()
    assert "se rompio" in panel.view.screen.full_text()


def test_a_cancelled_workflow_uses_a_neutral_tone_and_cannot_be_reported(qtbot, panel):
    assert run_and_wait(qtbot, panel, "exit 130") == 130
    assert panel.state_label.property("tone") == "plain"
    assert panel.report_button.isHidden()


def test_turning_auto_hide_off_keeps_a_successful_workflow_on_screen(qtbot, panel):
    panel.set_auto_hide(False)
    run_and_wait(qtbot, panel, "exit 0")
    qtbot.wait(AUTO_HIDE_DELAY_MS + 400)
    assert panel.isVisible()


def test_the_stop_button_is_only_live_while_something_runs(qtbot, panel):
    panel.set_auto_hide(False)
    run_and_wait(qtbot, panel, "exit 0")
    assert panel.stop_button.isEnabled() is False


def test_stopping_a_workflow_ends_it(qtbot, panel):
    panel.set_auto_hide(False)
    assert panel.run(["/bin/sleep", "300"])
    with qtbot.waitSignal(panel.workflow_finished, timeout=15000):
        panel.stop_button.click()
    assert panel.busy is False


def test_a_command_that_cannot_start_is_reported_not_swallowed(qtbot, panel):
    panel.set_auto_hide(False)
    assert run_and_wait(qtbot, panel, "exit 0") == 0
    panel.active_tab._on_failed(
        "A pseudo-terminal could not be opened: too many open files"
    )
    assert "too many open files" in panel.view.screen.full_text()
    assert panel.state_label.property("tone") == "failed"


# --------------------------------------------------------------- side by side


def test_a_second_workflow_opens_a_tab_beside_the_first(qtbot, panel):
    panel.set_auto_hide(False)
    assert panel.run(["/bin/sleep", "300"], title="primera")
    assert panel.run(["/bin/sleep", "300"], title="segunda")
    assert panel.tab_count() == 2
    assert panel.running_count() == 2
    # The new one is the one on screen, and the first is still there.
    assert panel.title_label.text() == "segunda"
    assert [tab.title for tab in panel._tabs] == ["primera", "segunda"]
    panel.shutdown()


def test_a_spare_tab_is_taken_over_rather_than_a_new_one_opened(qtbot, panel):
    """A workflow that succeeded has nothing left to read.

    Opening a tab per workflow regardless would grow the strip for the life of
    the window, each one still holding a pseudo-terminal.
    """
    panel.set_auto_hide(False)
    run_and_wait(qtbot, panel, "echo de-la-primera", title="primera")
    first = panel.active_tab

    assert panel.run(["/bin/sleep", "300"], title="segunda")

    assert panel.tab_count() == 1
    assert panel.active_tab is first
    assert "de-la-primera" not in panel.view.screen.full_text()
    panel.shutdown()


def test_concurrent_workflows_do_not_share_a_grid(qtbot, panel):
    """Two workflows in one grid would be two workflows nobody can read."""
    panel.set_auto_hide(False)
    assert panel.run(["/bin/sh", "-c", "echo de-la-primera; sleep 300"], title="primera")
    first = panel.active_tab
    qtbot.waitUntil(
        lambda: "de-la-primera" in first.view.screen.full_text(), timeout=8000
    )
    assert panel.run(["/bin/sh", "-c", "echo de-la-segunda; sleep 300"], title="segunda")
    second = panel.active_tab
    qtbot.waitUntil(
        lambda: "de-la-segunda" in second.view.screen.full_text(), timeout=8000
    )

    assert second is not first
    assert "de-la-segunda" not in first.view.screen.full_text()
    assert "de-la-primera" not in second.view.screen.full_text()
    panel.shutdown()


def test_a_failed_tab_keeps_its_place_while_the_next_workflow_runs(qtbot, panel):
    """The output of a failure is the only thing that explains it."""
    panel.set_auto_hide(False)
    run_and_wait(qtbot, panel, "echo se rompio; exit 23", title="primera")
    assert panel.run(["/bin/sleep", "300"], title="segunda")
    assert panel.tab_count() == 2
    failed = panel._tabs[0]
    assert failed.title == "primera"
    assert "se rompio" in failed.view.screen.full_text()
    panel.shutdown()


def test_selecting_a_tab_puts_its_grid_on_screen(qtbot, panel):
    panel.set_auto_hide(False)
    run_and_wait(qtbot, panel, "echo se rompio; exit 23", title="primera")
    assert panel.run(["/bin/sleep", "300"], title="segunda")
    first = panel._tabs[0]

    first.activated.emit()

    assert panel.active_tab is first
    assert panel.stack.currentWidget() is first.view
    assert panel.title_label.text() == "primera"
    panel.shutdown()


def test_a_finished_tab_can_be_dismissed(qtbot, panel):
    panel.set_auto_hide(False)
    run_and_wait(qtbot, panel, "exit 23", title="primera")
    assert panel.run(["/bin/sleep", "300"], title="segunda")
    assert panel.tab_count() == 2

    panel._tabs[0].close_requested.emit()

    assert panel.tab_count() == 1
    assert panel.active_tab.title == "segunda"
    panel.shutdown()


def test_a_running_tab_offers_no_close_button(qtbot, panel):
    """Ending a privileged workflow is what Stop says it does, not a ✕."""
    panel.set_auto_hide(False)
    assert panel.run(["/bin/sleep", "300"], title="primera")
    assert panel.active_tab.close_button.isVisible() is False
    panel.shutdown()


def test_closing_the_only_tab_empties_it_rather_than_leaving_no_grid(qtbot, panel):
    panel.set_auto_hide(False)
    run_and_wait(qtbot, panel, "echo algo", title="primera")

    panel.active_tab.close_requested.emit()

    assert panel.tab_count() == 1
    assert "algo" not in panel.view.screen.full_text()


def test_the_panel_declines_once_every_tab_is_taken(qtbot, panel):
    from apps.desktop.console.console_panel import MAXIMUM_TABS

    panel.set_auto_hide(False)
    for index in range(MAXIMUM_TABS):
        assert panel.run(["/bin/sleep", "300"], title=f"w{index}")
    assert panel.run(["/bin/sleep", "300"], title="extra") is False
    panel.shutdown()


def test_auto_hide_waits_for_the_last_workflow(qtbot, panel):
    """Withdrawing over a workflow that is still printing hides the live one."""
    panel.set_auto_hide(True)
    assert panel.run(["/bin/sleep", "300"], title="larga")
    with qtbot.waitSignal(panel.workflow_finished, timeout=15000):
        assert panel.run(["/bin/sh", "-c", "exit 0"], title="corta")
    qtbot.wait(AUTO_HIDE_DELAY_MS + 400)
    assert panel.isVisible()
    panel.shutdown()


def test_a_failure_in_a_background_tab_says_so_without_stealing_the_screen(qtbot, panel):
    """The chip carries the failure, so nothing has to be yanked to the front."""
    panel.set_auto_hide(False)
    assert panel.run(["/bin/sh", "-c", "sleep 0.4; exit 9"], title="al fondo")
    background = panel.active_tab
    assert panel.run(["/bin/sleep", "300"], title="al frente")
    foreground = panel.active_tab
    assert foreground is not background

    with qtbot.waitSignal(panel.workflow_finished, timeout=15000):
        pass

    assert panel.active_tab is foreground
    assert background.property("tone") == "failed"
    panel.shutdown()


def test_the_panel_accepts_a_new_workflow_once_the_last_one_ended(qtbot, panel):
    panel.set_auto_hide(False)
    run_and_wait(qtbot, panel, "exit 0", title="primera")
    with qtbot.waitSignal(panel.workflow_finished, timeout=15000):
        assert panel.run(["/bin/sh", "-c", "exit 0"], title="segunda")
    assert panel.title_label.text() == "segunda"


def test_the_pid_is_available_while_the_workflow_runs(qtbot, panel):
    panel.set_auto_hide(False)
    assert panel.session_pid() is None
    panel.run(["/bin/sleep", "300"])
    assert isinstance(panel.session_pid(), int)
    panel.shutdown()


# --------------------------------------------------------------- the geometry


def test_the_panel_never_shrinks_below_a_usable_height(panel):
    panel.set_panel_height(10)
    assert panel.panel_height() == MINIMUM_HEIGHT


def test_the_stored_height_is_honoured(panel):
    panel.set_panel_height(420)
    assert panel.panel_height() == 420


def test_hiding_the_panel_reports_the_height_to_keep(qtbot, panel):
    seen: list[bool] = []
    panel.visibility_changed.connect(seen.append)
    panel.set_auto_hide(False)
    panel.run(["/bin/sleep", "300"])
    panel.slide_out()
    assert seen == [True, False]
    panel.shutdown()


def test_sliding_out_a_panel_that_was_never_shown_does_nothing(panel):
    panel.slide_out()
    assert panel.isVisible() is False


# ------------------------------------------------------------------ the shell


def test_retranslating_relabels_the_header(panel):
    """Stop keeps a word; the icon-only actions carry theirs in the tooltip."""
    panel.retranslate()

    assert panel.stop_button.toolTip().strip()
    assert not panel.stop_button.icon().isNull()
    for button in (panel.copy_button, panel.external_button, panel.hide_button):
        assert button.toolTip().strip()
        assert not button.icon().isNull()


def test_applying_a_theme_does_not_disturb_a_running_workflow(qtbot, panel):
    panel.set_auto_hide(False)
    assert panel.run(["/bin/sleep", "300"])
    panel.apply_theme()
    assert panel.busy
    panel.shutdown()


def test_asking_for_an_external_terminal_passes_the_script_along(qtbot, panel):
    requests: list[str] = []
    panel.external_terminal_requested.connect(requests.append)
    panel.set_auto_hide(False)
    panel.run(["/bin/sleep", "300"], launch_path="/tmp/bc250-launch.sh")
    panel.external_button.click()
    assert requests == ["/tmp/bc250-launch.sh"]
    panel.shutdown()


def test_no_external_terminal_is_requested_without_a_script(qtbot, panel):
    requests: list[str] = []
    panel.external_terminal_requested.connect(requests.append)
    panel.external_button.click()
    assert requests == []


def test_shutdown_stops_a_running_workflow(qtbot, panel):
    assert panel.run(["/bin/sleep", "300"])
    panel.shutdown()
    assert panel.busy is False


def test_shutdown_is_safe_twice(panel):
    panel.shutdown()
    panel.shutdown()


def test_a_finished_session_is_released_before_the_next_one(qtbot, panel):
    """One object per workflow would otherwise pile up for the whole session."""
    from apps.desktop.console.pty_session import PtySession

    panel.set_auto_hide(False)
    for _ in range(4):
        run_and_wait(qtbot, panel, "exit 0")
    qtbot.wait(120)
    alive = [
        child for child in panel.findChildren(PtySession)
        if not child.signalsBlocked() or True
    ]
    assert len(alive) <= 2, f"{len(alive)} sessions still attached to the panel"


def test_the_resize_connection_is_not_stacked_across_workflows(qtbot, panel):
    panel.set_auto_hide(False)
    for _ in range(3):
        run_and_wait(qtbot, panel, "exit 0")
    # A stacked connection would raise here on the second disconnect.
    panel.active_tab._release_session()


def test_the_grid_is_sized_for_the_open_panel_not_the_closed_one(qtbot, panel):
    """The workflow starts while the panel is still sliding into place.

    Sizing the terminal from the viewport at that instant gave the process a
    three-row screen, and everything it printed in the first moments scrolled
    away before anyone could see it.
    """
    panel.set_auto_hide(False)
    panel.set_panel_height(320)
    assert panel.run(["/bin/sleep", "5"])
    # Still animating, but the grid already reflects where the panel is going.
    assert panel.maximumHeight() < 320
    assert panel.view.rows > 8
    panel.shutdown()


def test_every_line_of_a_workflow_survives_the_opening_animation(qtbot, panel):
    panel.set_auto_hide(False)
    panel.set_panel_height(320)
    script = "for i in $(seq 1 12); do echo paso $i; done"
    with qtbot.waitSignal(panel.workflow_finished, timeout=15000):
        assert panel.run(["/bin/sh", "-c", script], title="Prueba")
    qtbot.waitUntil(lambda: panel.maximumHeight() == 320, timeout=4000)
    text = panel.view.screen.full_text()
    for index in (1, 6, 12):
        assert f"paso {index}" in text


def test_a_failed_run_offers_the_report_and_a_new_run_takes_it_back(qtbot, panel):
    run_and_wait(qtbot, panel, "echo 'Diagnostic code: BC250-TEST-001'; exit 3", title="Prueba")
    assert panel.report_button.isVisibleTo(panel)
    run_and_wait(qtbot, panel, "exit 0")
    assert not panel.report_button.isVisibleTo(panel)


def test_the_report_button_sends_the_output_and_the_code(qtbot, panel, monkeypatch):
    sent = {}
    monkeypatch.setattr(
        "apps.desktop.components.feedback_dialog.open_feedback",
        lambda parent=None, **kwargs: sent.update(kwargs) or 0,
    )
    run_and_wait(qtbot, panel, "echo 'Código de diagnóstico: BC250-TEST-001'; exit 3", title="Prueba")
    panel.report_button.click()
    assert sent["workflow_details"]["exit_status"] == 3
    assert sent["workflow_details"]["duration_seconds"] >= 0
    assert sent["opened_from"] == "Terminal"
    assert sent["code"] == "BC250-TEST-001"
    assert "BC250-TEST-001" in sent["terminal"]
    assert "Prueba" in sent["summary"]

@pytest.mark.parametrize("outcome", ["stopped", "window_closed"])
def test_interrupted_run_keeps_one_context_in_the_log(qtbot, panel, tmp_path, outcome):
    import json

    log = tmp_path / "workflow.log"
    panel.window().current_page_key = "fans"
    assert panel.run(["/bin/sleep", "30"], title="Check fan", log_file=str(log))
    if outcome == "stopped":
        with qtbot.waitSignal(panel.workflow_finished, timeout=5000):
            panel._stop_workflow()
    else:
        panel.shutdown()
    entries = [json.loads(row.removeprefix("BC250_CONTEXT ")) for row in log.read_text().splitlines()
               if row.startswith("BC250_CONTEXT ")]
    assert len(entries) == 1
    assert (entries[0]["outcome"], entries[0]["page"]) == (outcome, "fans")
    assert entries[0]["exit_status"] != 0 and entries[0]["duration_seconds"] >= 0
    assert not panel.report_button.isVisibleTo(panel)


def test_incorrect_password_offers_retry_inside_the_application(qtbot, panel, tmp_path):
    log = tmp_path / 'authorization.log'
    script = 'printf "sudo: 3 incorrect password attempts\\n"; exit 1'
    with qtbot.waitSignal(panel.workflow_finished, timeout=10000):
        assert panel.run(['/bin/sh', '-c', script], title='VRAM', log_file=str(log))
    assert panel.retry_button.isVisible()
    assert panel.active_tab._authentication_failed
    assert not panel.report_button.isVisible()
    with qtbot.waitSignal(panel.workflow_finished, timeout=10000):
        panel.retry_button.click()
    assert panel.active_tab.title == 'VRAM'
    assert '3 incorrect password attempts' in log.read_text()


def test_a_build_failure_does_not_offer_a_password_retry(qtbot, panel, tmp_path):
    with qtbot.waitSignal(panel.workflow_finished, timeout=10000):
        assert panel.run(['/bin/sh', '-c', 'echo "build failed"; exit 2'], log_file=str(tmp_path/'build.log'))
    assert not panel.retry_button.isVisible()


def test_password_prompt_keeps_the_controller_field_hidden_without_navigation(qtbot, panel):
    assert panel.run(['/bin/sleep', '300'])
    assert not panel.input_row.isVisible()
    qtbot.waitUntil(lambda: panel.maximumHeight() == panel.panel_height(), timeout=4000)
    panel._on_input_mode_changed(panel.active_tab, True)
    assert not panel.input_row.isVisible()
    assert panel.view.hasFocus()


def test_deferred_swap_restore_shows_restart_state_without_an_error(qtbot, panel, tmp_path):
    panel.set_auto_hide(True)
    with qtbot.waitSignal(panel.workflow_finished, timeout=10000) as result:
        assert panel.run(['/bin/sh', '-c', 'echo BC250_MEMORY_RESTORE_PENDING=1'],
                         log_file=str(tmp_path/'restore.log'))
    assert result.args == [0]
    assert panel.state_label.property('tone') == 'warning'
    assert not panel._auto_hide_timer.isActive()
    assert not panel.report_button.isVisible()


def test_closing_an_authorization_failure_forgets_the_retry(qtbot, panel, tmp_path):
    with qtbot.waitSignal(panel.workflow_finished, timeout=10000):
        assert panel.run(['/bin/sh', '-c', 'echo "sudo: 3 incorrect password attempts"; exit 1'],
                         log_file=str(tmp_path/'password.log'))
    assert panel.retry_button.isVisible()
    panel.close_tab(panel.active_tab)
    assert not panel.retry_button.isVisible()
    assert panel.active_tab._retry_spec is None
    assert not panel.active_tab._authentication_failed


def test_report_button_follows_the_selected_failed_workflow(qtbot, panel, monkeypatch, tmp_path):
    from apps.desktop.components import feedback_dialog

    opened = []
    monkeypatch.setattr(feedback_dialog, "open_feedback", lambda _parent, **kwargs: opened.append(kwargs))
    panel.set_auto_hide(False)
    log = tmp_path / "ai.log"
    log.write_text("Old code: BC250-GENERAL-001\nDiagnostic code: BC250-AI-002\n", encoding="utf-8")
    with qtbot.waitSignal(panel.workflow_finished, timeout=5000):
        assert panel.run(["/bin/sh", "-c", "exit 69"], title="llama.cpp · Vulkan", log_file=str(log))

    failed = panel.active_tab
    assert panel.report_button.isVisible()
    assert "Report this problem" in failed.view.screen.full_text()
    assert panel.run(["/bin/sleep", "30"], title="Other workflow")
    running = panel.active_tab
    assert running is not failed and panel.report_button.isHidden()
    panel._activate(failed)
    assert panel.report_button.isVisible()
    panel.report_button.click()
    assert opened[-1]["code"] == "BC250-AI-002"
    assert opened[-1]["opened_from"] == "Terminal"
    assert opened[-1]["workflow_details"]["exit_status"] == 69
    assert "BC250-AI-002" in opened[-1]["terminal"]


def test_read_only_monitor_is_protected_and_can_be_reopened(panel, qtbot):
    tab = panel.start_monitor("BIOS")
    assert tab is not None and tab.session is None and not tab.is_reusable()
    monitor_id = tab.monitor_id
    tab.append_monitor("Verifying modules")
    assert not panel.stop_button.isEnabled() and not panel.external_button.isEnabled()
    panel.close_tab(tab)
    assert tab.monitoring and tab.title == "BIOS"
    panel.slide_out()
    assert panel.show_monitor(tab, monitor_id)
    assert panel.shown
    tab.finish_monitor(True)
    assert panel.show_text("Other operation", title="Other")
    assert not panel.show_monitor(tab, monitor_id)
