"""A user tty opened for one validated action and closed as soon as it ends.

RPC carries validated action data; input reaches the tty only while that action
asks for it. There is no shell, no SSH, no root worker and no saved password:
closing the tty also ends whatever sudo remembered for it.
"""
from __future__ import annotations

import errno
import itertools
import json
import os
import queue
import re
import select
import sys
import threading
import time
from subprocess import TimeoutExpired

from bc250cc.application.system.privacy import redact_machine
from bc250cc.infrastructure.security.polkit_session import WEB_SUDO_PROMPT
from bc250cc.shared.operation_contract import OperationExit

from apps.tui.console import Console
from apps.web.actions import all_actions
from apps.web.console_worker import PREFIX

VIEW_ROWS = 240
# Leave room for the 24 mutable screen rows after the last complete scrollback page.
LOG_ROWS = VIEW_ROWS - 24

IDLE_SECONDS = 15 * 60


#: Job numbers are unique across sessions: each action has a tty of its own.
_NUMBERS = itertools.count(1)


class ConsoleSession:
    def __init__(self) -> None:
        self.console = Console("Web", 24, 100)
        self.job_console: Console | None = None
        self.ready = False
        self.closed = False
        self.last_used = time.monotonic()
        self._rpc_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._responses: queue.Queue = queue.Queue()
        self._counter = 0
        self._token = ""
        self._job_id = 0
        self._active = False
        self._answered_prompt = ""
        self._kind = ""
        self._firmware_write = False
        self._sample = {}
        self._sample_at = 0.0
        self._sample_buffer = b""
        self._sample_prompt_fed = 0
        self._monitor_stopped = False
        argv = [sys.executable, "-u", "-m", "apps.web.console_worker"]
        self.console.process, self.console.master = self.console._spawn(argv)
        threading.Thread(target=self._read, name="bc250-web-tty", daemon=True).start()

    def _feed(self, data: bytes) -> None:
        target = self.job_console if self._active else self.console
        if not data:
            return
        if self._active and self._kind == "gddr6.monitor":
            self._sample_buffer += data
            while b"\n" in self._sample_buffer:
                line, self._sample_buffer = self._sample_buffer.split(b"\n", 1)
                already_fed = min(self._sample_prompt_fed, len(line))
                self._sample_prompt_fed = 0
                brace = line.find(b"{")
                is_sample_json = False
                if brace >= 0:
                    try:
                        sample = json.loads(line[brace:].strip())
                        if isinstance(sample, dict) and (
                            isinstance(sample.get("chips"), list)
                            or "session_ended" in sample
                            or "blocked_reason" in sample
                        ):
                            is_sample_json = True
                            if isinstance(sample.get("chips"), list):
                                self._sample, self._sample_at = sample, time.monotonic()
                    except ValueError:
                        pass
                if is_sample_json:
                    prefix = line[:brace]
                    if target is not None and len(prefix) > already_fed:
                        target._feed(prefix[already_fed:] + b"\n")
                    elif target is not None and already_fed > 0:
                        target._feed(b"\n")
                elif target is not None:
                    rest = line[already_fed:] + b"\n"
                    if rest:
                        target._feed(rest)
            if len(self._sample_buffer) > 65536:
                self._sample_buffer = b""
                self._sample_prompt_fed = 0
            # Stream password prompts immediately even before a newline arrives,
            # while holding back partial JSON sample lines that begin with '{'.
            prompt = self._sample_buffer.partition(b"{")[0]
            if (
                target is not None
                and len(prompt) > self._sample_prompt_fed
            ):
                target._feed(prompt[self._sample_prompt_fed:])
                self._sample_prompt_fed = len(prompt)
            return
        if target is not None:
            target._feed(data)

    def _read(self) -> None:
        pending = b""
        prefix = PREFIX.encode()
        master, process = self.console.master, self.console.process
        try:
            while not self.closed and (self._active or time.monotonic() - self.last_used < IDLE_SECONDS):
                readable, _, _ = select.select([master], [], [], .2)
                if not readable:
                    if process.poll() is not None:
                        break
                    continue
                try:
                    chunk = os.read(master, 65536)
                except OSError as error:
                    if error.errno == errno.EIO:
                        break
                    raise
                if not chunk:
                    break
                pending += chunk
                while pending:
                    offset = pending.find(prefix)
                    if offset < 0:
                        # Keep a split frame prefix, but stream prompts without
                        # waiting for a newline (sudo prompts have none).
                        keep = next((n for n in range(min(len(pending), len(prefix) - 1), 0, -1)
                                     if pending.endswith(prefix[:n])), 0)
                        self._feed(pending[:-keep] if keep else pending)
                        pending = pending[-keep:] if keep else b""
                        break
                    self._feed(pending[:offset])
                    pending = pending[offset:]
                    if b"\n" not in pending:
                        break
                    line, pending = pending.split(b"\n", 1)
                    try:
                        message = json.loads(line[len(prefix):])
                    except ValueError:
                        continue
                    if message.get("event") == "ready":
                        self._token = message["token"]
                        self.ready = True
                    elif "id" in message:
                        self._responses.put(message)
                if len(pending) > 2 * 1024 * 1024:
                    break
        finally:
            self.closed, self.ready = True, False
            self.console.master = None
            os.close(master)
            if process.poll() is None:
                process.terminate()
            try:
                process.wait(timeout=3)
            except TimeoutExpired:
                process.kill()
                process.wait()
            self._responses.put({"id": None, "result": {"ok": False, "error": "Terminal disconnected"}})

    def _execute(self, values: dict) -> None:
        with self._rpc_lock:
            self._counter += 1
            identifier = self._counter
            self.console.send((json.dumps({**values, "id": identifier, "op": "action", "token": self._token}) + "\n").encode())
            while True:
                try:
                    answer = self._responses.get(timeout=.5)
                except queue.Empty:
                    if not self.closed:
                        continue
                    answer = {"id": None, "result": {"ok": False}}
                if answer["id"] in (None, identifier):
                    result = answer["result"]
                    with self._state_lock:
                        status = result.get("exit_code")
                        if self.job_console.interrupted and status in (-2, -15, 143):
                            status = OperationExit.CANCELLED
                        stopped_monitor = self._monitor_stopped and status in (0, 1, -2, -15, 130, 143, OperationExit.CANCELLED)
                        self.job_console.exit_status = 0 if stopped_monitor else status
                        self.job_console.finish(bool(result.get("ok")) or stopped_monitor, "" if stopped_monitor else result.get("error", ""))
                        self._active = False
                        self.ready, self.closed = False, True  # the tty is only open while it is needed
                    break

    def request(self, op: str, **values) -> dict:
        self.last_used = time.monotonic()
        if op == "job":
            return self.view()
        if op == "input":
            text = str(values.get("text", ""))
            with self._state_lock:
                job = self.view()
                allowed = (self._active and job.get("interactive") and len(text) <= 256
                           and not any(ord(c) < 32 or ord(c) == 127 for c in text))
                if not allowed or not self.console.send(text.encode() + b"\n"):
                    return {"ok": False}
                self._answered_prompt = job["text"]
                return {"ok": True}
        if op == "interrupt":
            with self._state_lock:
                if self._active and self._firmware_write:
                    return {"ok": False, "error": "A BIOS write cannot be interrupted."}
                if self._active and not self.job_console.interrupted:
                    self._monitor_stopped = self._kind == "gddr6.monitor"
                    # The line selector has its own cancellation path. Let the
                    # upstream script unwind without signalling sudo mid-cleanup.
                    selection = self.view().get("patch_selector")
                    self.job_console.interrupted = True
                    if not selection or not self.console.send(b"cancel\n"):
                        self.console.interrupt()
            return {"ok": True}
        if op != "action" or values.get("action") not in all_actions():
            return {"ok": False, "error": "Invalid operation"}
        with self._state_lock:
            if not self.ready or self.closed or self._active:
                return {"ok": False, "error": "Terminal unavailable or busy"}
            self._job_id = next(_NUMBERS)
            self._started = time.strftime("%H:%M")
            self._log_head = None
            self._log_epoch = 0
            self._kind = values["action"]
            self._firmware_write = self._kind == "firmware.linux" and (
                values.get("params") or {}
            ).get("operation") in {"install", "restore"}
            self._answered_prompt = ""
            self._sample, self._sample_at, self._sample_buffer = {}, 0.0, b""
            self._sample_prompt_fed = 0
            self._monitor_stopped = False
            self.job_console = Console(str(values.get("title", ""))[:80], 24, 100)
            self._active = True
            threading.Thread(target=self._execute, args=(values,), name="bc250-web-action", daemon=True).start()
            return {"ok": True, "job": self._job_id}

    @staticmethod
    def _text(rows) -> str:
        return "\n".join("".join(cell.text for cell in row if not cell.placeholder).rstrip() for row in rows)

    def log_page(self, page: int, epoch: int) -> str | None:
        console = self.job_console
        with console.lock:
            history = console.term.scrollback
            start = page * LOG_ROWS
            if (self._log_epoch != epoch or not history or history[0] is not self._log_head
                    or start < 0 or start + LOG_ROWS > len(history)):
                return None
            text = self._text(history[start:start + LOG_ROWS])
        return redact_machine(text)

    def view(self) -> dict:
        console = self.job_console
        if console is None:
            return {"id": 0}
        with console.lock:
            grid = console.term.all_lines()
            end = len(grid)
            while end and not any(cell.text.strip() for cell in grid[end - 1]):
                end -= 1
            start = max(0, end - VIEW_ROWS)
            pages = (start + LOG_ROWS - 1) // LOG_ROWS
            head = grid[0] if console.term.scrollback else None
            if head is not self._log_head:
                self._log_head = head
                self._log_epoch += 1
            epoch = self._log_epoch
            text = self._text(grid[start:end])
        action_needed = console.done.is_set() and console.exit_status == OperationExit.ACTION_NEEDED
        visible = redact_machine(text)
        stopping = self._active and console.interrupted
        pending = self._active and not stopping and visible != getattr(self, "_answered_prompt", "")
        waiting = pending and text.rstrip().endswith(WEB_SUDO_PROMPT.rstrip())
        interactive = pending and (waiting or bool(re.search(
            r"[:?：？→]\s*$|\[[yYnN/]+\]\s*$|\b(?:press|hit)\s+(?:the\s+)?enter\b[^\n]*$", text, re.I)))
        protected = getattr(self, "_firmware_write", False) and self._active
        if protected:
            interactive = waiting
        return {"id": self._job_id, "kind": getattr(self, "_kind", ""),
                "sample": getattr(self, "_sample", {}), "sample_age": time.monotonic() - getattr(self, "_sample_at", 0.0),
                "log_pages": pages, "log_epoch": epoch, "log_overlap": pages * LOG_ROWS - start,
                "time": self._started, "label": console.label, "done": console.done.is_set(),
                "ok": console.succeeded if console.done.is_set() else None,
                "message": redact_machine(text.strip()) if action_needed else "",
                "cancelled": console.done.is_set() and not console.succeeded and console.exit_status == OperationExit.CANCELLED,
                "action_needed": action_needed, "stopping": stopping,
                "patch_selector": interactive and text.rstrip().endswith("Selection (numbers, all, none, done, cancel):"),
                "text": visible, "waiting": waiting, "interactive": interactive,
                "protected": protected}

    def close(self) -> None:
        if self.closed or (self._firmware_write and self._active):
            return
        self.closed = True
        if self.console.process.poll() is None:
            # SIGHUP ends the tty session and native sudo timestamp context.
            self.console.process.terminate()
