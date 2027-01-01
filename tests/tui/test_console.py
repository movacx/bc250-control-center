"""The console pane: a job's output, commands on a pty, and workflows that never leave the screen."""

import threading
import time

import pytest

from apps.tui.console import Console


def text(console):
    return "\n".join("".join(run[0] for run in line) for line in console.view(1000)[0])


def wait_for(predicate, seconds=5.0):
    deadline = time.monotonic() + seconds
    while not predicate() and time.monotonic() < deadline:
        time.sleep(0.02)
    return predicate()


def test_progress_redraws_colours_and_print_output_read_like_a_terminal():
    console = Console("x", 10, 40)
    console._feed("progress 10%\rprogress 90%\r\n\x1b[1;32mOK\x1b[0m next\tcol\r\n")
    print("from python", file=console)
    lines = console.view(1000)[0]
    assert "".join(r[0] for r in lines[0]).rstrip() == "progress 90%"
    assert lines[1][0] == ("OK", "ok", True)  # green and bold survive as a tone
    assert "from python" in text(console) and "\x1b" not in text(console)


def test_a_command_runs_on_a_pty_and_writes_the_workflow_log(tmp_path):
    console = Console("cmd")
    log = tmp_path / "workflow.log"
    status = console.run(["bash", "-c", "echo hello; echo oops >&2; exit 3"], str(log))
    assert status == 3 and "hello" in text(console) and "oops" in text(console)
    assert "hello" in log.read_text()


def test_the_keyboard_reaches_a_command_that_asks_a_question():
    console = Console("ask")
    result = {}
    thread = threading.Thread(target=lambda: result.update(
        status=console.run(["bash", "-c", 'read -p "name? " n; echo "hi $n"'])))
    thread.start()
    assert wait_for(lambda: "name?" in text(console))
    console.send(b"bob\r")
    thread.join(5)
    assert result["status"] == 0 and "hi bob" in text(console)


def test_ctrl_c_interrupts_the_running_command_not_the_interface():
    console = Console("long")
    result = {}
    thread = threading.Thread(target=lambda: result.update(status=console.run(["bash", "-c", "echo go; sleep 30"])))
    thread.start()
    assert wait_for(lambda: "go" in text(console))
    console.interrupt()
    thread.join(5)
    assert not thread.is_alive() and result["status"] != 0


class Patient:
    """A curses window that idles until the console job is done, then closes it with Esc."""

    def __init__(self):
        from .test_screen import FakeWindow

        self.window = FakeWindow()
        self.screen = None

    def __getattr__(self, name):
        return getattr(self.window, name)

    def getch(self):
        time.sleep(0.02)
        console = self.screen.active_console
        if console is None or not console.done.is_set():
            return -1
        self.seen = getattr(self, "seen", 0) + 1  # one redraw after the end, as a person would see it
        return 27 if self.seen > 1 else -1


@pytest.fixture
def screen():
    from apps.tui.pages import build_pages
    from apps.tui.screen import Screen

    from .fakes import make_context

    window = Patient()
    window.screen = Screen(window, make_context(), build_pages(), None)
    return window.screen


def test_firmware_write_console_ignores_cancel_and_hide_until_the_job_finishes(screen):
    console = Console("Restore backup")
    console.protected = True
    for code in (3, 27):
        assert screen._console_key(console, code) == ""
        assert not console.interrupted
    console.finish(True, None)
    assert screen._console_key(console, 27) == "close"


def test_a_repository_workflow_runs_inside_the_screen_never_in_a_terminal_emulator(screen, tmp_path, monkeypatch):
    from bc250cc.application.system.workflow_console import (
        set_embedded_terminal_launcher,
    )
    from bc250cc.infrastructure.terminal.terminal_repository import TerminalRepository

    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    launched = []
    monkeypatch.setattr(TerminalRepository, "_launch_terminal_candidates",
                        staticmethod(lambda candidates: launched.append(candidates) or ("", None, [])))
    set_embedded_terminal_launcher(screen.launch_workflow)
    try:
        ok, result = screen.run("Prepare", lambda: TerminalRepository()._abrir_terminal("echo from-the-workflow", "Prepare"))
    finally:
        set_embedded_terminal_launcher(None)
    assert ok and not launched
    assert result.terminal == "bc250-tui-console"
    assert "from-the-workflow" in screen.stdscr.window.text()
    assert (tmp_path / "bc250-control-center" / "terminal").exists()
    assert "0" in open(result.status_file).read()


