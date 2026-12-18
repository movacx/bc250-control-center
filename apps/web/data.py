"""What the pages read: live metrics, each page's state and the Performance charts.

Everything comes from the same places the terminal interface reads: its page
``load`` functions, its ``Context`` and the desktop's Qt-free performance model.
Nothing samples while nobody is looking, so the service costs nothing idle.
"""

from __future__ import annotations

import threading
import time
from dataclasses import asdict

from bc250cc.application.cpu.core_unlock import (
    CORE_MASK_BOOT_RISK,
    CORE_MASK_SEEN,
    CORE_MASK_STOCK,
    core_unlock_controls,
    reported_core_mask,
)
from bc250cc.application.fan import board_view
from bc250cc.application.fan.system_control import build_system_fan_policy
from bc250cc.application.gpu.voltage_lab_state import build_voltage_lab_state
from bc250cc.domain.compute_units import WgpMaskTable
from bc250cc.domain.fan.channels import BUILTIN_MODE_CURVES, BUILTIN_MODE_NAMES
from bc250cc.domain.gpu.profiles import profiles_for_allowed_range
from bc250cc.domain.gpu.voltage_profiles import (
    CUSTOM_VOLTAGE_MAX_MV,
    CUSTOM_VOLTAGE_MIN_MV,
    SUPPORTED_VOLTAGE_LEVELS,
    voltage_profile,
)
from bc250cc.shared.contract import (
    CPU_FREQUENCY_RANGE,
    CPU_SCALE_RANGE,
    CPU_TEMPERATURE_RANGE,
    CPU_VID_RANGE,
)

from apps.desktop.components.chart_axes import (
    range_axis,
    value_axis,
    zoomed_percent_axis,
)
from apps.desktop.core.cpu_refresh_presenter import (
    present_cpu_persistence,
    present_cpu_tuning,
)
from apps.desktop.core.cu_balance import engine_balance
from apps.desktop.core.performance_model import (
    DEFAULT_PLOTTED,
    KIND_FILTERS,
    MINIMUM_SPAN,
    RESOURCE_BY_KEY,
    RESOURCE_DEFINITIONS,
    SENSOR_VIEWS,
    PerformanceRecorder,
    group_title,
    search_text,
    sensor_label,
    series_statistics,
)
from apps.desktop.core.performance_sample_presenter import format_rate
from apps.desktop.core.performance_views import VIEW_BY_KEY, views_for
from apps.desktop.core.sensor_log import format_sensor_value
from apps.desktop.i18n import governor_fix_label
from apps.tui.i18n import tr, tr_format
from apps.tui.pages import build_pages
from apps.tui.pages.cpu import GUIDE_URL, mask_text, said
from apps.tui.pages.cpu import PROFILES as CPU_PROFILES
from apps.tui.runtime import Context, record_metrics
from apps.web.actions import cpu_profiles
from apps.web.gddr6 import Gddr6Page
from apps.web.modules import LECTURAS

STALE_SECONDS = 12  # how much older than its pace a reading may be answered while it is renewed
IDLE_SECONDS = 20  # sampling stops this long after the last request
PAGES = ("dashboard", "cpu", "gpu", "cu", "fans", "gddr6")
VRM_PRESENCE_GRACE_SECONDS = 5.0  # preserve the panel across one missed PMBus sample


