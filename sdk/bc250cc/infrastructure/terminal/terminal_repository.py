from __future__ import annotations

import logging
import os
import shlex
import shutil
import subprocess
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from bc250cc.infrastructure.distros.bazzite.bazzite_deployment import (
    RPM_OSTREE_IDLE_WAIT,
)
from bc250cc.infrastructure.security.helper_permissions import recovery_preflight
from bc250cc.infrastructure.terminal.terminal_plan import (
    terminal_candidates,
    workflow_wrapper,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TerminalLaunchResult:
    """Evidence that an authenticated workflow was handed to a terminal."""

    terminal: str
    title: str
    pid: int | None
    status_file: str
    log_file: str


@dataclass(frozen=True)
class EmbeddedTerminalRequest:
    """Everything a host needs to run one workflow inside its own window."""

    argv: tuple[str, ...]
    title: str
    status_file: str
    log_file: str
    launch_file: str


_embedded_launcher: Callable[[EmbeddedTerminalRequest], TerminalLaunchResult | None] | None = None


def set_embedded_terminal_launcher(
    launcher: Callable[[EmbeddedTerminalRequest], TerminalLaunchResult | None] | None,
) -> None:
    """Register a host that can run workflows without a separate window.

    The desktop shell installs its console panel here at start-up. Nothing else
    changes: the workflow text, the log file and the status file are identical
    either way, so the thirty-seven call sites and everything that waits on
    their status files stay exactly as they were. A host that is busy or that
    cannot take the workflow returns None, and the external terminals are then
    tried in the usual order.
    """
    global _embedded_launcher
    _embedded_launcher = launcher


def embedded_terminal_launcher():
    return _embedded_launcher


_workflow_observers: list[Callable[[TerminalLaunchResult], None]] = []


def add_workflow_observer(observer: Callable[[TerminalLaunchResult], None]) -> None:
    """Be told about every workflow handed to a terminal, as it starts.

    Installers run in a terminal and the call that launched them returns at
    once, so whoever shows what is installed learns about the change only by
    polling. An observer gets the launch result, status file included, and can
    watch for the moment it is written instead. Observers are called from the
    worker thread that launched the workflow.
    """
    if observer not in _workflow_observers:
        _workflow_observers.append(observer)


def remove_workflow_observer(observer: Callable[[TerminalLaunchResult], None]) -> None:
    if observer in _workflow_observers:
        _workflow_observers.remove(observer)


def _announce_workflow(result: TerminalLaunchResult) -> TerminalLaunchResult:
    for observer in tuple(_workflow_observers):
        try:
            observer(result)
        except Exception:
            # Watching a workflow is a courtesy; it must never cost the launch.
            logger.exception("A workflow observer failed")
    return result


class TerminalRepository:
    def _terminal_state_dir(self) -> Path:
        state_home = os.environ.get("XDG_STATE_HOME", "").strip()
        root = Path(state_home) if state_home else Path.home() / ".local" / "state"
        directory = root / "bc250-control-center" / "terminal"
        directory.mkdir(parents=True, exist_ok=True)
        try:
            directory.chmod(0o700)
        except OSError:
            logger.debug("Could not restrict terminal workflow state directory permissions", exc_info=True)
        return directory

    @staticmethod
    def _launch_terminal_candidates(candidates):
        errors: list[str] = []
        for cmd in candidates:
            if not shutil.which(cmd[0]):
                continue
            try:
                process = subprocess.Popen(cmd, start_new_session=True)
                time.sleep(0.35)
                return_code = process.poll()
                if return_code not in (0, None):
                    errors.append(f"{cmd[0]} exited with code {return_code}")
                    continue
                return cmd[0], process.pid, errors
            except OSError as error:
                errors.append(f"{cmd[0]}: {error}")
        return "", None, errors

    @staticmethod
    def _write_launch_script(
        path: Path, comando, status_path: Path, log_path: Path, *, hold: bool,
        host_logs: bool = False,
        inherit_tty: bool = False,
    ) -> Path:
        wrapped = workflow_wrapper(
            comando, status_path, log_path, hold=hold, host_logs=host_logs,
            inherit_tty=inherit_tty,
        )
        path.write_text("#!/usr/bin/env bash\n" + wrapped + "\n", encoding="utf-8")
        path.chmod(0o700)
        return path

    def _try_embedded_terminal(
        self, comando, titulo: str, state_dir: Path, run_id: int,
        status_path: Path, log_path: Path,
    ):
        """Offer the workflow to the in-application console, if one is listening."""
        launcher = embedded_terminal_launcher()
        if launcher is None:
            return None
        launch_path = self._write_launch_script(
            state_dir / f"embedded-{run_id}.sh", comando, status_path, log_path,
            hold=False,
            # The console writes the log from the pty, so the workflow keeps
            # the terminal as its stdout and draws its real progress.
            host_logs=getattr(launcher, "writes_transcript", True),
            inherit_tty=getattr(launcher, "inherit_tty", False),
        )
        request = EmbeddedTerminalRequest(
            argv=("bash", str(launch_path)),
            title=str(titulo),
            status_file=str(status_path),
            log_file=str(log_path),
            launch_file=str(launch_path),
        )
        try:
            return launcher(request)
        except Exception:
            # The console failing must never cost the user the workflow; fall
            # through to the terminal emulators that were always used here.
            logger.exception("The embedded terminal could not run the workflow")
            return None

    def _abrir_terminal(self, comando, titulo="BC250 Control Center"):
        if not str(comando or "").strip():
            raise RuntimeError("The requested terminal workflow is empty.")
        comando = recovery_preflight() + "\n" + str(comando)
        if shutil.which("rpm-ostree"):
            comando = f"{RPM_OSTREE_IDLE_WAIT}; {comando}"
        state_dir = self._terminal_state_dir()
        run_id = time.time_ns()
        status_path = state_dir / f"status-{run_id}.txt"
        log_path = state_dir / f"workflow-{run_id}.log"
        embedded = self._try_embedded_terminal(
            comando, titulo, state_dir, run_id, status_path, log_path
        )
        if embedded is not None:
            return _announce_workflow(embedded)
        launch_path = self._write_launch_script(
            state_dir / f"launch-{run_id}.sh", comando, status_path, log_path, hold=True
        )
        # Some terminal launchers inspect and expand command-line environment
        # references before Bash receives them. Keep the complex reviewed
        # workflow in a private script and pass the terminal a simple path.
        launch_command = f"exec bash {shlex.quote(str(launch_path))}"
        candidates = terminal_candidates(
            launch_command,
            titulo,
            terminal_env=os.environ.get("TERMINAL", ""),
            home=Path.home(),
        )
        terminal, pid, launch_errors = self._launch_terminal_candidates(candidates)
        if terminal:
            return _announce_workflow(TerminalLaunchResult(
                terminal=terminal,
                title=titulo,
                pid=pid,
                status_file=str(status_path),
                log_file=str(log_path),
            ))

        detail = f" Attempts: {'; '.join(launch_errors)}" if launch_errors else ""
        raise RuntimeError(
            "No supported graphical terminal could be opened. "
            f"The workflow was saved to {launch_path}. "
            f"Run it manually with: bash {launch_path}.{detail}"
        )
