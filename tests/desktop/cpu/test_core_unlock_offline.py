"""Exercise each front end down to the privileged command, without running it."""

from types import SimpleNamespace

import pytest
from bc250cc.infrastructure.cpu import cpu_repository
from bc250cc.infrastructure.ipc import system_service
from PyQt6.QtWidgets import QDialog

from apps.desktop.pages import cpu_smu
from apps.tui.i18n import set_language
from apps.tui.layout import Glyphs, build_layout
from apps.tui.pages.cpu import CpuPage
from apps.web import actions, data
from tests.tui.fakes import FakeUI, make_context

HELPER = "/usr/libexec/bc250-control-center/bc250-core-unlock-helper"


@pytest.fixture
def offline(monkeypatch, tmp_path):
    set_language("en")
    repo = cpu_repository.CPURepository()
    monkeypatch.setattr(cpu_repository, "detect_init_manager", lambda: SimpleNamespace(kind="systemd"))
    monkeypatch.setattr(cpu_repository, "cpu_threads_present", lambda: 12)
    monkeypatch.setattr(cpu_repository, "is_bc250_platform", lambda: True)
    monkeypatch.setattr(cpu_repository, "detect_core_unlock_persistence", lambda **kw: {})
    monkeypatch.setattr(system_service, "require_bc250_hardware", lambda: None)
    monkeypatch.setattr(repo, "_tool_dir", lambda: tmp_path, raising=False)
    monkeypatch.setattr(repo, "_command_path", lambda name: name == "pkexec", raising=False)
    monkeypatch.setattr(repo, "_service_state", lambda *args: "inactive", raising=False)
    monkeypatch.setattr(repo, "_core_unlock_helper_path", lambda: HELPER)
    monkeypatch.setattr(repo, "_persistent_payload_ready", lambda path: path == HELPER)
    monkeypatch.setattr(repo, "_ejecutar", lambda *a, **kw: pytest.fail("Unexpected checkout command"), raising=False)
    service = system_service.SistemaService(repo)
    snapshot = service.estado_desbloqueo_nucleos_cpu()
    assert not snapshot["repository_ready"]
    assert snapshot["persistent_payload_ready"]
    return service, snapshot


def test_desktop_installs_from_the_persistence_button(qtbot, offline, monkeypatch):
    service, snapshot = offline
    page = cpu_smu.CpuSmuPage(service)
    qtbot.addWidget(page)
    commands = []
    monkeypatch.setattr(cpu_smu, "ConfirmDialog", lambda *a, **kw: SimpleNamespace(
        exec=lambda: QDialog.DialogCode.Accepted))
    monkeypatch.setattr(page, "_build_and_start_process", lambda build, *args: commands.append(build()))
    page._apply_refresh_payload({"core_unlock": snapshot})
    view = page._unified_cpu_control
    view._choose_mode("persistent")
    view.unlock_button.click()
    assert commands[0][-2:] == [HELPER, "--persist-install"]
    page._apply_refresh_payload({"core_unlock": dict(snapshot, persistent_payload_ready=False)})
    assert not view.unlock_button.isEnabled()
    assert view.unlock_button.toolTip()
    assert view._unlock_note.text() == view.unlock_button.toolTip()
    page._apply_refresh_payload({"core_unlock": snapshot})
    assert view.unlock_button.isEnabled()
    assert not view._unlock_note.text()


def test_tui_installs_from_the_cores_tab(offline):
    service, snapshot = offline
    ctx, ui, page = make_context(), FakeUI(), CpuPage()
    ctx.service = service
    commands = []
    ui.shell = commands.append

    def click(label):
        panels = page.build(ctx, {"unlock": snapshot}, "cores", ui)
        choices = build_layout(panels, 100, Glyphs.for_terminal(unicode_ok=True)).choices
        choice = next(item for item in choices if item.label == label)
        assert choice.enabled
        choice.handler(ui)

    click("Persistence")
    click("Install persistence and restart")
    assert ui.confirmations[-1][1]
    assert commands[0][-2:] == [HELPER, "--persist-install"]


def test_web_installs_and_can_remove_without_the_payload(offline):
    service, snapshot = offline
    ctx = make_context(service)
    controls = data._cpu({"unlock": snapshot}, ctx)["unlock_controls"]
    assert controls["offered"] and controls["persist_allowed"] and not controls["temporary_allowed"]
    commands = []
    risk, install = actions.all_actions()["cpu.unlock_persist"](ctx, {"mask": 0x77, "force_mask": False}, commands.append)
    assert risk == 2
    install()
    assert commands[0][-2:] == [HELPER, "--persist-install"]
    service.repo._persistent_payload_ready = lambda path: False
    snapshot.update(persistent_payload_ready=False, persistence={"boot_service_installed": True})
    controls = data._cpu({"unlock": snapshot}, ctx)["unlock_controls"]
    assert controls["hint"] and not controls["persist_allowed"] and controls["remove_allowed"]
    _, remove = actions.all_actions()["cpu.unlock_persist_off"](ctx, {}, commands.append)
    remove()
    assert commands[1][-2:] == [HELPER, "--persist-uninstall"]


def test_unreadable_temporary_tools_do_not_hide_the_boot_service(offline, monkeypatch):
    service, _ = offline

    def unavailable():
        raise PermissionError("read-only home")

    monkeypatch.setattr(service.repo, "_tool_dir", unavailable)
    state = service.estado_desbloqueo_nucleos_cpu()
    assert not state["repository_ready"] and state["persistent_payload_ready"]
    assert service.comando_persistir_desbloqueo_nucleos_cpu()[-2:] == [HELPER, "--persist-install"]
