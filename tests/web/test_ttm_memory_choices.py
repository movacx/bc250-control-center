"""The web and TUI send the same bounded TTM choice to the shared service."""
from types import SimpleNamespace

import pytest

from apps.tui.content import Choice
from apps.tui.pages import extras as tui
from apps.web.modules import additional_settings_presentation as web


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
    assert choices == presets + ([-1] if family == 'bazzite' else [])
    assert calls == ([('current' if family == 'bazzite' else 'preserve', 14)] if presets else [])


@pytest.mark.parametrize('frontend', [web, tui])
@pytest.mark.parametrize('policy', ['current', 'zram-swap-16', 'zswap-16', 'zswap-32'])
def test_bazzite_swap_choices_match_backend_and_can_restore_default(frontend, policy, monkeypatch):
    calls, offered = [], []
    service = SimpleNamespace(preparar_memoria_bazzite=lambda value, ttm: calls.append((value, ttm)))
    blocks = frontend.AdditionalSettingsPage()._memory(SimpleNamespace(service=service), {'tools': {}}, 'bazzite')
    row = next(row for panel in blocks for row in panel.blocks if isinstance(row, Choice) and row.label.startswith('Swap'))

    def choose(_label, options):
        offered.extend(value for value, _title in options)
        return policy

    monkeypatch.setattr(frontend, 'guarded', lambda _ui, _label, work: work())
    row.handler(SimpleNamespace(choose=choose, confirm=lambda *a, **kw: True))
    assert offered == ['current', 'zram-swap-16', 'zswap-16', 'zswap-32']
    assert calls == [(policy, 0)]


@pytest.mark.parametrize('frontend', [web, tui])
@pytest.mark.parametrize('policy', ['swap-32', 'zswap-16'])
def test_unreachable_or_unsupported_direct_swap_is_not_executed(frontend, policy, monkeypatch):
    calls, notices = [], []
    service = SimpleNamespace(preparar_memoria=lambda *args, **kwargs: calls.append((args, kwargs)))
    memory = {
        'supported': True, 'policies': ['preserve', 'swap-16', 'swap-32', 'restore'],
        'configured_policy': 'swap-16', 'direct_switches': ['zswap-16'], 'phase': 'configured',
    }
    blocks = frontend.AdditionalSettingsPage()._memory(
        SimpleNamespace(service=service), {'tools': {'system_setup': {'memory': memory}}}, 'fedora'
    )
    row = next(row for panel in blocks for row in panel.blocks if isinstance(row, Choice) and row.label.startswith('Swap'))
    monkeypatch.setattr(frontend, 'guarded', lambda _ui, _label, work: work())
    row.handler(SimpleNamespace(choose=lambda *_args: policy, confirm=lambda *a, **kw: True,
                                notify=lambda message, tone='': notices.append((message, tone))))
    assert not calls
    assert notices and notices[0][1] == 'warn'