class Live:
    """The one-second metrics sampler, started by the first request and ended when they stop."""

    def __init__(self, ctx: Context):
        self.ctx, self.recorder = ctx, PerformanceRecorder()
        self.pages = build_pages()
        self.pages["gddr6"] = Gddr6Page()
        self.monitor_job = lambda: {}
        self.gddr6 = {"active": False, "sample": {}}
        self._wanted = 0.0
        self._thread: threading.Thread | None = None
        self._cache: dict[str, tuple[float, object]] = {}
        self._turn = 0
        self._cache_lock = threading.Lock()  # a reading is kept only if nothing was forgotten meanwhile
        self._locks = {key: threading.Lock() for key in PAGES}
        self._vrm_presence_lock = threading.Lock()
        self._vrm_last_present_at = float("-inf")
        ctx.state("performance")["recorder"] = self.recorder

    def vrm_present(self, sensors: dict) -> bool:
        """Keep the rail panel mounted through a transient PMBus read miss."""
        now = time.monotonic()
        if sensors.get("vrm_source") == "pmbus":
            with self._vrm_presence_lock:
                self._vrm_last_present_at = now
            return True
        if sensors.get("vrm_driver_present") is True:
            return True
        with self._vrm_presence_lock:
            return now - self._vrm_last_present_at <= VRM_PRESENCE_GRACE_SECONDS

    def touch(self) -> None:
        self._wanted = time.monotonic()
        if self._thread is None or not self._thread.is_alive():
            self._thread = threading.Thread(target=self._loop, name="bc250-web-metrics", daemon=True)
            self._thread.start()

    def _loop(self) -> None:
        ctx = self.ctx
        while time.monotonic() - self._wanted < IDLE_SECONDS:
            started = time.monotonic()
            try:
                metrics = ctx.service.metricas_tiempo_real()
                metrics = metrics if isinstance(metrics, dict) else {}
                job = self.monitor_job()
                active = job.get("kind") == "gddr6.monitor" and not job.get("done", True)
                sample = job.get("sample") or {} if active and job.get("sample_age", 999) <= 15 else {}
                source = "web" if active else ""
                stamp, status = self._cache.get("gddr6", (0, {}))
                external = (status or {}).get("external") or {}
                if not active and time.monotonic() - stamp <= 15 and external.get("state") == "active":
                    sample, source = external, "bc250-telemetry"
                readings = self.recorder.read(metrics)
                self.gddr6 = {"active": active or source == "bc250-telemetry", "sample": sample, "source": source}
                with ctx.lock:
                    ctx.metrics, ctx.metrics_error = metrics, ""
                    record_metrics(ctx, metrics)
                    self.recorder.record(metrics, readings)
            except Exception as error:  # a failed read must not end the loop
                with ctx.lock:
                    ctx.metrics_error = str(error) or error.__class__.__name__
            time.sleep(max(0.1, 1.0 - (time.monotonic() - started)))

    def live(self) -> dict:
        with self.ctx.lock:
            return {"metrics": self.ctx.metrics, "gddr6": self.gddr6, "error": self.ctx.metrics_error,
                    }

    def page(self, key: str) -> dict:
        """A page's state, read at the pace the terminal interface reads it."""
        page = self.pages[key]
        return self._kept(key, page.interval, lambda: _derive(key, page.load(self.ctx), self.ctx))

    def reading(self, name: str) -> dict:
        """A page module's own reading (``modulos``), kept for the seconds it asks."""
        seconds, read = LECTURAS[name]
        return self._kept(name, seconds, lambda: read(self.ctx, self))

    def _kept(self, key: str, seconds: float, read):
        """A reading no older than it asks. One slightly older is answered at once and renewed
        behind it, so a visitor who keeps looking at a page never waits for its probes."""
        stamp, value = self._cache.get(key, (0.0, None))
        age = time.monotonic() - stamp
        if value is not None and age < seconds:
            return value
        lock = self._locks.setdefault(key, threading.Lock())
        if value is not None and age < seconds + STALE_SECONDS:
            if lock.acquire(blocking=False):
                threading.Thread(target=self._renew, args=(key, read, lock), name=f"bc250-web-{key}", daemon=True).start()
            return value
        with lock:
            stamp, value = self._cache.get(key, (0.0, None))
            if value is None or time.monotonic() - stamp >= seconds:
                value = self._store(key, read)
        return value

    def _store(self, key: str, read):
        """What was read before an action must not be kept as if it were read after it."""
        turn = self._turn
        value = read()
        with self._cache_lock:
            if turn == self._turn:
                self._cache[key] = (time.monotonic(), value)
        return value

    def _renew(self, key: str, read, lock) -> None:
        try:
            self._store(key, read)
        except Exception:  # noqa: BLE001 - the next request reads it again and reports it
            self._cache.pop(key, None)
        finally:
            lock.release()

    def forget(self) -> None:
        with self._cache_lock:
            self._turn += 1
            self._cache.clear()


# -- pages ----------------------------------------------------------------------------------------

def _derive(key: str, raw: dict, ctx: Context) -> dict:
    return {"cpu": _cpu, "gpu": _gpu, "cu": _cu, "fans": _fans}.get(key, lambda r, c: r)(raw or {}, ctx)


