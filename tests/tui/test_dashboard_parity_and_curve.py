"""Dashboard readings match the desktop sources; curve persistence is available inline."""
from copy import deepcopy
from types import SimpleNamespace

import pytest

from apps.tui.pages import build_pages

from .fakes import FakeService, FakeUI, make_context
from .test_pages import choice, render, text_of


def test_dashboard_shortcuts_open_editors_without_applying_changes():
    ctx, ui = make_context(), FakeUI()
    pages = build_pages()
    layout = render(pages["dashboard"], ctx, ui)
    for label, target in (("Configure CPU", "cpu"), ("Configure Governor", "gpu"),
                          ("Configure CUs", "cu"), ("Fan Control", "fans"), ("Automatic curve", "fans")):
        choice(layout, label).handler(ui)
        assert ui.page == target
    assert ui.tab == "channels"
    render(pages["fans"], ctx, ui, ui.tab)
    assert ctx.state("fans")["draft"]["mode"] == "curve"
    assert not ui.ran


@pytest.mark.parametrize('present', [True, False])
def test_dashboard_shows_voltage_registered_oc_vrm_and_storage_without_hiding_missing_sensors(present):
    service = FakeService()
    service.rendimiento = lambda: SimpleNamespace(to_dict=lambda: {'cpu_voltage': 1199} if present else {})
    service.estado_cpu_oc_persistente = lambda: {'applied_this_boot': present, 'config':
                                               {'valid': True, 'frequency': 3850, 'scale': -34}}
    service.estado_control_fan_sistema = lambda: {'enabled': True, 'policy': {'mode': 'curve'}}
    ctx, ui = make_context(service), FakeUI()
    ctx.metrics = deepcopy(ctx.metrics)
    ctx.metrics['disk'] = {'used': 10 * 2**30, 'total': 100 * 2**30}
    ctx.metrics['sensors'].update(vrm_cpu_temperature_c=58 if present else None,
                                  vrm_gpu_temperature_c=61 if present else None)
    shown = text_of(render(build_pages()['dashboard'], ctx, ui))
    assert 'Core voltage' in shown and 'Registered OC' in shown
    assert ('VRM CPU' in shown and 'VRM GPU' in shown) if present else 'No sensor reads the power rails' in shown
    assert '10.0/100.0 GiB' in shown and 'System service' in shown
    assert 'N8' in shown and 'Hidden' in shown
    if present:
        assert '1.199 V' in shown and '3850 MHz' in shown and '-34' in shown
    else:
        assert '3850 MHz' not in shown and 'Not detected' in shown


@pytest.mark.parametrize("confirm", [True, False])
def test_prepare_both_sensor_groups_only_in_the_console(confirm):
    service, ui = FakeService(), FakeUI(confirm=confirm)
    ctx = make_context(service)
    ctx.state("dashboard")["selected"] = {"runtime", "fan_pwm", "board_sensors"}
    layout = render(build_pages()["dashboard"], ctx, ui, "prepare")
    assert "lockdown=integrity" not in text_of(layout)
    choice(layout, "Prepare selected (3)").handler(ui)
    calls = [kw for name, _, kw in service.calls if name == "instalar_dependencias_bc250"]
    assert len(calls) == int(confirm)
    if confirm:
        assert set(calls[0]["components"]) == {"runtime", "fan_pwm", "board_sensors"}
        assert calls[0]["include_pwm"] and ui.ran


def test_dashboard_installs_telemetry_only_after_confirmation_and_in_the_console():
    service, ui = FakeService(), FakeUI()
    ctx = make_context(service)
    ui.choose = lambda title, options: 'install'
    choice(render(build_pages()['dashboard'], ctx, ui, 'prepare'), 'BC250-Telemetry service ›').handler(ui)
    assert ('gestionar_apu_telemetry', ('install',), {}) in service.calls
    assert ui.confirmations and ui.ran
    service.calls.clear()
    ui.confirm_answer = False
    ui.choose = lambda title, options: 'install'
    choice(render(build_pages()['dashboard'], ctx, ui, 'prepare'), 'BC250-Telemetry service ›').handler(ui)
    assert not service.calls


