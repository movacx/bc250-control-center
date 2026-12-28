"""Run one validated action as the ordinary user on the session's inherited tty.

Only the existing installed helpers elevate via native sudo. This module must
never be run as root. Passwords belong to sudo's /dev/tty, never to this protocol.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

from bc250cc.application import ApplicationContainer
from bc250cc.application.system.workflow_console import (
    TERMINAL_AUTH_ENV,
    WEB_SUDO_AUTH_ENV,
    TerminalLaunchResult,
    set_embedded_terminal_launcher,
    set_translator,
)
from bc250cc.shared.errors import ActionNeeded
from bc250cc.shared.operation_contract import (
    CANCELLED_MESSAGE,
    OperationCancelled,
    OperationExit,
)

from bc250cc.infrastructure.security.polkit_session import WEB_SUDO_PROMPT

from apps.desktop.i18n import set_language, tr
from apps.tui.runtime import Context, describe_error, describe_result
from apps.web.actions import Invalid, all_actions

#: Pagers and editors can start a shell of their own: nothing an action runs may open one here.
SIN_PROGRAMAS_INTERACTIVOS = {
    "PAGER": "cat", "MANPAGER": "cat", "GIT_PAGER": "cat", "SYSTEMD_PAGER": "cat", "SYSTEMD_PAGERSECURE": "1",
    "LESSSECURE": "1", "EDITOR": "/bin/false", "VISUAL": "/bin/false", "SUDO_EDITOR": "/bin/false",
    "SYSTEMD_EDITOR": "/bin/false", "GIT_EDITOR": "/bin/false", "GIT_TERMINAL_PROMPT": "0",
}


class InheritedTerminal:
    """Synchronous workflows: no nested pty, GUI agent or external terminal."""

    writes_transcript = False
    inherit_tty = True

    def __init__(self):
        self.status = 0

    def run(self, argv):
        try:
            status = subprocess.call(argv)
        except OSError as error:
            print(describe_error(error), flush=True)
            status = 127
        if status and self.status in (0, OperationExit.CANCELLED):
            self.status = status
        return status

    def __call__(self, request):
        self.run(list(request.argv))
        # A launched workflow must never fall back to another terminal and run
        # again after an error. The child exit status reports failure instead.
        return TerminalLaunchResult(terminal="bc250-web", title=request.title, pid=None,
                                    status_file=request.status_file, log_file=request.log_file)

    def shell(self, command):
        status = self.run(list(command) if isinstance(command, (list, tuple)) else ["bash", "-c", command])
        if status == OperationExit.CANCELLED:
            raise OperationCancelled()
        if status:
            raise RuntimeError("The hardware workflow did not complete successfully.")
        return ""


def run(raw: str) -> int:
    if os.geteuid() == 0:
        print("The web action worker must run as the ordinary Linux user.", flush=True)
        return 1
    os.environ[TERMINAL_AUTH_ENV] = "1"
    os.environ[WEB_SUDO_AUTH_ENV] = "1"
    os.environ["SUDO_PROMPT"] = WEB_SUDO_PROMPT
    os.environ.update(SIN_PROGRAMAS_INTERACTIVOS)
    terminal = InheritedTerminal()
    set_embedded_terminal_launcher(terminal)
    try:
        request = json.loads(raw)
        set_language(request.get("language") or "en")
        set_translator(tr)
        container = ApplicationContainer.production()
        ctx = Context(service=container.system_service, settings=container.settings_service,
                      activity=container.activity_service, platform=container.platform,
                      config=container.settings_service.read_local_config())
        build = all_actions().get(request.get("action"))
        if build is None or not isinstance(request.get("params", {}), dict):
            raise Invalid("action")
        level, work = build(ctx, request.get("params") or {}, terminal.shell)
        if level and request.get("confirmed") is not True:
            raise Invalid("confirmation")
        result = work()
        if terminal.status:
            return OperationExit.CANCELLED if terminal.status == OperationExit.CANCELLED else 1
        message = describe_result(result)
        if message:
            print(message, flush=True)
        return 0
    except (OperationCancelled, KeyboardInterrupt):
        print(tr(CANCELLED_MESSAGE), flush=True)
        return OperationExit.CANCELLED
    except ActionNeeded as error:
        print(tr(str(error)), flush=True)
        return OperationExit.ACTION_NEEDED
    except Exception as error:
        print(describe_error(error), flush=True)
        return 1


def main() -> int:
    return run(sys.argv[1])


if __name__ == "__main__":
    raise SystemExit(main())