def _cpu(raw: dict, ctx: Context) -> dict:
    persistent = raw.get("persistent") or {}
    # Actions run in a separate user worker. Read the settings it just saved,
    # rather than the server's startup snapshot.
    config = ctx.settings.read_local_config()
    stored = present_cpu_persistence(persistent, {} if persistent else {"persistent": "--"})
    tuning = present_cpu_tuning(persistent, raw.get("detection") or {}, raw.get("scale") or {}, raw.get("quick"),
                                last_applied_frequency=config.get("cpu_oc_last_applied_frequency"),
                                scale_override_enabled=False)
    unlock_controls = core_unlock_controls(raw.get("unlock") or {})
    for key in ("status", "action", "note", "hint"):
        unlock_controls[key] = tr(unlock_controls[key]) if unlock_controls[key] else ""
    board_mask = reported_core_mask(((raw.get("unlock") or {}).get("persistence") or {}).get("boot_service_note"))
    masks = list(dict.fromkeys((CORE_MASK_STOCK, *([board_mask] if board_mask else []), *CORE_MASK_SEEN)))
    limits = {"frequency": CPU_FREQUENCY_RANGE, "vid": CPU_VID_RANGE, "temperature": CPU_TEMPERATURE_RANGE, "scale": CPU_SCALE_RANGE}
    return {**raw, "config": {"cpu_oc_last_applied_frequency": config.get("cpu_oc_last_applied_frequency")},
            "profiles": cpu_profiles(config), "default_profiles": [dict(item) for item in CPU_PROFILES],
            "limits": {name: {"min": low, "max": high} for name, (low, high) in limits.items()},
            "masks": [{"value": str(mask), "short": f"0x{mask:02X}", "text": mask_text(mask, board_mask)} for mask in masks],
            "board_mask": board_mask or CORE_MASK_STOCK, "unlock_warning": tr(CORE_MASK_BOOT_RISK), "firmware_guide": GUIDE_URL,
            "unlock_controls": unlock_controls,
            "persistence": {"enabled": stored.enabled, "value": said(stored.status_value),
                                   "detail": said(stored.status_detail)},
            "tuning": {name: said(getattr(tuning, name)) for name in (
                "detection_value", "detection_detail", "live_value", "live_detail", "applied_value", "applied_detail")}}


def _gpu(raw: dict, ctx: Context) -> dict:
    low, high = int(raw.get("allowed_min") or 500), int(raw.get("allowed_max") or 2000)
    lab = build_voltage_lab_state(raw)
    # D-Bus describes loaded points; the file can already contain additional
    # enabled points. Profile application handles their explicit reload.
    configured = [frequency for frequency, _ in lab.points]
    high_points = raw.get("high_frequency_points") or {}
    enabled = set(high_points.get("enabled_frequencies") or [])
    allowed_values = high_points.get("allowed_frequencies")
    allowed = enabled if allowed_values is None else set(allowed_values)
    governor = "oberon" if str(raw.get("governor_backend") or "").startswith("oberon") else "cyan"
    profile_max = high if governor == "oberon" else max(
        (f for f in configured if f <= 2000 or f in enabled & allowed), default=high)
    profiles = [{"key": item.key, "label": tr(item.label), "min": item.minimum_mhz, "max": item.maximum_mhz}
                for item in profiles_for_allowed_range(low, profile_max, governor=governor)]
    return {**raw, "profile_max": profile_max, "voltage_lab": {
        **asdict(lab), "minimum_mv": CUSTOM_VOLTAGE_MIN_MV, "maximum_mv": CUSTOM_VOLTAGE_MAX_MV,
        "levels": [{"level": level, "values": voltage_profile(level)} for level in SUPPORTED_VOLTAGE_LEVELS],
    }, "profiles": profiles, "fix_labels": {kind: governor_fix_label(kind) for kind in ("metrics", "frequency")}}


def _cu(raw: dict, ctx: Context) -> dict:
    cu = raw.get("cu") or {}
    masks = [int(row.get("mask", 31)) for row in cu.get("rows") or []][:4]
    if len(masks) < 4:
        return raw
    balance = engine_balance(masks)
    return {**raw, "active": WgpMaskTable.from_values(masks).active_cus,
            "balance": {"se0": balance.se0, "se1": balance.se1, "balanced": balance.balanced,
                        "effective": balance.effective, "idle": balance.idle}}


