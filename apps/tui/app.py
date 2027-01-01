"""Entry point of the terminal interface."""

from __future__ import annotations

import argparse
import locale
import logging
import os
import sys
from pathlib import Path

from bc250cc.shared.version import __version__

MISSING_PSUTIL = (
    "The terminal interface needs psutil: python3-psutil (Fedora, Debian, Ubuntu, Mint) or python-psutil "
    "(Arch, CachyOS, SteamOS). tools/install-tui.sh installs it for you."
)
MISSING_CURSES = (
    "The terminal interface needs Python's curses module, which this Python was built without.\n"
    "Install it with your package manager (for example: python3-curses or python3-libs), "
    "or use the desktop application / bc250-control-center-cli."
)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bc250-control-center-tui",
        description="BC250 Control Center in the terminal (works over SSH and on a plain TTY)",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--theme", choices=("auto", "light", "dark", "mono"), default=None,
                        help="default: saved TUI theme; auto follows the terminal; mono draws without colour")
    parser.add_argument("--lang", default="", help="Interface language code (default: the saved setting)")
    parser.add_argument("--page", default="", help="Open this section first (dashboard, cpu, gpu, ...)")
    return parser


def resolve_theme(override: str | None, config: dict) -> str:
    theme = override if override is not None else config.get("tui_theme", "auto")
    return theme if theme in ("auto", "light", "dark", "mono") else "auto"


def _quiet_logging() -> None:
    """Keep log lines off the screen: curses owns stdout/stderr while it runs."""
    state = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state") / "bc250-control-center"
    handler: logging.Handler
    try:
        state.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(state / "tui.log", encoding="utf-8")
    except OSError:
        handler = logging.NullHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s"))
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(logging.WARNING)


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        import curses

        import psutil  # noqa: F401 - the service layer reads every sensor through it
    except ImportError as error:
        print(MISSING_CURSES if error.name in ("curses", "_curses") else MISSING_PSUTIL, file=sys.stderr)
        return 3
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print("The terminal interface needs an interactive terminal. "
              "Use bc250-control-center-cli for scripts.", file=sys.stderr)
        return 2
    _quiet_logging()
    try:  # the user's locale: "auto" picks its language, and curses draws UTF-8 with it
        locale.setlocale(locale.LC_ALL, "")
    except locale.Error:
        pass

    from bc250cc.application import ApplicationContainer
    from bc250cc.application.system.workflow_console import (
        TERMINAL_AUTH_ENV,
        set_embedded_terminal_launcher,
        set_translator,
    )

    from apps.desktop.core.temperature_unit import use_unit

    from . import preferences
    from .console import SUDO
    from .i18n import set_language, tr
    from .pages import build_pages
    from .runtime import Context, Poller
    from .screen import Screen
    from .support import check_in_background, desktop_temperature_unit

    # Passwords are asked in the console pane with sudo; polkit is never involved.
    os.environ[TERMINAL_AUTH_ENV] = "1"
    container = ApplicationContainer.production()
    if container.system_service is None or container.settings_service is None:
        print("The application services could not be built.", file=sys.stderr)
        return 1
    config = {}
    try:
        config = container.settings_service.read_local_config()
    except Exception:  # an unreadable config must not stop the interface
        logging.getLogger(__name__).warning("Could not read the saved settings", exc_info=True)
    set_language(args.lang or config.get("tui_language") or config.get("idioma", "auto"))
    use_unit(config.get("tui_temperature_unit") or desktop_temperature_unit())
    set_translator(tr)  # what the workflow wrapper prints (Completed, the log path) in this language
    ctx = Context(
        service=container.system_service, settings=container.settings_service,
        activity=container.activity_service, platform=container.platform, config=config,
    )
    theme = resolve_theme(args.theme, config)
    pages = build_pages()
    poller = Poller(ctx, pages, metrics_interval=float(preferences.read(config)["tui_interval"]))

    def start(stdscr) -> None:
        screen = Screen(stdscr, ctx, pages, poller, theme=theme)
        # Every repository offers its workflows here before any terminal emulator.
        set_embedded_terminal_launcher(screen.launch_workflow)
        check_in_background(ctx)  # the title bar names a newer version when there is one
        ctx.state("ui")["theme"] = theme
        first = args.page or (screen.prefs["tui_last_page"] if screen.prefs["tui_reopen"] else "") or screen.prefs["tui_start_page"]
        from bc250cc.application.firmware.secure_boot import recovery_path

        if recovery_path().exists():
            first = "firmware"
        if first in screen.order:
            screen.focus = "content" if args.page or screen.collapsed else "sidebar"
            screen._go(screen.order.index(first))
        # Its charts have a past from the first visit. The sensor list, whose reads go
        # over buses other programs share, waits until that page is opened.
        pages["performance"].recorder(ctx).sensors = False
        poller.start()
        if crashed:
            screen.open_report("BC250 Control Center · " + tr("Operation failed"), error=crashed[0])
        try:
            screen.loop()
        finally:
            set_embedded_terminal_launcher(None)
            SUDO.stop()
            poller.stop()
            last = ctx.state("ui").get("last_page")
            if last and last != config.get("tui_last_page"):
                try:
                    container.settings_service.save_local_config({"tui_last_page": last})
                except Exception:  # only where to start next time
                    logging.getLogger(__name__).debug("Could not save the last page", exc_info=True)

    os.environ.setdefault("ESCDELAY", "25")
    # Let ncurses query the actual TTY instead of stale exported dimensions.
    os.environ.pop("LINES", None)
    os.environ.pop("COLUMNS", None)
    crashed: list[Exception] = []
    while True:  # an interface that falls over comes back once, on the report of why
        try:
            curses.wrapper(start)
            return 0
        except Exception as error:
            logging.getLogger(__name__).exception("The interface stopped")
            if crashed:
                print(f"{tr('Operation failed')}: {error}", file=sys.stderr)
                return 1
            crashed.append(error)
            poller = Poller(ctx, pages, metrics_interval=float(preferences.read(config)["tui_interval"]))


if __name__ == "__main__":
    raise SystemExit(main())
