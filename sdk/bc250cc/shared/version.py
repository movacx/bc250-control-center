"""Single read-only application version sourced from the release VERSION file."""

from __future__ import annotations

from pathlib import Path


def version_file(root: Path) -> Path:
    """Locate the installed version marker or the checkout's release version."""
    installed = root / "VERSION"
    return installed if installed.is_file() else root / "packaging" / "VERSION"


def application_version() -> str:
    for parent in Path(__file__).resolve().parents:
        try:
            value = version_file(parent).read_text(encoding="utf-8").strip()
        except OSError:
            continue
        return value or "development"
    return "development"


__version__ = application_version()