def _fans(raw: dict, ctx: Context) -> dict:
    """The desktop Fans page's channel board, as plain data the web app
    translates: the same rows, states and notices (``board_view``)."""
    fans, system, config = raw.get("fans") or {}, raw.get("system") or {}, raw.get("config") or {}
    board = board_view.board_from_config(config)
    policy = build_system_fan_policy(config)
    summary, values, tone = board_view.service_summary(system, policy)
    sensors = fans.get("sensores") or {}
    if not fans:
        driver = ""
    elif not sensors.get("chip"):
        driver = "No NCT fan controller was found. Prepare the PWM driver to read and control the fans."
    elif not board_view.control_available(fans):
        driver = "The fans are shown read-only. Prepare the nct6687 PWM driver to control them."
    else:
        driver = ""
    rows = board_view.board_rows(board, fans, system)
    return {
        "channels": rows,
        "profiles": {"builtin": list(BUILTIN_MODE_NAMES.values()), "saved": [mode["name"] for mode in board.modes],
                     "active": board.active_mode, "custom": bool(board.channels and not board.active_mode)},
        "builtin_curves": {BUILTIN_MODE_NAMES[key]: points for key, points in BUILTIN_MODE_CURVES.items()},
        "default_curve": board_view.DEFAULT_CURVE,
        "needs_root_service": board.needs_root_service,
        "external": bool(system.get("external")),
        "service": {"enabled": bool(system.get("enabled")), "available": bool(system.get("available")),
                    "state": str(system.get("state") or "stopped"), "has_policy": policy is not None,
                    "out_of_date": board_view.service_out_of_date(system, policy),
                    "supported": board_view.policy_supported(system, policy),
                    "summary": summary, "summary_values": values, "tone": tone},
        "driver": driver,
        "chip": str(sensors.get("chip") or ""),
        "counts": {"channels": len(rows), "turning": sum(1 for row in rows if (row["rpm"] or 0) > 0),
                   "controlled": sum(1 for row in rows if row["mode"] != "firmware")},
        "low_duty": board_view.LOW_DUTY_CONFIRM_PERCENT,
    }


# -- Performance ----------------------------------------------------------------------------------

def _axis(values: list[float], unit: str, fixed: bool, rate: bool):
    peak = max(values, default=0.0)
    if unit == "%" and not rate:
        return value_axis(0, fixed_maximum=100) if fixed else zoomed_percent_axis(peak)
    if rate:
        return value_axis(peak, minimum_span=1024.0)
    return range_axis(min(values, default=0.0), peak, minimum_span=MINIMUM_SPAN.get(unit, 1.0))


def _shower(unit: str, rate: bool = False):
    if rate:
        return format_rate
    return (lambda value: f"{value:.1f}%") if unit == "%" else (lambda value: format_sensor_value(value, unit))


def _chart(series: list[tuple[str, list[float]]], ages: list[float], unit: str, fixed: bool, rate: bool,
           heatmap: bool = False) -> dict:
    axis = _axis([v for _n, values in series for v in values], unit, fixed, rate)
    show = _shower(unit, rate)
    chart = {"series": [{"name": name, "values": values} for name, values in series], "ages": ages,
             "min": axis.minimum, "max": axis.maximum,
             "ticks": [{"value": tick, "label": f"{tick:g}%" if unit == "%" and not rate else show(tick)} for tick in axis.ticks],
             "heatmap": heatmap, "unit": unit, "rate": rate}
    if len(series) == 1 and series[0][1]:
        values = series[0][1]
        chart.update(avg=show(sum(values) / len(values)), last=show(values[-1]), peak=show(max(values)))
    return chart


def performance(live: Live, query: dict) -> dict:
    recorder = live.recorder
    tabs = [{"key": "sensors", "title": tr("Sensors")}] + [
        {"key": item.key, "title": tr(item.title)} for item in RESOURCE_DEFINITIONS]
    out = {"tabs": tabs, "tab": query.get("tab") or "sensors", "waiting": not recorder.plans}
    if out["waiting"]:
        return out
    tab = query.get("tab") or "sensors"
    with live.ctx.lock:
        out.update(_sensors(recorder, query) if tab == "sensors" else _resource(recorder, tab, query))
    out["sampled"] = recorder.sampled_at
    return out


