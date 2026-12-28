"""Graphical Polkit session support for desktop hardware actions.

The desktop application has no controlling terminal.  When a compositor does
not start an authentication agent, pkexec otherwise falls back to /dev/tty and
returns an implementation error instead of showing a password dialog.  This
module starts an already-installed desktop agent and keeps every pkexec call
on the external graphical-agent path.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Mapping, Sequence
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path

AUTH_AGENT_MESSAGE = (
    "The live dashboard needs administrator permissions. If the Polkit window "
    "does not appear, check that your desktop has an active authentication agent."
)

#: Set by the terminal interface: sudo asks on its console; polkit is never involved.
TERMINAL_AUTH_ENV = "BC250_TERMINAL_AUTH"
WEB_SUDO_AUTH_ENV = "BC250_WEB_SUDO_AUTH"
WEB_SUDO_PROMPT = "BC250 Linux password: "
TERMINAL_AGENT_READY: ContextVar[bool] = ContextVar("bc250_terminal_agent_ready", default=False)

_AGENT_MARKERS = (
    "hyprpolkitagent",
    "polkit-kde-authentication-agent",
    "polkit-gnome-authentication-agent",
    "lxqt-policykit-agent",
    "mate-polkit",
    "xfce-polkit",
)


@dataclass(frozen=True)
class PolkitAgentState:
    ready: bool
    source: str
    detail: str = ""


@dataclass(frozen=True)
class _AgentCandidate:
    desktops: tuple[str, ...]
    unit: str
    binaries: tuple[Path, ...]


_CANDIDATES = (
    _AgentCandidate(
        ("hyprland",),
        "hyprpolkitagent.service",
        (
            Path("/usr/lib/hyprpolkitagent/hyprpolkitagent"),
            Path("/usr/libexec/hyprpolkitagent"),
            Path("/usr/bin/hyprpolkitagent"),
        ),
    ),
    _AgentCandidate(
        ("kde", "plasma", "lxqt", "hyprland"),
        "plasma-polkit-agent.service",
        (
            Path("/usr/lib/polkit-kde-authentication-agent-1"),
            Path("/usr/libexec/kf6/polkit-kde-authentication-agent-1"),
            Path("/usr/libexec/polkit-kde-authentication-agent-1"),
        ),
    ),
    _AgentCandidate(
        ("lxqt", "lxde"),
        "lxqt-policykit-agent.service",
        (Path("/usr/bin/lxqt-policykit-agent"),),
    ),
    _AgentCandidate(
        ("gnome", "unity", "budgie", "xfce", "i3", "sway", "hyprland"),
        "polkit-gnome-authentication-agent-1.service",
        (
            Path("/usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1"),
            Path("/usr/libexec/polkit-gnome-authentication-agent-1"),
            Path("/usr/lib/policykit-1-gnome/polkit-gnome-authentication-agent-1"),
        ),
    ),
    _AgentCandidate(
        ("mate",),
        "mate-polkit.service",
        (Path("/usr/lib/mate-polkit/polkit-mate-authentication-agent-1"),),
    ),
    _AgentCandidate(
        ("xfce",),
        "xfce-polkit.service",
        (Path("/usr/lib/xfce-polkit/xfce-polkit"),),
    ),
)

_START_LOCK = threading.Lock()
_DEFAULT_READY_STATE: PolkitAgentState | None = None
_CACHED_AGENT_PID: int | None = None


def _graphical_session(environment: Mapping[str, str]) -> bool:
    return bool(environment.get("WAYLAND_DISPLAY") or environment.get("DISPLAY"))


def _desktop_name(environment: Mapping[str, str]) -> str:
    return " ".join(
        environment.get(name, "")
        for name in ("XDG_CURRENT_DESKTOP", "XDG_SESSION_DESKTOP", "DESKTOP_SESSION")
    ).casefold()


def _agent_running(proc_root: Path = Path("/proc"), uid: int | None = None) -> bool:
    global _CACHED_AGENT_PID
    owner = os.getuid() if uid is None else int(uid)
    default_proc = proc_root == Path("/proc") and uid is None
    if default_proc and _CACHED_AGENT_PID is not None:
        try:
            command = (proc_root / str(_CACHED_AGENT_PID) / "cmdline").read_bytes().replace(b"\0", b" ").decode(
                "utf-8", errors="ignore"
            ).casefold()
            executable = command.split(" ", 1)[0].rsplit("/", 1)[-1]
            if any(marker in command for marker in _AGENT_MARKERS) or executable in {"gnome-shell", "cinnamon"}:
                return True
        except OSError:
            _CACHED_AGENT_PID = None
    try:
        processes = tuple(proc_root.glob("[0-9]*"))
    except OSError:
        return False
    for process in processes:
        try:
            status = (process / "status").read_text(encoding="utf-8", errors="ignore")
            uid_line = next(line for line in status.splitlines() if line.startswith("Uid:"))
            if int(uid_line.split()[1]) != owner:
                continue
            command = (process / "cmdline").read_bytes().replace(b"\0", b" ").decode(
                "utf-8", errors="ignore"
            ).casefold()
        except (OSError, StopIteration, ValueError, IndexError):
            continue
        executable = command.split(" ", 1)[0].rsplit("/", 1)[-1]
        if any(marker in command for marker in _AGENT_MARKERS) or executable in {"gnome-shell", "cinnamon"}:
            if default_proc and process.name.isdigit():
                _CACHED_AGENT_PID = int(process.name)
            return True
    return False


def _ordered_candidates(desktop: str) -> tuple[_AgentCandidate, ...]:
    preferred = tuple(
        candidate
        for candidate in _CANDIDATES
        if any(marker in desktop for marker in candidate.desktops)
    )
    return preferred + tuple(candidate for candidate in _CANDIDATES if candidate not in preferred)


def ensure_graphical_polkit_agent(
    *,
    environment: Mapping[str, str] | None = None,
    proc_root: Path = Path("/proc"),
    run=subprocess.run,
    spawn=subprocess.Popen,
    which=shutil.which,
    sleep=time.sleep,
) -> PolkitAgentState:
    """Start one installed user-session agent when the desktop omitted it.

    No package is installed and no system setting is changed.  Full desktop
    environments normally already have an agent, while standalone Wayland/X11
    compositors can reuse any supported agent that is present on the host.
    """
    global _DEFAULT_READY_STATE
    env = dict(os.environ if environment is None else environment)
    if env.get(TERMINAL_AUTH_ENV) == "1":
        # The terminal interface authorizes with sudo on its own console.
        return PolkitAgentState(False, "terminal", "The terminal interface asks for the password itself.")
    default_probe = environment is None and proc_root == Path("/proc")
    if default_probe and _DEFAULT_READY_STATE is not None:
        # Agents can exit after application startup or a session restart.
        # Re-probe instead of trusting a stale successful launch forever.
        if _agent_running(proc_root):
            return _DEFAULT_READY_STATE
        _DEFAULT_READY_STATE = None
    if os.geteuid() == 0:
        return PolkitAgentState(False, "root", "Root does not need a Polkit agent.")
    if not _graphical_session(env):
        return PolkitAgentState(False, "non-graphical", "No graphical session was detected.")
    if _agent_running(proc_root):
        state = PolkitAgentState(True, "existing")
        if default_probe:
            _DEFAULT_READY_STATE = state
        return state

    with _START_LOCK:
        if _agent_running(proc_root):
            return PolkitAgentState(True, "existing")
        desktop = _desktop_name(env)
        systemctl = which("systemctl")
        for candidate in _ordered_candidates(desktop):
            binary = next((path for path in candidate.binaries if path.is_file()), None)
            if binary is None:
                continue
            if systemctl:
                try:
                    result = run(
                        [systemctl, "--user", "start", candidate.unit],
                        text=True,
                        capture_output=True,
                        timeout=3,
                        check=False,
                    )
                except (OSError, subprocess.SubprocessError):
                    result = None
                if result is not None and result.returncode == 0:
                    for _attempt in range(10):
                        if _agent_running(proc_root):
                            state = PolkitAgentState(True, f"user-unit:{candidate.unit}")
                            if default_probe:
                                _DEFAULT_READY_STATE = state
                            return state
                        sleep(0.05)
                    # A successful unit start does not prove that its agent
                    # survived. Try the installed executable as a fallback.
            try:
                spawn(
                    [str(binary)],
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    start_new_session=True,
                    close_fds=True,
                    env=env,
                )
            except OSError:
                continue
            for _attempt in range(10):
                if _agent_running(proc_root):
                    state = PolkitAgentState(True, f"process:{binary}")
                    if default_probe:
                        _DEFAULT_READY_STATE = state
                    return state
                sleep(0.05)
        return PolkitAgentState(False, "missing", AUTH_AGENT_MESSAGE)


def uses_sudo() -> bool:
    """Whether this process authorizes with sudo instead of Polkit."""
    return os.environ.get(WEB_SUDO_AUTH_ENV) == "1" or os.environ.get(TERMINAL_AUTH_ENV) == "1"


def authorization_command(name: str) -> str:
    """What a service that needs ``pkexec`` should look for: sudo where sudo authorizes."""
    return "sudo" if name == "pkexec" and uses_sudo() else name


def pkexec_prefix(executor: str, *, prepare_agent: bool = True) -> list[str]:
    """Graphical Polkit on the desktop; native sudo in the terminal interface and the web action child."""
    value = str(executor or "")
    if not value or "\x00" in value:
        raise ValueError("Invalid privileged command")
    if os.environ.get(WEB_SUDO_AUTH_ENV) == "1":
        # Only the unprivileged web action child sets this. The caller still
        # supplies the same installed, validated helper and typed arguments.
        # Native sudo owns /dev/tty, its password handling and authorization.
        sudo = shutil.which("sudo")
        if not sudo:
            raise RuntimeError("sudo is required for web hardware authorization.")
        return [sudo, "-p", WEB_SUDO_PROMPT, "--"]
    if os.environ.get(TERMINAL_AUTH_ENV) == "1":
        if not TERMINAL_AGENT_READY.get():  # a background reading: it must never ask
            from bc250cc.shared.errors import ActionNeeded

            raise ActionNeeded("Terminal authorization is unavailable. Run this action from the terminal interface, "
                               "with sudo installed.")
        return [sys.executable, "-I", str(Path(__file__).resolve().parents[1] / "terminal" / "terminal_sudo.py"), "--"]
    if prepare_agent:
        ensure_graphical_polkit_agent()
    return [value, "--disable-internal-agent"]


def pkexec_argv(
    executor: str,
    program: str,
    *arguments: object,
    prepare_agent: bool = True,
) -> list[str]:
    """Build a desktop pkexec request without its unusable tty fallback."""
    values = [str(program or ""), *(str(item) for item in arguments)]
    if not values[0] or any("\x00" in value for value in values):
        raise ValueError("Invalid privileged command")
    prefix = pkexec_prefix(executor, prepare_agent=prepare_agent)
    if uses_sudo() and Path(values[0]).name in {
        "bc250-gddr6-temp-helper", "bc250-gddr6-temp-reader", "bc250-core-unlock-helper",
    }:
        # These installed helpers predate SUDO_UID support. Supply their expected
        # identity through sudo's checked environment-assignment syntax. The
        # current UID is fixed by the OS, never provided by a browser request.
        # sudo stops parsing assignments at --. After it, NAME=value is
        # interpreted as the executable rather than an environment variable.
        prefix.insert(-1, f"PKEXEC_UID={os.getuid()}")
    return [*prefix, *values]


def normalize_polkit_error(command: Sequence[object], detail: object) -> str:
    """Replace pkexec's no-tty implementation detail with useful guidance."""
    text = str(detail or "").strip()
    if not command:
        return text
    executable = Path(str(command[0])).name
    if executable != "pkexec":
        return text
    lowered = text.casefold()
    if (
        "textual authentication agent" in lowered
        or "controlling terminal" in lowered
        or "/dev/tty" in lowered
        or "no authentication agent" in lowered
    ):
        return AUTH_AGENT_MESSAGE
    return text
