"""Boot option state agrees across the shared web and TUI presentations."""
from types import SimpleNamespace

import pytest

from apps.tui.pages import compat as tui_compat
from apps.tui.pages import extras as tui
from apps.web.modules import additional_settings_compat as web_compat
from apps.web.modules import additional_settings_presentation as web
from apps.web.modules.additional_settings import Invalid, Pendiente, Selector


@pytest.mark.parametrize("frontend", [tui_compat, web_compat])
def test_pending_restore_displays_next_boot_state(frontend):
    state = {"helper_available": True, "kernel_options": {
        "available": True, "allowed": ["nosmt"], "arguments": {
            "nosmt": {"active": True, "configured": False, "managed": False, "external": False}}}}
    panel = frontend.kernel_options(SimpleNamespace(), state)
    row = panel.blocks[0]
    assert row.badge == "Reboot required"
    if frontend is tui_compat:
        assert row.label.startswith("[ ]")
    else:
        assert row.encendida is False


@pytest.mark.parametrize("frontend", [tui, web])
@pytest.mark.parametrize("key", ["bazzite_mitigations", "bazzite_smt", "bazzite_boot_messages"])
def test_external_bazzite_arguments_have_no_restore_action(frontend, key):
    service = SimpleNamespace()
    ctx = SimpleNamespace(service=service, state=lambda _key: {})
    data = {"tools": {key: {"available": True, "active": True, "configured": True, "managed": False}}}
    panels = frontend.AdditionalSettingsPage()._boot_options(ctx, data, "bazzite")
    row = panels[0].blocks[0]
    assert row.badge == "Set outside Control Center" and not row.enabled
    if frontend is web:
        assert row.encendida is True and row.acciones == []
    else:
        assert row.label.startswith("[x]")


@pytest.mark.parametrize("frontend", [tui, web])
def test_owned_bazzite_argument_offers_restore(frontend):
    ctx = SimpleNamespace(service=SimpleNamespace(), state=lambda _key: {})
    data = {"tools": {"bazzite_smt": {"available": True, "active": False, "configured": True,
                                       "managed": True, "reboot_required": True}}}
    row = frontend.AdditionalSettingsPage()._boot_options(ctx, data, "bazzite")[0].blocks[0]
    assert row.enabled and row.badge == "Reboot required"
    if frontend is web:
        assert row.encendida is True and row.acciones[0].label == "Restore SMT"


@pytest.mark.parametrize("frontend", [tui_compat, web_compat])
def test_supported_mastag_values_are_offered_and_external_values_are_protected(frontend):
    option = "amdgpu.bc250_cc_wgp_mask"
    setup = {"helper_available": True, "kernel_options": {"available": True, "backend": "grub",
        "allowed": ["nosmt"], "arguments": {}, "values": {
            option: {"supported": True, "active": None, "configured": None, "managed": None, "external": False}}}}
    panel = frontend.kernel_options(SimpleNamespace(), setup)
    row = next(row for row in panel.blocks if "Selective CU mask" in row.label)
    assert row.enabled
    setup["kernel_options"]["values"][option].update(external=True, configured="0x1f,0x1f,0x1f,0x1f")
    row = next(row for row in frontend.kernel_options(SimpleNamespace(), setup).blocks if "Selective CU mask" in row.label)
    assert not row.enabled and row.badge == "Set outside Control Center"


@pytest.mark.parametrize("value", ["0x00,0x00,0x00,0x00", "0x20,0x01,0x01,0x01", "$(touch /tmp/no)", 1])
def test_web_kernel_value_rejects_invalid_or_unsafe_input(value):
    with pytest.raises(Invalid):
        Selector([value]).ask_kernel_value("Mask", "", "wgp-mask", "format")


def test_web_kernel_value_requests_input_and_accepts_a_valid_mask():
    with pytest.raises(Pendiente) as pending:
        Selector([]).ask_kernel_value("Mask", "0x1f,0x1f,0x1f,0x1f", "wgp-mask", "format")
    assert pending.value.formulario["kind"] == "kernel_value"
    assert Selector(["0x01,0x02,0x03,0x04"]).ask_kernel_value("Mask", "", "wgp-mask", "format") == "0x01,0x02,0x03,0x04"


def test_web_mastag_value_is_confirmed_and_sent_to_the_shared_service():
    calls = []
    service = SimpleNamespace(gestionar_valor_kernel_mastag=lambda key, value: calls.append((key, value)))
    setup = {"helper_available": True, "kernel_options": {"available": True, "backend": "grub",
        "allowed": ["nosmt"], "arguments": {}, "values": {
            "amdgpu.bc250_cc_wgp_mask": {"supported": True, "active": None, "configured": None,
                                         "managed": None, "external": False}}}}
    row = next(row for row in web_compat.kernel_options(service, setup).blocks if "Selective CU mask" in row.label)
    action = row.acciones[0]
    value = "0x01,0x02,0x03,0x04"
    with pytest.raises(Pendiente) as pending:
        action.show(Selector([value]))
    assert pending.value.formulario["kind"] == "confirm" and calls == []
    action.show(Selector([value], ejecutar=True))
    assert calls == [("wgp-mask", value)]