def _resource(recorder: PerformanceRecorder, key: str, query: dict) -> dict:
    if key not in RESOURCE_BY_KEY:
        return {}
    definition = RESOURCE_BY_KEY[key]
    view = VIEW_BY_KEY.get(query.get("view") or key)
    if view is not None and view.resource != key:
        view = None
    view = view or VIEW_BY_KEY.get(key)
    # A disk's own view (Disk tab) reads like the tab's summary, from its plan.
    history, chart_def, (primary, context, stats), summary = recorder.reading(key, view)
    rate = bool(definition.rate_scale and summary)
    unit = "B/s" if rate else chart_def.unit
    show = _shower(unit, rate)
    hint = view.shown_hint(tr) if view is not None and not view.is_summary else tr(definition.subtitle)
    out = {"title": tr(definition.title), "primary": primary, "context": context,
           "hint": hint, "view": view.key if view else key,
           "views": [{"key": item.key, "title": item.shown_title(tr), "hint": item.shown_hint(tr),
                      "available": item.key in recorder.available} for item in views_for(key)],
           "percent": unit == "%", "legend": [], "cards": []}
    names = [name for name, _tone in chart_def.series] if history else []
    series = [(name, list(history.values[name])) for name in names if history.values.get(name)]
    if not series:
        return out
    now = time.monotonic()
    for name, _values in series:
        low, average, high = series_statistics(history, name) or (0.0, 0.0, 0.0)
        out["legend"].append({"name": tr(name), "min": show(low), "avg": show(average), "max": show(high)})
    out["chart"] = _chart([(tr(name), values) for name, values in series], [now - moment for moment in history.times], unit,
                          query.get("scale") == "fixed", rate, chart_def.form == "heatmap")
    out["cards"] = [{"label": tr(label), "value": value} for label, value in zip(chart_def.stat_labels, stats)]
    return out


def _sensors(recorder: PerformanceRecorder, query: dict) -> dict:
    log = recorder.log
    kind = int(query.get("kind") or 0) % len(KIND_FILTERS)
    needle = (query.get("q") or "").casefold()
    hide = query.get("hide", "1") != "0"
    ticked = set(query["ticked"].split(",")) if "ticked" in query else set(DEFAULT_PLOTTED)
    kinds = KIND_FILTERS[kind][1]
    shown = [entry for entry in map(log.entries.get, log.order)
             if (not kinds or entry.reading.kind in kinds) and (not hide or entry.active)
             and (not needle or needle in search_text(entry.reading))]
    rows, group = [], None
    for entry in shown:
        reading = entry.reading
        if (reading.group, reading.device) != group:
            group = (reading.group, reading.device)
            rows.append({"group": group_title(reading.group, reading)})

        def text(value, unit=reading.unit):
            return format_sensor_value(value, unit) if value is not None else "--"

        rows.append({"key": reading.key, "label": sensor_label(reading), "value": text(entry.value),
                     "min": text(entry.minimum), "avg": text(entry.average), "max": text(entry.maximum),
                     "ticked": reading.key in ticked})
    now, traces = time.monotonic(), []
    for entry in (log.entries[key] for key in log.order if key in log.entries):
        values = [value for _moment, value in entry.trace]
        if entry.reading.key in ticked and values:
            unit = entry.reading.unit
            chart = _chart([(sensor_label(entry.reading), values)], [now - moment for moment, _v in entry.trace],
                           unit, False, unit == "B/s")
            traces.append({"key": entry.reading.key, "label": sensor_label(entry.reading), "value": _shower(unit, unit == "B/s")(values[-1]),
                           "chart": chart, "fresh": now - entry.trace[-1][0] <= 15,
                           "min": _shower(unit, unit == "B/s")(entry.minimum) if entry.minimum is not None else "--",
                           "avg": _shower(unit, unit == "B/s")(entry.average) if entry.average is not None else "--",
                           "max": _shower(unit, unit == "B/s")(entry.maximum) if entry.maximum is not None else "--"})
    return {"rows": rows, "traces": traces,
            "missing_traces": [{"key": key, "label": sensor_label(log.entries[key].reading) if key in log.entries else key}
                               for key in sorted(ticked - {item["key"] for item in traces})], "ticked": sorted(ticked), "count": tr_format("{shown} of {count} sensors", shown=len(shown),
                                                              count=len(log.order)),
            "kinds": [{"index": index, "title": tr(label)} for index, (label, _k) in enumerate(KIND_FILTERS)],
            "layouts": [{"key": item.key, "title": tr(item.title), "hint": tr(item.hint)} for item in SENSOR_VIEWS]}
