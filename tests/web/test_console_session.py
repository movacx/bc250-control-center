"""The tty an action runs in: opened for it, private, and closed when it ends."""
from __future__ import annotations

import os
import sys
import time

import pytest

from frontends.web.console_session import ConsoleSession

#: The real protocol and pty, with a harmless program where the hardware action would run.
STANDIN = "import subprocess; from frontends.web import console_worker; console_worker.preload=lambda: None; "


def wait_for(predicate, seconds=12):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        result = predicate()
        if result:
            return result
        time.sleep(.05)
    return None


def test_tty_streams_prompts_without_echoing_input_and_closes_with_its_action(tmp_path, monkeypatch):
    """Use the real protocol/pty, but a harmless stand-in for hardware services."""
    from frontends.tui.console import Console
    standin = tmp_path / "action-child"
    standin.write_text(f"#!{sys.executable}\n" + '''import sys
print("BC250 Linux password: ", end="", flush=True)
with open("/dev/tty") as terminal:
    value = terminal.readline().strip()
print("\\ninput accepted" if value == "dummy-secret" else "\\ninput refused", flush=True)
raise SystemExit(0 if value == "dummy-secret" else 1)
''')
    standin.chmod(0o700)
    spawn = Console._spawn
    script = (f"{STANDIN}console_worker.run_action=lambda _a: subprocess.call([{str(standin)!r}]); console_worker.main()")
    monkeypatch.setattr(Console, "_spawn", lambda self, _argv: spawn(self, [sys.executable, "-u", "-c", script]))
    session = ConsoleSession()
    try:
        assert wait_for(lambda: session.ready)
        # Model text typed outside an action: even valid-looking JSON
        # cannot impersonate transport RPCs.
        session.console.send(b'{"op":"action","action":"gpu.status","confirmed":true}\n')
        time.sleep(.1)
        assert session.ready and not session.closed
        assert session.request("action", action="exec", params={"command": "id"})["ok"] is False
        assert session.request("action", action="gpu.status", title="no hardware")["ok"]
        assert wait_for(lambda: session.view().get("waiting"))
        assert session.request("input", text="dummy-secret")["ok"]
        assert wait_for(lambda: session.view().get("done"))
        job = session.view()
        assert job["ok"] and "input accepted" in job["text"]
        assert "dummy-secret" not in job["text"]
        assert "BC250_RPC" not in job["text"]
        assert session.request("input", text="never sent after completion")["ok"] is False
        assert session.closed and not session.ready
        assert wait_for(lambda: session.console.process.poll() is not None)
        assert session.request("action", action="gpu.status")["ok"] is False
        assert session.view()["id"] == job["id"], "its result can still be read"
        again = ConsoleSession()
        try:
            assert wait_for(lambda: again.ready)
            assert again.request("action", action="gpu.status")["job"] > job["id"]
            assert wait_for(lambda: again.view().get("waiting"))
            again.request("interrupt")
            assert wait_for(lambda: again.view().get("done"))
            assert again.view()["cancelled"] and not again.view()["ok"]
        finally:
            again.close()
    finally:
        session.close()


def test_no_program_an_action_runs_can_offer_a_shell():
    from frontends.web.action_worker import SIN_PROGRAMAS_INTERACTIVOS as entorno
    assert entorno["LESSSECURE"] == "1" and entorno["PAGER"] == "cat"
    assert all(entorno[name] == "/bin/false" for name in ("EDITOR", "VISUAL", "SUDO_EDITOR", "SYSTEMD_EDITOR"))


@pytest.mark.parametrize("stop_exit", [None, 42])
def test_memory_helper_streams_samples_and_only_clean_interrupts_count_as_a_normal_stop(tmp_path, monkeypatch, stop_exit):
    from frontends.tui.console import Console
    child = tmp_path / "memory-child"
    handler = "" if stop_exit is None else f"import signal,sys;signal.signal(signal.SIGINT,lambda *_:sys.exit({stop_exit}))\n"
    child.write_text(f"#!{sys.executable}\nimport json,time\n" + handler + "print(json.dumps({'chips':[{'chip':0,'temperature_c':52.5}],'average_c':52.5}),flush=True)\ntime.sleep(30)\n")
    child.chmod(0o700)
    spawn = Console._spawn
    script = f"{STANDIN}console_worker.run_action=lambda _a: subprocess.call([{str(child)!r}]); console_worker.main()"
    monkeypatch.setattr(Console, "_spawn", lambda self, _argv: spawn(self, [sys.executable, "-u", "-c", script]))
    session = ConsoleSession()
    try:
        assert wait_for(lambda: session.ready)
        assert session.request("action", action="gddr6.monitor", confirmed=True)["ok"]
        sample = wait_for(lambda: session.view().get("sample"))
        assert sample["average_c"] == 52.5
        session.request("interrupt")
        assert wait_for(lambda: session.view().get("done"))
        assert session.view()["ok"] is (stop_exit is None)
    finally:
        session.close()


def test_an_action_runs_in_a_child_of_its_own_and_its_result_comes_back(capfd):
    """The worker keeps its imports warm: each action is a fork, so nothing it changes reaches the next one."""
    from frontends.web import action_worker, console_worker

    def fake(raw):
        os.environ["BC250_TEST_LEAK"] = "1"
        print(raw, flush=True)
        return 7

    original, action_worker.run = action_worker.run, fake
    try:
        assert console_worker.run_action({"action": "gpu.status"}) == 7
    finally:
        action_worker.run = original
    assert "gpu.status" in capfd.readouterr().out
    assert "BC250_TEST_LEAK" not in os.environ


def _log_session():
    from frontends.tui.console import Console
    session = ConsoleSession.__new__(ConsoleSession)
    session.job_console = Console('Build', 24, 100)
    session._job_id, session._active, session._started = 19, False, '14:32'
    session._log_head, session._log_epoch = None, 0
    return session


def test_paged_log_reassembles_every_retained_line_without_overlap():
    from frontends.web.console_session import VIEW_ROWS
    session = _log_session()
    lines = [f'output {i:04d}' for i in range(1200)]
    session.job_console._feed(('\r\n'.join(lines)).encode())
    session.job_console.finish(True, "")
    job = session.view()
    assert job['time'] == '14:32' and job['done'] and job['ok']
    assert len(job['text'].splitlines()) <= VIEW_ROWS
    parts = [session.log_page(i, job['log_epoch']) for i in range(job['log_pages'])]
    assert all(part is not None and len(part.splitlines()) <= VIEW_ROWS for part in parts)
    restored = '\n'.join(parts).splitlines() + job['text'].splitlines()[job['log_overlap']:]
    assert restored == lines
    assert session.log_page(-1, job['log_epoch']) is None
    assert session.log_page(job['log_pages'], job['log_epoch']) is None


def test_rotated_log_never_mixes_pages_from_different_epochs():
    session = _log_session()
    session.job_console.term.scrollback_limit = 450
    session.job_console._feed(b'first\r\n' * 400)
    old = session.view()
    assert session.log_page(0, old['log_epoch']) is not None
    session.job_console._feed(b'last\r\n' * 300)
    assert session.log_page(0, old['log_epoch']) is None
    new = session.view()
    assert new['log_epoch'] != old['log_epoch']
    assert session.log_page(0, new['log_epoch']) is not None