def test_a_failing_workflow_marks_the_job_failed_and_keeps_its_output(screen):
    from types import SimpleNamespace

    request = SimpleNamespace(argv=("bash", "-c", "echo broken; exit 4"), title="x", status_file="", log_file="")
    ok, _result = screen.run("Broken", lambda: screen.launch_workflow(request))
    assert not ok and "broken" in screen.stdscr.window.text()


def test_without_a_console_on_screen_the_launcher_declines():
    from types import SimpleNamespace

    from apps.tui.pages import build_pages
    from apps.tui.screen import Screen

    from .fakes import make_context
    from .test_screen import FakeWindow

    screen = Screen(FakeWindow(), make_context(), build_pages(), None)
    assert screen.launch_workflow(SimpleNamespace(argv=("true",), title="", status_file="", log_file="")) is None


def test_r_on_a_failed_workflow_opens_the_report_with_its_log(screen, monkeypatch):
    from types import SimpleNamespace

    reported = []
    monkeypatch.setattr(screen, "open_report", lambda title="", log="", details=None, **_more: reported.append((title, log, details)))
    window = screen.stdscr
    window.getch = lambda: (time.sleep(0.02), ord("r") if screen.active_console.done.is_set() else -1)[1]
    request = SimpleNamespace(argv=("bash", "-c", "echo E: broken package; exit 1"), title="x", status_file="",
                              log_file="")
    ok, _result = screen.run("Prepare", lambda: screen.launch_workflow(request))
    assert reported[0][2]["exit_status"] == 1 and reported[0][2]["duration_seconds"] >= 0
    assert not ok and reported and reported[0][0] == "Prepare" and "broken package" in reported[0][1]


def fake_sudo(tmp_path, monkeypatch):
    """A stand-in sudo: asks on /dev/tty once per terminal, then runs the command as this user."""
    import os

    sudo = tmp_path / "sudo"
    sudo.write_text(
        "#!/bin/bash\n"
        'here="$(dirname "$0")"; echo "$@" >> "$here/args"\n'
        'ticket="$here/ticket-$(ps -o sid= -p $$ | tr -d " ")"\n'
        'if [ ! -e "$ticket" ]; then printf "%s" "$2" > /dev/tty; read -r answer < /dev/tty; echo "$answer" >> "$here/answers"; touch "$ticket"; fi\n'
        'shift 2; while [ "$1" != "--" ]; do export "$1"; shift; done; shift; exec "$@"\n')
    sudo.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")


def test_sudo_asks_in_the_console_once_and_a_helper_keeps_its_pipes(tmp_path, monkeypatch, never_the_real_sudo):
    import subprocess
    import threading

    from bc250cc.infrastructure import polkit_session as auth

    fake_sudo(tmp_path, monkeypatch)
    monkeypatch.setenv(auth.TERMINAL_AUTH_ENV, "1")
    console = Console("auth")
    results = []
    try:
        with console.password_agent():
            argv = auth.pkexec_argv("pkexec", "/bin/sh", "-c", "read x; echo out:$x; echo err >&2; exit 7")
            assert "pkexec" not in argv

            def work():
                for _ in range(2):  # the second is covered by sudo's own memory of that terminal
                    results.append(subprocess.run(argv, input="hi\n", capture_output=True, text=True, timeout=20))
            thread = threading.Thread(target=work)
            thread.start()
            assert wait_for(lambda: "Linux password" in text(console))
            console.send(b"secret\r")
            thread.join(20)
        assert [(r.stdout, r.stderr, r.returncode) for r in results] == [("out:hi\n", "err\n", 7)] * 2
        assert (tmp_path / "answers").read_text() == "secret\n"
    finally:
        never_the_real_sudo.stop()


def test_a_console_workflow_lets_sudo_ask_on_its_own_pty(tmp_path, monkeypatch):
    import shlex

    from bc250cc.infrastructure import polkit_session as auth

    fake_sudo(tmp_path, monkeypatch)
    monkeypatch.setenv(auth.TERMINAL_AUTH_ENV, "1")
    token = auth.TERMINAL_AGENT_READY.set(True)
    try:
        command = shlex.join(auth.pkexec_argv("pkexec", "/bin/echo", "done-here"))
    finally:
        auth.TERMINAL_AGENT_READY.reset(token)
    console = Console("workflow")
    import threading
    thread = threading.Thread(target=lambda: console.run(["bash", "-c", command]))
    thread.start()
    assert wait_for(lambda: "Linux password" in text(console))
    console.send(b"secret\r")
    thread.join(20)
    assert "done-here" in text(console)


def test_without_sudo_the_job_still_runs(monkeypatch):
    monkeypatch.setattr("apps.tui.console.shutil.which", lambda name: None)
    with Console("x").password_agent():
        pass
