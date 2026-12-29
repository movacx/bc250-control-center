"""Layering ratchet: the interface reaches the system through ``application``.

``docs/ARCHITECTURE.md`` describes Desktop -> application -> infrastructure,
but older pages import ``bc250cc.infrastructure`` directly. Those files are
listed below so they can be migrated one by one; a new file may not join them,
and a migrated one must leave the list.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMPORT = re.compile(r"^\s*(?:from|import) bc250cc\.infrastructure", re.MULTILINE)

LEGACY = frozenset({
    "apps/cli/cli.py",
    "apps/decky/main.py",
    "apps/desktop/app.py",
    "apps/desktop/components/community_presets_ui.py",
    "apps/desktop/components/dashboard_widgets.py",
    "apps/desktop/components/preparation_pages.py",
    "apps/desktop/components/preparation_render.py",
    "apps/desktop/components/system_setup_controls.py",
    "apps/desktop/components/update_dialog.py",
    "apps/desktop/console/console_host.py",
    "apps/desktop/console/pty_session.py",
    "apps/desktop/core/diagnostic_history.py",
    "apps/desktop/core/firmware_session.py",
    "apps/desktop/core/gddr6_monitor.py",
    "apps/desktop/core/performance_views.py",
    "apps/desktop/core/preferences.py",
    "apps/desktop/core/report_facts.py",
    "apps/desktop/core/sensor_log.py",
    "apps/desktop/core/state.py",
    "apps/desktop/core/workflow_watch.py",
    "apps/desktop/main.py",
    "apps/desktop/pages/dashboard.py",
    "apps/desktop/pages/additional_settings.py",
    "apps/desktop/pages/fans.py",
    "apps/desktop/pages/firmware.py",
    "apps/desktop/pages/gpu_governor.py",
    "apps/desktop/pages/gpu_governor_state.py",
    "apps/desktop/pages/gpu_governor_widgets.py",
    "apps/desktop/pages/performance.py",
    "apps/desktop/pages/performance_sensors.py",
    "apps/desktop/pages/settings.py",
    "apps/tui/pages/advanced_tools.py",
    "apps/tui/pages/extras.py",
    "apps/web/action_worker.py",
    "apps/web/console_session.py",
    "apps/web/modules/additional_settings_compat.py",
    "apps/web/modules/additional_settings_presentation.py",
    "apps/web/modules/dashboard_memory_model.py",
})


def _importers() -> set[str]:
    return {
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "apps").rglob("*.py")
        if IMPORT.search(path.read_text(encoding="utf-8"))
    }


def test_no_new_frontend_file_imports_infrastructure_directly():
    new = sorted(_importers() - LEGACY)
    assert not new, f"Go through bc250cc.application instead of infrastructure: {new}"


def test_migrated_files_leave_the_legacy_list():
    stale = sorted(LEGACY - _importers())
    assert not stale, f"No longer import infrastructure, remove from LEGACY: {stale}"


def test_domain_and_application_do_not_import_the_interface():
    offenders = [
        path.relative_to(ROOT).as_posix()
        for layer in ("domain", "application")
        for path in (ROOT / "sdk" / "bc250cc" / layer).rglob("*.py")
        if re.search(r"^\s*(?:from|import) (?:frontends|PyQt6)", path.read_text(encoding="utf-8"), re.MULTILINE)
    ]
    assert not offenders, offenders
