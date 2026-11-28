"""The web and TUI send the same bounded TTM choice to the shared service."""
from types import SimpleNamespace

import pytest

from frontends.tui.content import Choice
from frontends.tui.pages import extras as tui
from frontends.web.modulos import ajustes_adicionales_presentacion as web


@pytest.mark.parametrize('frontend', [web, tui])
@pytest.mark.parametrize('family', ['arch', 'ubuntu', 'debian', 'fedora', 'bazzite', 'steamos'])
@pytest.mark.parametrize('presets', [[8, 10, 12, 14], []])
def test_14_gib_reaches_the_shared_service_only_when_offered(frontend, family, presets, monkeypatch):
    calls, choices = [], []
    service = SimpleNamespace(preparar_memoria=lambda policy, value: calls.append((policy, value)))
    data = {'tools': {'memory_runtime': {'supported_ttm_gib_presets': presets}}}
    blocks = frontend.AdditionalSettingsPage()._memory(SimpleNamespace(service=service), data, family)
    row = next(row for panel in blocks for row in panel.blocks if isinstance(row, Choice) and 'TTM' in row.label)
    def choose(label, options):
        choices.extend(value for value, title in options)
        return 14 if 14 in choices else None
    monkeypatch.setattr(frontend, 'guarded', lambda ui, label, work: work())
    row.handler(SimpleNamespace(choose=choose, confirm=lambda *a, **kw: True))
    assert choices == presets
    assert calls == ([('current' if family == 'bazzite' else 'preserve', 14)] if presets else [])
