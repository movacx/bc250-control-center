"""The contract between a page and the screen that draws it."""

from __future__ import annotations

import os
from collections.abc import Callable, Sequence
from typing import Any, Protocol

from ..content import (
    Block,
    Choice,
    Meter,
    Note,
    Trend,
    heat_tone,
    load_tone,
    number,
    percent,
)
from ..i18n import tr
from ..runtime import Context, describe_error, describe_result, operation_tone


class UI(Protocol):
    """What an action may ask of the screen. The screen implements it."""

    unicode: bool

    def confirm(self, message: str, *, danger: bool = False) -> bool: ...
    def ask_int(self, label: str, minimum: int, maximum: int, default: int) -> int | None: ...
    def ask_text(self, label: str, default: str = "") -> str | None: ...
    def choose(self, title: str, options: list[tuple[Any, str]]) -> Any: ...
    def notify(self, message: str, tone: str = "") -> None: ...
    def run(self, label: str, work: Callable[[], Any], *, protected: bool = False) -> tuple[bool, Any]: ...
    def shell(self, command: str | Sequence[str]) -> str: ...
    def show_text(self, title: str, text: str) -> None: ...
    def refresh(self) -> None: ...
    def apply_theme(self, theme: str) -> None: ...
    def apply_preferences(self, config: dict) -> None: ...
    def help_text(self) -> str: ...
    def show_activity(self) -> None: ...
    def goto(self, page_key: str) -> None: ...
    def show_tab(self, key: str) -> None: ...


class Page:
    """One sidebar entry.

    ``load`` runs on a worker thread and may block on hardware; ``build`` runs
    on the drawing thread and must only format what ``load`` returned.
    """

    key = ""
    title = ""  # English source text; shown through tr()
    loads = True
    interval = 3.0

    def tabs(self, ctx: Context) -> list[tuple[str, str]]:
        return []

    def load(self, ctx: Context) -> Any:
        return None

    def build(self, ctx: Context, data: Any, tab: str, ui: UI) -> list[Block]:
        raise NotImplementedError


def guarded(ui: UI, label: str, work: Callable[[], Any], *, success: str = "", protected: bool = False) -> bool:
    """Run a mutating service call in the console pane and report its outcome."""
    ok, result = ui.run(label, work, protected=True) if protected else ui.run(label, work)
    if isinstance(result, BaseException):
        ui.notify(describe_error(result), operation_tone(result))
    elif ok:
        ui.notify(describe_result(result) or success or tr("Done"), "ok")
    ui.refresh()
    return bool(ok)


def os_family(ctx: Context) -> tuple[str, str]:
    """(family, display name) of this system, read once per session."""
    state = ctx.state("system")
    if "os" not in state:
        import shutil

        from bc250cc.platform.packages.strategies.detector import (
            detect_os_info,
            read_os_release,
        )

        info = detect_os_info(read_os_release(), has_rpm_ostree=bool(shutil.which("rpm-ostree")))
        state["os"] = (info.family, info.pretty_name or info.name or info.family)
    return state["os"]


def metric_blocks(ctx: Context) -> dict[str, dict]:
    metrics = ctx.metrics or {}
    return {name: metrics.get(name) if isinstance(metrics.get(name), dict) else {} for name in
            ("gpu", "cpu", "power", "sensors", "memory", "disk", "network")}


def waiting(ctx: Context, key: str) -> list[Block] | None:
    """The placeholder while a page has neither data nor an error yet."""
    if key in ctx.page_data:
        return None
    if ctx.page_error.get(key):
        return [Note(ctx.page_error[key], "bad")]
    return [Note(tr("Waiting for data…"), "dim")]


def trend(ctx: Context, label: str, name: str, unit: str, tone: str = "accent") -> Trend:
    values = list(ctx.history.get(name, ()))
    return Trend(label, values, number(values[-1], unit) if values else "--", tone)


def temperature_meter(label: str, celsius: object, ceiling: float = 110.0) -> Meter:
    try:
        fraction = max(0.0, min(1.0, float(celsius) / ceiling))
    except (TypeError, ValueError):
        fraction = None
    return Meter(label, fraction, number(celsius, "°C", 1), heat_tone(celsius))


def load_meter(label: str, value: object) -> Meter:
    return Meter(label, percent(value), number(value, "%", 0), load_tone(value))


# -- pieces every hardware page draws the same way, as the desktop's shared components --------------


def check(label: str, on: bool, toggle: Callable[[UI], None], *, enabled: bool = True) -> Choice:
    """A checkbox row."""
    return Choice(f"[{'x' if on else ' '}] {label}", toggle, enabled=enabled)


def has_display() -> bool:
    """A window can open here: not on a plain TTY, not over SSH."""
    return bool(os.environ.get("WAYLAND_DISPLAY") or os.environ.get("DISPLAY"))


def switch(label: str, on: bool, toggle: Callable[[UI], None], *, enabled: bool = True, info=None, id: str = "") -> Choice:
    """A setting that is on or off: a box in the value column, Enter or Space flips it."""
    return Choice(label, toggle, "[x]" if on else "[ ]", enabled=enabled, info=info, id=id)


def stepper(label: str, store: dict, key: str, low: int, high: int, step: int, unit: str, *,
            enabled: bool = True) -> Choice:
    """A number: arrows (or a tap on < >) step it, Enter types it."""
    def adjust(ui_, direction):
        store[key] = max(low, min(high, store[key] + step * direction))

    def edit(ui_):
        value = ui_.ask_int(f"{label} ({unit})", low, high, store[key])
        if value is not None:
            store[key] = value

    return Choice(label, edit, f"< {store[key]} {unit} >", adjust=adjust, enabled=enabled)

