"""Inspect Cyan and the loaded GDDR6 driver without accessing the SMU itself."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from tomllib import TOMLDecodeError
from typing import Literal

from bc250cc.infrastructure.gpu.governors.cyan_governor_runtime import (
    CYAN_CONFIG,
    CYAN_SERVICE,
    parse_openrc_command_args,
    parse_systemd_exec_argv,
)
from bc250cc.infrastructure.gpu.governors.governor_toml import (
    GovernorTomlEditor,
    GovernorTomlError,
)
from bc250cc.platform.init.services import detect_init_manager

Contention = Literal["clear", "conflict", "timeout"]
MEMORY_DRIVER = Path("/sys/module/bc250_memory")


def _run(*args: str) -> subprocess.CompletedProcess[str] | None:
    try:
        return subprocess.run(
            args, capture_output=True, text=True, timeout=2, env={**os.environ, "LC_ALL": "C"},
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def _config_contends(config: str | Path) -> Contention | None:
    try:
        state = GovernorTomlEditor(config).gpu_telemetry_state()
    except (OSError, GovernorTomlError, TOMLDecodeError):
        return None
    if not state["valid"]:
        return None
    return "conflict" if state["set_method"] == "smu" or state["fix_frequency"] else "clear"


def read_smu_contention() -> Contention | None:
    """Return None for an unreadable state so the UI can keep its last warning."""
    if not MEMORY_DRIVER.is_dir():
        return "clear"
    manager = detect_init_manager().kind
    if manager == "openrc":
        service = CYAN_SERVICE.removesuffix(".service")
        status = _run("rc-service", service, "status")
        if status is None:
            return None
        if status.returncode:
            return "clear"
        try:
            arguments = parse_openrc_command_args(Path("/etc/init.d", service).read_text(encoding="utf-8"))
        except OSError:
            return None
        return _config_contends(arguments[0] if arguments else CYAN_CONFIG)
    if manager != "systemd":
        return None

    status = _run("systemctl", "show", CYAN_SERVICE, "-p", "LoadState", "-p", "ActiveState",
                  "-p", "SubState", "-p", "ExecStart")
    if status is None or status.returncode:
        return None
    values = dict(line.split("=", 1) for line in status.stdout.splitlines() if "=" in line)
    active = values.get("ActiveState")
    substate = values.get("SubState", "")
    if values.get("LoadState") == "not-found" or active in {"inactive", "deactivating"}:
        return "clear"
    if active == "active" and substate == "exited":
        return "clear"
    arguments = parse_systemd_exec_argv(values.get("ExecStart", ""))
    config = _config_contends(arguments[1] if len(arguments) >= 2 else CYAN_CONFIG)
    if config == "conflict" or active in {"failed", "activating"} or substate.startswith("auto-restart"):
        journal = _run("journalctl", "-b", "-u", CYAN_SERVICE, "--since", "45 seconds ago",
                       "-n", "40", "--no-pager", "-o", "cat")
        journal_read = journal is not None and journal.returncode == 0
        if journal_read and any(
            marker in journal.stdout.lower() for marker in ("smu(timeout)", "smu timeout waiting for response")
        ):
            return "timeout"
        if active == "failed":
            return "clear" if journal_read else None
    if active not in {"active", "activating", "reloading"}:
        return None
    return config
